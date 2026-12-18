import test from "node:test";
import assert from "node:assert/strict";
import { initialGraph, run, validate } from "../engine.mjs";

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
