import test from "node:test";
import assert from "node:assert/strict";
import * as budget from "../budget.mjs";

test("different Git paths and pins remain independently attributable", () => {
  const at = (id, path, commit) => ({ ...span, id, git: { path, commit } });
  const turn = budget.planTurn({ ...fixture, window: 16384 }, [
    at("a", "a", "v1"),
    at("b", "b", "v1"),
    at("c", "a", "v2"),
    at("d", "a", "v1"),
  ]);
  assert.deepEqual(turn.omitted, ["d"]);
  assert.ok(turn.request.includes('"commit":"v2"'));
  assert.throws(
    () => budget.planTurn(fixture, Array(1001).fill(span)),
    /Too many/,
  );
});

test("invalid final measurements cannot reuse a previous estimate", () => {
  let permitted = true;
  const settings = {
    ...fixture,
    count: () => {
      const tokens = permitted ? 10 : null;
      permitted = false;
      return tokens;
    },
  };
  assert.equal(budget.planTurn(settings).status, "unknown");
});

const span = {
  id: "e1",
  source_id: "guide",
  source_sha256: "v1",
  start_byte: 0,
  end_byte: 10,
  line: 1,
  text: "Token test",
};
// Synthetic counter for the CW-05 arithmetic fixture, never a model estimate.
const fixture = {
  window: 8192,
  reserve: 1024,
  outputLimit: 2048,
  remainingInput: 10000,
  remainingOutput: 2000,
  format: (evidence) => "system/policy/history/query/tools:" + evidence,
  count: (request) => {
    assert.ok(request.startsWith("system/policy/history/query/tools:"));
    const body = request.split(":").slice(1).join(":");
    return 1536 + (body ? JSON.parse(body).evidence.length * 2048 : 0);
  },
};

test("a missing measurement mid-template blocks only the model, not validation", () => {
  for (const change of [
    { count: (request) => (request.length > 40 ? null : 100) },
    {
      format: () => {
        throw Error("template offline");
      },
    },
    { format: () => null },
  ]) {
    const result = budget.planTurn({ ...fixture, ...change }, [span]);
    assert.equal(result.status, "unknown");
    assert.equal(result.request, undefined);
  }
  assert.throws(
    () => budget.planTurn(fixture, [span, { ...span, source_id: "two" }]),
    /Duplicate citation/,
  );
});
test("CW-05 example meters unique ranges and the whole template", () => {
  const result = budget.planTurn(fixture, [
    span,
    { ...span, id: "e2", start_byte: 1 },
  ]);
  assert.equal(result.input, 3584);
  assert.equal(result.allocated, 4608);
  assert.equal(result.percent, 56);
  assert.equal(result.available, 3584);
  assert.equal(result.fixed, 1536);
  assert.equal(result.reserve, 1024);
  assert.deepEqual(result.omitted, ["e2"]);
  assert.equal(result.status, "fits");
  assert.match(result.request, /source_sha256/);
  assert.match(result.summary, /4,608.*8,192.*56%/);
  assert.match(result.detail, /3,584.*input.*1,024.*reply.*3,584.*available/);
});
test("recompute from current state and block one-token overflows without a request", () => {
  const current = { ...fixture, remainingInput: 3584, remainingOutput: 80 };
  const fit = budget.planTurn(current, [span]);
  assert.equal(fit.available, 0);
  assert.equal(fit.reserve, 80);
  assert.equal(fit.status, "fits");
  for (const change of [
    { remainingInput: 3583 },
    { window: 3663 },
    { count: () => 3585 },
  ]) {
    const blocked = budget.planTurn({ ...current, ...change }, [span]);
    assert.equal(blocked.status, "blocked");
    assert.ok(!blocked.request);
    assert.match(blocked.detail, /reduce/i);
  }
  assert.equal(
    budget.planTurn({ ...fixture, outputLimit: 100 }, []).reserve,
    100,
  );
  const distinct = budget.planTurn(fixture, [
    span,
    { ...span, id: "e2", source_id: "other" },
    { ...span, id: "e3", source_sha256: "v2" },
    { ...span, id: "e4", start_byte: 10, end_byte: 20 },
  ]);
  assert.deepEqual(distinct.omitted, []);
  assert.equal(distinct.status, "blocked");
});
test("missing or invalid measurements fail closed and preserve reported usage", () => {
  for (const invalid of [
    { window: 0 },
    { count: null },
    { remainingInput: null },
    { format: null },
    { remainingOutput: 0 },
    { reserve: -1 },
    { count: () => NaN },
  ]) {
    const unknown = budget.planTurn({ ...fixture, ...invalid }, []);
    assert.equal(unknown.status, "unknown");
    assert.equal(unknown.request, undefined);
  }
  assert.equal(budget.planTurn(null).status, "unknown");
  assert.deepEqual(
    budget.turnUsage({ cancelled: true, input: 100, output: 3 }),
    { input: 100, output: 3, total: 103 },
  );
  assert.deepEqual(budget.turnUsage({ input: 0 }), {
    input: 0,
    output: null,
    total: null,
  });
  assert.deepEqual(budget.turnUsage(), {
    input: null,
    output: null,
    total: null,
  });
});
