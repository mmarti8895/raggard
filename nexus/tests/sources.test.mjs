import { test } from "node:test";
import assert from "node:assert/strict";
import { once } from "node:events";
import { join } from "node:path";
import { unlinkSync, writeFileSync } from "node:fs";
import { sourceFixture } from "./source-fixture.mjs";
import { createWorkspace } from "../connected.mjs";

async function session(t) {
  const fixture = sourceFixture();
  t.after(fixture.cleanup);
  const { server, code } = createWorkspace(fixture.path);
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
