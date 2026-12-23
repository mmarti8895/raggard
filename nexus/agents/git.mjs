import childProcess from "node:child_process";
import { lstatSync, realpathSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { limits } from "../engine.mjs";

const maxBytes = limits.characters * 4;
const metadata =
  "--batch-check=%(objectname) %(objecttype) %(objectmode) %(objectsize)";

export function runGit(gitDir, deadline, args, input, maxBuffer = maxBytes) {
  const timeout = Math.min(3000, Math.ceil(deadline - performance.now()));
  if (!(timeout > 0)) throw Error("Git read deadline expired.");
  return childProcess.execFileSync(
    "git",
    [
      "--git-dir=" + gitDir,
      "--no-lazy-fetch",
      "--no-replace-objects",
      "--no-optional-locks",
      "--literal-pathspecs",
      "-c",
      "core.hooksPath=/dev/null",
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
      maxBuffer,
      input,
    },
  );
}

function checkout(location) {
  const gitDir = join(realpathSync(location), ".git");
  if (!lstatSync(gitDir).isDirectory()) throw Error("Expected a Git checkout.");
  return gitDir;
}

export function validLocalPath(path) {
  return (
    typeof path === "string" &&
    path.trim() !== "" &&
    path.isWellFormed() &&
    !/^[\\/]{2}/.test(path) &&
    !/[:\p{Cc}]/u.test(path.replace(/^[a-z]:[\\/]/i, ""))
  );
}

export function fullId(id) {
  return typeof id === "string" && /^[a-f0-9]{40}(?:[a-f0-9]{24})?$/i.test(id);
}

export function validGitPath(path) {
  return (
    typeof path === "string" &&
    path.isWellFormed() &&
    !/[:\\\p{Cc}]/u.test(path) &&
    !path.split("/").some((part) => /^(?:|\.|\.\.|\.git)$/i.test(part))
  );
}

function treeEntry(record, idLength) {
  const match =
    /^(100644|100755|120000|160000) (blob|commit) ([a-f0-9]+) +(-|\d+)\t(.+)$/su.exec(
      record,
    );
  if (!match) throw Error("Malformed Git tree entry.");
  const [, mode, type, id, bytes, path] = match;
  const module = mode === "160000";
  const size = module ? 0 : Number(bytes);
  if (
    id.length !== idLength ||
    module !== (type === "commit") ||
    module !== (bytes === "-") ||
    !Number.isSafeInteger(size) ||
    !validGitPath(path)
  )
    throw Error("Invalid Git tree metadata.");
  return {
    path,
    regular: mode === "100644" || mode === "100755",
    size,
    objectId: id,
  };
}

function resolvePin(gitDir, commit, deadline) {
  const revision = runGit(
    gitDir,
    deadline,
    ["cat-file", "--batch-check"],
    (commit ?? "HEAD") + "\n",
  ).toString("utf8");
  const pin = /^([a-f0-9]+) commit \d+\n$/.exec(revision)?.[1];
  if (!fullId(pin) || (commit !== undefined && pin !== commit.toLowerCase()))
    throw Error("Expected an available Git commit.");
  return pin;
}

export function currentHead(repository, deadline) {
  return resolvePin(checkout(repository), undefined, deadline);
}

export function listGitTree(repository, commit, includes, deadline) {
  if (
    !validLocalPath(repository) ||
    (commit !== undefined && !fullId(commit)) ||
    !Array.isArray(includes) ||
    !includes.length
  )
    throw Error(
      "Expected a checkout, optional full commit ID and explicit scope.",
    );
  const paths = includes.length === 1 && includes[0] === "." ? [] : includes;
  if (!paths.every(validGitPath)) throw Error("Invalid Git path.");
  const gitDir = checkout(resolve(repository));
  const pin = resolvePin(gitDir, commit, deadline);
  const bytes = runGit(gitDir, deadline, [
    "ls-tree",
    "-rz",
    "--long",
    "--full-tree",
    pin,
    "--",
    ...paths,
  ]);
  const records = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true })
    .decode(bytes)
    .split("\0");
  if (records.pop() !== "") throw Error("Incomplete Git tree.");
  return {
    repository: dirname(gitDir),
    commit: pin,
    entries: records.map((record) => treeEntry(record, pin.length)),
  };
}

export function validateEntry(entry) {
  const { repository, commit, path } = entry;
  if (
    Object.keys(entry).length !== 3 ||
    !validLocalPath(repository) ||
    !fullId(commit) ||
    !validGitPath(path)
  )
    throw Error(
      "Expected a local checkout, full commit ID and relative Git path.",
    );
}

export function selectionBlobs(repository, pin, paths, deadline) {
  return pinnedBlobs(checkout(repository), pin, paths, deadline);
}

function pinnedBlobs(gitDir, pin, paths, deadline) {
  const input = [pin, ...paths.map((path) => pin + ":" + path), ""].join("\n");
  const [revision, ...files] = runGit(
    gitDir,
    deadline,
    ["cat-file", metadata],
    input,
  )
    .toString("utf8")
    .split("\n");
  if (
    files.pop() !== "" ||
    files.length !== paths.length ||
    !revision.startsWith(pin + " commit ") ||
    !/^[a-f0-9]+ commit +\d+$/.test(revision)
  )
    throw Error("Incomplete Git metadata or unavailable commit.");
  return files.map((file) => {
    const blob = /^([a-f0-9]+) blob 100(?:644|755) (\d+)$/.exec(file);
    if (!blob || blob[1].length !== pin.length || Number(blob[2]) > maxBytes)
      throw Error("Expected a pinned regular Git file within the size limit.");
    return { objectId: blob[1], size: Number(blob[2]) };
  });
}

export function verifyGitIndex(base, sources, index, deadline) {
  const ids = Object.keys(sources);
  if (!ids.length || ids.length !== index.size)
    throw Error("Incomplete Git index.");
  const { repository, commit } = sources[ids[0]];
  const pin = commit.toLowerCase();
  const paths = ids.map((id) => {
    const entry = sources[id];
    validateEntry(entry);
    if (entry.repository !== repository || entry.commit.toLowerCase() !== pin)
      throw Error("Expected one checkout and one pinned commit.");
    return entry.path;
  });
  const blobs = selectionBlobs(resolve(base, repository), pin, paths, deadline);
  for (const [i, id] of ids.entries()) {
    if (index.get(id)?.objectId !== blobs[i].objectId)
      throw Error("Incomplete or stale Git index.");
  }
}

export function openGitFile(base, entry) {
  validateEntry(entry);
  const { repository, commit, path } = entry;
  const location = resolve(base, repository);
  const gitDir = checkout(location);
  const pin = commit.toLowerCase();
  return function read(deadline) {
    if (checkout(location) !== gitDir) throw Error("Git checkout unavailable.");
    const [{ objectId, size }] = pinnedBlobs(gitDir, pin, [path], deadline);
    const bytes = runGit(gitDir, deadline, ["cat-file", "blob", objectId]);
    if (bytes.length !== size || bytes.includes(0))
      throw Error("Expected a complete Git text file.");
    return new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(
      bytes,
    );
  };
}
