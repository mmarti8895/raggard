import { test } from "node:test";
import assert from "node:assert/strict";
import { once } from "node:events";
import { join } from "node:path";
import { unlinkSync, writeFileSync } from "node:fs";
import { sourceFixture } from "./source-fixture.mjs";
import { sourceGrant } from "../agents/sources.mjs";
import { createWorkspace, lookup } from "../connected.mjs";
import schema from "../workspace-openapi.json" with { type: "json" };

async function session(t, options) {
  const fixture = sourceFixture();
  t.after(fixture.cleanup);
  const { server, code } = createWorkspace(fixture.path, options);
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  t.after(() => server.close());
  const origin = "http://127.0.0.1:" + server.address().port;
  const headers = { origin, "content-type": "application/json" };
  async function post(
    route,
    body = {},
    status = 200,
    signal = AbortSignal.timeout(12000),
  ) {
    const res = await fetch(origin + "/workspace/" + route, {
      headers,
      method: "POST",
      body: JSON.stringify(body),
      signal,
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
  return { ...fixture, post, build, find, origin, headers };
}

test("paired source review compares equal-size edits before pruning without changing legacy progress", async (t) => {
  const { post, put, folder, build, find } = await session(t);
  const review = () => post("progress", { review: 1 });
  const idle = await post("progress");
  assert.deepEqual(await review(), {
    review: 1,
    state: idle,
    searchable: 0,
    changes: null,
  });
  const before = await build();
  const prior = await find("deletebefore");
  put("a.md", "Replaced note.");
  put("new.md", "Added.");
  unlinkSync(join(folder, "b.md"));
  const preview = await post("preview");
  const rows = preview.files.map(({ path }) =>
    path === "a.md" ? "changed" : path === "new.md" ? "added" : "unchanged",
  );
  const edit = (state) => state.files.find((f) => f.path === "a.md").bytes;
  assert.equal(edit(before), edit(preview));
  assert.equal(
    preview.files.filter((f) => f.path.endsWith("README.md")).length,
    3,
  );
  const result = await review();
  assert.deepEqual(result, {
    review: 1,
    state: preview,
    searchable: 154,
    changes: { rows, removed: 1 },
  });
  assert.deepEqual(await post("progress"), preview);
  assert.doesNotMatch(
    JSON.stringify(result),
    /b\.md|private\.md|synthetic-example|sha256|hidden\.md/,
  );
  await post("citation", { id: prior.id }, 409);
  assert.equal(await find("original"), undefined);
  assert.equal(await find("replaced"), undefined);
  const { revision } = preview;
  const partial = await post("batch", { revision });
  assert.deepEqual(await review(), { ...result, state: partial });
  const published = await post("batch", { revision });
  assert.equal(published.reused, 154);
  assert.deepEqual(await review(), {
    review: 1,
    state: published,
    searchable: 156,
    changes: null,
  });
});

test("paired source review rejects unapproved fields, credentials and expired sessions", async (t) => {
  let time = 0;
  const { post, headers } = await session(t, { now: () => time });
  const denial = { error: "Request refused." };
  for (const request of [
    { review: 0 },
    { review: "1" },
    { review: 1, path: "outside" },
    { review: 1, revision: "unknown" },
  ])
    assert.deepEqual(await post("progress", request, 400), denial);
  const request = { review: 1 };
  for (const key of ["cookie", "x-workspace-csrf", "origin", "authorization"]) {
    const original = headers[key];
    headers[key] = "invalid";
    assert.deepEqual(await post("progress", request, 403), denial);
    if (original) headers[key] = original;
    else delete headers[key];
  }
  time = 900000;
  assert.deepEqual(await post("progress", request, 403), denial);
});

test("workspace OpenAPI distinguishes closed progress requests and their corresponding responses", () => {
  const progress = schema.paths["/workspace/progress"].post;
  assert.deepEqual(
    progress.requestBody.content["application/json"].schema.oneOf,
    [
      { type: "object", additionalProperties: false },
      {
        type: "object",
        additionalProperties: false,
        required: ["review"],
        properties: { review: { const: 1 } },
      },
    ],
  );
  const reference = (name) => ({ $ref: "#/components/schemas/" + name });
  assert.deepEqual(
    progress.responses[200].content["application/json"].schema.oneOf,
    [reference("SourceState"), reference("SourceReview")],
  );
  const { SourceState, SourceReview } = schema.components.schemas;
  assert.equal(SourceState.additionalProperties, false);
  assert.equal(SourceReview.additionalProperties, false);
  assert.deepEqual(SourceReview.properties.state, reference("SourceState"));
  assert.deepEqual(
    SourceReview.properties.changes.oneOf[1].properties.rows.items.enum,
    ["added", "changed", "unchanged"],
  );
});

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
  await post("batch", { revision }, 409);
  const failed = await post("progress", { review: 1 });
  assert.deepEqual(failed.state, state);
  assert.equal(failed.searchable, 0);
  assert.deepEqual(failed.changes, {
    rows: Array(156).fill("added"),
    removed: 0,
  });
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
  assert.deepEqual((await post("progress", { review: 1 })).changes, {
    rows: [],
    removed: 0,
  });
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

function syntheticGrant(t) {
  const f = sourceFixture();
  t.after(f.cleanup);
  const config = { roots: f.roots };
  return { ...f, grant: sourceGrant(f.path, JSON.stringify(config), config) };
}
function snapshot() {
  return {
    roots: [{ name: "Test" }],
    revision: "same",
    files: [
      {
        id: "one",
        root: 0,
        kind: "git",
        path: "one.md",
        bytes: 4,
        sha256: "test",
      },
    ],
  };
}
const sections = () => ({ sections: new Map([["one", ["test"]]]) });

test("stale batch success and failure cannot replace an identical retry", async (t) => {
  const { grant } = syntheticGrant(t);
  for (const outcome of ["success", "failure"]) {
    const held = Promise.withResolvers();
    const { revision } = await grant.preview(snapshot);
    const late = grant.batch(revision, () => held.promise);
    grant.cancel();
    await assert.rejects(grant.batch(revision, sections), /Preview again/);
    await grant.preview(snapshot);
    const retry = grant.progress(true);
    if (outcome === "success") held.resolve(sections());
    else held.reject(Error("old worker detail"));
    await assert.rejects(late, /Preview again/);
    assert.deepEqual(grant.progress(true), retry);
    const state = await grant.batch(revision, sections);
    assert.equal(state.reused, outcome === "success" ? 0 : 1);
    assert.equal(grant.progress(true).changes, null);
  }
});

test("stale preview and search results cannot survive withdrawal, reset or a revoked grant", async (t) => {
  const { grant, path } = syntheticGrant(t);
  for (const action of ["withdraw", "reset", "revoke"]) {
    const { revision } = await grant.preview(snapshot);
    await grant.batch(revision, sections);
    const held = Promise.withResolvers();
    const search = grant.search("test", async () => {
      await held.promise;
      return [{ source_id: "one" }];
    });
    const preview = grant.preview(() => held.promise);
    if (action === "withdraw") grant.withdraw("one");
    else if (action === "reset") grant.reset();
    else unlinkSync(path);
    const stable = grant.progress(true);
    held.resolve(snapshot());
    await Promise.all([
      assert.rejects(preview, /Preview again/),
      assert.rejects(search, /Preview again/),
    ]);
    assert.deepEqual(grant.progress(true), stable);
  }
});

test("expired workers cannot install sections even transiently", async (t) => {
  let time = 0;
  let closed = 0;
  const held = Promise.withResolvers();
  const started = Promise.withResolvers();
  const scan = snapshot();
  const { post } = await session(t, {
    onClose: () => closed++,
    now: () => time,
    run({ build }) {
      if (!build) return scan;
      started.resolve();
      return held.promise;
    },
  });
  const { revision } = await post("preview");
  const pending = post("batch", { revision }, 403);
  await started.promise;
  time = 900000;
  held.resolve(sections());
  await pending;
  assert.ok(!Object.hasOwn(scan.files[0], "sections"));
  await post("progress", { review: 1 }, 403);
  assert.equal(closed, 1);
});

test("a session that expires between publication and disclosure withholds the review", async (t) => {
  let elapsed;
  const { post } = await session(t, {
    now: () => (elapsed === undefined ? 0 : elapsed++),
    run() {
      // Only one valid tick remains after the scan.
      elapsed = 899999;
      return snapshot();
    },
  });
  assert.deepEqual(await post("preview", {}, 403), {
    error: "Request refused.",
  });
  await post("progress", { review: 1 }, 403);
});

test("expiry after source verification still blocks a pending disclosure", async (t) => {
  let tick;
  const { post, build } = await session(t, {
    generatorPort: "18181",
    now: () => (tick === undefined ? 0 : tick++),
    async run(data, signal) {
      const value = await lookup(data, signal);
      if (data.query) tick = 899999;
      return value;
    },
  });
  await post("model", { model, version: 1 });
  const { files } = await build();
  const id = files.find((f) => f.path === "a.md").id;
  const result = await post(
    "chat/preview",
    { question: "Original", version: 1, files: [id] },
    403,
  );
  assert.deepEqual(result, { error: "Request refused." });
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

const model = "qwen2.5-0.5b-instruct-q4_k_m";
const mockCompletion = (content = "Original note.") => ({
  choices: [{ message: { role: "assistant", content } }],
  usage: { prompt_tokens: 100, completion_tokens: 4, total_tokens: 104 },
});
async function chat(t, respond = async () => mockCompletion()) {
  const requests = [];
  const fixture = await session(t, {
    generatorPort: "18181",
    async complete(_, signal, messages, authorize) {
      await authorize();
      requests.push(messages);
      return respond(signal);
    },
  });
  const { post, build } = fixture;
  await post("model", { model, version: 1 });
  const { files } = await build();
  const file = (path) => files.find((f) => f.path === path).id;
  const preview = (question = "Original", path = "a.md", status = 200) =>
    post("chat/preview", { question, version: 1, files: [file(path)] }, status);
  return { ...fixture, requests, preview, file };
}
test("cancel invalidates prior citations, chat drafts and remembered context", async (t) => {
  const { post, find, preview } = await chat(t);
  const { turn } = await preview();
  const result = await post("chat/ask", { turn });
  const hit = await find("original");
  await post("cancel");
  await post("citation", { id: hit.id }, 409);
  await post("chat/citation", { turn, id: result.citations[0] }, 409);
  const draft = await preview("note");
  assert.equal(
    JSON.parse(draft.request).some((m) => m.role === "assistant"),
    false,
  );
  await post("cancel");
  await post("chat/ask", { turn: draft.turn }, 409);
});
test("preview, ask and follow up in one session with a checked citation", async (t) => {
  const { post, preview, requests } = await chat(t);
  const plan = await preview();
  assert.equal(plan.status, "ready");
  assert.equal(requests.length, 0);
  const { turn } = plan;
  const result = await post("chat/ask", { turn });
  assert.deepEqual(requests, [JSON.parse(plan.request)]);
  assert.equal(result.status, "answered");
  assert.equal(result.usage.total, 104);
  const { line, path } = await post("chat/citation", {
    turn,
    id: result.citations[0],
  });
  assert.equal(line, 1);
  assert.equal(path, "a.md");
  await post("chat/ask", { turn }, 409);
  const follow = JSON.parse((await preview("note")).request);
  assert.ok(
    follow.some(
      (m) => m.role === "assistant" && m.content === "Original note.",
    ),
  );
  const switched = await preview("deletebefore", "b.md");
  assert.doesNotMatch(switched.request, /Original/);
  await post("model", { model: null, version: 2 });
  await post("chat/ask", { turn: switched.turn }, 409);
  await post("model", { model, version: 3 });
  await post("chat/ask", { turn: switched.turn }, 409);
});
test("withdrawing the file aborts the turn, its links and remembered text", async (t) => {
  const started = Promise.withResolvers();
  const { post, preview, file } = await chat(t, async (signal) => {
    started.resolve();
    await once(signal, "abort");
    return mockCompletion();
  });
  const { turn } = await preview();
  const pending = post("chat/ask", { turn }, 409);
  await started.promise;
  await post("withdraw", { id: file("a.md") });
  await pending;
  await post("chat/citation", { turn, id: "1" }, 409);
  assert.doesNotMatch(
    (await preview("deletebefore", "b.md")).request,
    /Original/,
  );
});
test("stop discards late output and retry without the model keeps extracts", async (t) => {
  const started = Promise.withResolvers();
  let calls = 0;
  const { post, preview } = await chat(t, async (signal) => {
    if (++calls > 1) throw Error("offline");
    started.resolve();
    await once(signal, "abort");
    return mockCompletion();
  });
  const { turn } = await preview();
  const pending = post("chat/ask", { turn }, 409);
  await started.promise;
  await post("chat/stop", { turn });
  await pending;
  const retry = await preview();
  assert.equal(
    (await post("chat/ask", { turn: retry.turn })).status,
    "offline",
  );
  assert.equal(
    (await post("chat/citation", { turn: retry.turn, id: "1" })).text,
    "Original note.",
  );
  assert.equal(calls, 2);
});

test("no message overrides, invalid file choices, stale requests or unauthorized evidence", async (t) => {
  const { preview, post, file, requests } = await chat(t);
  const valid = { question: "original", version: 1, files: [file("a.md")] };
  for (const body of [
    { ...valid, prompt: "extra" },
    { ...valid, version: 0 },
    { ...valid, files: null },
    { ...valid, files: [] },
    { ...valid, question: "password = example" },
    { ...valid, question: null },
  ])
    await post("chat/preview", body, 400);
  await post("chat/preview", { ...valid, files: ["other"] }, 409);
  const { turn } = await preview("xylophone");
  await post("chat/ask", { turn }, 409);
  await post("chat/citation", { turn }, 400);
  await post("chat/citation", { turn, id: "other" }, 400);
  await post("chat/other", { turn }, 400);
  await post("chat/ask", { turn: "stale" }, 409);
  await post("chat/stop", { turn: "malformed" }, 400);
  await post("chat/stop", { turn: [turn] }, 400);
  await post("chat/stop", { turn, extra: true }, 400);
  assert.equal(requests.length, 0);
});
test("deny any changed stamp before dispatch and reject a late response if consent changes", async (t) => {
  const fixture = await chat(t, async () => {
    unlinkSync(fixture.path);
    return mockCompletion();
  });
  const { post, preview, put, requests } = fixture;
  const first = await preview();
  put(".gitignore", "unused.txt\n");
  await post("chat/ask", { turn: first.turn }, 409);
  assert.equal(requests.length, 0);
  const next = await preview();
  await post("chat/ask", { turn: next.turn }, 403);
});
test("an unsupported claim does not enter history and turns never cross sessions", async (t) => {
  const one = await chat(t, async () => mockCompletion("invented"));
  const two = await chat(t);
  const { turn } = await one.preview();
  const result = await one.post("chat/ask", { turn });
  assert.equal(result.status, "unsupported");
  assert.doesNotMatch((await one.preview()).request, /invented/);
  await two.post("chat/ask", { turn }, 409);
  assert.equal(two.requests.length, 0);
});
test("while a turn is pending, reject overlaps and cancel work when the browser leaves", async (t) => {
  const waiting = Promise.withResolvers(),
    closed = Promise.withResolvers();
  const { post, preview } = await chat(t, async (signal) => {
    waiting.resolve();
    await once(signal, "abort");
    closed.resolve();
    throw Error("cancelled");
  });
  const { turn } = await preview();
  const controller = new AbortController();
  const pending = post("chat/ask", { turn }, 200, controller.signal);
  await waiting.promise;
  await preview("Original", "a.md", 409);
  controller.abort();
  await assert.rejects(pending, { name: "AbortError" });
  await closed.promise;
  await post("chat/stop", { turn });
});

test("a short follow-up can retry after Stop without losing its authorized context", async (t) => {
  const started = Promise.withResolvers();
  let calls = 0;
  const { post, preview } = await chat(t, async (signal) => {
    if (++calls === 2) {
      started.resolve();
      await once(signal, "abort");
    }
    return mockCompletion();
  });
  const original = await preview();
  await post("chat/ask", { turn: original.turn });
  const follow = await preview("Which one?");
  assert.equal(follow.status, "ready");
  const pending = post("chat/ask", { turn: follow.turn }, 409);
  await started.promise;
  await post("chat/stop", { turn: follow.turn });
  await pending;
  const retry = await preview("Which one?");
  assert.equal(retry.request, follow.request);
  assert.equal(
    (await post("chat/ask", { turn: retry.turn })).status,
    "answered",
  );
});

const joint = (file) => ({
  version: 1,
  files: [file("z/README.md"), file("a.md")],
  question: "Gitlast Original",
});
test("two approved files produce one request with citations into both versions", async (t) => {
  const { file, post, requests, roots } = await chat(t, async () =>
    mockCompletion("Gitlast shipped on Monday.\nOriginal note."),
  );
  const body = joint(file);
  const reversed = await post("chat/preview", {
    ...body,
    files: body.files.toReversed(),
  });
  assert.deepEqual(
    reversed.evidence.map((r) => r.kind),
    ["folder", "git"],
  );
  const plan = await post("chat/preview", body);
  assert.equal(plan.status, "ready");
  assert.equal(requests.length, 0);
  assert.deepEqual(
    plan.evidence.map((r) => r.kind),
    ["git", "folder"],
  );
  const { turn } = plan;
  const result = await post("chat/ask", { turn });
  assert.deepEqual(requests, [JSON.parse(plan.request)]);
  assert.equal(result.status, "answered");
  assert.deepEqual(result.citations, ["1", "2"]);
  const first = await post("chat/citation", { turn, id: "1" });
  const second = await post("chat/citation", { turn, id: "2" });
  assert.equal(first.commit, roots[0].commit);
  assert.equal(first.line, 2);
  assert.equal(second.text, "Original note.");
  assert.equal(second.path, "a.md");
  assert.equal(second.line, 1);
  assert.equal(second.commit, plan.evidence[1].commit);
  const follow = await post("chat/preview", {
    ...body,
    question: "Which ones?",
  });
  assert.ok(
    JSON.parse(follow.request).some(
      (m) => m.role === "assistant" && m.content === result.answer,
    ),
  );
  const single = await post("chat/preview", { ...body, files: [file("a.md")] });
  assert.doesNotMatch(single.request, /Monday/);
});
test("withdrawing the folder after model failure invalidates both links and preserves Git search", async (t) => {
  const { post, file, find, requests } = await chat(t, async () => {
    throw Error("offline");
  });
  const body = joint(file);
  const { turn } = await post("chat/preview", body);
  assert.equal((await post("chat/ask", { turn })).status, "offline");
  assert.equal(requests.length, 1);
  await post("withdraw", { id: file("a.md") });
  for (const id of ["1", "2"]) await post("chat/citation", { turn, id }, 409);
  await post("chat/preview", body, 409);
  const hit = await find("Gitlast");
  const checked = await post("citation", { id: hit.id });
  assert.equal(checked.path, "z/README.md");
  assert.equal(checked.text, "Gitlast shipped on Monday.");
  assert.equal(requests.length, 1);
});
test("a joint request needs distinct active sources of both kinds with matching evidence", async (t) => {
  const { post, file, requests } = await chat(t);
  const body = joint(file);
  await post(
    "chat/preview",
    { ...body, files: [...body.files, file("c.md")] },
    400,
  );
  for (const pair of [
    ["a.md", "b.md"],
    ["a.md", "a.md"],
    ["guide/1.md", "z/README.md"],
  ])
    await post("chat/preview", { ...body, files: pair.map(file) }, 409);
  const partial = await post("chat/preview", { ...body, question: "Gitlast" });
  assert.equal(partial.status, "empty");
  assert.equal(partial.request, undefined);
  await post("chat/ask", { turn: partial.turn }, 409);
  assert.equal(requests.length, 0);
});

import { potion } from "../agents/potion.mjs";
test("ranking is pinned at startup and never controlled by a request", async (t) => {
  const load = t.mock.method(potion, "load", () => {
    throw Error("Missing weights");
  });
  await assert.rejects(session(t, { retrieval: "invalid" }), /retrieval/i);
  await assert.rejects(session(t, { retrieval: "hybrid" }), /weights/);
  load.mock.mockImplementation(() => () => new Float32Array(256));
  for (const retrieval of ["vector", "hybrid"]) {
    const { post, origin } = await session(t, {
      retrieval,
      run: async (data, signal) => {
        assert.equal(data.retrieval, retrieval);
        return lookup(data, signal);
      },
    });
    const page = await fetch(origin, { signal: AbortSignal.timeout(5000) });
    assert.match(await page.text(), new RegExp(retrieval + " search", "i"));
    await post("preview");
    await post("search", { query: "hello", mode: "lexical" }, 400);
  }
});
