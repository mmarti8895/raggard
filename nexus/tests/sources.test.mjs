import { test } from "node:test";
import assert from "node:assert/strict";
import { once } from "node:events";
import { join } from "node:path";
import { unlinkSync, writeFileSync } from "node:fs";
import { sourceFixture } from "./source-fixture.mjs";
import { createWorkspace, lookup } from "../connected.mjs";

async function session(t, options) {
  const fixture = sourceFixture();
  t.after(fixture.cleanup);
  const { server, code } = createWorkspace(fixture.path, options);
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  t.after(() => server.close());
  const origin = "http://127.0.0.1:" + server.address().port;
  const headers = { origin, "content-type": "application/json" };
  async function post(route, body = {}, status = 200) {
    const res = await fetch(origin + "/workspace/" + route, {
      headers,
      method: "POST",
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(12000),
    });
    assert.equal(res.status, status, route);
    if (route === "session")
      headers.cookie = res.headers.get("set-cookie").split(";")[0];
    return res.json();
  }
  const paired = await post("session", { code });
  assert.equal(paired.sources, true);
  headers["x-workspace-csrf"] = paired.csrf;
  async function build() {
    let state = await post("preview");
    while (state.queued)
      state = await post("batch", { revision: state.revision });
    return state;
  }
  async function find(query) {
    const {
      evidence: [hit],
    } = await post("search", { query });
    return hit;
  }
  return { ...fixture, post, build, find };
}

test("confirm all Git and folder batches and inspect the final Git file", async (t) => {
  const { post, find, roots } = await session(t);
  const preview = await post("preview");
  assert.equal(preview.files.length, 156);
  assert.equal(preview.queued, 156);
  assert.equal(preview.active, "");
  assert.equal(
    preview.files.filter((f) => f.path.endsWith("README.md")).length,
    3,
  );
  assert.ok(Object.keys(preview.skipped).length);
  assert.doesNotMatch(
    JSON.stringify(preview),
    /hidden.md|private.md|synthetic-example/,
  );
  const { revision } = preview;
  await post("search", { query: "gitlast" }, 409);
  const first = await post("batch", { revision });
  assert.equal(first.indexed, 128);
  assert.equal(first.active, "");
  const done = await post("batch", { revision });
  assert.equal(done.active, revision);
  const hit = await find("gitlast");
  assert.equal(hit.kind, "git");
  const checked = await post("citation", { id: hit.id });
  assert.equal(checked.commit, roots[0].commit);
  assert.equal(checked.path, "z/README.md");
  assert.equal(checked.rootLabel, "1. checkout");
  assert.equal(checked.line, 2);
});

test("cancel refresh after edits, deletion and withdrawal without publishing a partial revision", async (t) => {
  const { post, find, build, put, folder } = await session(t);
  const active = await build();
  const old = await find("withdrawthis");
  put("a.md", "Editeditem.");
  unlinkSync(join(folder, "b.md"));
  const removed = active.files.find((f) => f.path === "c.md");
  await post("withdraw", { id: removed.id });
  await post("citation", { id: old.id }, 409);
  assert.equal(await find("withdrawthis"), undefined);
  const { revision, active: previous } = await post("preview");
  assert.equal(previous, active.active);
  await post("batch", { revision });
  assert.equal((await post("cancel")).active, previous);
  assert.equal(await find("editeditem"), undefined);
  const fresh = await build();
  assert.equal(fresh.indexed, 154);
  assert.equal(fresh.reused, 153);
  assert.equal((await find("editeditem")).kind, "folder");
  assert.equal(await find("deletebefore"), undefined);
  assert.equal(await find("withdrawthis"), undefined);
});

test("later batch drift blocks publication, retry resolves the original line and rejects stale citations", async (t) => {
  const { post, find, build, put, path } = await session(t);
  const { revision } = await post("preview");
  await post("batch", { revision });
  put("a.md", "Changed after preview");
  await post("batch", { revision }, 409);
  const state = await post("progress");
  assert.equal(state.active, "");
  assert.ok(state.failed);
  await build();
  const hit = await find("folderlast");
  const row = await post("citation", { id: hit.id });
  assert.equal(row.path, "z.txt");
  assert.equal(row.line, 1001);
  assert.equal(row.start_byte, 14000);
  put("z.txt", "Changed.");
  await post("citation", { id: hit.id }, 409);
  writeFileSync(path, "{}");
  await post("preview", {}, 403);
});
test("invalid grants, linked or overlapping roots and incomplete pins fail before pairing", (t) => {
  const f = sourceFixture();
  t.after(f.cleanup);
  const folder = f.roots[1],
    git = f.roots[0];
  for (const roots of [
    null,
    [],
    [folder, folder, folder],
    [folder, folder],
    [folder, { ...folder, root: f.dir }],
    [{ kind: "url", root: f.dir }],
    [{ ...folder, extra: 1 }],
    [{ ...git, commit: 123 }],
    [{ ...git, commit: "HEAD" }],
    [{ ...folder, root: "." }],
    [{ ...folder, root: f.path }],
  ]) {
    writeFileSync(f.path, JSON.stringify({ roots }));
    assert.throws(() => createWorkspace(f.path));
  }
});

test("reject new paths, mismatched revisions and withdrawals outside a preview", async (t) => {
  const { post, path } = await session(t);
  await post("preview", { path: "outside" }, 400);
  await post("batch", { revision: "invalid" }, 409);
  await post("withdraw", { id: "unknown" }, 409);
  const preview = await post("preview");
  await post("batch", { revision: "invalid" }, 409);
  const state = await post("withdraw", { id: preview.files[0].id });
  assert.equal(state.active, "");
  assert.equal((await post("preview")).skipped.withdrawn, 1);
  unlinkSync(path);
  await post("progress", {}, 403);
});

test("a worker refuses to transfer sections over its remaining budget", async (t) => {
  const { post } = await session(t, {
    run(data, signal) {
      if (data.build) data.remainingBytes = 1;
      return lookup(data, signal);
    },
  });
  const { revision } = await post("preview");
  await post("batch", { revision }, 409);
  assert.equal((await post("progress")).active, "");
});

test("empty scans and an oversized index cannot be published", async (t) => {
  const file = {
    id: "first",
    path: "test.md",
    root: 0,
    sha256: "original",
    bytes: 1,
  };
  let files = [];
  const { post } = await session(t, {
    async run({ build }) {
      if (build)
        return { sections: new Map([["first", "x".repeat(16 * 1024 * 1024)]]) };
      return { revision: "test", files };
    },
  });
  await post("preview");
  await post("batch", { revision: "test" }, 409);
  files = [file];
  await post("preview");
  await post("batch", { revision: "test" }, 409);
  assert.equal(file.sections === undefined, true);
  await post("batch", { revision: "test" }, 409);
  assert.equal((await post("progress")).active, "");
});

test("cancel or withdraw preempts a running batch and no late result can publish", async (t) => {
  let started;
  const { post } = await session(t, {
    async run({ build }, signal) {
      if (build) {
        started.resolve();
        await once(signal, "abort");
        return { sections: new Map() };
      }
      return {
        revision: "test",
        files: [{ id: "one", path: "one.md", bytes: 4 }],
      };
    },
  });
  for (const action of ["cancel", "withdraw"]) {
    await post("preview");
    started = Promise.withResolvers();
    const pending = post("batch", { revision: "test" }, 409);
    await started.promise;
    await post("preview", {}, 503);
    await post(action, action === "withdraw" ? { id: "one" } : {});
    await pending;
    assert.equal((await post("progress")).active, "");
  }
});

test("a withdrawn catalog withholds even a finished preview", async (t) => {
  const { post, path } = await session(t, {
    async run() {
      writeFileSync(path, "{}");
      return { revision: "test", files: [] };
    },
  });
  await post("preview", {}, 403);
});

test("revoked grant and worker error during preview return a session denial", async (t) => {
  const { post, path } = await session(t, {
    async run() {
      unlinkSync(path);
      throw Error();
    },
  });
  await post("preview", {}, 403);
});
test("the last withdrawal disables search until new sources are confirmed", async (t) => {
  const { post } = await session(t, {
    async run({ build }) {
      if (build) return { sections: new Map([["one", []]]) };
      return {
        revision: "test",
        files: [{ id: "one", path: "one.md", bytes: 4 }],
      };
    },
  });
  await post("preview");
  await post("batch", { revision: "test" });
  assert.equal((await post("withdraw", { id: "one" })).active, "");
  await post("search", { query: "test" }, 409);
});
test("deny a folder result changed after lookup and an ignore change before citation delivery", async (t) => {
  let change;
  const { build, find, post, put } = await session(t, {
    async run(data, signal) {
      const value = await lookup(data, signal);
      if (data.query) change?.();
      return value;
    },
  });
  await build();
  const hit = await find("folderlast");
  change = () => put(".gitignore", "z.txt\n");
  await post("citation", { id: hit.id }, 409);
  change = () => put("a.md", "new");
  await post("search", { query: "original" }, 409);
});
