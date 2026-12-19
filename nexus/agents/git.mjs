import { execFileSync } from "node:child_process";
import { lstatSync, realpathSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { limits } from "../engine.mjs";

const maxBytes = limits.characters * 4;
const metadata =
  "--batch-check=%(objectname) %(objecttype) %(objectmode) %(objectsize)";

function catFile(gitDir, deadline, args, input) {
  const timeout = Math.min(3000, Math.ceil(deadline - performance.now()));
  if (!(timeout > 0)) throw Error("Git read deadline expired.");
  return execFileSync(
    "git",
    [
      "--git-dir=" + gitDir,
      "--no-lazy-fetch",
      "--no-replace-objects",
      "--no-optional-locks",
      "-c",
      "core.hooksPath=/dev/null",
      "cat-file",
      ...args,
    ],
    {
      cwd: dirname(process.execPath),
      env: {
        PATH: process.env.PATH,
        SystemRoot: process.env.SystemRoot,
        GIT_CONFIG_GLOBAL: "/dev/null",
        GIT_CONFIG_NOSYSTEM: "1",
        GIT_TERMINAL_PROMPT: "0",
        GIT_ALLOW_PROTOCOL: "",
      },
      stdio: "pipe",
      windowsHide: true,
      timeout,
      maxBuffer: maxBytes,
      input,
    },
  );
}

function checkout(location) {
  const gitDir = join(realpathSync(location), ".git");
  if (!lstatSync(gitDir).isDirectory()) throw Error("Expected a Git checkout.");
  return gitDir;
}

export function openGitFile(base, entry) {
  const { repository, commit, path } = entry;
  if (
    Object.keys(entry).length !== 3 ||
    typeof repository !== "string" ||
    !repository.trim() ||
    !repository.isWellFormed() ||
    /^[\\/]{2}/.test(repository) ||
    /[:\p{Cc}]/u.test(repository.replace(/^[a-z]:[\\/]/i, "")) ||
    typeof commit !== "string" ||
    !/^[a-f0-9]{40}(?:[a-f0-9]{24})?$/i.test(commit) ||
    typeof path !== "string" ||
    !path.isWellFormed() ||
    /[:\\\p{Cc}]/u.test(path) ||
    path.split("/").some((part) => /^(?:|\.|\.\.|\.git)$/i.test(part))
  )
    throw Error(
      "Expected a local checkout, full commit ID and relative Git path.",
    );

  const location = resolve(base, repository);
  const gitDir = checkout(location);
  const pin = commit.toLowerCase();
  return function read(deadline) {
    if (checkout(location) !== gitDir) throw Error("Git checkout unavailable.");
    const input = pin + "\n" + pin + ":" + path + "\n";
    const [revision, file] = catFile(gitDir, deadline, [metadata], input)
      .toString("utf8")
      .split("\n");
    const blob =
      /^([a-f0-9]{40}(?:[a-f0-9]{24})?) blob 100(?:644|755) (\d+)$/.exec(file);
    if (
      !revision.startsWith(pin + " commit ") ||
      !blob ||
      Number(blob[2]) > maxBytes
    )
      throw Error("Expected a pinned regular Git file within the size limit.");

    const bytes = catFile(gitDir, deadline, ["blob", blob[1]]);
    if (bytes.length !== Number(blob[2]) || bytes.includes(0))
      throw Error("Expected a complete Git text file.");
    return new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(
      bytes,
    );
  };
}
