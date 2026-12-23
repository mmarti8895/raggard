import test from "node:test";
import assert from "node:assert/strict";
import { defaults } from "../policy.mjs";
import { fileList, readNote } from "../source-manager.mjs";

const item = (name = "A.md", size = 1) => ({ name, size });
test("bound metadata for the complete picker before reads", () => {
  const max = Array.from({ length: 20 }, () =>
    item("a".repeat(1021) + ".md", 400000),
  );
  assert.equal(fileList(max, defaults).length, 20);
  for (const bad of [
    [...max, item()],
    [item("é".repeat(511) + ".md")],
    [item("n.md", NaN)],
    [item("n.md", -1)],
    [item("a.md", 400001)],
  ]) {
    assert.throws(() => fileList(bad, defaults), /20 files|1,024|400,000/);
  }
  assert.ok(
    fileList([{ ...item(), webkitRelativePath: "dir/a.md" }], defaults)[0]
      .error,
  );
  for (const name of [
    "secret.md",
    "x.generated.md",
    "bad.pdf",
    "X/a.txt",
    "X／a.md",
    "a\\b.md",
    "x\u202e.md",
    "\ud800.md",
  ]) {
    const [entry] = fileList([item(name)], defaults);
    assert.ok(entry.error);
    assert.equal(entry.file, undefined);
  }
});
test("read a bounded inspected version once, distinguish policy and transport failures", async () => {
  const read = async (text, options = defaults, name = "A.MD") => {
    const bytes = new TextEncoder().encode(text);
    const [entry] = fileList([item(name, bytes.length)], options);
    return readNote(entry, options, async () => bytes.buffer);
  };
  assert.equal((await read("\uFEFF\r\n  Café")).text, "\uFEFF\r\n  Café");
  assert.equal((await read("token=demo")).text, "[credential]");
  assert.equal(
    (await read("Text", { ...defaults, generated: false }, "x.generated.md"))
      .generated,
    true,
  );
  assert.match((await read("  ")).error, /empty/);
  assert.match((await read("\0")).error, /inspect/);
  const [entry] = fileList([item()], defaults);
  for (const fn of [
    () => new Uint8Array([255]),
    () => new Uint8Array(2),
    () => {
      throw new Error("sensitive");
    },
  ]) {
    assert.match((await readNote(entry, defaults, fn)).error, /Cannot read/);
  }
});
