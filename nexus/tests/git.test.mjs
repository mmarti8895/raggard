import test from "node:test";
import assert from "node:assert/strict";
import {
  mkdtempSync,
  rmSync,
  renameSync,
  mkdirSync,
  symlinkSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { openGitFile } from "../agents/git.mjs";
import { repository } from "./repository.mjs";

function fixture(t) {
  const dir = mkdtempSync(join(tmpdir(), "nexus git-"));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  return { dir, ...repository(dir) };
}

const deadline = () => performance.now() + 5000;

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
