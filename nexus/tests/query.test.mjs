import test from "node:test";
import fs from "node:fs";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { mkdtempSync, rmSync, writeFileSync, unlinkSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { openCatalog } from "../agents/query.mjs";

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
  return { path, file, text, config };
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
