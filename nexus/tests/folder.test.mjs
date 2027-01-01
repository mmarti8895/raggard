import { fixtureDirectory } from "./fixture-directory.mjs";
import { test } from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import childProcess from "node:child_process";
import { join } from "node:path";
import { repository } from "./repository.mjs";
import { scan, readSelected } from "../agents/folder.mjs";

function fixture(t) {
  const dir = fixtureDirectory("rg6-folder-");
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  const root = join(dir, "docs");
  fs.mkdirSync(root);
  function write(path, text) {
    fs.writeFileSync(join(root, path), text);
  }
  return { dir, root, source: { kind: "folder", root }, write };
}
const deadline = () => performance.now() + 10000;

test("folder scan separates duplicates, obeys nested ignores and excludes restricted sources", (t) => {
  const { dir, root, source, write } = fixture(t);
  fs.mkdirSync(join(root, "notes"));
  fs.mkdirSync(join(root, "build"));
  fs.symlinkSync(dir, join(root, "outside"), "junction");
  write("README.md", "Hello");
  write("notes/README.md", "Nested");
  write("notes/private.js", "Skip");
  write("notes/retained.js", "Keep");
  write("notes/.gitignore", "*.js\n!retained.js");
  write(".gitignore", "omit.*\n");
  write("omit.md", "hidden");
  write("build/compiled.js", "generated");
  write("secrets.txt", "hidden");
  write("password.txt", "token: testsynthetic");
  write("img.png", "unsupported");
  write("binary.txt", Buffer.from([0, 1]));
  write("empty.md", "\n\n");
  write("bad.txt", Buffer.from([255]));
  const { files, skipped } = scan(source, deadline());
  assert.deepEqual(files, [
    { path: "README.md", text: "Hello" },
    { path: "notes/README.md", text: "Nested" },
    { path: "notes/retained.js", text: "Keep" },
  ]);
  assert.ok(skipped.length >= 11);
  assert.doesNotMatch(
    JSON.stringify(skipped),
    /private\.js|omit\.md|hidden|password\.txt|synthetic/,
  );
  assert.equal(readSelected(source, "notes/retained.js", deadline()), "Keep");
  for (const p of [
    "notes/private.js",
    "omit.md",
    "build/compiled.js",
    "secrets.txt",
    "password.txt",
    "outside/docs/README.md",
    "../docs/README.md",
  ]) {
    assert.throws(() => readSelected(source, p, deadline()));
  }
  write("notes/.gitignore", "*.js\n");
  assert.throws(() => readSelected(source, "notes/retained.js", deadline()));
  fs.unlinkSync(join(root, "README.md"));
  assert.throws(() => readSelected(source, "README.md", deadline()));
});

test("pinned Git preview includes final file beyond one batch and applies committed ignore rules", (t) => {
  const { dir } = fixture(t);
  const repo = repository(dir);
  const hash = repo.git(["hash-object", "-w", "--stdin"], "Source");
  repo.git(
    ["update-index", "--index-info"],
    Array.from(
      { length: 149 },
      (_, i) => "100644 " + hash + "\tsrc/entry" + i + ".js\n",
    ).join(""),
  );
  repo.stage("src/.gitignore", "ignore*");
  repo.stage("src/ignore.js", "private");
  repo.stage("src/link", "elsewhere", "120000");
  const { commit, path } = repo.commit("unique marker");
  repo.edit("Later text");
  const source = { kind: "git", root: repo.root, commit };
  const { files, skipped } = scan(source, deadline());
  assert.equal(files.length, 150);
  assert.deepEqual(files.at(-1), { path, text: "unique marker" });
  assert.equal(skipped.length, 3);
  assert.equal(readSelected(source, path, deadline()), "unique marker");
  assert.throws(() => readSelected(source, "src/ignore.js", deadline()));
  assert.throws(() => scan({ ...source, commit: undefined }, deadline()));
});

test("keep original line endings through 1001 lines and reject oversized snapshots", (t) => {
  const { source, write } = fixture(t);
  const text = "foo\r\n".repeat(1000) + "last";
  write("notes.txt", text);
  assert.equal(scan(source, deadline()).files[0].text, text);
  write("large.txt", "x".repeat(100001));
  assert.throws(() => scan(source, deadline()), /incomplete/i);
  assert.throws(() => scan(source, 0));
});
test("unreadable files are never returned even when discovered", (t) => {
  const { source, write } = fixture(t);
  write("public.md", "public");
  write("restricted.md", "never return");
  const original = fs.openSync;
  t.mock.method(fs, "openSync", function (path, ...args) {
    if (path.endsWith("restricted.md"))
      throw Object.assign(Error("denied"), { code: "EACCES" });
    return original(path, ...args);
  });
  assert.deepEqual(scan(source, deadline()), {
    files: [{ path: "public.md", text: "public" }],
    skipped: [{ reason: "unreadable" }],
  });
  assert.throws(() => readSelected(source, "restricted.md", deadline()));
});

test("refuse redirected roots, linked files and unsupported source kinds", (t) => {
  const { root, source, dir, write } = fixture(t);
  write("example.md", "approved");
  const redirect = join(dir, "redirect");
  fs.symlinkSync(root, redirect, "junction");
  fs.linkSync(join(root, "example.md"), join(dir, "outside.md"));
  assert.throws(() => scan({ ...source, root: redirect }, deadline()));
  // An ordinary child under a redirected parent is also refused.
  const redirectedParent = join(dir, "redirect-parent");
  fs.symlinkSync(dir, redirectedParent, "junction");
  assert.throws(() =>
    scan({ ...source, root: join(redirectedParent, "docs") }, deadline()),
  );
  assert.throws(() => scan({ ...source, kind: "ftp" }, deadline()));
  assert.throws(() => scan({ ...source, root: "relative" }, deadline()));
  assert.deepEqual(scan(source, deadline()).files, []);
});

test("skip nested checkouts, unreadable metadata and private key material", (t) => {
  const { root, source, write } = fixture(t);
  fs.mkdirSync(join(root, "nested", ".git"), { recursive: true });
  write("nested/foreign.md", "no access");
  write("secret-key-data.txt", "-----BEGIN PRIVATE KEY-----\nExample");
  write("locked.txt", "no access");
  const original = fs.lstatSync;
  t.mock.method(fs, "lstatSync", (p, ...args) => {
    if (p.endsWith("locked.txt")) throw Error("metadata denied");
    return original(p, ...args);
  });
  assert.deepEqual(scan(source, deadline()), {
    files: [],
    skipped: [
      { reason: "unreadable" },
      { reason: "nested checkout" },
      { reason: "private" },
    ],
  });
});
test("a changed file size between discovery and open aborts publication", (t) => {
  const { source, write } = fixture(t);
  write("change.txt", "small");
  const original = fs.openSync;
  t.mock.method(fs, "openSync", function (p, ...args) {
    if (p.endsWith("change.txt") && typeof args[0] === "number")
      write("change.txt", "larger");
    return original(p, ...args);
  });
  assert.throws(() => scan(source, deadline()), /incomplete/i);
});
test("honor ignores before accounting for oversized data and reject malformed rule files", (t) => {
  const { source, write } = fixture(t);
  write("large.md", "x".repeat(410000));
  write(".gitignore", "large.md");
  assert.equal(scan(source, deadline()).files.length, 0);
  write(".gitignore", "x\0");
  assert.throws(() => scan(source, deadline()), /incomplete/i);
});
test("if no rules match all approved files remain searchable", (t) => {
  const { source, write } = fixture(t);
  write(".gitignore", "never");
  write("test.md", "test");
  assert.equal(readSelected(source, "test.md", deadline()), "test");
});
test("do not publish unexpected git matcher errors", (t) => {
  const { source, write } = fixture(t);
  write(".gitignore", "x");
  write("test.md", "test");
  const original = childProcess.execFileSync;
  t.mock.method(
    childProcess,
    "execFileSync",
    function (command, args, options) {
      if (args[0] === "check-ignore") throw Error("matcher unavailable");
      return original(command, args, options);
    },
  );
  assert.throws(() => scan(source, deadline()), /matcher unavailable/);
});

test("a scan refuses more than 8 MiB or 2048 entries instead of returning partial results", (t) => {
  const { source, write } = fixture(t);
  const text = "a".repeat(100000);
  for (let i = 0; i < 84; i++) write(i + ".txt", text);
  assert.throws(() => scan(source, deadline()), /incomplete/i);
  const empty = fixture(t).source;
  const large = fs.opendirSync;
  t.mock.method(fs, "opendirSync", function (path) {
    const dir = large(path);
    let n = 0;
    dir.readSync = () => (n++ < 2049 ? { name: "0.txt" } : null);
    return dir;
  });
  assert.throws(() => scan(empty, deadline()), /incomplete/i);
});
test("a missing ignore policy and symlink ignore policy deny access", (t) => {
  const { source, root, dir, write } = fixture(t);
  write("readme.md", "restrict");
  fs.symlinkSync(dir, join(root, ".gitignore"), "junction");
  assert.throws(() => scan(source, deadline()), /incomplete/i);
  const original = fs.lstatSync;
  t.mock.method(fs, "lstatSync", (path, ...args) => {
    if (path.endsWith(".gitignore")) throw Error("denied");
    return original(path, ...args);
  });
  assert.throws(
    () => readSelected(source, "readme.md", deadline()),
    /incomplete/i,
  );
});
test("no source or matcher files remain after matching inside an operator-owned temp parent", (t) => {
  const { dir, source, write } = fixture(t);
  const parent = join(dir, "temp");
  fs.mkdirSync(parent);
  write(".gitignore", "foo*.md");
  write("README.md", "yes");
  write("foo-README.md", "no");
  assert.deepEqual(scan(source, deadline(), parent).files, [
    { path: "README.md", text: "yes" },
  ]);
  assert.equal(readSelected(source, "README.md", deadline(), parent), "yes");
  assert.deepEqual(fs.readdirSync(parent), []);
});
test("withdrawn files are skipped before reads and cannot exhaust the next scan", (t) => {
  const { source, write } = fixture(t);
  write("gone.txt", "a".repeat(100001));
  assert.deepEqual(
    scan(source, deadline(), undefined, (path) => path === "gone.txt"),
    { files: [], skipped: [{ reason: "withdrawn" }] },
  );
});
test("a locked file is reported as unreadable and never indexed", (t) => {
  const { write, source } = fixture(t);
  write("locked.txt", "test");
  t.mock.method(fs, "openSync", () => {
    throw Object.assign(Error("busy"), { code: "EBUSY" });
  });
  assert.deepEqual(scan(source, deadline()).skipped, [
    { reason: "unreadable" },
  ]);
});
test("skip an inaccessible subtree without hiding a root or quota failure", (t) => {
  const { source, root, write } = fixture(t);
  fs.mkdirSync(join(root, "denied"));
  write("yes.md", "available");
  const open = fs.opendirSync;
  let denied = join(root, "denied");
  t.mock.method(fs, "opendirSync", (dir) => {
    if (dir.startsWith(denied))
      throw Object.assign(Error("Access denied"), { code: "EACCES" });
    return open(dir);
  });
  assert.deepEqual(scan(source, deadline()).skipped, [
    { reason: "unreadable" },
  ]);
  denied = root;
  assert.throws(() => scan(source, deadline()), /Access denied/);
});
