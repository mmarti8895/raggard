import fs from "node:fs";
import { tmpdir } from "node:os";
import { dirname, isAbsolute, join, relative } from "node:path";
import childProcess from "node:child_process";
import { validLocalPath, validGitPath, listGitTree, runGit } from "./git.mjs";
import { redact, inspectName, defaults } from "../policy.mjs";
import { limits } from "../engine.mjs";

const maxEntries = 2048;
const maxBytes = 8 * 1024 * 1024;
const decode = (bytes) =>
  new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(bytes);
function requireBudget(condition) {
  if (!condition) throw Error("Index incomplete. Narrow the source or retry.");
}
function timeLeft(deadline) {
  const remaining = Math.ceil(deadline - performance.now());
  requireBudget(remaining > 0);
  return Math.min(remaining, 3000);
}

function folderEntries(root, deadline, selected) {
  const entries = [];
  let count = 0;
  function visit(prefix) {
    timeLeft(deadline);
    const dir = join(root, prefix);
    const names = [];
    requireBudget(prefix.split("/").length <= 65);
    let handle;
    try {
      handle = fs.opendirSync(dir);
    } catch (error) {
      if (!prefix || !["EACCES", "EPERM", "EBUSY"].includes(error.code))
        throw error;
      entries.push({ reason: "unreadable" });
      return;
    }
    try {
      let next;
      while ((next = handle.readSync())) {
        requireBudget(++count <= maxEntries);
        names.push(next.name);
      }
    } finally {
      handle.closeSync();
    }
    names.sort();
    if (prefix && names.includes(".git")) {
      entries.push({ reason: "nested checkout" });
      return;
    }
    for (const name of names) {
      const path = prefix + name;
      if (
        selected &&
        path !== selected &&
        !selected.startsWith(path + "/") &&
        name !== ".gitignore"
      )
        continue;
      const location = join(root, path);
      let info;
      try {
        info = fs.lstatSync(location);
      } catch {
        requireBudget(name !== ".gitignore");
        entries.push({ reason: "unreadable" });
        continue;
      }
      if (
        info.isDirectory() &&
        validGitPath(path) &&
        name !== ".gitignore" &&
        !excluded(path)
      ) {
        requireBudget(!relative(location, fs.realpathSync.native(location)));
        visit(path + "/");
      } else
        entries.push({
          path,
          size: info.size,
          regular: info.isFile() && info.nlink === 1,
          info,
        });
    }
  }
  visit("");
  return entries;
}
function excluded(path) {
  try {
    inspectName(path, defaults);
  } catch {
    return true;
  }
  return path.split("/").some((part) => /^(?:\.|venv$)/i.test(part));
}

function fileBytes(root, { path, info }) {
  const location = join(root, path);
  const fd = fs.openSync(
    location,
    fs.constants.O_RDONLY | fs.constants.O_NOFOLLOW | fs.constants.O_NONBLOCK,
  );
  try {
    const current = fs.fstatSync(fd);
    requireBudget(
      current.dev === info.dev &&
        current.ino === info.ino &&
        current.size === info.size &&
        !relative(location, fs.realpathSync.native(location)),
    );
    const bytes = Buffer.alloc(info.size);
    requireBudget(fs.readSync(fd, bytes) === info.size);
    return bytes;
  } finally {
    fs.closeSync(fd);
  }
}
function gitBytes(root, entries, deadline) {
  const data = runGit(
    join(root, ".git"),
    deadline,
    ["cat-file", "--batch"],
    entries.map((e) => e.objectId + "\n").join(""),
    maxBytes + maxEntries * 100,
  );
  let cursor = 0;
  for (const e of entries) {
    const header = Buffer.from(e.objectId + " blob " + e.size + "\n");
    requireBudget(data.subarray(cursor, cursor + header.length).equals(header));
    cursor += header.length;
    e.bytes = data.subarray(cursor, cursor + e.size);
    cursor += e.size;
    requireBudget(data[cursor++] === 10);
  }
  requireBudget(cursor === data.length);
}

// Use Git's matcher on the pinned ignore rules, without exposing a checkout
// or local Git configuration to the matching process.
function ignoredPaths(rules, files, deadline, temporaryDirectory) {
  if (!rules.length || !files.length) return new Set();
  const cwd = fs.mkdtempSync(join(temporaryDirectory, "nexus-rules-"));
  const command = (args, input) =>
    childProcess.execFileSync("git", args, {
      cwd,
      input,
      env: {
        PATH: process.env.PATH,
        SystemRoot: process.env.SystemRoot,
        GIT_CONFIG_GLOBAL: "/dev/null",
        GIT_CONFIG_NOSYSTEM: "1",
      },
      timeout: timeLeft(deadline),
      windowsHide: true,
      maxBuffer: maxBytes,
      stdio: "pipe",
    });
  try {
    command(["init", "--quiet", "--template="]);
    for (const { path, bytes } of rules) {
      const patterns = decode(bytes);
      requireBudget(!patterns.includes("\0"));
      requireBudget(redact(patterns, true) === patterns);
      const dest = join(cwd, path);
      fs.mkdirSync(dirname(dest), { recursive: true });
      fs.writeFileSync(dest, bytes, { flag: "wx", mode: 0o600 });
    }
    try {
      const input = files.map((f) => f.path + "\0").join("");
      const output = command(
        ["check-ignore", "--no-index", "--stdin", "-z"],
        input,
      );
      return new Set(decode(output).split("\0"));
    } catch (e) {
      if (e.status === 1) return new Set();
      throw e;
    }
  } finally {
    fs.rmSync(cwd, { recursive: true, force: true });
  }
}
function scanTree(
  { kind, root, commit },
  deadline,
  temporaryDirectory = tmpdir(),
  selected,
  withdrawn,
) {
  timeLeft(deadline);
  requireBudget(
    validLocalPath(root) &&
      isAbsolute(root) &&
      !relative(root, fs.realpathSync.native(root)),
  );
  const git = kind === "git";
  requireBudget(git ? commit !== undefined : kind === "folder");
  const entries = git
    ? listGitTree(root, commit, ["."], deadline).entries
    : folderEntries(root, deadline, selected);
  requireBudget(entries.length <= maxEntries);
  const skipped = [];
  const skip = (reason) => skipped.push({ reason });
  const candidates = [],
    rules = [];
  let size = 0;
  for (const entry of entries) {
    const { path, regular, reason } = entry;
    if (reason) {
      skip(reason);
      continue;
    }
    const rule = /(^|\/)\.gitignore$/.test(path);
    if (selected && path !== selected && !rule) continue;
    if (rule) {
      requireBudget(regular && validGitPath(path) && !/[. ]\//.test(path));
      skip("ignore rules");
      size += entry.size;
      requireBudget(entry.size <= limits.characters * 4 && size <= maxBytes);
      rules.push(entry);
    } else if (withdrawn?.(path)) {
      skip("withdrawn");
      continue;
    } else if (!regular) {
      skip("link or non-regular");
      continue;
    } else if (!validGitPath(path) || excluded(path)) {
      skip("excluded");
      continue;
    } else if (!/\.(?:[cm]?js|py|md|txt)$/i.test(path)) {
      skip("unsupported");
      continue;
    } else candidates.push(entry);
  }
  if (git && rules.length) gitBytes(root, rules, deadline);
  else for (const entry of rules) entry.bytes = fileBytes(root, entry);
  const ignored = ignoredPaths(rules, candidates, deadline, temporaryDirectory);
  const allowed = candidates.filter(({ path }) => {
    if (!ignored.has(path)) return true;
    skip("ignored");
    return false;
  });
  for (const entry of allowed) {
    size += entry.size;
    requireBudget(entry.size <= limits.characters * 4 && size <= maxBytes);
  }
  if (git && allowed.length) gitBytes(root, allowed, deadline);
  const files = [];
  for (const entry of allowed) {
    timeLeft(deadline);
    let bytes, text;
    try {
      bytes = git ? entry.bytes : fileBytes(root, entry);
    } catch (e) {
      if (!["EACCES", "EPERM", "EBUSY"].includes(e.code)) throw e;
      skip("unreadable");
      continue;
    }
    try {
      text = decode(bytes);
    } catch {
      skip("binary");
      continue;
    }
    requireBudget(text.length <= limits.characters);
    if (!text.trim()) {
      skip("empty");
      continue;
    }
    if (text.includes("\0")) {
      skip("binary");
      continue;
    }
    try {
      if (redact(text, true) !== text) {
        skip("private");
        continue;
      }
    } catch {
      skip("private");
      continue;
    }
    files.push({ path: entry.path, text });
  }
  timeLeft(deadline);
  return { files, skipped };
}

export function scan(root, deadline, temporaryDirectory, withdrawn) {
  return scanTree(root, deadline, temporaryDirectory, undefined, withdrawn);
}
export function readSelected(root, path, deadline, temporaryDirectory) {
  requireBudget(validGitPath(path));
  const { files } = scanTree(root, deadline, temporaryDirectory, path);
  if (!files.length) throw Error("Source unavailable.");
  return files[0].text;
}
// Compare each winning file and its policy chain across the worker handoff.
export function folderStamp(root, path) {
  const parts = path.split("/");
  const leaf = parts.pop();
  const stamp = [];
  const identity = (info) =>
    [info.dev, info.ino, info.ctimeNs, info.mtimeNs, info.size, info.mode].join(
      ":",
    );
  let dir = root;
  for (const part of ["", ...parts]) {
    dir = join(dir, part);
    const directory = fs.lstatSync(dir, { bigint: true });
    requireBudget(directory.isDirectory());
    stamp.push(identity(directory));
    const rule = fs.lstatSync(join(dir, ".gitignore"), {
      bigint: true,
      throwIfNoEntry: false,
    });
    if (rule) stamp.push(identity(rule));
  }
  stamp.push(identity(fs.lstatSync(join(dir, leaf), { bigint: true })));
  return stamp.join("|");
}
