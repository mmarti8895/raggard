import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { openCatalog } from "../agents/query.mjs";
import { packEvidence } from "../packing.mjs";

const sha = (text) => createHash("sha256").update(text).digest("hex");

function span(text, options = {}) {
  return {
    id: "e1",
    source_id: "notes",
    source_sha256: sha(text),
    start_byte: 0,
    end_byte: Buffer.byteLength(text),
    line: 1,
    text,
    ...options,
  };
}

test("one source dictionary preserves precise JSON, code and overlapping citations", () => {
  const markdown =
    "# Guide\r\n\r\n- First\r\n| a | b |\r\n```sh\r\n  echo '🦀   🐳'\r\n```";
  const json = String.raw`{ "id" : 9007199254740993123, "name" : "a  \" b", "id" : 1e-20 }`;
  const source = markdown + "\r\n" + json;
  const git = { path: "guide.md", commit: "a".repeat(40), symbol: "omit" };
  const whole = span(source, { git });
  const part = {
    ...whole,
    id: "e2",
    text: json,
    start_byte: Buffer.byteLength(markdown + "\r\n"),
    line: 8,
    format: "json",
  };
  const { serialized, tokens, originalTokens } = packEvidence([whole, part]);
  const result = JSON.parse(serialized);
  assert.deepEqual(result.sources, {
    s1: {
      source_id: "notes",
      source_sha256: sha(source),
      path: "guide.md",
      commit: git.commit,
    },
  });
  const [first, second] = result.evidence;
  assert.equal(first.text, source);
  assert.equal(first.source, second.source);
  assert.equal(second.id, "e2");
  assert.equal(second.line, 8);
  assert.equal(
    second.text,
    String.raw`{"id":9007199254740993123,"name":"a  \" b","id":1e-20}`,
  );
  assert.equal(
    Buffer.from(source).subarray(second.start_byte, second.end_byte).toString(),
    json,
  );
  assert.equal(part.text, json);
  assert.equal(tokens, null);
  assert.equal(originalTokens, null);
});

test("project only permitted fields and compare both full payloads with one counter", () => {
  const masked = span("Ask  [TOKEN]  later", {
    format: "prose",
    raw: "hidden",
    reason: "hidden",
  });
  const counts = [];
  const result = packEvidence([masked], (s) => {
    assert(!s.includes("hidden"));
    assert.equal(JSON.parse(s).sources.s1.source_id, "notes");
    counts.push(s);
    return s.includes("Ask  ") ? 3 : 5;
  });
  assert.equal(counts.length, 2);
  assert.equal(result.tokens, 3);
  assert.equal(result.originalTokens, 3);
  assert.equal(JSON.parse(result.serialized).evidence[0].text, masked.text);
  const cheaper = packEvidence([masked], (s) => s.length);
  assert.equal(cheaper.tokens, cheaper.serialized.length);
  assert.equal(cheaper.originalTokens, cheaper.tokens + 2);
  assert.equal(
    JSON.parse(cheaper.serialized).evidence[0].text,
    "Ask [TOKEN] later",
  );
  assert.deepEqual(JSON.parse(packEvidence([]).serialized), {
    sources: {},
    evidence: [],
  });
});

test("real agent citations retain their version and original UTF-8 ranges for LF and CRLF", (t) => {
  const root = mkdtempSync(join(tmpdir(), "nexus-pack-"));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const catalog = join(root, "grant.json");
  writeFileSync(
    catalog,
    JSON.stringify({ principal: "tester", sources: { guide: "guide.txt" } }),
  );

  writeFileSync(join(root, "guide.txt"), "");
  const { query } = openCatalog(catalog);

  const run = (eol) => {
    const source = "🌱" + eol + "Review\t  🌱\u0085notes";
    writeFileSync(join(root, "guide.txt"), source);
    const { evidence } = query({ source_ids: ["guide"], query: "review" });
    const pack = packEvidence(
      evidence.map((item) => ({ ...item, format: "prose" })),
    );
    const {
      sources,
      evidence: [row],
    } = JSON.parse(pack.serialized);
    assert.equal(sources[row.source].source_sha256, sha(source));
    assert.equal(
      Buffer.from(source).subarray(row.start_byte, row.end_byte).toString(),
      evidence[0].text,
    );
    assert.equal(pack.contentCharacters, 12);
    assert.equal(row.text, "Review 🌱\u0085notes");
    return row;
  };
  const lf = run("\n"),
    crlf = run("\r\n");
  assert.equal(crlf.start_byte, lf.start_byte + 1);
  assert.equal(crlf.end_byte, lf.end_byte + 1);
});

test("unsafe transformations keep the authorized form", () => {
  const spans = [
    span('{"value":  5e}', { format: "json" }),
    span('Display "a   b" exactly', { format: "prose", id: "e2" }),
    span("  launch  -f", { id: "e3" }),
    span("  keep   indentation\n  on   lines", { id: "e4", format: "prose" }),
  ];
  const { evidence, sources } = JSON.parse(packEvidence(spans).serialized);
  assert.equal(Object.keys(sources).length, 4);
  assert.deepEqual(
    evidence.map((row) => row.text),
    [
      ...spans.slice(0, 3).map((row) => row.text),
      "  keep indentation\n  on lines",
    ],
  );
});

test("bound per-request work and reject ambiguous references or invalid counters", () => {
  const row = span("hello");
  assert.throws(() => packEvidence([row, row]), /Duplicate citation/);
  assert.throws(() => packEvidence(Array(1001).fill(row)), /Too many passages/);
  assert.throws(
    () => packEvidence([span(" ".repeat(100001))]),
    /Evidence too large/,
  );
  const unique = Array.from({ length: 21 }, (_, i) =>
    span(String(i), { id: "e" + (i + 1) }),
  );
  assert.throws(() => packEvidence(unique), /Too many sources/);
  for (const bad of [-1, 0.5, NaN, Infinity, null]) {
    assert.throws(() => packEvidence([row], () => bad), /Invalid token count/);
  }
});
