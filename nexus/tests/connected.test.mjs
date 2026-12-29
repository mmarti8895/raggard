import { test } from "node:test";
import assert from "node:assert/strict";
import { once } from "node:events";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { repository } from "./repository.mjs";
import { onboard } from "../agents/onboarding.mjs";
import { createWorkspace, lookup } from "../connected.mjs";

function fixture(t, text = "Run tests.\nOrchid ships on Friday.") {
  const dir = mkdtempSync(join(tmpdir(), "bridge-"));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const repo = repository(dir);
  const pin = repo.commit(text);
  const path = join(dir, "grant.json");
  onboard([
    "--repo",
    repo.root,
    "--include",
    "src",
    "--indexed",
    "--commit",
    pin.commit,
    "--output",
    path,
  ]);
  return { path, pin };
}
async function start(t, options) {
  const { path, pin } = fixture(t);
  const { server, code } = createWorkspace(path, options);
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  t.after(() => server.close());
  const origin = "http://127.0.0.1:" + server.address().port;
  const headers = { origin, "content-type": "application/json" };
  function post(route, body, extra, signal = AbortSignal.timeout(8000)) {
    return fetch(origin + "/workspace/" + route, {
      method: "POST",
      headers: { ...headers, ...extra },
      body: JSON.stringify(body),
      signal,
    });
  }
  async function connect() {
    const response = await post("session", { code });
    assert.equal(response.status, 200);
    const cookie = response.headers.get("set-cookie");
    assert.match(cookie, /HttpOnly.*SameSite=Strict/);
    headers.cookie = cookie.split(";")[0];
    const { csrf, expiresIn, generator } = await response.json();
    assert.equal(expiresIn, 900);
    headers["x-workspace-csrf"] = csrf;
    return generator;
  }
  return { connect, post, path, pin, code, origin };
}
const terms = { query: "orchid" };
test("paired prebuilt catalogs cannot enable source management through review", async (t) => {
  const { connect, post } = await start(t);
  const review = { review: 1 };
  assert.equal((await post("progress", review)).status, 403);
  await connect();
  const result = await post("progress", review);
  assert.equal(result.status, 400);
  assert.deepEqual(await result.json(), { error: "Request refused." });
});
test("paired browser searches the approved commit and checks its citation", async (t) => {
  const { connect, post, pin } = await start(t);
  await connect();
  const {
    evidence: [row],
  } = await (await post("search", terms)).json();
  assert.equal(row.text, "Orchid ships on Friday.");
  assert.equal(row.commit, pin.commit);
  const checked = await (await post("citation", { id: row.id })).json();
  assert.deepEqual(checked, {
    ...row,
    path: pin.path,
    line: 2,
    start_byte: 11,
    end_byte: 34,
    source_sha256: checked.source_sha256,
  });
  assert.match(checked.source_sha256, /^[a-f0-9]{64}$/);
});
test("deny requests without a session or outside the grant", async (t) => {
  const { connect, post } = await start(t);
  assert.equal((await post("search", terms)).status, 403);
  await connect();
  assert.equal(
    (await post("search", { ...terms, path: "outside" })).status,
    400,
  );
  assert.equal((await post("citation", { id: "unknown" })).status, 403);
});
test("close and withdrawal both prevent citation access", async (t) => {
  for (const close of [true, false]) {
    const { connect, post, path } = await start(t);
    await connect();
    const {
      evidence: [{ id }],
    } = await (await post("search", terms)).json();
    if (close) assert.equal((await post("close", {})).status, 200);
    else writeFileSync(path, "{}");
    assert.equal((await post("citation", { id })).status, 403);
  }
});
import http from "node:http";
import tty from "node:tty";
import { fileURLToPath } from "node:url";

test("validate the entire catalog before accepting any connection", (t) => {
  const { path } = fixture(t, "Orchid contact test@example.invalid.");
  assert.throws(() => createWorkspace(path), /narrow/);
  assert.throws(
    () =>
      createWorkspace(
        fileURLToPath(new URL("../example.json", import.meta.url)),
      ),
    /indexed/,
  );
  assert.throws(() => createWorkspace("//remote/share"), /local/);
});

test("reject malformed, oversized and cross-origin requests without query execution", async (t) => {
  const { origin, post, code, connect } = await start(t, { run: assert.fail });
  const raw = http.request(origin, { headers: { Host: "example.invalid" } });
  raw.end();
  const [bad] = await once(raw, "response");
  assert.equal(bad.statusCode, 403);
  bad.resume();
  for (const headers of [
    { origin: "null" },
    { authorization: "invalid" },
    { "content-type": "text/plain" },
    { "content-encoding": "gzip" },
  ]) {
    const denial = await post("session", { code }, headers);
    assert.equal(denial.status, 403);
    assert.equal(denial.headers.get("access-control-allow-origin"), null);
  }
  assert.equal((await fetch(origin + "/workspace/search")).status, 403);
  for (const input of [null, [], 1, { code: "a".repeat(4097) }])
    assert.equal((await post("session", input)).status, 400);
  assert.equal((await post("session", { code: "invalid" })).status, 403);
  await connect();
  assert.equal((await post("session", { code })).status, 403);
  for (const headers of [{ cookie: "" }, { "x-workspace-csrf": "" }])
    assert.equal((await post("search", terms, headers)).status, 403);
  for (const body of [
    { query: 123 },
    { query: "" },
    { query: "x".repeat(501) },
    { query: '"phrase"' },
    { query: "ok", scope: "repository" },
    { source_ids: ["other"] },
  ])
    assert.equal((await post("search", body)).status, 400);
  assert.equal((await post("unsupported", terms)).status, 400);
});

test("expire before release, never overlap requests or leak partial evidence", async (t) => {
  let clock = 0;
  const started = Promise.withResolvers(),
    finish = Promise.withResolvers();
  const { post, connect } = await start(t, {
    now: () => clock,
    run() {
      started.resolve();
      return finish.promise;
    },
  });
  await connect();
  const pending = post("search", terms);
  await started.promise;
  assert.equal((await post("search", terms)).status, 503);
  clock = 900000;
  finish.resolve([{ text: "withheld" }]);
  const response = await pending;
  assert.equal(response.status, 403);
  assert.doesNotMatch(await response.text(), /withheld/);
  assert.equal((await post("search", terms)).status, 403);
});

test("worker enforces its pinned grant and caller cancellation", async (t) => {
  const { path } = fixture(t);
  await assert.rejects(
    lookup({ path, grantDigest: "changed" }, new AbortController().signal),
    /Grant changed/,
  );
  const controller = new AbortController();
  const stopped = lookup({ path }, controller.signal);
  controller.abort();
  await assert.rejects(stopped, /Stopped/);
});
test("worker failures and changed citations fail closed", async (t) => {
  let rows;
  const { post, connect } = await start(t, {
    async run() {
      if (!rows) throw Error("private checkout");
      return rows;
    },
  });
  await connect();
  const failure = await post("search", terms);
  assert.equal(failure.status, 503);
  assert.doesNotMatch(await failure.text(), /checkout/);
  rows = [{ git: { commit: "a" }, source_sha256: "one" }];
  const {
    evidence: [{ id }],
  } = await (await post("search", terms)).json();
  rows[0].source_sha256 = "two";
  assert.equal((await post("citation", { id })).status, 403);
  rows = [];
  assert.equal((await post("citation", { id })).status, 403);
  assert.deepEqual(await (await post("search", terms)).json(), {
    evidence: [],
  });
  assert.equal((await post("citation", { id })).status, 403);
});
test("close interrupts outstanding work", async (t) => {
  const started = Promise.withResolvers();
  const { post, connect } = await start(t, {
    async run(_, signal) {
      started.resolve();
      await once(signal, "abort");
      throw Error();
    },
  });
  await connect();
  const pending = post("search", terms);
  await started.promise;
  await post("close", {});
  assert.equal((await pending).status, 403);
});
test("serve only connected assets with same-origin restrictions", async (t) => {
  const { origin } = await start(t);
  for (const url of ["/", "/workspace.mjs", "/workspace.css"]) {
    const response = await fetch(origin + url);
    assert.equal(response.status, 200);
    assert.match(
      response.headers.get("content-security-policy"),
      /connect-src 'self'/,
    );
    assert.equal(response.headers.get("cache-control"), "no-store");
  }
  assert.equal((await fetch(origin + "/app.mjs")).status, 403);
});
test("launcher prints a private one-time code on loopback and fails safely on bad arguments", async (t) => {
  const { path } = fixture(t);
  // Node's isolated test runner also writes binary reporter messages through
  // stdout. Forward those unchanged and capture only actual launcher text.
  const output = [];
  const write = process.stdout.write;
  t.mock.method(process.stdout, "write", function (chunk, ...args) {
    if (typeof chunk !== "string") return write.call(this, chunk, ...args);
    output.push(chunk);
    return true;
  });
  const terminal = t.mock.method(tty, "isatty", () => true);
  const err = t.mock.method(console, "error", () => {});
  const listen = t.mock.method(
    http.Server.prototype,
    "listen",
    function (port, host, ready) {
      this.address = () => ({ port: 8767 });
      ready();
    },
  );
  const previous = process.argv,
    exit = process.exitCode;
  try {
    process.argv = ["node", "connect", path];
    const { launch } = await import("../connect.mjs");
    assert.deepEqual(listen.mock.calls[0].arguments.slice(0, 2), [
      0,
      "127.0.0.1",
    ]);
    assert.equal(output.length, 2);
    assert.match(
      output[0],
      /^Raggard workspace at http:\/\/127\.0\.0\.1:8767\n$/,
    );
    assert.match(
      output[1],
      /^One-time pairing code \(private, valid for 15 minutes\): [a-f0-9]{32}\n$/,
    );
    terminal.mock.mockImplementation(() => false);
    launch();
    assert.equal(listen.mock.calls.length, 1);
    process.argv.pop();
    launch();
    assert.equal(process.exitCode, 1);
    assert.match(err.mock.calls[0].arguments[0], /catalog/);
  } finally {
    process.argv = previous;
    process.exitCode = exit;
  }
});
test("deadline cancels a slow lookup and a later query can retry", async (t) => {
  const entered = Promise.withResolvers();
  let attempts = 0;
  const { connect, post } = await start(t, {
    async run(_, signal) {
      if (++attempts > 1) return [];
      entered.resolve();
      await once(signal, "abort");
      return [{ text: "late result" }];
    },
  });
  await connect();
  t.mock.timers.enable({ apis: ["setTimeout"] });
  const pending = post("search", terms);
  await entered.promise;
  t.mock.timers.tick(5000);
  assert.equal((await pending).status, 503);
  t.mock.timers.reset();
  assert.equal((await post("search", terms)).status, 200);
});

const model = "qwen2.5-0.5b-instruct-q4_k_m";
const selection = { model, version: 1 };

test("the operator enables a fixed local model and only its synthetic prompt", async (t) => {
  const { connect, post } = await start(t, {
    generatorPort: "18181",
    generate: async () => "Blue.",
  });
  const descriptor = await connect();
  assert.equal(descriptor?.id, model);
  assert.equal(descriptor.endpoint, "http://127.0.0.1:18181");
  assert.equal((await post("model", selection)).status, 200);
  assert.deepEqual(await (await post("model/test", { version: 1 })).json(), {
    text: "Blue.",
  });
});

test("a model failure leaves authorized keyword search usable", async (t) => {
  const { connect, post } = await start(t, {
    generatorPort: "18181",
    generate: async () => {
      throw Error("unavailable");
    },
  });
  await connect();
  await post("model", selection);
  assert.equal((await post("model/test", { version: 1 })).status, 503);
  assert.equal(
    (await (await post("search", terms)).json()).evidence[0].line,
    2,
  );
});

test("disconnect interrupts a test and rejects later attempts on the stale selection", async (t) => {
  const started = Promise.withResolvers();
  const { connect, post } = await start(t, {
    generatorPort: "18181",
    generate: async (_, signal) => {
      started.resolve();
      await once(signal, "abort");
      return "late";
    },
  });
  await connect();
  assert.equal((await post("model", selection)).status, 200);
  const result = post("model/test", { version: 1 });
  await started.promise;
  assert.equal((await post("model", { model: null, version: 2 })).status, 200);
  assert.equal((await result).status, 409);
  assert.equal((await post("model/test", { version: 1 })).status, 409);
});

test("require opt-in, reject overrides, stale selections and extra prompt fields", async (t) => {
  const offline = await start(t);
  assert.equal(await offline.connect(), undefined);
  assert.equal((await offline.post("model", selection)).status, 400);
  const { connect, post } = await start(t, { generatorPort: "18181" });
  await connect();
  for (const body of [
    { ...selection, port: 1234 },
    { ...selection, version: "1" },
    { ...selection, model: "other" },
    { ...selection, version: 0 },
  ]) {
    assert.equal((await post("model", body)).status, 400);
  }
  await post("model", selection);
  assert.equal((await post("model", selection)).status, 400);
  assert.equal((await post("model/test", { version: 0 })).status, 409);
  assert.equal(
    (await post("model/test", { version: 1, prompt: "orchid" })).status,
    409,
  );
});
test("one active probe has a deadline independent of search", async (t) => {
  const started = Promise.withResolvers();
  const { connect, post } = await start(t, {
    generatorPort: "18181",
    generate: async (_, signal) => {
      started.resolve();
      await once(signal, "abort");
      throw Error("timeout");
    },
  });
  await connect();
  await post("model", selection);
  t.mock.timers.enable({ apis: ["setTimeout"] });
  const pending = post("model/test", { version: 1 });
  await started.promise;
  assert.equal((await post("model/test", { version: 1 })).status, 409);
  assert.equal((await post("search", terms)).status, 200);
  t.mock.timers.tick(8000);
  assert.equal((await pending).status, 504);
});
test("close, expiry and browser cancellation suppress a late model reply", async (t) => {
  for (const action of ["close", "expire", "cancel", "switch"]) {
    let time = 0;
    const started = Promise.withResolvers(),
      stopped = Promise.withResolvers();
    const { connect, post } = await start(t, {
      generatorPort: "18181",
      now: () => time,
      generate: async (_, signal) => {
        started.resolve();
        if (action === "expire") time = 900001;
        else await once(signal, "abort");
        stopped.resolve();
        return "late";
      },
    });
    await connect();
    await post("model", selection);
    const ctrl = new AbortController();
    const pending = post("model/test", { version: 1 }, {}, ctrl.signal);
    await started.promise;
    if (action === "close") await post("close", {});
    if (action === "cancel") {
      ctrl.abort();
      await assert.rejects(pending, { name: "AbortError" });
    } else if (action === "switch") {
      await post("model", { ...selection, version: 2 });
      assert.equal((await pending).status, 409);
    } else assert.equal((await pending).status, 403);
    await stopped.promise;
  }
});

test("semantic retrieval must use the approved source workflow", (t) => {
  const { path } = fixture(t);
  assert.throws(
    () => createWorkspace(path, { retrieval: "hybrid" }),
    /source/i,
  );
});
