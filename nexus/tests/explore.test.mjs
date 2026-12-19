import assert from "node:assert/strict";
import test from "node:test";
import { mountExplore } from "../explore.mjs";

const run = {
  question: "Where is amber?",
  answer: "Amber is here.",
  evidence: [
    {
      name: "<doc>",
      text: "Amber is here.",
      score: 2.25,
      selected: true,
      reason: "Matches amber",
    },
    {
      name: "Notes",
      text: "No match",
      score: 0,
      selected: false,
      reason: "Outside query",
    },
  ],
  steps: [
    {
      id: "a",
      label: "Search",
      input: "<b>raw",
      output: "Candidates",
      ms: 2.5,
    },
    {
      id: "b",
      label: "Extract",
      input: "Matches",
      output: "Amber is here.",
      ms: 1.5,
    },
  ],
  ms: 5,
};
const old = { ...run, question: "Earlier", ms: 0, evidence: [], answer: "" };

function render(view, runs, selected) {
  const slots = new Map();
  const root = {
    querySelector(key) {
      if (!slots.has(key))
        slots.set(key, {
          querySelector: root.querySelector,
          setAttribute() {},
          focus() {},
        });
      return slots.get(key);
    },
  };
  mountExplore(root, view, runs, selected);
  return root;
}

test("an older answer opens its own evidence and trace", () => {
  for (const view of ["runs", "knowledge"]) {
    const root = render(view, [old, run], 1);
    assert.equal(root.querySelector("[name=run]").value, "1");
    assert.match(root.querySelector(".nx-body").innerHTML, /amber/);
  }
});

test("no fabricated history", () => {
  for (const view of ["runs", "knowledge"]) {
    assert.match(render(view, []).innerHTML, /href="#ask"/);
  }
});

test("explore cited and excluded passages, narrow by source and search, switch runs", () => {
  const root = render("knowledge", [run, old]);
  const panel = root.querySelector(".nx-body");
  const source = root.querySelector("[name=source]");
  const filter = root.querySelector("[name=relationship]");
  const search = root.querySelector("[name=find]");
  const pick = (index) =>
    panel.onclick({
      target: {
        closest: () => ({ dataset: { pick: index }, setAttribute() {} }),
      },
    });
  assert.doesNotMatch(panel.innerHTML + root.innerHTML, /<doc>/);
  assert.match(panel.innerHTML, /Matches amber/);
  pick("1");
  assert.match(panel.querySelector(".nx-info").outerHTML, /Outside query/);
  panel.onclick({ target: { closest: () => null } });
  filter.value = "selected";
  filter.onchange();
  assert.doesNotMatch(panel.innerHTML, /Outside query|No match/);
  source.value = "1";
  source.onchange();
  assert.match(panel.innerHTML, /No passages/);
  filter.value = "excluded";
  filter.onchange();
  assert.match(panel.innerHTML, /Outside query/);
  search.value = "AMBER";
  search.oninput();
  assert.match(panel.innerHTML, /No passages/);
  search.value = "notes";
  search.oninput();
  assert.match(panel.innerHTML, /Outside query/);
  const select = root.querySelector("[name=run]");
  select.value = "1";
  select.onchange();
  assert.match(panel.innerHTML, /No passages/);
});

test("trace details and comparison use only recorded observations", () => {
  const root = render("runs", [run, old]);
  const panel = root.querySelector(".nx-body");
  assert.match(panel.innerHTML, /&lt;b&gt;raw/);
  assert.match(panel.innerHTML, /2.50 ms/);
  panel.onclick({
    target: { closest: () => ({ dataset: { pick: "1" }, setAttribute() {} }) },
  });
  assert.match(panel.querySelector(".nx-info").outerHTML, /Amber is here/);
  const compare = root.querySelector("[name=compare]");
  compare.value = "1";
  compare.onchange();
  assert.match(panel.innerHTML, /Earlier/);
  assert.match(panel.innerHTML, /0.00 ms/);
  const select = root.querySelector("[name=run]");
  select.value = "1";
  select.onchange();
  assert.match(panel.innerHTML, /No matching/);
  assert.doesNotMatch(render("runs", [run]).innerHTML, /name="compare"/);
});

test("page through repeated sources and handle a zero-clock run", () => {
  const evidence = Array.from({ length: 7 }, (_, i) => ({
    ...run.evidence[0],
    text: "chunk " + i,
  }));
  const root = render("knowledge", [{ ...run, evidence }]);
  const panel = root.querySelector(".nx-body");
  const page = (pick) =>
    panel.onclick({ target: { closest: () => ({ dataset: { pick } }) } });
  page("next");
  assert.match(panel.innerHTML, /chunk 6/);
  page("prev");
  assert.match(panel.innerHTML, /chunk 0/);
  const zero = render("runs", [
    { ...old, steps: [{ ...run.steps[0], ms: 0 }] },
  ]);
  assert.doesNotMatch(zero.querySelector(".nx-body").innerHTML, /NaN/);
});
