import { test } from "node:test";
import assert from "node:assert/strict";
import { EventEmitter, once } from "node:events";
import {
  renameSync,
  unlinkSync,
  mkdirSync,
  mkdtempSync,
  readFileSync,
  readdirSync,
  realpathSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import http from "node:http";
import { connect } from "node:net";
import { protect } from "../cli-private.mjs";
import { workspace } from "../cli-workspace.mjs";
import { join } from "node:path";
import { createWorkspace } from "../connected.mjs";
import { repository } from "./repository.mjs";
import { potion } from "../agents/potion.mjs";
import { main } from "../cli-core.mjs";

function fixture(t) {
  const dir = realpathSync.native(mkdtempSync(join(tmpdir(), "rg-launch-")));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const folder = join(dir, "Release notes");
  const temp = join(dir, "temp");
  mkdirSync(folder);
  mkdirSync(temp);
  writeFileSync(join(folder, "notes.md"), "Orchid ships Friday.");
  return { dir, folder, temp };
}

test("connected owner gets one notification on expiry followed by server close", async (t) => {
  const { dir, folder } = fixture(t);
  const path = join(dir, "grant");
  writeFileSync(
    path,
    JSON.stringify({ roots: [{ kind: "folder", root: folder }] }),
  );
  t.mock.timers.enable({ apis: ["setTimeout"] });
  const onClose = t.mock.fn();
  const { server } = createWorkspace(path, { onClose });
  t.mock.timers.tick(900000);
  assert.equal(onClose.mock.callCount(), 1);
  server.close();
  await once(server, "close");
  assert.equal(onClose.mock.callCount(), 1);
});

function launchContext(t) {
  const fs = fixture(t);
  const output = [],
    signals = new EventEmitter();
  const io = {
    interactive: true,
    print: (line) => output.push(line),
    error: (line) => output.push(line),
    confirm: async (label) => label === "Start private workspace?",
  };
  return { ...fs, io, output, signals };
}

async function start(t, ctx, values = { folder: ctx.folder }) {
  const { server } = await workspace.run(
    { values, io: ctx.io },
    { temp: ctx.temp, signals: ctx.signals },
  );
  t.after(() => server.close());
  const { port } = server.address();
  const origin = "http://127.0.0.1:" + port;
  const headers = { origin, "content-type": "application/json" };
  const [code] = /[a-f0-9]{32}$/.exec(ctx.output.at(-1));
  const grant = join(ctx.temp, readdirSync(ctx.temp)[0], "grant.json");
  const closed = once(server, "close");
  assert.ok(ctx.output.join(" ").includes(origin));
  async function post(route, body = {}) {
    return fetch(origin + "/workspace/" + route, {
      method: "POST",
      headers,
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(5000),
    });
  }
  async function pair() {
    const res = await post("session", { code });
    assert.equal(res.status, 200);
    headers.cookie = res.headers.get("set-cookie").split(";")[0];
    const result = await res.json();
    headers["x-workspace-csrf"] = result.csrf;
    return result;
  }
  async function released() {
    await closed;
    assert.equal(server.listening, false);
    assert.deepEqual(readdirSync(ctx.temp), []);
    assert.equal(ctx.signals.listenerCount("SIGINT"), 0);
    assert.equal(ctx.signals.listenerCount("SIGTERM"), 0);
    await assert.rejects(
      fetch(origin, { signal: AbortSignal.timeout(5000) }),
      (e) => e.cause.code === "ECONNREFUSED",
    );
    assert.equal(
      readFileSync(join(ctx.folder, "notes.md"), "utf8"),
      "Orchid ships Friday.",
    );
  }
  return { pair, post, origin, grant, released, server };
}

test("combined review pins the displayed HEAD and finishes Close before releasing the port and grant", async (t) => {
  const ctx = launchContext(t);
  const repo = repository(ctx.dir);
  const { commit } = repo.commit("Orchid ships Thursday.");
  ctx.io.confirm = async () => {
    const review = ctx.output.join(" ");
    assert.ok(
      review.includes(commit) &&
        review.includes(ctx.folder) &&
        review.includes(repo.root),
    );
    assert.match(review, /preview reads files/i);
    assert.deepEqual(readdirSync(ctx.temp), []);
    repo.commit("Orchid ships Saturday.");
    return true;
  };
  const session = await start(t, ctx, { folder: ctx.folder, repo: repo.root });
  const config = JSON.parse(readFileSync(session.grant));
  assert.deepEqual(config.roots, [
    { kind: "git", root: repo.root, commit },
    { kind: "folder", root: ctx.folder },
  ]);
  assert.equal((await session.pair()).sources, true);
  const close = await session.post("close");
  assert.equal(close.status, 200);
  assert.deepEqual(await close.json(), {});
  await session.released();
});

test("changed temporary grants revoke paired and unpaired access", async (t) => {
  for (const paired of [true, false]) {
    const ctx = launchContext(t);
    const session = await start(t, ctx);
    if (paired) await session.pair();
    writeFileSync(session.grant, "{}");
    const res = await session.post(paired ? "progress" : "session");
    assert.equal(res.status, 403);
    assert.deepEqual(await res.json(), { error: "Request refused." });
    await session.released();
  }
});

test("expiry stops paired and unpaired listeners", async (t) => {
  for (const paired of [true, false]) {
    const ctx = launchContext(t);
    t.mock.timers.enable({ apis: ["setTimeout"] });
    const session = await start(t, ctx);
    if (paired) await session.pair();
    t.mock.timers.tick(900000);
    t.mock.timers.reset();
    await session.released();
  }
});

test("Git alone can be interrupted and releases only its own grant", async (t) => {
  const ctx = launchContext(t);
  const repo = repository(ctx.dir);
  repo.commit("Orchid ships Friday.");
  const session = await start(t, ctx, { repo: repo.root });
  assert.equal(JSON.parse(readFileSync(session.grant)).roots.length, 1);
  ctx.signals.emit("SIGINT");
  await session.released();
});

test("reject invalid, redirected or overlapping roots before creating any grant", async (t) => {
  const ctx = launchContext(t);
  const repo = repository(ctx.dir);
  repo.commit("Orchid");
  const io = { ...ctx.io, read: t.mock.fn() };
  for (const args of [
    [],
    ["--folder", ""],
    ["--folder", "//outside"],
    ["--folder", ctx.dir, "--repo", repo.root],
    ["--repo", ctx.folder],
    ["--folder", join(ctx.folder, "notes.md")],
  ]) {
    assert.equal(await main([workspace], ["workspace", ...args], io), 2);
  }
  assert.equal(
    await main([workspace], ["workspace", "--folder", ctx.folder], {
      ...io,
      interactive: false,
    }),
    2,
  );
  assert.equal(io.read.mock.callCount(), 0);
  assert.ok(!ctx.output.join(" ").includes(ctx.dir));
  assert.deepEqual(readdirSync(ctx.temp), []);
});

test("guided paths stay values, and declining or backing out leaves nothing behind", async (t) => {
  const ctx = launchContext(t);
  const answers = ["--repo=bad", "", "", ""];
  assert.deepEqual(await workspace.guide({ ask: () => answers.shift() }), [
    "--folder=--repo=bad",
  ]);
  const prompts = ["1", ctx.folder, "", "", "", "n", "0"];
  assert.equal(
    await main([workspace], [], { ...ctx.io, read: () => prompts.shift() }),
    0,
  );
  assert.deepEqual(prompts, []);
  assert.deepEqual(readdirSync(ctx.temp), []);
});

test("private directory checks reject unprotected grants before disclosure", async (t) => {
  const ctx = launchContext(t);
  const options = { io: ctx.io, values: { folder: ctx.folder } };
  await assert.rejects(workspace.run(options, { temp: ctx.folder }), {
    code: 2,
  });
  await assert.rejects(
    workspace.run(options, {
      temp: ctx.temp,
      secure(dir) {
        assert.deepEqual(readdirSync(dir), []);
        throw Error("No permission");
      },
    }),
    { code: 4 },
  );
  assert.deepEqual(readdirSync(ctx.temp), []);
  assert.doesNotMatch(ctx.output.join(" "), /pairing code/);
  const run = t.mock.fn();
  protect(ctx.temp, { win: true, run, system: ctx.dir });
  const [exe, args, opts] = run.mock.calls[0].arguments;
  assert.ok(exe.startsWith(ctx.dir));
  assert.ok(!args.join(" ").includes(ctx.temp));
  assert.equal(opts.env.RAGGARD_PRIVATE_DIR, ctx.temp);
  assert.equal(opts.timeout, 5000);
  protect(ctx.temp, { win: false, mode: 0o700 });
  assert.throws(() => protect(ctx.temp, { win: false, mode: 0o705 }));
});

test("invalid source policy and listener startup failures leave no grant or code", async (t) => {
  const ctx = launchContext(t);
  const folder = join(ctx.dir, ".ssh");
  mkdirSync(folder);
  await assert.rejects(
    workspace.run({ io: ctx.io, values: { folder } }, { temp: ctx.temp }),
    { code: 4 },
  );
  assert.deepEqual(readdirSync(ctx.temp), []);
  t.mock.method(http.Server.prototype, "listen", function () {
    queueMicrotask(() => this.emit("error", Error("bind failed")));
    return this;
  });
  await assert.rejects(
    workspace.run(
      { io: ctx.io, values: { folder: ctx.folder } },
      { temp: ctx.temp },
    ),
    { code: 4 },
  );
  assert.deepEqual(readdirSync(ctx.temp), []);
  assert.doesNotMatch(ctx.output.join(" "), /pairing code/);
});

test("a stalled connection cannot hold the workspace open after an interrupt", async (t) => {
  const ctx = launchContext(t);
  const { server, released } = await start(t, ctx);
  const socket = connect(server.address().port, "127.0.0.1");
  socket.on("error", t.mock.fn());
  t.after(() => socket.destroy());
  await once(server, "connection");
  socket.write("POST /workspace/session HTTP/1.1\r\n");
  t.mock.timers.enable({ apis: ["setTimeout"] });
  ctx.signals.emit("SIGTERM");
  t.mock.timers.tick(1000);
  t.mock.timers.reset();
  await released();
});

test("cleanup preserves unrelated replacement files and warns if the directory remains", async (t) => {
  const ctx = launchContext(t);
  const { grant, server } = await start(t, ctx);
  renameSync(grant, join(ctx.dir, "saved.json"));
  writeFileSync(grant, "unrelated");
  const closed = once(server, "close");
  ctx.signals.emit("SIGINT");
  await closed;
  assert.equal(readFileSync(grant, "utf8"), "unrelated");
  assert.match(ctx.output.at(-1), /temporary directory/);
});

test("external removal is safe, and an empty checkout fails before review", async (t) => {
  const ctx = launchContext(t);
  const { grant, released } = await start(t, ctx);
  unlinkSync(grant);
  ctx.signals.emit("SIGINT");
  await released();
  const repo = repository(ctx.dir);
  await assert.rejects(
    workspace.run({ io: ctx.io, values: { repo: repo.root } }),
    { code: 2 },
  );
});

test("cleanup never follows a replaced grant directory", async (t) => {
  const ctx = launchContext(t);
  const { grant, server } = await start(t, ctx);
  const [name] = readdirSync(ctx.temp);
  const dir = join(ctx.temp, name);
  renameSync(dir, join(ctx.dir, "moved"));
  mkdirSync(dir);
  writeFileSync(grant, "owner");
  const closed = once(server, "close");
  server.close();
  await closed;
  assert.equal(readFileSync(grant, "utf8"), "owner");
});

test("reject a root exchanged while waiting for confirmation", async (t) => {
  const ctx = launchContext(t);
  ctx.io.confirm = async () => {
    renameSync(ctx.folder, join(ctx.dir, "original"));
    mkdirSync(ctx.folder);
    return true;
  };
  await assert.rejects(
    workspace.run(
      { io: ctx.io, values: { folder: ctx.folder } },
      { temp: ctx.temp, signals: ctx.signals },
    ),
    { code: 2 },
  );
  assert.deepEqual(readdirSync(ctx.temp), []);
});

test("keyword sessions ignore inherited model settings", async (t) => {
  const ctx = launchContext(t);
  const env = process.env;
  t.mock.property(process, "env", {
    ...env,
    RAGGARD_RETRIEVAL: "hybrid",
    RAGGARD_LLAMA_PORT: "18181",
  });
  const session = await start(t, ctx);
  const page = await fetch(session.origin, {
    signal: AbortSignal.timeout(5000),
  });
  assert.match(await page.text(), /Keyword search/);
  assert.equal((await session.pair()).generator, undefined);
  assert.equal(
    (await session.post("model", { model: null, version: 1 })).status,
    400,
  );
  await session.post("close");
  await session.released();
});

test("workspace rejects unsafe ports and unsupported retrieval before confirmation", async (t) => {
  const ctx = launchContext(t);
  const io = { ...ctx.io, read: t.mock.fn() };
  for (const args of [
    ["--model-port", "0"],
    ["--model-port", "65536"],
    ["--model-port", "18181x"],
    ["--model-port", "127.0.0.1:18181"],
    ["--retrieval", "remote"],
  ]) {
    assert.equal(
      await main(
        [workspace],
        ["workspace", "--folder", ctx.folder, ...args],
        io,
      ),
      2,
    );
  }
  assert.equal(io.read.mock.callCount(), 0);
  assert.deepEqual(readdirSync(ctx.temp), []);
});

test("semantic startup fails closed without prepared models", async (t) => {
  const ctx = launchContext(t);
  t.mock.method(potion, "load", () => {
    throw Error("Unavailable");
  });
  for (const retrieval of ["hybrid", "vector"]) {
    await assert.rejects(
      workspace.run(
        { io: ctx.io, values: { folder: ctx.folder, retrieval } },
        { temp: ctx.temp },
      ),
      { code: 4, message: /embedding/i },
    );
  }
  assert.doesNotMatch(ctx.output.join(" "), /pairing code/);
  assert.deepEqual(readdirSync(ctx.temp), []);
});

test("explicit retrieval and model port still require Qwen selection", async (t) => {
  const ctx = launchContext(t);
  const calls = t.mock.method(potion, "load", () => true);
  const answers = [ctx.folder, "", "hybrid", "18181"];
  assert.deepEqual(await workspace.guide({ ask: () => answers.shift() }), [
    "--folder=" + ctx.folder,
    "--retrieval=hybrid",
    "--model-port=18181",
  ]);
  const session = await start(t, ctx, {
    folder: ctx.folder,
    retrieval: "hybrid",
    "model-port": "18181",
  });
  assert.equal(calls.mock.callCount(), 1);
  const page = await fetch(session.origin, {
    signal: AbortSignal.timeout(5000),
  });
  assert.match(await page.text(), /Hybrid search/);
  const { generator } = await session.pair();
  assert.equal(generator.endpoint, "http://127.0.0.1:18181");
  assert.equal(generator.id, "qwen2.5-0.5b-instruct-q4_k_m");
  assert.equal((await session.post("chat/preview")).status, 409);
  assert.equal(
    (await session.post("model", { model: generator.id, version: 1 })).status,
    200,
  );
  assert.equal((await session.post("chat/preview")).status, 400);
  await session.post("close");
  await session.released();
});

test("an interrupt at bind time prevents pairing and releases the grant", async (t) => {
  const ctx = launchContext(t);
  const listen = http.Server.prototype.listen;
  t.mock.method(http.Server.prototype, "listen", function (...args) {
    t.after(() => this.close());
    this.once("listening", () => ctx.signals.emit("SIGINT"));
    return listen.apply(this, args);
  });
  const result = await workspace.run(
    { io: ctx.io, values: { folder: ctx.folder } },
    { temp: ctx.temp, signals: ctx.signals },
  );
  assert.equal(Boolean(result), false);
  assert.deepEqual(readdirSync(ctx.temp), []);
  assert.doesNotMatch(ctx.output.join(" "), /pairing code/);
});

test("exclusive PostgreSQL aliases require a real approved profile before pairing", async (t) => {
  const { io, output, temp } = launchContext(t);
  const args = ["workspace", "--postgres-profile", "lab-export"];
  assert.equal(await main([workspace], args, io), 4);
  assert.deepEqual(output, [
    "PostgreSQL profile unavailable. Check approved prerequisites.",
  ]);
  for (const values of [
    [...args, "--folder", temp],
    [...args, "--repo", temp],
    [...args, "--model-port", "3000"],
    [...args, "--retrieval", "lexical"],
    [...args, "--json"],
    [...args, "--postgres-profile", "lab-export"],
    ["workspace", "--postgres-profile", "secret://untrusted"],
    ["workspace", "--postgres-profile="],
  ])
    assert.equal(await main([workspace], values, io), 2);
  assert.equal(await main([workspace], args, { ...io, interactive: false }), 2);
  assert.equal(await main([workspace], ["workspace", "--help"], io), 0);
  assert.match(output.at(-1), /^raggard workspace --postgres-profile ALIAS$/m);
  assert.doesNotMatch(output.join(" "), /secret|pairing code/);
  const secure = t.mock.fn();
  await assert.rejects(
    workspace.run(
      { io, values: { "postgres-profile": "lab-export" } },
      { temp, secure },
    ),
    { code: 4 },
  );
  assert.equal(secure.mock.callCount(), 0);
  assert.deepEqual(readdirSync(temp), []);
});
