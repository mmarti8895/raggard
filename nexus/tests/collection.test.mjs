import test from "node:test";
import assert from "node:assert/strict";
import { tree, checkLabel } from "../collection.mjs";
const entry = (path, size = 1) => ({
  webkitRelativePath: path,
  name: path.split("/").at(-1),
  size,
});
const root = (path) => entry("Lab/" + path);
test("inspect all metadata before reading and distinguish equal basenames", () => {
  let reads = 0;
  const first = {
    ...root("north/README.md"),
    get text() {
      reads++;
      return "";
    },
  };
  const files = [first, root("south/README.md")];
  assert.deepEqual(
    tree(files, "Notes", []).entries.map((e) => e.path),
    ["north/README.md", "south/README.md"],
  );
  for (const path of [
    "x",
    "/a",
    "b/z",
    "lab/z",
    "Lab/../a",
    "Lab/a\\b",
    "Lab/c:a",
    "Lab/con.txt",
    "Lab/COM¹.md",
    "Lab/\u061c",
    "Lab/\ud800",
    "Lab/a．",
    "Lab/／b",
    "Lab/a//b",
    "Lab/.",
    "Lab/a\u0001",
    "Lab/north/README.md",
    "Lab/North/b",
    "Lab/north",
    "Lab/north/README.md/x",
    "Lab/north/Ｒeadme.md",
    "Lab/vendor/．GITIGNORE",
    "Lab/.hidden/.git/a",
    "Lab/.gitmodules",
  ]) {
    assert.throws(
      () => tree([...files, entry(path)], "Notes", []),
      /folder|path|tree/i,
      path,
    );
  }
  for (const list of [
    [{ ...root("a.txt"), name: "wrong" }],
    [entry("secrets/x")],
    [entry(".hidden/x")],
    [entry("venv/x")],
    [entry("build/x")],
    [entry("Lab/x", -1)],
    [],
    Array(2049).fill(first),
  ])
    assert.throws(() => tree(list, "X", []));
  assert.equal(reads, 0);
});
test("names are unambiguous across ordinary documents and collections", () => {
  for (const label of [
    "",
    "  ",
    "a".repeat(121),
    "a/b",
    "a／b",
    "credentials",
    "test@example.org",
    ".hidden",
    "build",
    "Ａ",
  ])
    assert.throws(() => tree([root("a.txt")], label, [{ name: "a" }]));
  assert.throws(() =>
    tree([root("a.txt")], "group", [{ name: "Group/A.txt" }]),
  );
  assert.throws(() =>
    checkLabel("GrOup", [{ name: "group/a.txt", group: { label: "group" } }]),
  );
  assert.equal(
    tree([root("a.txt")], " " + "z".repeat(120), []).label.length,
    120,
  );
});
test("metadata ceilings include skipped files", () => {
  const list = Array.from({ length: 2048 }, (_, i) =>
    entry("a/" + String(i).padStart(62, "0"), 4096),
  );
  assert.equal(tree(list, "Group", []).entries.length, 2048);
  assert.throws(
    () => tree([...list.slice(1), entry("a/b", 4097)], "Group", []),
    /8 MiB/,
  );
  assert.throws(
    () => tree([...list.slice(1), entry("a/" + "x".repeat(63))], "Group", []),
    /128 KiB/,
  );
  assert.equal(
    tree([entry("a/" + "é".repeat(511))], "A", []).entries.length,
    1,
  );
  assert.throws(() => tree([entry("a/" + "é".repeat(512))], "A", []), /1,024/);
});
test("unexpected policy faults block selection", (t) => {
  const trim = String.prototype.trim;
  let calls = 0;
  t.mock.method(String.prototype, "trim", function () {
    if (String(this) === "uninspectable" && ++calls === 2) throw Error("fault");
    return trim.call(this);
  });
  assert.throws(
    () => tree([entry("Lab/uninspectable/x.md")], "Doc", []),
    /fault/,
  );
});
test("check hidden and generated descendants and adjacent aliases", () => {
  const r = tree(
    [
      root("build/x"),
      root("．dir/x"),
      root("ｖｅｎｖ/x"),
      root("a.txt"),
      root("secret.txt"),
    ],
    "one",
    [{ name: "other/a.txt", group: { label: "other" } }],
  );
  assert.deepEqual(
    r.entries.map((e) => e.reason),
    ["generated", "hidden", "hidden", null, "private"],
  );
});

import { scan } from "../collection.mjs";
const sample = (path, text) => {
  const data = Buffer.from(text);
  return { ...root(path), size: data.length, data };
};
const fixture = () => [
  sample("south/guide.txt", "Spare note."),
  sample("north/README.md", "North only."),
  sample(
    "south/README.md",
    "\ufeffCafé 🍐.\r\n  Orchid opens.\r\n  Orchid opens.",
  ),
  sample("diagram.svg", "<svg/>"),
  sample("binary.txt", "x\0y"),
  sample("restricted.md", "password = synthetic-example"),
];
const io = {
  read: (f) => f.data,
  hash: (data) => crypto.subtle.digest("SHA-256", data),
  progress() {},
};
const inspect = (list, ops = io) => scan(tree(list, "Notes", []), ops);
test("original bytes and sorted private-safe folder revision", async () => {
  const result = await inspect(fixture());
  assert.equal(
    result.revision,
    "73085735bae8f65d1ead297b98000b080501f70913a14264b6aecee4d12e5d5b",
  );
  assert.deepEqual(result.skips, { unsupported: 1, binary: 1, private: 1 });
  assert.equal(result.bytes, 70);
  assert.equal(
    result.children[1].digest,
    "6568e3b857473eff58ff8ba424d43d1a03603214633d68fd7366cc3137712f29",
  );
  assert.doesNotMatch(JSON.stringify(result), /restricted|diagram|password/);
});
test("exclude before read, strict decoding and no empty publication", async () => {
  const seen = [];
  const result = await inspect(
    [
      sample("a.MD", "ok"),
      sample(".hidden", "bad"),
      sample("venv/x.txt", "bad"),
      sample("target/x.md", "bad"),
      sample("secret.md", "bad"),
      sample("a.txt", [255]),
      sample("e.md", " "),
      sample("q.txt", "alice@example.org"),
      sample("k.md", "-----BEGIN PRIVATE KEY-----"),
      sample("m.txt", ""),
    ],
    {
      ...io,
      read: (f) => {
        seen.push(f.name);
        return f.data;
      },
    },
  );
  assert.deepEqual(result.skips, {
    hidden: 2,
    generated: 1,
    private: 3,
    binary: 1,
    empty: 2,
  });
  assert.equal(seen.includes("secret.md"), false);
  assert.equal(seen.includes("x.md"), false);
  assert.deepEqual((await inspect([sample("x.md", "")])).children, []);
});
test("failed, interrupted, inconsistent and oversize reads never publish", async () => {
  for (const read of [
    () => {
      throw Error("denied");
    },
    () => Buffer.alloc(1),
  ])
    await assert.rejects(inspect(fixture(), { ...io, read }));
  await assert.rejects(
    inspect(fixture(), {
      ...io,
      progress() {
        throw Error("cancelled");
      },
    }),
    /cancelled/,
  );
  await assert.rejects(
    inspect([root("x.md")].map((f) => ({ ...f, size: 400001 }))),
    /400,000/,
  );
  await assert.rejects(
    inspect([sample("a.md", "x".repeat(100001))]),
    /100,000/,
  );
  await assert.rejects(
    inspect([sample("a.md", "x".repeat(400000))]),
    /100,000/,
  );
  await assert.rejects(
    inspect(fixture(), {
      ...io,
      hash() {
        throw Error("no digest");
      },
    }),
    /no digest/,
  );
});
test("unexpected content inspection failures block the entire draft", async (t) => {
  const replace = String.prototype.replace;
  t.mock.method(String.prototype, "replace", function (...args) {
    if (String(this) === "fault body") throw Error("inspection failed");
    return replace.apply(this, args);
  });
  await assert.rejects(
    inspect([sample("a.txt", "fault body")]),
    /inspection failed/,
  );
  await assert.rejects(
    inspect([sample("a.md", "x".repeat(100000)), sample("b.txt", "b")]),
    /100,000/,
  );
});
test("decoder failure cannot silently drop a valid child", async (t) => {
  t.mock.method(TextDecoder.prototype, "decode", () => {
    throw Error("fault");
  });
  await assert.rejects(inspect(fixture()), /fault/);
});
import { capacity } from "../collection.mjs";
const part = (n, name = "d") => ({
  name,
  text: "x. ".repeat(n),
  enabled: true,
});
test("group must fit alone even when disabled and respect stored and active budgets", () => {
  const one = [part(600, "first")];
  assert.equal(capacity([part(600)], one, false, 0).passages, 600);
  assert.throws(() => capacity([part(600)], one, true, 0), /1,000/);
  assert.throws(() => capacity([part(1001)], one, false, 0), /1,000/);
  assert.equal(capacity([part(1000)], [], true, 19).slots, 0);
  assert.throws(() => capacity([part(1)], [], true, 20), /20/);
  assert.throws(() => capacity([], [], false, 0), /eligible/);
  const full = { name: "book", text: "a".repeat(100000) };
  assert.equal(capacity([full], [], true, 0).units, 100000);
  assert.throws(() => capacity([full], one, false, 0), /100,000/);
});
test("stop retaining children before combined storage overflows", async () => {
  await assert.rejects(scan(tree(fixture(), "n", []), io, 19, 0), /20/);
  await assert.rejects(scan(tree(fixture(), "n", []), io, 0, 99999), /100,000/);
});
import { build } from "../collection.mjs";
test("large child yields for cancellation before final publication", async () => {
  const updates = [];
  const rows = await build([part(33)], {}, (n) => updates.push(n));
  assert.deepEqual(updates, [0, 1]);
  assert.equal(rows[0].counts.size, 33);
});
import { citation } from "../collection.mjs";
test("folder citation rejects a mismatched passage", () =>
  assert.throws(
    () => citation({ text: "x" }, { start: 0, text: "y" }),
    /Evidence changed/,
  ));
import { compare } from "../collection.mjs";
test("same-size changes and renamed files rebuild, clean and incremental maps agree", async () => {
  const a = await inspect(fixture()),
    group = { id: 1 };
  const before = await build(a.children, group, () => {});
  const b = await inspect([
    fixture()[1],
    sample(
      "south/README.md",
      fixture()[2].data.toString().replaceAll("Orchid", "Violet"),
    ),
    sample("south/new.txt", "New note."),
  ]);
  const { kept, summary } = compare(
    b.children,
    new Map(before.map((c) => [c.path, c])),
  );
  assert.equal(summary, "1 added · 1 changed · 1 removed · 1 unchanged");
  const incremental = await build(b.children, group, () => {}, kept, false);
  assert.equal(incremental[0].counts, before[0].counts);
  assert.deepEqual(
    incremental,
    await build(b.children, group, () => {}, new Map(), false),
  );
  assert.ok(incremental.every((c) => !c.enabled));
  assert.equal(
    compare(
      [{ ...before[0], path: "renamed.txt" }],
      new Map([[before[0].path, before[0]]]),
    ).kept.size,
    0,
  );
});

import {
  inspectFolder,
  projectFolder,
  folderRevision,
  sources,
} from "../collection.mjs";
const preview = (files, ops = io) =>
  inspectFolder(tree(files, "Notes", []), ops);
test("folder preview inspects safely and keeps eligible metadata without decoded content", async () => {
  const list = [
    ...fixture(),
    sample(".hidden/a.md", "Hidden."),
    sample("empty.md", " "),
  ];
  const reads = [];
  const result = await preview(list, {
    ...io,
    read(file) {
      reads.push(file.name);
      return io.read(file);
    },
  });
  assert.equal(reads.includes("a.md"), false);
  assert.equal(reads.includes("diagram.svg"), false);
  assert.equal(result.bytes, 70);
  assert.deepEqual(result.skips, {
    hidden: 1,
    unsupported: 1,
    binary: 1,
    private: 1,
    empty: 1,
  });
  assert.deepEqual(
    result.children.map((c) => c.path),
    ["north/README.md", "south/README.md", "south/guide.txt"],
  );
  assert.ok(result.children.every((c) => !("text" in c)));
  assert.equal(
    await folderRevision(result.children, io),
    (await inspect(list)).revision,
  );
  const south = result.children[1];
  assert.equal(south.file, list[2]);
  assert.equal(south.units, list[2].data.toString().length);
  assert.equal(south.passages, 3);
  assert.equal(
    south.digest,
    "6568e3b857473eff58ff8ba424d43d1a03603214633d68fd7366cc3137712f29",
  );
});
test("folder preview allows a smaller selection from an oversized aggregate", async () => {
  const files = Array.from({ length: 21 }, (_, n) =>
    sample(n + ".md", "x".repeat(5000)),
  );
  const { children } = await preview(files);
  assert.equal(children.length, 21);
  assert.equal(children[20].units, 5000);
});
test("folder preview stops on expiry or unsafe hierarchy without reading further", async () => {
  let reads = 0;
  const ops = {
    ...io,
    read(file) {
      reads++;
      return io.read(file);
    },
    progress() {
      throw Error("Expired");
    },
  };
  assert.throws(() =>
    preview([...fixture(), sample(".git/test.txt", "Unsafe")], ops),
  );
  assert.equal(reads, 0);
  await assert.rejects(preview(fixture(), ops), /Expired/);
  assert.equal(reads, 1);
});

test("folder budget projects uncapped totals for empty and disabled selections", async () => {
  const { children } = await preview([sample("a.md", "x. ".repeat(994))]);
  const docs = [part(19), { ...part(1, "off"), enabled: false }];
  const shown = projectFolder(children, docs, true, 17);
  assert.deepEqual(shown, {
    slots: 0,
    group: 994,
    passages: 1013,
    active: 2,
    bytes: 2982,
    units: 3042,
  });
  assert.deepEqual(projectFolder(children, docs, false, 18), {
    ...shown,
    slots: -1,
    passages: 19,
    active: 1,
  });
  assert.deepEqual(projectFolder([], [], true, 0), {
    slots: 20,
    group: 0,
    passages: 0,
    active: 0,
    bytes: 0,
    units: 0,
  });
});
test("folder budget shows exact and one-over passage, slot and unit limits", async () => {
  const all = await preview([
    sample("a.md", "x. ".repeat(999)),
    sample("b.md", "y".repeat(97003)),
    sample("c.md", "z"),
  ]);
  const exact = projectFolder(all.children.slice(0, 2), [], true, 18);
  assert.deepEqual(exact, {
    slots: 0,
    group: 1000,
    passages: 1000,
    active: 2,
    bytes: 100000,
    units: 100000,
  });
  assert.deepEqual(projectFolder(all.children, [], true, 18), {
    slots: -1,
    group: 1001,
    passages: 1001,
    active: 3,
    bytes: 100001,
    units: 100001,
  });
});

test("a selected pair has the approved revision and occupies two slots under one source", async () => {
  const all = await preview(fixture());
  const pair = all.children.filter((c) => c.path.endsWith("/README.md"));
  const projected = projectFolder(pair, [], true, 0);
  assert.equal(projected.slots, 18);
  const reread = await inspect(pair.map((c) => c.file));
  assert.equal(reread.revision, await folderRevision(pair, io));
  assert.notEqual(reread.revision, await folderRevision(all.children, io));
  const group = { label: "Notes" };
  const built = await build(reread.children, group, () => {});
  assert.deepEqual(
    sources([part(1), ...built]).map((s) => s.name),
    ["d", "Notes"],
  );
});
