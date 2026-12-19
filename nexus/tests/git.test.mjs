import test from "node:test";
import assert from "node:assert/strict";
import childProcess from "node:child_process";
import {
  mkdtempSync,
  realpathSync,
  rmSync,
  renameSync,
  mkdirSync,
  symlinkSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join, relative } from "node:path";
import {
  openGitFile,
  listGitTree,
  validGitPath,
  verifyGitIndex,
} from "../agents/git.mjs";
import { repository } from "./repository.mjs";

function fixture(t) {
  const dir = mkdtempSync(join(tmpdir(), "nexus git-"));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  return { dir, ...repository(dir) };
}

const deadline = () => performance.now() + 5000;

test("one Git metadata batch verifies every indexed file at the original pin", (t) => {
  const { dir, stage, commit, git } = fixture(t);
  const path = "src/é tool.js";
  const executable = stage(path, "version one", "100755");
  const link = stage("src/link", "version one", "120000");
  const a = commit("unchanged");
  const sample = git(["rev-parse", a.commit + ":" + a.path]);
  stage(path, "version two");
  const b = commit("unchanged");
  const index = new Map([
    ["first", { objectId: sample }],
    ["second", { objectId: executable }],
  ]);
  const sources = { first: a, second: { ...a, path } };
  const spy = t.mock.method(childProcess, "execFileSync");
  verifyGitIndex(dir, sources, index, deadline());
  assert.equal(spy.mock.callCount(), 1);
  const [, args, options] = spy.mock.calls[0].arguments;
  assert.match(args.at(-1), /^--batch-check=/);
  assert.equal(
    options.input,
    [a.commit, a.commit + ":" + a.path, a.commit + ":" + path, ""].join("\n"),
  );

  const verify = (grants, records = index) =>
    verifyGitIndex(dir, grants, records, deadline());
  assert.throws(() => verifyGitIndex(dir, sources, index, -1), /deadline/);
  assert.throws(() =>
    verify(sources, new Map([["first", { objectId: sample }]])),
  );
  assert.throws(() => verify({ first: b, second: { ...b, path } }));
  assert.throws(() => verify({ first: b, second: sources.second }));
  assert.throws(() =>
    verify({ first: a, second: { ...a, path, repository: "another" } }),
  );
  assert.throws(() => verify({ first: a, second: { ...a, path: "missing" } }));
  assert.throws(() =>
    verify(
      { first: a, second: { ...a, path: "src/link" } },
      new Map([
        ["first", { objectId: sample }],
        ["second", { objectId: link }],
      ]),
    ),
  );
});

test("repository identity checks reject malformed or incomplete batches", (t) => {
  const { dir, commit } = fixture(t);
  const entry = commit("content");
  const objectId = "a".repeat(40);
  const header = entry.commit + " commit  123\n";
  const blob = objectId + " blob 100644 7\n";
  const batch = t.mock.method(childProcess, "execFileSync");
  for (const data of [
    header,
    header + blob.trim(),
    header + blob + blob,
    "wrong commit  123\n" + blob,
    header + "bad\n",
  ]) {
    batch.mock.mockImplementation(() => Buffer.from(data));
    assert.throws(() =>
      verifyGitIndex(
        dir,
        { one: entry },
        new Map([["one", { objectId }]]),
        deadline(),
      ),
    );
  }
});

test("literal scopes use pinned Git metadata across branch and checkout changes", (t) => {
  const { commit, edit, stage, git, root } = fixture(t);
  const parent = commit("old");
  const script = stage("src/café.js", "é", "100755");
  const link = stage("src/link", "target", "120000");
  stage("src-other/b.js", "");
  const binary = stage("[a].py", Buffer.from([0xff]));
  stage("a.py", "");
  git([
    "update-index",
    "--add",
    "--cacheinfo",
    "160000",
    parent.commit,
    "module",
  ]);
  const pin = commit("abc").commit;
  const includes = ["src", "[a].py", "module"];
  const preview = listGitTree(
    relative(process.cwd(), root),
    undefined,
    includes,
    deadline(),
  );
  assert.deepEqual(preview, {
    repository: realpathSync(root),
    commit: pin,
    entries: [
      { path: "[a].py", regular: true, size: 1, objectId: binary },
      { path: "module", regular: false, size: 0, objectId: parent.commit },
      { path: "src/café.js", regular: true, size: 2, objectId: script },
      { path: "src/link", regular: false, size: 6, objectId: link },
      {
        path: "src/sample file.js",
        regular: true,
        size: 3,
        objectId: git(["rev-parse", pin + ":src/sample file.js"]),
      },
    ],
  });
  const next = commit("changed");
  edit("dirty");
  git(["replace", pin, next.commit]);
  assert.deepEqual(
    listGitTree(root, pin.toUpperCase(), includes, deadline()),
    preview,
  );
  const all = listGitTree(root, undefined, ["."], deadline());
  assert.equal(all.commit, next.commit);
  assert.equal(all.entries.length, 7);
  assert.equal(
    all.entries.find((e) => e.path === "src/café.js").objectId,
    script,
  );
  assert.notEqual(
    all.entries.find((e) => e.path === next.path).objectId,
    preview.entries.at(-1).objectId,
  );
  assert.deepEqual(listGitTree(root, pin, ["missing"], deadline()).entries, []);
});

test("tree discovery requires a checkout, a valid commit and explicit literal selectors", (t) => {
  const { commit, git, root } = fixture(t);
  const pin = commit("").commit;
  git(["tag", "-a", "test", "-m", "test"]);
  for (const rev of [
    "HEAD",
    "main",
    pin.slice(0, 12),
    null,
    git(["rev-parse", "test"]),
    "0".repeat(40),
  ])
    assert.throws(() => listGitTree(root, rev, ["."], deadline()));
  for (const includes of [
    null,
    [],
    [".", "src"],
    [""],
    ["../src"],
    [":(glob)src*"],
  ])
    assert.throws(() => listGitTree(root, pin, includes, deadline()));
  assert.throws(() => listGitTree("", pin, ["."], deadline()));
  assert.throws(() => listGitTree(root, pin, ["."], -1));
  assert.equal(validGitPath("a/../b"), false);
  assert.equal(validGitPath("-test.py"), true);
});

test("tree discovery rejects incomplete, invalid or undecodable metadata", (t) => {
  const { root } = fixture(t);
  const pin = "a".repeat(64);
  const prefix = "100644 blob " + pin + " ";
  let tree = prefix + "1\ta\0";
  t.mock.method(childProcess, "execFileSync", (_, args) =>
    Buffer.from(args.includes("ls-tree") ? tree : pin + " commit 123\n"),
  );
  assert.equal(listGitTree(root, pin, ["."], deadline()).commit, pin);
  assert.throws(() => listGitTree(root, pin.slice(0, 40), ["."], deadline()));
  for (const data of [
    prefix + "1\ta",
    "bad\0",
    "100644 blob abc 1\ta\0",
    "160000 blob " + pin + " -\ta\0",
    prefix + "-\ta\0",
    prefix + "1\t../a\0",
    prefix + "9007199254740992\ta\0",
    Buffer.from([0xff]),
  ]) {
    tree = data;
    assert.throws(() => listGitTree(root, pin, ["."], deadline()));
  }
});

test("commit A survives branch movement, local changes and replacement refs", (t) => {
  const { dir, commit, edit, git, root } = fixture(t);
  const original = "\ufeffRésumé.\r\nconst old_name = 1;\r\n";
  const a = commit(original);
  const read = openGitFile(dir, a);
  assert.equal(read(deadline()), original);
  const b = commit("const new_name = 2;");
  edit("Uncommitted");
  git(["replace", a.commit, b.commit]);
  assert.equal(git(["rev-parse", "HEAD"]), b.commit);
  assert.equal(read(deadline()), original);
  assert.equal(openGitFile(dir, b)(deadline()), "const new_name = 2;");
  assert.throws(() => read(-1));
  renameSync(root, join(dir, "moved"));
  mkdirSync(root);
  assert.throws(() => read(deadline()));
  writeFileSync(join(root, ".git"), "gitdir: ../moved/.git\n");
  assert.throws(() => openGitFile(dir, a));
  renameSync(root, join(dir, "indirect"));
  symlinkSync(join(dir, "moved"), root, "junction");
  assert.throws(() => read(deadline()));
});

test("only normalized relative paths and full commits can be configured", (t) => {
  const { dir, commit } = fixture(t);
  const a = commit("ok");
  for (const override of [
    { extra: true },
    { repository: 3 },
    { repository: "" },
    { repository: "https://example.invalid/repo" },
    { repository: "checkout/src" },
    { repository: "//example.invalid/share" },
    { repository: "checkout\0" },
    { commit: 3 },
    { commit: "HEAD" },
    { commit: a.commit.slice(0, 12) },
    { commit: a.commit + "^" },
    ...[
      null,
      "",
      "..",
      "/src/code",
      "src/../a",
      "./x",
      "a//x",
      ".Git/config",
      "src\\code",
      "a\nx",
      "C:/x",
      "file\0",
      "file\ud800",
    ].map((path) => ({ path })),
  ])
    assert.throws(
      () => openGitFile(dir, { ...a, ...override }),
      JSON.stringify(override),
    );
});

test("missing objects, symlinks, directories, invalid bytes and oversize blobs fail closed", (t) => {
  const { dir, commit, stage } = fixture(t);
  const blob = stage("link", "src/sample file.js", "120000");
  stage("bad", Buffer.from([0xff]));
  stage("binary", "abc\0xyz");
  stage("oversized", "a".repeat(400001));
  stage("src/café.js", "éclair");
  stage("executable", "do not run", "100755");
  const a = commit("good");
  const read = (overrides) =>
    openGitFile(dir, { ...a, ...overrides })(deadline());
  assert.equal(read({ path: "executable" }), "do not run");
  assert.equal(read({ path: "src/café.js" }), "éclair");
  for (const path of ["missing", "link", "src", "bad", "binary", "oversized"]) {
    assert.throws(() => read({ path }), path);
  }
  assert.throws(() => read({ commit: "0".repeat(40) }));
  assert.throws(() => read({ commit: blob }));
});
