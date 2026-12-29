import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import fs from "node:fs";
import { once } from "node:events";
import {
  mkdtempSync,
  writeFileSync,
  rmSync,
  unlinkSync,
  readFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { createInterface } from "node:readline";
import test from "node:test";
import { onboard } from "../agents/onboarding.mjs";
import { openCatalog } from "../agents/query.mjs";
import { repository } from "./repository.mjs";

async function fixture(t, optIn, indexed = false) {
  const root = mkdtempSync(join(tmpdir(), "raggard-context-"));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const file = join(root, "notes.md");
  const catalog = join(root, "catalog.json");
  const note = "Résumé.\r\nOrchid blooms.";
  writeFileSync(file, note);
  writeFileSync(join(root, "ticket.txt"), "Orchid release decision.");
  writeFileSync(join(root, "decoy.txt"), "Orchid secret.");
  writeFileSync(
    catalog,
    JSON.stringify({
      principal: "local-reader",
      sources: { notes: "notes.md", ticket: "ticket.txt" },
    }),
  );
  if (indexed) {
    const repo = repository(root);
    repo.stage("outside.md", "Orchid secret.");
    const pin = repo.commit(note);
    unlinkSync(catalog);
    onboard([
      "--repo",
      repo.root,
      "--include",
      "src",
      "--indexed",
      "--commit",
      pin.commit,
      "--output",
      catalog,
    ]);
  }
  const child = spawn(
    process.execPath,
    [fileURLToPath(new URL("../stdio.mjs", import.meta.url)), catalog],
    { env: { ...process.env, RAGGARD_AGENT_EVIDENCE: optIn ? "1" : "0" } },
  );
  t.after(async () => {
    if (child.exitCode === null) {
      child.stdin.end();
      await once(child, "exit");
    }
  });
  const lines = createInterface({ input: child.stdout });
  const output = [];
  lines.on("line", (line) => output.push(JSON.parse(line)));
  let id = 0;
  async function call(method, params) {
    const request = { jsonrpc: "2.0", id: ++id, method, params };
    child.stdin.write(JSON.stringify(request) + "\n");
    const deadline = Date.now() + 3000;
    while (!output.length) {
      if (child.exitCode !== null) assert.fail("stdio exited unexpectedly");
      if (Date.now() >= deadline) assert.fail("stdio response timed out");
      await new Promise((resolve) => setTimeout(resolve, 10));
    }
    const reply = output.shift();
    assert.equal(reply.id, request.id);
    return reply;
  }
  const init = await call("initialize", {
    protocolVersion: "2025-06-18",
    capabilities: {},
    clientInfo: { name: "fixture", version: "1" },
  });
  assert.equal(init.result.protocolVersion, "2025-06-18");
  child.stdin.write('{"jsonrpc":"2.0","method":"notifications/initialized"}\n');
  const tool = (name, args) => call("tools/call", { name, arguments: args });
  return { call, tool, file, catalog, note };
}

test(
  "default stdio still advertises only context_query",
  { timeout: 5000 },
  async (t) => {
    const { call } = await fixture(t, false);
    assert.deepEqual(
      (await call("tools/list")).result.tools.map((x) => x.name),
      ["context_query"],
    );
  },
);

test(
  "opt-in discovery and exact fetch recheck their authority",
  { timeout: 5000 },
  async (t) => {
    const { call, tool, file, catalog, note } = await fixture(t, true);
    assert.deepEqual(
      (await call("tools/list")).result.tools.map((x) => x.name),
      ["context_query", "context_search", "context_read"],
    );
    const search = await tool("context_search", { query: "Orchid" });
    const data = search.result.structuredContent;
    assert.equal(data.status, "complete");
    assert.deepEqual(data.coverage.source_ids, ["notes", "ticket"]);
    assert.equal(data.coverage.exhaustive, false);
    assert.equal(data.matches.length, 2);
    assert.doesNotMatch(
      JSON.stringify(data),
      /Orchid blooms|Orchid release decision|secret|decoy/,
    );
    const noteId = data.matches.find((x) => x.source_id === "notes").id;
    assert.match(noteId, /^[0-9a-f]{64}$/);
    const same = (await tool("context_search", { query: "Orchid" })).result
      .structuredContent;
    assert.equal(same.matches.find((x) => x.source_id === "notes").id, noteId);
    const fetched = (await tool("context_read", { id: noteId })).result
      .structuredContent;
    assert.equal(fetched.text, "Orchid blooms.");
    assert.equal(fetched.line, 2);
    assert.equal(fetched.start_byte, 11);
    assert.equal(fetched.end_byte, 25);
    assert.equal(
      Buffer.from(note)
        .subarray(fetched.start_byte, fetched.end_byte)
        .toString(),
      fetched.text,
    );
    assert.equal(
      (await tool("context_read", { id: "0".repeat(64) })).result.isError,
      true,
    );
    assert.equal(
      (await tool("context_search", { query: "Orchid", source_ids: ["decoy"] }))
        .result.isError,
      true,
    );
    const empty = (
      await tool("context_search", { query: "NoSuchIdentifierABC123" })
    ).result.structuredContent;
    assert.equal(empty.status, "insufficient_evidence");
    assert.deepEqual(empty.matches, []);
    assert.equal(
      (await tool("context_read", { id: noteId, path: "decoy.txt" })).result
        .isError,
      true,
    );
    writeFileSync(file, "Orchid changed.");
    const stale = await tool("context_read", { id: noteId });
    assert.equal(stale.result.isError, true);
    assert.doesNotMatch(JSON.stringify(stale), /Orchid blooms|Orchid changed/);
    const next = (await tool("context_search", { query: "Orchid" })).result
      .structuredContent;
    const nextId = next.matches.find((x) => x.source_id === "notes").id;
    assert.notEqual(nextId, noteId);
    const saved = readFileSync(catalog);
    unlinkSync(catalog);
    assert.equal(
      (await tool("context_read", { id: nextId })).result.isError,
      true,
    );
    assert.equal(
      (await tool("context_search", { query: "Orchid" })).result.isError,
      true,
    );
    assert.deepEqual((await call("tools/list")).result.tools, []);
    writeFileSync(catalog, saved);
    assert.deepEqual(
      (await call("tools/list")).result.tools.map((x) => x.name),
      ["context_query"],
    );
    assert.equal(
      (await tool("context_read", { id: nextId })).result.isError,
      true,
    );
    assert.equal(
      (await tool("context_search", { query: "Orchid" })).result.isError,
      true,
    );
  },
);

test(
  "indexed discovery uses the approved commit and refuses a broken index",
  { timeout: 10000 },
  async (t) => {
    const { tool, catalog } = await fixture(t, true, true);
    const result = (await tool("context_search", { query: "Orchid" })).result
      .structuredContent;
    assert.equal(result.status, "complete");
    assert.deepEqual(result.coverage, {
      scope: "repository",
      source_count: 1,
      exhaustive: false,
    });
    assert.equal(result.matches.length, 1);
    const match = result.matches[0];
    assert.equal(match.git.path, "src/sample file.js");
    assert.match(match.git.commit, /^[0-9a-f]{40}$/);
    const contents = (await tool("context_read", { id: match.id })).result
      .structuredContent;
    assert.equal(contents.text, "Orchid blooms.");
    assert.deepEqual(contents.git, match.git);
    assert.equal(
      (await tool("context_search", { query: "secret" })).result
        .structuredContent.status,
      "insufficient_evidence",
    );
    writeFileSync(catalog + ".keywords", "changed");
    assert.equal(
      (await tool("context_search", { query: "Orchid" })).result.isError,
      true,
    );
    unlinkSync(catalog + ".keywords");
    assert.equal(
      (await tool("context_search", { query: "Orchid" })).result.isError,
      true,
    );
  },
);

test(
  "discovery rejects malformed requests and oversized excerpts without publishing handles",
  { timeout: 10000 },
  async (t) => {
    const { tool, file } = await fixture(t, true);
    for (const args of [
      {},
      { query: null },
      { query: " " },
      { query: "x".repeat(501) },
      { query: "Orchid", scope: "repository" },
      { query: "Orchid", source_ids: [] },
      { query: "Orchid", source_ids: ["notes", "notes"] },
    ])
      assert.equal((await tool("context_search", args)).result.isError, true);
    for (const args of [{}, { id: 42 }, { id: "not-a-handle" }])
      assert.equal((await tool("context_read", args)).result.isError, true);
    writeFileSync(file, "Orchid " + "x".repeat(65536));
    const result = await tool("context_search", {
      query: "Orchid",
      source_ids: ["notes"],
    });
    assert.equal(result.result.isError, true);
    assert.match(result.result.content[0].text, /exceeds 65536 bytes/);
    assert.doesNotMatch(JSON.stringify(result), /xxxxxx/);
  },
);

test("mixed grants retain pins and local authority; handles are bounded and session-local", (t) => {
  const dir = mkdtempSync(join(tmpdir(), "raggard-handles-"));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const catalog = join(dir, "catalog.json");
  const file = join(dir, "notes.txt");
  const repo = repository(dir);
  const pin = repo.commit("Pinned SharedRelease.");
  const note =
    "Live SharedRelease.\n" +
    Array.from({ length: 257 }, (_, i) => `Orchid_${i}.`).join("\n");
  writeFileSync(file, note);
  writeFileSync(
    catalog,
    JSON.stringify({
      principal: "local-reader",
      sources: { notes: "notes.txt", pinned: pin },
    }),
  );
  const opened = openCatalog(catalog);
  const other = openCatalog(catalog);
  const result = opened.contextSearch({ query: "SharedRelease" });
  assert.ok(
    result.matches.some(
      (match) =>
        match.source_id === "pinned" && match.git.commit === pin.commit,
    ),
  );
  assert.ok(
    result.matches.some((match) => match.source_id === "notes" && !match.git),
  );
  const handles = [];
  for (let i = 0; i < 257; i++) {
    const matches = opened.contextSearch({
      query: `Orchid_${i}`,
      source_ids: ["notes"],
    }).matches;
    assert.equal(matches.length, 1);
    handles.push(matches[0].id);
  }
  assert.equal(new Set(handles).size, 257);
  assert.throws(() => opened.contextRead({ id: handles[0] }), { status: 404 });
  assert.equal(opened.contextRead({ id: handles[1] }).text, "Orchid_1.");
  assert.throws(() => other.contextRead({ id: handles.at(-1) }), {
    status: 404,
  });
  assert.equal(opened.contextRead({ id: handles.at(-1) }).text, "Orchid_256.");
  assert.throws(() => opened.contextSearch(null), { status: 422 });
  assert.throws(() => opened.contextRead(null), { status: 422 });
  const old = opened.contextSearch({ query: "Orchid_0", source_ids: ["notes"] })
    .matches[0].id;
  let ticks = 0;
  const timedOut = t.mock.method(performance, "now", () =>
    ticks++ === 0 ? 0 : 4001,
  );
  assert.throws(() => opened.contextRead({ id: old }), { status: 404 });
  timedOut.mock.restore();
  assert.throws(() => opened.contextRead({ id: old }), { status: 404 });
});

test(
  "legacy query's observed withdrawal also closes the opt-in evidence session",
  { timeout: 5000 },
  async (t) => {
    const { call, tool, catalog } = await fixture(t, true);
    const original = readFileSync(catalog);
    const search = (await tool("context_search", { query: "Orchid" })).result
      .structuredContent;
    const id = search.matches[0].id;
    unlinkSync(catalog);
    const request = { query: "Orchid", source_ids: ["notes"] };
    assert.equal((await tool("context_query", request)).result.isError, true);
    writeFileSync(catalog, original);
    assert.equal(
      (await tool("context_query", request)).result.structuredContent.status,
      "complete",
    );
    assert.equal((await tool("context_read", { id })).result.isError, true);
    assert.equal(
      (await tool("context_search", { query: "Orchid" })).result.isError,
      true,
    );
    assert.deepEqual(
      (await call("tools/list")).result.tools.map((x) => x.name),
      ["context_query"],
    );
  },
);

test("a catalog change observed inside search closes the session even if immediately restored", (t) => {
  const dir = mkdtempSync(join(tmpdir(), "raggard-observed-"));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const catalog = join(dir, "catalog.json");
  writeFileSync(join(dir, "note.md"), "Orchid.");
  writeFileSync(
    catalog,
    JSON.stringify({
      principal: "reader",
      sources: { note: "note.md" },
    }),
  );
  const opened = openCatalog(catalog);
  const args = { query: "Orchid" };
  const id = opened.contextSearch(args).matches[0].id;
  const read = fs.readSync;
  let calls = 0;
  // Simulate a catalog mutation only during query()'s inner current() check.
  const changed = t.mock.method(fs, "readSync", (fd, bytes) => {
    const result = read(fd, bytes);
    if (++calls === 2) bytes[0] = 32;
    return result;
  });
  assert.throws(() => opened.contextSearch(args), { status: 404 });
  changed.mock.restore();
  assert.equal(opened.current(), true);
  assert.equal(opened.evidenceAvailable(), false);
  assert.throws(() => opened.contextRead({ id }), { status: 404 });
});

test("exact excerpt verification refuses invalid ranges, partial UTF-8 and wrong hashes", async () => {
  const { verifiedExcerpt } = await import("../agents/query.mjs");
  const { createHash } = await import("node:crypto");
  const sha = (text) => createHash("sha256").update(text).digest("hex");
  const original = "AéB";
  assert.equal(typeof verifiedExcerpt, "function");
  assert.equal(verifiedExcerpt(original, 1, 3, sha("é")), "é");
  for (const [start, end, digest] of [
    [-1, 3, sha("é")],
    [1, 5, sha("é")],
    [1, 1, sha("")],
    [1, 2, sha("é")],
    [1, 3, sha("B")],
  ]) {
    assert.throws(() => verifiedExcerpt(original, start, end, digest));
  }
});

test(
  "optional compact discovery returns reverified exact excerpts once",
  { timeout: 5000 },
  async (t) => {
    const { call, tool, note } = await fixture(t, true);
    const listing = (await call("tools/list")).result.tools;
    assert.equal(
      listing.find((t) => t.name === "context_search").inputSchema.properties
        .include_excerpts?.type,
      "boolean",
    );
    const plain = (await tool("context_search", { query: "Orchid" })).result
      .structuredContent;
    assert.equal(plain.disclosure, undefined);
    assert.equal(plain.matches[0].text, undefined);
    const compact = (
      await tool("context_search", { query: "Orchid", include_excerpts: true })
    ).result.structuredContent;
    assert.equal(compact.disclosure, "exact_excerpts");
    assert.equal(compact.status, "complete");
    assert.equal(compact.coverage.exhaustive, false);
    assert.equal(compact.answer, undefined);
    assert.equal(compact.claims, undefined);
    const row = compact.matches.find((r) => r.source_id === "notes");
    assert.equal(row.id, plain.matches.find((r) => r.source_id === "notes").id);
    assert.equal(row.text, "Orchid blooms.");
    assert.equal(
      Buffer.from(note).subarray(row.start_byte, row.end_byte).toString(),
      row.text,
    );
    const reread = (await tool("context_read", { id: row.id })).result
      .structuredContent;
    assert.equal(reread.source_sha256, row.source_sha256);
    assert.equal(reread.text, row.text);
    const miss = (
      await tool("context_search", {
        query: "NoSuchCompactFixture",
        include_excerpts: true,
      })
    ).result.structuredContent;
    assert.equal(miss.disclosure, "exact_excerpts");
    assert.equal(miss.status, "insufficient_evidence");
    assert.deepEqual(miss.matches, []);
    assert.equal(
      (
        await tool("context_search", {
          query: "Orchid",
          include_excerpts: "true",
        })
      ).result.isError,
      true,
    );
  },
);

test("compact evidence budget refusal publishes no previously unissued handles", (t) => {
  const dir = mkdtempSync(join(tmpdir(), "raggard-compact-budget-"));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const catalog = join(dir, "catalog.json");
  writeFileSync(join(dir, "note.md"), "Orchid " + "x".repeat(8192));
  writeFileSync(
    catalog,
    JSON.stringify({ principal: "reader", sources: { note: "note.md" } }),
  );
  const engine = openCatalog(catalog);
  const other = openCatalog(catalog);
  const handle = other.contextSearch({ query: "Orchid" }).matches[0].id;
  assert.throws(
    () => engine.contextSearch({ query: "Orchid", include_excerpts: true }),
    { status: 422, message: /8192 bytes/ },
  );
  assert.throws(() => engine.contextRead({ id: handle }), { status: 404 });
  assert.equal(engine.contextSearch({ query: "Orchid" }).matches[0].id, handle);
});

test("compact discovery withholds all handles and excerpt text when a source changes on re-read", (t) => {
  const dir = mkdtempSync(join(tmpdir(), "raggard-compact-race-"));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const catalog = join(dir, "catalog.json");
  const original = "Orchid one.";
  writeFileSync(join(dir, "note.txt"), original);
  writeFileSync(
    catalog,
    JSON.stringify({ principal: "reader", sources: { note: "note.txt" } }),
  );
  const engine = openCatalog(catalog);
  const expected = openCatalog(catalog).contextSearch({ query: "Orchid" })
    .matches[0].id;
  const read = fs.readSync;
  let reads = 0;
  const changed = t.mock.method(fs, "readSync", (fd, bytes) => {
    const n = read(fd, bytes);
    if (bytes.length === Buffer.byteLength(original) && ++reads === 2)
      bytes[0] = 88;
    return n;
  });
  assert.throws(
    () => engine.contextSearch({ query: "Orchid", include_excerpts: true }),
    { status: 404 },
  );
  changed.mock.restore();
  assert.equal(reads, 2);
  assert.throws(() => engine.contextRead({ id: expected }), { status: 404 });
  assert.equal(
    engine.contextSearch({ query: "Orchid", include_excerpts: false })
      .matches[0].text,
    undefined,
  );
});
