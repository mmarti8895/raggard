import test from "node:test";
import assert from "node:assert/strict";
import { checkJourney } from "./evidence-journey.mjs";

const blob = Buffer.from("Résumé.\r\nOrchid blooms.");
const commit = "b".repeat(40);
const path = "docs/guide-20.md";
const source = "guide";
const row = {
  text: "Orchid blooms.",
  line: 2,
  source_sha256:
    "612648759f511e22cc41c413c296235bf5622750b880721fd8e67856b6ececd2",
  start_byte: 11,
  end_byte: 25,
};
const result = {
  schema_version: "nexus-eval/1",
  route: "lexical",
  status: "complete",
  answer: row.text,
  claims: [{ text: row.text, evidence_ids: ["e1"] }],
  evidence: [
    {
      ...row,
      id: "e1",
      source_id: source,
      git: { path, commit },
      reason: "Matched orchid",
    },
  ],
  warnings: [
    "Verbatim keyword matches. Relevance and factual accuracy are unverified.",
  ],
};

function sample() {
  return {
    blob,
    commit,
    source,
    observations: {
      http: structuredClone(result),
      python: structuredClone(result),
      mcp: structuredClone(result),
      "raggard.cmd": structuredClone(result),
      "raggard.ps1": structuredClone(result),
      browser: [{ ...row, path, commit }],
    },
  };
}

test("requires the host launchers and every requested client", () => {
  const data = sample();
  checkJourney(data, "win32", true);
  delete data.observations.browser;
  data.observations.raggard = result;
  checkJourney(data, "linux", false);
});

for (const [name, change, expected] of [
  ["missing Python", (o) => delete o.python, /python: missing/],
  ["missing launcher", (o) => delete o["raggard.cmd"], /raggard.cmd: missing/],
  ["unopened citation", (o) => (o.browser = []), /browser: citation/],
  ["missing browser", (o) => delete o.browser, /browser: missing/],
  [
    "wrong pin",
    (o) => (o.mcp.evidence[0].git.commit = "a".repeat(40)),
    /mcp: commit/,
  ],
  ["shifted range", (o) => o.browser[0].start_byte--, /browser: start_byte/],
  [
    "wrong source",
    (o) => (o.http.evidence[0].source_id = "other"),
    /http: source/,
  ],
  ["lost link", (o) => (o.python.claims = []), /python: claims/],
  [
    "lost warning",
    (o) => (o["raggard.ps1"].warnings = []),
    /raggard.ps1: warnings/,
  ],
]) {
  test("reports " + name + " without exposing data", () => {
    const data = sample();
    change(data.observations);
    assert.throws(() => checkJourney(data, "win32", true), expected);
  });
}
test("agreement cannot conceal a different original blob", () => {
  const data = sample();
  assert.throws(
    () => checkJourney({ ...data, blob: Buffer.from("other") }, "win32", true),
    /fixture: digest/,
  );
});
