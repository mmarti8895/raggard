import test from "node:test";
import assert from "node:assert/strict";
import {
  initialGraph,
  run,
  validate,
  keywordCounts,
  repositoryKeywords,
  rankRepository,
} from "../engine.mjs";

test("repository search ranks the whole catalog in grant and offset order", () => {
  const index = new Map([
    ["last", { counts: { 0: keywordCounts("Café tea café milk.") } }],
    [
      "first",
      {
        counts: {
          24: keywordCounts("Tea."),
          0: keywordCounts("Café tea café milk."),
        },
      },
    ],
    ["second", { counts: { 0: keywordCounts("Café tea café milk.") } }],
  ]);
  const names = ["first", "second", "last"];
  const ranked = rankRepository(
    names,
    index,
    repositoryKeywords("tea_cafe\u0301"),
  );
  const ordinary = run(
    initialGraph(),
    [
      { name: "first", text: "Café tea café milk.     Tea." },
      { name: "second", text: "Café tea café milk." },
      { name: "last", text: "Café tea café milk." },
    ],
    "tea café",
  );
  assert.deepEqual(
    ranked,
    ordinary.evidence
      .filter((row) => row.selected)
      .map(({ text, ...row }) => row),
  );
  assert.deepEqual(
    ranked.map((r) => r.name),
    names,
  );
  assert.deepEqual(
    rankRepository(names, index, repositoryKeywords("absent")),
    [],
  );
  assert.deepEqual(
    rankRepository(names, index, repositoryKeywords("tea")).map((r) => r.start),
    [24, 0, 0],
  );
  index.get("last").counts = Array(1001).fill([]);
  assert.throws(
    () => rankRepository(names, index, repositoryKeywords("tea")),
    /Oversized/,
  );
});

test("repository scope accepts only bounded keyword questions", () => {
  for (const q of [
    "",
    "  ",
    "the or",
    "x".repeat(501),
    '"exact words"',
    "`Code`",
  ])
    assert.throws(() => repositoryKeywords(q));
  assert.deepEqual(
    [...repositoryKeywords(" How is Café café served? ")],
    ["café", "served"],
  );
});

const docs = [
  { name: "Log", text: "The launch slipped. Revised launch is Friday!\nSnow." },
  { name: "Notes", text: "Friday launch. Café opens tomorrow." },
];

test("ranked excerpts stay attributable and trace actual pipeline order", () => {
  const graph = initialGraph();
  graph.nodes.reverse();
  const before = structuredClone(graph);
  const result = run(graph, docs, "When is the Friday launch?");
  assert.equal(result.answer.split("\n")[0], "Friday launch.");
  assert.equal(result.evidence[0].name, "Notes");
  assert.equal(result.evidence.length, 5);
  assert.ok(result.evidence[0].score > result.evidence[2].score);
  assert.equal(result.evidence[3].selected, false);
  assert.match(result.evidence[0].reason, /friday/i);
  assert.deepEqual(
    result.steps.map((s) => s.id),
    ["source", "search", "answer"],
  );
  assert.ok(result.steps.every((s) => s.ms >= 0 && s.input && s.output));
  assert.ok(result.ms >= 0);
  assert.deepEqual(graph, before);
});

test("Unicode, term repetition, blank lines and absent evidence", () => {
  const data = [{ name: "n", text: "CAFÉ café.\n\n☁" }];
  assert.equal(run(initialGraph(), data, "cafe\u0301").answer, "CAFÉ café.");
  const absent = run(initialGraph(), data, "what is space?");
  assert.equal(absent.answer, "");
  assert.ok(absent.evidence.every((e) => !e.selected && e.reason && !e.score));
});

test("keyword counts preserve first occurrence, normalization and repeats", () => {
  assert.deepEqual(keywordCounts("CAFÉ and cold cafe\u0301, cold 42"), [
    ["café", 2],
    ["cold", 2],
    ["42", 1],
  ]);
  assert.deepEqual(keywordCounts("the ☁"), []);
});

test("indexed and uncached passages share selected-set scores, ties and reasons", () => {
  const text = "Café tea café milk.\nTea.";
  const data = [
    { name: "one", text },
    { name: "two", text },
    { name: "excluded", text: "Milk." },
  ];
  const graph = initialGraph();
  graph.nodes[0].limit = 2;
  const seen = [];
  const lookup = (row) => {
    seen.push([row.name, row.start]);
    if (row.name === "one") return keywordCounts(row.text);
  };
  const indexed = run(graph, data, "tea café", lookup);
  const ordinary = run(graph, data.slice(0, 2), "tea café");
  assert.deepEqual(seen, [
    ["one", 0],
    ["one", 20],
    ["two", 0],
    ["two", 20],
  ]);
  assert.deepEqual(indexed.evidence, ordinary.evidence);
  assert.equal(indexed.answer, ordinary.answer);
  assert.equal(indexed.evidence[0].reason, "Matched café, tea");
  assert.deepEqual(
    indexed.evidence.slice(0, 2).map((row) => row.name),
    ["one", "two"],
  );
  assert.equal(run(graph, data, "tea", () => []).answer, "");
  for (const exact of ['"Café tea"', "`tea`"]) {
    assert.deepEqual(
      run(graph, data, exact, assert.fail).evidence,
      run(graph, data, exact).evidence,
    );
  }
});

test("limits narrow but never restore earlier exclusions", () => {
  const graph = initialGraph();
  graph.nodes[0].limit = 1;
  graph.nodes[1].limit = 3;
  graph.nodes[2].limit = 1;
  graph.nodes.push(
    { ...graph.nodes[1], type: "filter", id: "a", label: "First", limit: 2 },
    { ...graph.nodes[1], type: "filter", id: "b", label: "Second", limit: 5 },
  );
  graph.edges = [
    { from: "b", to: "answer" },
    { from: "search", to: "a" },
    { from: "a", to: "b" },
    { from: "source", to: "search" },
  ];
  const data = [{ name: "One", text: "Go 1. Go 2. Go 3. Go 4." }, docs[1]];
  const result = run(graph, data, "go");
  assert.equal(result.steps.length, 5);
  assert.equal(result.answer, "Go 1.");
  assert.deepEqual(
    result.evidence.map((e) => e.selected),
    [true, false, false, false],
  );
  assert.match(result.evidence[2].reason, /First/);
  assert.match(result.evidence[1].reason, /Answer/i);
  assert.match(result.evidence[3].reason, /Search/i);
});

test("bare identifiers reject near matches before limits and never relax on a miss", () => {
  const first = "source_ids_v2 uses source_ids.";
  const text = [
    "source and ids",
    "SOURCE_IDS",
    "old_source_ids",
    "source_ids2",
    "$source_ids",
    "source_ids$",
    "雪source_ids",
    "source_ids\u0301",
    "source_ids\u200c",
    "\u200dsource_ids",
    "𐐀source_ids",
    first,
    "Use source_ids!",
    "Again source_ids!",
  ].join("\n");
  const data = [
    { name: "api", text },
    { name: "other", text: "source_ids" },
  ];
  const graph = initialGraph();
  graph.nodes[0].limit = 1;
  graph.nodes[1].limit = 2;
  graph.nodes[2].limit = 1;
  const result = run(graph, data, " source_ids ");
  assert.equal(result.answer, first);
  assert.equal(result.strategy, "identifier");
  const hits = result.evidence.filter((e) => e.score === 1);
  assert.deepEqual(
    hits.map((e) => e.text),
    [first, "Use source_ids!", "Again source_ids!"],
  );
  assert.equal(hits[0].start, text.indexOf(first));
  assert.match(hits[0].reason, /exact identifier/i);
  assert.match(hits[1].reason, /Answer/);
  assert.match(hits[2].reason, /Search/);
  const miss = run(graph, data, "missing_ids");
  assert.equal(miss.answer, "");
  assert.ok(miss.evidence.every((e) => !e.selected && e.score === 0));
});

test("underscore identifiers without letters do not match ordinary numbers", () => {
  const data = [{ name: "code", text: "Code 123.\n_123\n$_123\n__" }];
  for (const question of ["_123", "$_123", "__"]) {
    assert.equal(run(initialGraph(), data, question).answer, question);
  }
});

test("explicit symbols include stop words, dollar signs and Unicode names", () => {
  const data = [
    { name: "code", text: "forEach(() => $run());\nfor (item of 变量_1) {}" },
  ];
  for (const question of ["`for`", "变量_1"]) {
    assert.equal(
      run(initialGraph(), data, question).answer,
      "for (item of 变量_1) {}",
    );
  }
  assert.equal(
    run(initialGraph(), data, "`$run`").answer,
    "forEach(() => $run());",
  );
  assert.equal(run(initialGraph(), data, "`run`").answer, "");
});

test("quoted phrases preserve stop words, case and literal punctuation within a passage", () => {
  const data = [
    {
      name: "prose",
      text: "On the way. on the way.\nabc_123\n.*[x]\nA cute\ncat",
    },
  ];
  const result = run(initialGraph(), data, ' "on the" ');
  assert.equal(result.answer, "on the way.");
  assert.equal(result.strategy, "phrase");
  assert.match(result.evidence.find((e) => e.selected).reason, /exact phrase/i);
  assert.equal(run(initialGraph(), data, '".*[x]"').answer, ".*[x]");
  assert.equal(run(initialGraph(), data, '"bc_1"').answer, "abc_123");
  assert.equal(run(initialGraph(), data, '"cute cat"').answer, "");
  assert.throws(() => run(initialGraph(), data, '"   "'));
});

test("ordinary names, mixed prose and ambiguous tokens retain BM25", () => {
  const data = [{ name: "prose", text: "ragflow includes ids and 123." }];
  for (const question of [
    "RAGFlow",
    "Find source_ids",
    "123_ids",
    '"ragflow" and "ids"',
  ]) {
    const result = run(initialGraph(), data, question);
    assert.equal(result.answer, data[0].text);
    assert.equal(result.strategy, "bm25");
  }
});

test("invalid graphs stop before execution", () => {
  const reject = (mutate) => {
    const graph = initialGraph();
    mutate(graph);
    assert.ok(validate(graph));
    assert.throws(() => run(graph, docs, "go"), { message: validate(graph) });
  };
  assert.ok(validate(null));
  assert.ok(validate({ nodes: [], edges: [] }));
  reject((g) => (g.nodes[0] = null));
  reject((g) => (g.nodes[0].label = " "));
  reject((g) => (g.nodes[0].id = ""));
  reject((g) => (g.nodes[1].id = "source"));
  reject((g) => (g.nodes[0].limit = 1.5));
  reject((g) => (g.nodes[0].limit = 0));
  reject((g) => (g.nodes[0].limit = 21));
  reject((g) => (g.nodes[0].type = "filter"));
  reject((g) => (g.nodes[1].type = "answer"));
  reject((g) => (g.nodes[2].type = "source"));
  reject((g) => g.edges.pop());
  reject((g) => (g.edges[0] = null));
  reject((g) => (g.edges[0].to = "missing"));
  reject((g) => (g.edges[1].from = "source"));
  reject((g) => (g.edges[1].to = "source"));
  reject((g) => (g.edges[1].to = "search"));
});

test("missing, ambiguous or excessive input is rejected", () => {
  const reject = (data, q) =>
    assert.throws(() => run(initialGraph(), data, q), Error);
  for (const data of [
    null,
    [],
    Array(21).fill(docs[0]),
    [null],
    [{ name: "", text: "a" }],
    [{ name: "A", text: " " }],
    [docs[0], docs[0]],
    [{ name: "Big", text: "a".repeat(100001) }],
    [{ name: "Long", text: "go\n".repeat(1001) }],
  ])
    reject(data, "go");
  for (const q of [null, " ", "x".repeat(501), "???"]) reject(docs, q);
});
test("the folder admission count matches actual selected child passages", async () => {
  const { selectionSize, passages } = await import("../engine.mjs");
  const docs = ["north/a", "south/a"].map((name) => ({
    name,
    text: "Orchid. Orchid.",
    enabled: true,
  }));
  assert.equal(selectionSize(docs), 4);
  assert.equal(passages(docs, 2).length, 4);
});
