import assert from "node:assert/strict";
import test from "node:test";
import { digest } from "../../nexus/agents/keywords.mjs";
import { measure, report, verify } from "./development.mjs";

const text = "Résumé 📎\nOrchid.";
const corpus = {
  sources: {
    notes: { kind: "folder", text },
    hidden: { kind: "git", text: "Car." },
  },
  cases: [
    {
      id: "unicode",
      allowed: ["notes"],
      query: "orchid",
      expected: ["notes:2"],
    },
    { id: "none", allowed: ["notes"], query: "quartz", expected: [] },
    { id: "withdrawn", allowed: [], query: "orchid", expected: [] },
    {
      id: "meaning",
      allowed: ["hidden"],
      query: "automobile",
      expected: ["hidden:1"],
    },
  ],
};

test("rank only approved inputs, distinguish missed answers from denials", () => {
  const rows = measure(corpus, "lexical");
  assert.deepEqual(
    rows.map((r) => r.status),
    ["returned", "no_match", "denied", "no_match"],
  );
  assert.equal(rows[0].verified, 1);
  assert.deepEqual(rows[0].expected, ["notes:2"]);
  assert.deepEqual(
    rows.map((r) => r.recall),
    [1, null, null, 0],
  );
  assert.deepEqual(
    rows.map((r) => r.results.length),
    [1, 0, 0, 0],
  );
  assert.equal(rows[0].results[0].start_byte, Buffer.byteLength("Résumé 📎\n"));
  assert.equal(rows[0].results[0].source_sha256, digest(text));
  for (const r of rows) {
    assert.ok(r.ms >= 0 && r.cpuUs >= 0 && r.rss > 0);
  }
});

test("independently reject wrong scope, digest, kind, version, path, line and original byte range", () => {
  const [row] = measure(corpus, "lexical");
  const hit = row.results[0];
  for (const patch of [
    { source_id: "hidden" },
    { source_sha256: "bad" },
    { kind: "git" },
    { git: { ...hit.git, commit: "other" } },
    { git: { ...hit.git, path: "other" } },
    { line: "2" },
    { line: 0 },
    { line: 1 },
    { start_byte: -1 },
    { end_byte: 900 },
    { text: "Fabricated." },
    { text: "Orch", end_byte: hit.start_byte + 4 },
  ]) {
    assert.throws(
      () => verify(corpus, corpus.cases[0], { ...hit, ...patch }),
      /Invalid evidence/,
    );
  }
});

test("pin the manifest, refuse impossible labels and repeated observations", () => {
  const content = JSON.stringify(corpus);
  assert.throws(() => report(content, "bad"), /digest/);
  for (const cases of [
    [corpus.cases[0], corpus.cases[0]],
    [{ ...corpus.cases[0], expected: ["hidden:1"] }],
    [{ ...corpus.cases[0], expected: ["notes:4"] }],
  ]) {
    const data = JSON.stringify({ ...corpus, cases });
    assert.throws(() => report(data, digest(data)), /Invalid case/);
  }
});

test("local model resolves a synonym without a lexical match on the same allowed file", () => {
  const content = JSON.stringify(corpus);
  const result = report(content, digest(content));
  assert.equal(result.runs.length, 18);
  for (const run of result.runs) {
    assert.equal(run.rows[3].recall, run.mode === "lexical" ? 0 : 1);
    assert.equal(run.rows[2].results.length, 0);
  }
});

test("pinned driver repeats the same rankings and dispositions in rotated order", async (t) => {
  const output = t.mock.method(console, "log", () => {});
  await import("./run.mjs");
  const data = JSON.parse(output.mock.calls[0].arguments[0]);
  assert.equal(data.runs.length, 18);
  for (const { mode, rows } of data.runs) {
    assert.equal(rows.length, 12);
    const first = data.runs.find((r) => r.mode === mode);
    assert.deepEqual(
      rows.map((r) => r.results),
      first.rows.map((r) => r.results),
    );
    assert.equal(rows.find((r) => r.case === "withdrawn").status, "denied");
    assert.ok(
      rows
        .filter((r) => r.case === "revoked")
        .every((r) => r.results.every((hit) => hit.source_id !== "private")),
    );
  }
});
