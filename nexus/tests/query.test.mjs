import test from "node:test";
import fs from "node:fs";
import { spawnSync } from "node:child_process";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { mkdtempSync, rmSync, writeFileSync, unlinkSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { openCatalog } from "../agents/query.mjs";
import { onboard } from "../agents/onboarding.mjs";
import { repository } from "./repository.mjs";

function fixture(t) {
  const root = mkdtempSync(join(tmpdir(), "nexus-"));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const path = join(root, "catalog.json");
  const file = join(root, "guide.txt");
  const text = "前言.\r\n  Launch Friday! Launch Friday!";
  writeFileSync(file, text);
  writeFileSync(join(root, "other.txt"), "Launch tomorrow. Hidden content.");
  const config = {
    principal: "reader",
    sources: { guide: "guide.txt", other: "other.txt" },
  };
  writeFileSync(path, JSON.stringify(config));
  return { root, path, file, text, config };
}

const request = { query: "launch", source_ids: ["guide"] };

test("a short read cannot produce partial evidence", (t) => {
  const { path } = fixture(t);
  const { query } = openCatalog(path);
  const read = fs.readSync;
  t.mock.method(fs, "readSync", (fd, bytes) =>
    read(fd, bytes, 0, bytes.length - 1),
  );
  assert.throws(() => query(request), { status: 404 });
});

test(
  "replaced grant or source FIFO fails closed without blocking",
  { skip: process.platform === "win32" },
  (t) => {
    const { path, file, config, text } = fixture(t);
    const module = new URL("../agents/query.mjs", import.meta.url).href;
    const script = `
    import { openCatalog } from ${JSON.stringify(module)};
    import { spawnSync } from "node:child_process";
    import { unlinkSync } from "node:fs";
    import assert from "node:assert/strict";
    const { query, contextSearch, contextRead } = openCatalog(process.argv[1]);
    const request = { query: "launch", source_ids: ["guide"] };
    assert.equal(query(request).status, "complete");
    const id = contextSearch(request).matches[0].id;
    assert.equal(contextRead({ id }).text, "Launch Friday!");
    unlinkSync(process.argv[2]);
    assert.equal(spawnSync("mkfifo", [process.argv[2]]).status, 0);
    assert.throws(() => query(request), { status: 404 });
    assert.throws(() => contextSearch(request), { status: 404 });
    assert.throws(() => contextRead({ id }), { status: 404 });
  `;
    for (const replaced of [file, path]) {
      const child = spawnSync(
        process.execPath,
        ["--input-type=module", "-e", script, path, replaced],
        { encoding: "utf8", timeout: 3000 },
      );
      assert.equal(child.error, undefined, child.error?.message);
      assert.equal(child.status, 0, child.stderr);
      unlinkSync(replaced);
      writeFileSync(
        replaced,
        replaced === file ? text : JSON.stringify(config),
      );
    }
  },
);

test("exact UTF-8 excerpts distinguish repeats and follow edits", (t) => {
  const { path, file, text } = fixture(t);
  const { sourceIds, query } = openCatalog(path);
  assert.deepEqual(sourceIds, ["guide", "other"]);
  const result = query(request);
  assert.equal(result.status, "complete");
  assert.equal(result.route, "lexical");
  assert.equal(result.answer, "Launch Friday!\nLaunch Friday!");
  assert.equal(result.evidence.length, 2);
  assert.ok(result.warnings.length);
  for (const [i, item] of result.evidence.entries()) {
    assert.equal(item.source_id, "guide");
    assert.equal(
      item.source_sha256,
      createHash("sha256").update(text).digest("hex"),
    );
    assert.equal(item.line, 2);
    assert.equal(item.start_byte, 11 + i * 15);
    assert.equal(
      Buffer.from(text).subarray(item.start_byte, item.end_byte).toString(),
      "Launch Friday!",
    );
    assert.deepEqual(result.claims[i], {
      text: item.text,
      evidence_ids: [item.id],
    });
  }
  assert.doesNotMatch(JSON.stringify(result), /tomorrow|Hidden/);
  writeFileSync(file, "Changed to Tuesday.");
  const miss = query(request);
  assert.equal(miss.status, "insufficient_evidence");
  assert.equal(miss.answer, "");
  assert.deepEqual(miss.claims, []);
  assert.deepEqual(miss.evidence, []);
  assert.equal(
    query({ ...request, query: "Tuesday" }).answer,
    "Changed to Tuesday.",
  );
  unlinkSync(file);
  assert.throws(() => query(request), { status: 404 });
});

test("exact results explain the strategy and stay within selected live files", (t) => {
  const { path, file } = fixture(t);
  const { query } = openCatalog(path);
  const text = "Résumé.\r\nold_source_ids.\r\nSet source_ids.";
  writeFileSync(file, text);
  const lookup = (question) => query({ ...request, query: question });
  const hit = lookup("source_ids");
  assert.equal(hit.route, "lexical");
  assert.equal(hit.answer, "Set source_ids.");
  assert.match(hit.warnings[0], /exact identifier/i);
  assert.equal(hit.evidence.length, 1);
  const [item] = hit.evidence;
  assert.equal(item.line, 3);
  assert.equal(
    item.source_sha256,
    createHash("sha256").update(text).digest("hex"),
  );
  assert.equal(
    Buffer.from(text).subarray(item.start_byte, item.end_byte).toString(),
    hit.answer,
  );
  assert.match(lookup('"Set source"').warnings[0], /exact phrase/i);
  writeFileSync(file, "source IDs. Launch later.");
  for (const [question, strategy] of [
    ["source_ids", /exact identifier/i],
    ['"Launch tomorrow"', /exact phrase/i],
  ]) {
    const miss = lookup(question);
    assert.equal(miss.status, "insufficient_evidence");
    assert.equal(miss.answer, "");
    assert.deepEqual(miss.claims, []);
    assert.deepEqual(miss.evidence, []);
    assert.match(miss.warnings[0], strategy);
  }
  const other = query({ query: '"Launch tomorrow"', source_ids: ["other"] });
  assert.equal(other.answer, "Launch tomorrow.");
});

test("validation and revocation never fall back to all sources", (t) => {
  const { path, config, file } = fixture(t);
  const { query } = openCatalog(path);
  for (const body of [
    null,
    {},
    [],
    { ...request, principal: "admin" },
    { ...request, query: 42 },
    { ...request, query: "???" },
    { ...request, query: "x".repeat(501) },
    ...[
      "guide",
      [],
      [null],
      ["guide", "guide"],
      ["../guide"],
      Array(21).fill("x"),
    ].map((source_ids) => ({ ...request, source_ids })),
  ]) {
    assert.throws(() => query(body), { status: 422 });
  }
  for (const id of ["hidden", "constructor", "__proto__"])
    assert.throws(() => query({ ...request, source_ids: ["guide", id] }), {
      status: 404,
    });
  writeFileSync(file, "x".repeat(100001));
  assert.throws(() => query(request), { status: 422 });
  writeFileSync(file, Buffer.from([255]));
  assert.throws(() => query(request), { status: 404 });
  writeFileSync(file, "Launch Tuesday.");
  delete config.sources.guide;
  writeFileSync(path, JSON.stringify(config));
  assert.throws(() => query(request), { status: 404 });
});

test("a live source cannot be redirected after the catalog opens", (t) => {
  const { root, path, config } = fixture(t);
  const folder = join(root, "docs");
  const moved = join(root, "moved");
  fs.mkdirSync(folder);
  writeFileSync(join(folder, "guide.txt"), "Launch Friday.");
  config.sources.guide = "docs/guide.txt";
  writeFileSync(path, JSON.stringify(config));
  const { query } = openCatalog(path);
  assert.equal(query(request).answer, "Launch Friday.");
  fs.renameSync(folder, moved);
  fs.symlinkSync(moved, folder, "junction");
  assert.throws(() => query(request), { status: 404 });
});

test("mixed selections preserve Git provenance and live file semantics", (t) => {
  const { root, path, file } = fixture(t);
  const { commit, edit } = repository(root);
  const original = "\ufeffRésumé.\r\nconst before = getValue();\r\n";
  const pin = commit(original);
  const sources = { code: pin, guide: "guide.txt" };
  writeFileSync(path, JSON.stringify({ principal: "reader", sources }));
  const { query, sourceIds } = openCatalog(path);
  assert.deepEqual(sourceIds, ["code", "guide"]);
  commit("const after = getValue();");
  edit("getValue(local)");
  writeFileSync(file, "getValue(live)");
  const lookup = { query: " `getValue` ", source_ids: ["code", "guide"] };
  const result = query(lookup);
  const [code, live] = result.evidence;
  assert.equal(result.answer, "const before = getValue();\ngetValue(live)");
  assert.equal(code.source_id, "code");
  const location = { commit: pin.commit, path: pin.path };
  assert.deepEqual(code.git, { ...location, symbol: "getValue" });
  assert.equal(
    code.source_sha256,
    createHash("sha256").update(original).digest("hex"),
  );
  assert.equal(code.line, 2);
  assert.equal(
    Buffer.from(original).subarray(code.start_byte, code.end_byte).toString(),
    code.text,
  );
  assert.deepEqual(result.claims[0], {
    text: code.text,
    evidence_ids: [code.id],
  });
  assert.equal(Object.hasOwn(live, "git"), false);
  assert.doesNotMatch(JSON.stringify(result), /checkout|Uncommitted/);
  for (const question of ["before", '"const before"']) {
    const hit = query({ query: question, source_ids: ["code"] });
    assert.deepEqual(hit.evidence[0].git, location);
  }
  writeFileSync(file, "A new live version.");
  assert.equal(query(lookup).answer, code.text);
  writeFileSync(
    path,
    JSON.stringify({ principal: "reader", sources: { guide: "guide.txt" } }),
  );
  assert.throws(() => query(lookup), {
    status: 404,
    message: "Source unavailable.",
  });
});

test("Git object failures never expose partial results or permit caller overrides", (t) => {
  const { root, path, config } = fixture(t);
  const { commit, edit } = repository(root);
  const pin = commit("Launch Friday.");
  edit("Launch from the working tree.");
  config.sources.unavailable = { ...pin, commit: "0".repeat(40) };
  writeFileSync(path, JSON.stringify(config));
  const { query } = openCatalog(path);
  assert.equal(query(request).status, "complete");
  for (const override of [
    { path: pin.path },
    { commit: pin.commit },
    { repository: pin.repository },
  ]) {
    assert.throws(() => query({ ...request, ...override }), { status: 422 });
  }
  assert.throws(
    () => query({ ...request, source_ids: ["guide", "unavailable"] }),
    {
      status: 404,
      message: "Source unavailable.",
    },
  );
});

test("invalid operator configuration prevents startup", (t) => {
  const { path, config } = fixture(t);
  for (const value of [
    null,
    [],
    {},
    { ...config, principal: "" },
    ...[
      null,
      [],
      {},
      { "?": "a" },
      { a: 1 },
      { a: "" },
      { a: "missing.txt" },
      { a: "." },
      Object.fromEntries(Array.from({ length: 21 }, (_, i) => [i, "x"])),
    ].map((sources) => ({ ...config, sources })),
  ]) {
    writeFileSync(path, JSON.stringify(value));
    assert.throws(() => openCatalog(path));
  }
  writeFileSync(path, " ".repeat(16385));
  assert.throws(() => openCatalog(path));
});

import { potion } from "../agents/potion.mjs";

test("agent retrieval requires a fresh, explicit file grant and separate model consent", (t) => {
  const { path, file, config } = fixture(t);
  const legacy = openCatalog(path);
  const { query } = openCatalog(path, { semantic: true });
  const semantic = { ...request, query: "automobile", retrieval: "vector" };
  writeFileSync(file, "Résumé.\nCar.");
  assert.throws(() => legacy.query(semantic), { status: 422 });
  assert.equal(
    legacy.query({ ...request, query: "car", retrieval: "lexical" }).answer,
    "Car.",
  );
  for (const patch of [
    { retrieval: "bad" },
    { retrieval: null },
    { navigation: "call" },
    { mode: "hybrid" },
    { scope: "repository" },
    { query: '"car"' },
  ]) {
    assert.throws(() => query({ ...semantic, ...patch }), { status: 422 });
  }
  assert.throws(() => query({ ...semantic, source_ids: ["missing"] }), {
    status: 404,
  });
  const encode = (text) => {
    const v = new Float32Array(256);
    if (text !== "unknown") v[/automobile|car/i.test(text) ? 0 : 1] = 1;
    return v;
  };
  const model = t.mock.method(potion, "load", () => encode);
  const fallback = query({
    ...semantic,
    query: "unknown",
    retrieval: "hybrid",
  });
  assert.equal(fallback.route, "lexical");
  assert.match(fallback.warnings[0], /keyword search/);
  assert.equal(model.mock.callCount(), 1);
  for (const retrieval of ["vector", "hybrid"]) {
    const out = query({ ...semantic, retrieval });
    assert.equal(out.route, retrieval);
    assert.equal(out.answer, "Car.");
    assert.equal(out.evidence[0].start_byte, Buffer.byteLength("Résumé.\n"));
    assert.match(out.evidence[0].reason, /cosine/);
  }
  assert.equal(
    query({ ...semantic, query: "Résumé", source_ids: ["other"] }).answer,
    "Launch tomorrow.\nHidden content.",
  );
  model.mock.mockImplementation(() => {
    throw Error("private path");
  });
  assert.throws(() => query(semantic), {
    status: 503,
    message: "Local embeddings unavailable.",
  });
  model.mock.mockImplementation(() => {
    writeFileSync(file, "changed.");
    return encode;
  });
  assert.throws(() => query(semantic), { status: 404 });
  model.mock.mockImplementation(() => {
    writeFileSync(path, JSON.stringify({ ...config, principal: "new" }));
    return encode;
  });
  assert.throws(() => query(semantic), { status: 404 });
});

test("long repository queries keep explicit-ID limits and reject unavailable grants even for misses", (t) => {
  const { root } = fixture(t);
  const repo = repository(root);
  const pin = repo.commit("x\n".repeat(1000) + "Orchid.");
  const dest = join(root, "long.json");
  const {
    sources: [{ id }],
  } = onboard([
    "--repo",
    repo.root,
    "--include",
    "src",
    "--indexed",
    "--commit",
    pin.commit,
    "--output",
    dest,
  ]);
  const { query } = openCatalog(dest);
  assert.throws(() => query({ query: "Orchid", source_ids: [id] }), {
    status: 422,
  });
  assert.throws(
    () => query({ query: "Orchid", scope: "repository", source_ids: [id] }),
    { status: 422 },
  );
  const absent = { query: "neverfound", scope: "repository" };
  assert.equal(query(absent).status, "insufficient_evidence");
  unlinkSync(dest + ".keywords");
  assert.throws(() => openCatalog(dest).query(absent), { status: 404 });
  unlinkSync(dest);
  assert.throws(() => query(absent), { status: 404 });
});
