import test from "node:test";
import assert from "node:assert/strict";
import { fuseRanks } from "../agents/hybrid.mjs";
import {
  keywordCounts,
  rankRepository,
  repositoryKeywords,
} from "../engine.mjs";

test("hybrid ranking retains multi-term support when headings crowd the answer out", () => {
  const index = new Map(
    [
      "solar",
      "energy",
      "storage",
      "Solar energy storage relies on batteries.",
    ].map((text, i) => [String(i), { counts: { 0: keywordCounts(text) } }]),
  );
  const ranked = rankRepository(
    index.keys(),
    index,
    repositoryKeywords("solar energy storage"),
    (rows, hits) =>
      fuseRanks(rows, hits, ({ name }) => (name === "3" ? 0.1 : 0.9)),
  );
  assert.equal(ranked.length, 3);
  assert.equal(ranked[2].name, "3");
  assert.match(ranked[2].reason, /3 distinct query terms/);
});

test("fusion sees all keyword hits before the three-passage cap", () => {
  const names = ["first", "second", "third", "fourth"];
  const index = new Map(
    names.map((name) => [name, { counts: { 0: keywordCounts("car") } }]),
  );
  const query = repositoryKeywords("car");
  const results = rankRepository(names, index, query, (rows, hits) =>
    fuseRanks(rows, hits, (row) => Number(row.name === "fourth")),
  );
  assert.deepEqual(
    results.map((r) => r.name),
    ["fourth", "first", "second"],
  );
  assert.equal(results[0].score, 1 / 64 + 1 / 61);
  assert.equal(results[1].score, 1 / 61);
  assert.equal(results[0].selected, true);
  assert.match(
    results[0].reason,
    /BM25 rank 4, cosine 1.0000 rank 1, RRF 0.032018/,
  );
});

test("a semantic match needs no keyword hit and respects the cosine floor", () => {
  const rows = [
    { name: "z", start: 1 },
    { name: "z", start: 5 },
    { name: "a", start: 1 },
    { name: "a", start: 5 },
  ];
  const scores = new Map([
    [rows[0], 0.5],
    [rows[1], 0.9],
    [rows[2], 0.5],
    [rows[3], 0.49999],
  ]);
  const ranked = fuseRanks(rows, [], (row) => scores.get(row));
  assert.deepEqual(
    ranked.map(({ name, start }) => [name, start]),
    [
      ["z", 5],
      ["z", 1],
      ["a", 1],
    ],
  );
  assert.equal(ranked[0].score, 1 / 61);
  assert.equal(ranked[0].selected, true);
  assert.deepEqual(
    fuseRanks(rows, [], () => -0.5),
    [],
  );
});

test("combined rank ties respect catalog order and merge matching offsets", () => {
  const rows = [
    { name: "z", start: 0 },
    { name: "a", start: 0 },
  ];
  const results = fuseRanks(rows, [{ ...rows[1] }, { ...rows[0] }], () => 0.75);
  assert.deepEqual(
    results.map((r) => r.name),
    ["z", "a"],
  );
  assert.equal(results[0].score, results[1].score);
  assert.equal(results[0].score, 1 / 61 + 1 / 62);
});
