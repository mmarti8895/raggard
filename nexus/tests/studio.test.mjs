import test from "node:test";
import assert from "node:assert/strict";
import { editor } from "../studio.mjs";
import { initialGraph, validate } from "../engine.mjs";

test("editing and history keep the same graph reference, with no snapshot aliasing", () => {
  const graph = initialGraph();
  const original = structuredClone(graph);
  const state = editor(graph);
  state.mark();
  state.insert([{ label: "Top two", limit: 2 }]);
  assert.equal(validate(graph), "");
  assert.equal(graph.nodes[2].limit, 2);
  assert.deepEqual(state.diff(), ["Added Top two"]);
  state.mark();
  state.repeat();
  const [a, b] = graph.nodes.slice(2, 4);
  assert.notEqual(a.id, b.id);
  assert.equal(validate(graph), "");
  state.change((nodes) => {
    nodes[2].limit = 1;
  });
  assert.equal(graph.nodes[3].limit, 2);
  assert.deepEqual(state.diff(), ["Changed Top two", "Added Top two"]);
  state.change((nodes) => nodes.splice(2, 2));
  assert.deepEqual(graph, original);
  assert.deepEqual(state.diff(), ["Removed Top two"]);
  state.travel("undo");
  assert.equal(graph.nodes[2].limit, 1);
  state.travel("redo");
  assert.deepEqual(graph, original);
  state.travel("undo");
  state.change((nodes) => {
    nodes[2].x += 20;
  });
  assert.equal(state.redo.length, 0);
  assert.equal(editor(graph), state);
});

test("reconnection requires compatible ports and restores a valid pipeline", () => {
  const graph = initialGraph();
  const state = editor(graph);
  state.connect("source", "answer");
  assert.ok(validate(graph));
  state.connect("source", "search");
  state.connect("search", "answer");
  assert.equal(validate(graph), "");
  for (let i = 0; i < 65; i++)
    state.change((nodes) => {
      nodes[0].y++;
    });
  assert.equal(state.undo.length, 50);
});

test("reordering filters by connection changes the reusable chain order", () => {
  const graph = initialGraph();
  const state = editor(graph);
  state.insert([
    { label: "First", limit: 4 },
    { label: "Second", limit: 2 },
  ]);
  const [, search, first, second, answer] = graph.nodes;
  state.connect(second.id, first.id);
  assert.ok(validate(graph));
  state.connect(search.id, second.id);
  state.connect(first.id, answer.id);
  assert.equal(validate(graph), "");
  assert.deepEqual(graph.nodes.slice(2, 4), [second, first]);
  state.mark();
  state.repeat();
  assert.deepEqual(
    graph.nodes.slice(4, 6).map((n) => n.limit),
    [2, 4],
  );
  assert.equal(validate(graph), "");
});
