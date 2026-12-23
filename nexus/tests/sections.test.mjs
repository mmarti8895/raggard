import assert from "node:assert/strict";
import test from "node:test";
import { digest } from "../agents/keywords.mjs";
import { indexFile, searchFiles, sourceSections } from "../agents/sections.mjs";

function file(id, text, kind = "git") {
  return {
    id,
    kind,
    version: kind === "git" ? "b".repeat(40) : "f".repeat(64),
    path: id + "/README.md",
    sha256: digest(text),
    sections: JSON.parse(JSON.stringify(indexFile(text))),
  };
}

test("long source reaches line 1001 with exact original byte range despite CRLF, spaces and astral characters", () => {
  const before = "🏵 café. Orchid grows.\r\n".repeat(1000) + "  ";
  const marker = "Final tréfoil.";
  const text = before + marker + "  \n";
  const source = file("last", text, "folder");
  assert.doesNotMatch(
    JSON.stringify(source.sections),
    /Orchid grows|Final tréfoil/,
  );
  const start = Buffer.byteLength(before);
  assert.deepEqual(
    searchFiles([source], "tréfoil", () => text),
    [
      {
        source_id: "last",
        kind: "folder",
        git: { path: "last/README.md", commit: source.version },
        source_sha256: digest(text),
        text: marker,
        start_byte: start,
        end_byte: start + Buffer.byteLength(marker),
        line: 1001,
      },
    ],
  );
});
test("global ranking prefers the last file across batches, reads three winners at most and keeps distinct identities", () => {
  const docs = Array.from({ length: 150 }, (_, i) =>
    i === 149 ? "Clover violet." : "Clover " + i + ".",
  );
  const files = docs.map((text, i) => file(String(i), text));
  const loaded = [];
  const hits = searchFiles(files, "clover violet", (f) => {
    loaded.push(f.id);
    return docs[Number(f.id)];
  });
  assert.deepEqual(loaded, ["149", "0", "1"]);
  assert.deepEqual(
    hits.map((r) => r.git.path),
    ["149/README.md", "0/README.md", "1/README.md"],
  );
  assert.deepEqual(searchFiles(files, "absent", assert.fail), []);
});
test("same-file hits are verified once and repeated excerpts do not crowd out other evidence", () => {
  const text = "Rose. Rose. Rose and fern.";
  const source = file("f", text);
  let loads = 0;
  const rows = searchFiles([source], "Rose", () => {
    loads++;
    return text;
  });
  assert.deepEqual(
    rows.map((r) => r.text),
    ["Rose.", "Rose and fern."],
  );
  assert.equal(loads, 1);
});
test("unavailable, changed and mismatched sources fail closed", () => {
  const doc = file("d", "Lily.");
  assert.throws(
    () =>
      searchFiles([doc], "Lily", () => {
        throw Error("removed");
      }),
    /removed/,
  );
  assert.throws(() => searchFiles([doc], "Lily", () => "Iris."), /source/i);
  assert.throws(
    () => searchFiles([doc], "Lily", () => "Lily revised."),
    /source/i,
  );
  assert.throws(
    () =>
      searchFiles([{ ...doc, sha256: digest("Iris.") }], "Lily", () => "Iris."),
    /source/i,
  );
});
test("retain existing materialization and input bounds", () => {
  const text = "Rose " + "bud ".repeat(14000);
  const files = [file("a", text), file("b", text)];
  const loaded = [];
  assert.throws(
    () =>
      searchFiles(files, "Rose", (f) => {
        loaded.push(f.id);
        return text;
      }),
    /limit/i,
  );
  assert.deepEqual(loaded, ["a"]);
  assert.throws(() => indexFile("a".repeat(100001)), /limit/i);
  assert.throws(() => indexFile("   "), /empty/i);
  assert.throws(() => searchFiles(files, "x".repeat(501), assert.fail), /500/);
});
test("the first and final hits share one checked source without overflowing the passage limit", () => {
  const text = "Early hit.\n" + "Padding.\n".repeat(999) + "Late hit.";
  const rows = searchFiles([file("over", text)], "hit", () => text);
  assert.deepEqual(
    rows.map((r) => r.line),
    [1, 1001],
  );
});
test("repeat matches never force materializing unbounded sections", () => {
  const repeated = "Pine.\n".repeat(1100);
  const doc = file("large", repeated);
  const hits = searchFiles([doc], "Pine", () => repeated);
  assert.equal(hits.length, 1);
});

test("a joint lookup gives each file one slot even for duplicate text or many stronger matches", () => {
  const a =
    "Orchid. Orchid and train. Orchid and train schedule. Orchid and train stop.";
  const b = "Orchid.";
  for (const query of ["orchid train", "orchid"]) {
    const rows = searchFiles(
      [file("a", a), file("b", b, "folder")],
      query,
      (f) => (f.id === "a" ? a : b),
      true,
    );
    assert.deepEqual(
      rows.map((r) => r.source_id),
      ["a", "b"],
    );
  }
});

test("joint lookup keeps the second file when the first fills the entire ranking cutoff", () => {
  const text = "Orchid.\n".repeat(1000);
  const last = "Orchid ships on Monday.";
  const hits = searchFiles(
    [file("large", text), file("last", last, "folder")],
    "orchid",
    (item) => (item.id === "large" ? text : last),
    true,
  );
  assert.deepEqual(
    hits.map((r) => r.text),
    ["Orchid.", last],
  );
});

import { potion } from "../agents/potion.mjs";

test("approved sections rank vector-only or combined evidence without crossing file or section boundaries", (t) => {
  const encode = (text) => {
    const v = new Float32Array(256);
    if (text !== "unknown")
      v[/car|vehicle|^automobile$/i.test(text) ? 0 : 1] = 1;
    return v;
  };
  t.mock.method(potion, "load", () => encode);
  const texts = {
    git: "  Automobile sales.",
    folder: "Note.\n".repeat(333) + "Vehicle.\nCar.\nUnknown word.",
  };
  const files = Object.entries(texts).map(([id, text]) => ({
    ...file(id, text, id),
    sections: indexFile(text, encode),
  }));
  const load = (f) => texts[f.id];
  const find = (mode, paired = false) =>
    searchFiles(files, "automobile", load, paired, mode);
  assert.deepEqual(
    find().map((r) => r.text),
    ["Automobile sales."],
  );
  assert.deepEqual(
    find("vector").map((r) => r.text),
    ["Vehicle.", "Car."],
  );
  assert.deepEqual(
    find("hybrid").map((r) => r.text),
    ["Automobile sales.", "Vehicle.", "Car."],
  );
  assert.deepEqual(
    find("hybrid", true).map((r) => r.text),
    ["Automobile sales.", "Vehicle."],
  );
  assert.equal(find("vector")[0].line, 334);
  assert.deepEqual(
    searchFiles(files, "unknown", assert.fail, false, "vector"),
    [],
  );
  assert.deepEqual(
    searchFiles(files, "unknown", load, false, "hybrid").map((r) => r.text),
    ["Unknown word."],
  );
  texts.folder = "changed";
  assert.throws(() => find("vector"), /changed/);
  files[1].sections[0].model = "old";
  assert.throws(() => find("hybrid"), /incompatible/i);
  assert.throws(() => find("other"), /retrieval/i);
});

test("indexed sections prefer heading starts and retain absolute positions", () => {
  const inline = "Body. ## Inline\n    ## Indented\n  ## Heading\nBody.";
  assert.deepEqual(
    Array.from(sourceSections("notes", inline), (p) => p.length),
    [3, 2],
  );
  const intro = "à😀.\r\n".repeat(330);
  const text = intro + "## Overview\r\n" + "same.\n".repeat(333) + "Last.";
  const parts = Array.from(sourceSections("manual", text));
  assert.deepEqual(
    parts.map((p) => p.length),
    [330, 333, 2],
  );
  assert.equal(parts[1][0].start, intro.length);
  assert.equal(parts[2].at(-1).start, text.indexOf("Last."));
  assert.deepEqual(
    parts.flat().map((r) => text.slice(r.start, r.start + r.text.length)),
    text.trim().split(/\r?\n/),
  );
});
