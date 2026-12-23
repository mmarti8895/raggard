import { lstatSync, realpathSync } from "node:fs";
import { dirname, resolve, relative, isAbsolute } from "node:path";
import { isDeepStrictEqual } from "node:util";
import { safe, CliError, invalid } from "./cli-core.mjs";
import { catalogPlan } from "./agents/onboarding.mjs";
import { parseCatalog } from "./agents/query.mjs";
import {
  fullId,
  validGitPath,
  listGitTree,
  selectionBlobs,
  verifyGitIndex,
  currentHead,
  openGitFile,
  validateEntry,
  validLocalPath,
} from "./agents/git.mjs";
import {
  read,
  readSnapshot,
  indexedLimits,
  digest,
} from "./agents/keywords.mjs";
import { reusable } from "./agents/vectors.mjs";
import { sourceSections } from "./agents/sections.mjs";
import { keywordCounts, limits, validateDocuments } from "./engine.mjs";

function regular(path) {
  const info = lstatSync(path, { bigint: true });
  if (
    !info.isFile() ||
    info.nlink !== 1n ||
    relative(path, realpathSync.native(path))
  )
    throw Error("Unsafe file");
  return [info.dev, info.ino, info.ctimeNs, info.size];
}

function inspectFile(base, id, entry, heads, deadline) {
  if (typeof entry === "string") {
    const location = resolve(base, entry);
    const row = {
      id,
      kind: "live",
      availability: "unavailable",
      workingCopy: "unknown",
    };
    try {
      const identity = regular(location);
      const text = read(location, limits.characters * 4);
      validateDocuments([{ name: id, text }]);
      if (isDeepStrictEqual(regular(location), identity)) {
        row.availability = "verified";
        return { row, location, hash: digest(text) };
      }
    } catch {
      return { row };
    }
    return { row };
  }

  const repository = resolve(base, entry.repository);
  const pin = entry.commit.toLowerCase();
  if (!heads.has(repository)) {
    try {
      heads.set(repository, currentHead(repository, deadline));
    } catch {
      heads.set(repository, null);
    }
  }
  const head = heads.get(repository);
  const row = {
    id,
    kind: "git",
    path: entry.path,
    pin,
    head: !head ? "unknown" : pin === head ? "matches" : "different",
    availability: "unavailable",
  };
  try {
    const text = openGitFile(base, entry)(deadline);
    validateDocuments([{ name: id, text }]);
    row.availability = "verified";
    return {
      row,
      location: resolve(repository, entry.path),
      hash: digest(text),
      text,
    };
  } catch {
    return { row };
  }
}

const headLabels = {
  matches: "Matches HEAD",
  different: "Different commit",
  unknown: "HEAD unavailable",
};

function validateIndex({ path, config, deadline }, checked) {
  try {
    const key = path + ".keywords";
    const identity = regular(key);
    const { records } = readSnapshot(path, config, true);
    for (const record of records.values())
      if (!reusable(record, false)) return "unchecked";
    if (!checked) return "lexical";
    verifyGitIndex(dirname(path), config.sources, records, deadline);
    for (const { row, hash, text } of checked) {
      const record = records.get(row.id);
      if (hash !== record.sha256) return "invalid";

      let remaining = Object.keys(record.counts).length;
      for (const part of sourceSections(row.id, text)) {
        for (const r of part) {
          if (!isDeepStrictEqual(record.counts[r.start], keywordCounts(r.text)))
            return "invalid";
          remaining--;
        }
      }
      if (remaining !== 0) return "invalid";
    }
    return isDeepStrictEqual(identity, regular(key)) ? "ready" : "invalid";
  } catch {
    return "invalid";
  }
}

function inspect(grant) {
  const { path, entries, deadline, indexed } = grant;
  const heads = new Map();
  const checked = entries.map(([id, e]) =>
    inspectFile(dirname(path), id, e, heads, deadline),
  );
  for (const item of checked) {
    if (item.row.kind !== "live" || !item.hash) continue;
    const pins = checked.filter(
      (p) => p.row.head === "matches" && p.location === item.location,
    );
    if (pins.length === 1)
      item.row.workingCopy =
        pins[0].hash === item.hash
          ? "matches_head_bytes"
          : "differs_from_head_bytes";
  }
  const files = checked.map((f) => f.row);
  const index = indexed ? validateIndex(grant, checked) : "none";
  const data = {
    v: 1,
    operation: "inspect",
    access: "read_only",
    index,
    files,
  };
  const text = [
    "Read-only sources · Index " + index,
    "Verification reads approved data. Git pins exclude uncommitted edits (staged, unstaged and untracked).",
    ...files.map((f) =>
      safe(
        f.id +
          " · " +
          f.availability +
          " · " +
          (f.kind === "live"
            ? "Live file · " + f.workingCopy.replaceAll("_", " ")
            : f.path + " · " + f.pin + " · " + headLabels[f.head]),
      ),
    ),
  ].join("\n");
  return { text, data };
}

function manual() {
  throw new CliError(
    3,
    "REFUSED Unsupported catalog. Stop readers and review access manually.",
  );
}

function publisher({ config, entries, indexed }) {
  try {
    const { repository, commit } = entries[0][1];
    if (
      config.principal !== "local-reader" ||
      !isAbsolute(repository) ||
      resolve(repository) !== repository
    )
      manual();
    try {
      if (relative(repository, realpathSync.native(repository))) manual();
    } catch (error) {
      if (error.code !== "ENOENT") throw error;
    }
    const tree = {
      repository,
      commit,
      entries: entries.map(([, item]) => ({ path: item.path, regular: true })),
    };
    const { grants } = catalogPlan(tree, {
      include: ["."],
      exclude: [],
      principal: config.principal,
      indexed,
    });
    if (!isDeepStrictEqual(Object.entries(grants), entries)) manual();
    return { repository, commit };
  } catch {
    manual();
  }
}

function compare(grant, values, pin) {
  const { deadline, indexed, entries } = grant;
  const { include, exclude = [], commit } = values;
  let tree, blobs;
  try {
    tree = listGitTree(pin.repository, commit, include, deadline);
    blobs = selectionBlobs(
      pin.repository,
      pin.commit,
      entries.map(([, e]) => e.path),
      deadline,
    );
  } catch {
    if (performance.now() >= deadline) timeout();
    throw new CliError(4, "UNAVAILABLE Check Git and local inputs.");
  }
  let plan;
  try {
    plan = catalogPlan(
      tree,
      { include, exclude, indexed, principal: grant.config.principal },
      true,
    );
  } catch {
    invalid("Check the selection and full commit.");
  }
  const prior = new Map(
    entries.map(([id, e], i) => [
      id,
      { path: e.path, objectId: blobs[i].objectId },
    ]),
  );
  const proposed = new Map(tree.entries.map((e) => [e.path, e.objectId]));
  const files = plan.sources.map(({ id, path }) => {
    const old = prior.get(id);
    if (old && old.path !== path) manual();
    prior.delete(id);
    return {
      id,
      path,
      change: !old
        ? "added"
        : old.objectId === proposed.get(path)
          ? "unchanged"
          : "changed",
    };
  });
  for (const [id, { path }] of prior)
    files.push({ id, path, change: "removed" });
  return {
    data: {
      v: 1,
      operation: "compare",
      commit: tree.commit,
      files,
      skipped: plan.skipped,
    },
    text: [
      "Read-only comparison · " + tree.commit,
      "Verification reads approved data. No access changed. Review the full selection before publishing.",
      ...files.map((f) => safe(f.change + " · " + f.id + " · " + f.path)),
      "Skipped · " +
        Object.entries(plan.skipped)
          .map(([k, n]) => k + " " + n)
          .join(", "),
    ].join("\n"),
  };
}

function timeout() {
  throw new CliError(4, "TIMEOUT Check state before retry.");
}

export async function manage(values, io) {
  try {
    const start = performance.now();
    const retiring = values["withdraw-to"] !== undefined;
    if (
      /[?*]/.test(values.catalog) ||
      (retiring && values.include) ||
      (!retiring && values.confirm !== undefined) ||
      (!values.include && (values.exclude || values.commit !== undefined))
    )
      invalid("Check the selection and full commit.");
    if (values.include) {
      const { include, exclude = [], commit } = values;
      if (
        (commit !== undefined && !fullId(commit)) ||
        [...include, ...exclude].some(
          (p) => p !== "." && (!validGitPath(p) || /[?*]/.test(p)),
        ) ||
        (include.includes(".") && include.length !== 1)
      )
        invalid("Check the selection and full commit.");
    }
    if (!validLocalPath(values.catalog)) throw Error("Invalid path");
    const path = resolve(values.catalog);
    const identity = regular(path);
    const original = read(path, indexedLimits.catalogBytes);
    const parsed = parseCatalog(original);
    const deadline = start + (parsed.indexed ? 60000 : 15000);
    const grant = { ...parsed, path, identity, original, deadline };
    for (const [, entry] of parsed.entries) {
      if (typeof entry === "string") {
        if (!validLocalPath(entry)) throw Error("Invalid live file");
      } else validateEntry(entry);
    }
    const pin = retiring || values.include ? publisher(grant) : null;
    let result;
    if (values.include) {
      if (grant.indexed && validateIndex(grant) === "unchecked") manual();
      result = compare(grant, values, pin);
    } else {
      result = inspect(grant);
      if (retiring && result.data.index === "unchecked") manual();
    }
    if (
      !isDeepStrictEqual(regular(path), identity) ||
      read(path, indexedLimits.catalogBytes) !== original ||
      !isDeepStrictEqual(regular(path), identity)
    )
      throw Error("Changed");
    if (performance.now() >= deadline) timeout();
    if (retiring) {
      const { withdraw } = await import("./cli-withdraw.mjs");
      return await withdraw(grant, values, io, result.data.index === "ready");
    }
    return result;
  } catch (error) {
    if (typeof error === "symbol" || error instanceof CliError) throw error;
    throw new CliError(3, "REFUSED Catalog unavailable.");
  }
}
