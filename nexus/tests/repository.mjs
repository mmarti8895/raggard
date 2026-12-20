import { execFileSync } from "node:child_process";
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";

export function repository(dir) {
  const root = join(dir, "checkout");
  const path = "src/sample file.js";
  mkdirSync(join(root, "src"), { recursive: true });
  const env = {
    PATH: process.env.PATH,
    SystemRoot: process.env.SystemRoot,
    GIT_CONFIG_GLOBAL: "/dev/null",
    GIT_CONFIG_NOSYSTEM: "1",
    GIT_AUTHOR_NAME: "Fixture",
    GIT_AUTHOR_EMAIL: "test@example.invalid",
    GIT_COMMITTER_NAME: "Fixture",
    GIT_COMMITTER_EMAIL: "test@example.invalid",
    GIT_AUTHOR_DATE: "2026-01-01T00:00:00Z",
    GIT_COMMITTER_DATE: "2026-01-01T00:00:00Z",
  };
  function git(args, input) {
    return execFileSync("git", args, {
      cwd: root,
      env,
      input,
      timeout: 5000,
      windowsHide: true,
      encoding: "utf8",
    }).trim();
  }
  git(["init", "--quiet", "--template=", "--initial-branch=main"]);
  let head;
  function stage(file, bytes, mode = "100644") {
    const id = git(["hash-object", "-w", "--stdin"], bytes);
    git(["update-index", "--add", "--cacheinfo", mode, id, file]);
    return id;
  }
  function commit(text) {
    stage(path, text);
    const tree = git(["write-tree"]);
    const parent = head ? ["-p", head] : [];
    head = git(["commit-tree", tree, ...parent, "-m", "Fixture"]);
    git(["update-ref", "HEAD", head]);
    return { repository: "checkout", commit: head, path };
  }
  function edit(text) {
    writeFileSync(join(root, path), text);
  }
  return { commit, edit, stage, git, root };
}
