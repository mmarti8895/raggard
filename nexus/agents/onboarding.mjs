import { createHash } from "node:crypto";
import {
  linkSync,
  lstatSync,
  mkdtempSync,
  rmSync,
  unlinkSync,
  writeFileSync,
} from "node:fs";
import { buildSnapshot, digest, indexedLimits } from "./keywords.mjs";
import { dirname, join, posix } from "node:path";
import { parseArgs } from "node:util";
import { limits, passages, validateDocuments } from "../engine.mjs";
import {
  listGitTree,
  openGitFile,
  validGitPath,
  validLocalPath,
} from "./git.mjs";
import { sourceSections } from "./sections.mjs";
import { catalogBytes, identifier } from "./query.mjs";

const usage =
  "Use --repo <checkout> --include <path> [--exclude <path>] [--principal <id>] [--indexed [--semantic] [--reuse <catalog>]] [--commit <full-id> [--output <new-file>]]. Repeat only --include and --exclude.";
const single = { type: "string" };
const paths = { type: "string", multiple: true, default: [] };

function options(args) {
  let parsed;
  try {
    parsed = parseArgs({
      args,
      tokens: true,
      options: {
        repo: single,
        include: paths,
        exclude: paths,
        commit: single,
        output: single,
        indexed: { type: "boolean" },
        semantic: { type: "boolean" },
        reuse: single,
        principal: { ...single, default: "local-reader" },
      },
    });
  } catch {
    throw Error(usage);
  }
  const { repo, include, exclude, principal, output, commit, indexed, reuse } =
    parsed.values;
  const names = parsed.tokens
    .map((t) => t.name)
    .filter((name) => name !== "include" && name !== "exclude");
  if (
    new Set(names).size !== names.length ||
    !repo ||
    !include.length ||
    !identifier(principal) ||
    (parsed.values.semantic && !indexed) ||
    (reuse !== undefined && (!indexed || !validLocalPath(reuse))) ||
    (output !== undefined && (!commit || !validLocalPath(output))) ||
    [...include, ...exclude].some(
      (p) => (p !== "." && !validGitPath(p)) || /[?*]/.test(p),
    )
  )
    throw Error(usage);
  return parsed.values;
}

const inside = (path, scope) =>
  scope === "." || path === scope || path.startsWith(scope + "/");
const ignored =
  /^(?:\.|(?:node_modules|dist|build|coverage|__pycache__|target|vendor|venv)$|(?:secrets?|credentials?)(?:\.|$))/i;

function sourceId(path) {
  const label = posix
    .basename(path)
    .replace(/[^a-z0-9_-]+/gi, "_")
    .slice(0, 40);
  return (
    label + "-" + createHash("sha256").update(path).digest("hex").slice(0, 16)
  );
}

export function catalogPlan(
  { repository, commit, entries },
  { include, exclude, principal, indexed },
  allowEmpty = false,
) {
  for (const scope of [...include, ...exclude]) {
    if (!entries.some(({ path }) => inside(path, scope)))
      throw Error(
        "No match in the selected Git tree for " + JSON.stringify(scope),
      );
  }
  const skipped = { excluded: 0, ignored: 0, nonregular: 0, unsupported: 0 };
  const sources = [];
  const grants = Object.create(null);
  for (const { path, regular } of entries) {
    if (!include.some((scope) => inside(path, scope)))
      throw Error("Unexpected Git path outside scope.");
    if (exclude.some((scope) => inside(path, scope))) skipped.excluded++;
    else if (!regular) skipped.nonregular++;
    else if (path.split("/").some((part) => ignored.test(part)))
      skipped.ignored++;
    else if (!/\.(?:[cm]?js|py|md|txt)$/.test(path)) skipped.unsupported++;
    else {
      const id = sourceId(path);
      if (Object.hasOwn(grants, id)) throw Error("Source ID collision.");
      grants[id] = { repository, commit, path };
      sources.push({ id, path });
    }
  }
  if (!sources.length && !allowEmpty)
    throw Error("No eligible files. Check --include and --exclude.");
  const maxFiles = indexed ? indexedLimits.files : limits.documents;
  if (sources.length > maxFiles)
    throw Error(
      "Selected " +
        sources.length +
        " files. Narrow --include or add --exclude to select at most " +
        maxFiles +
        ".",
    );
  const config = { principal, sources: grants };
  const maxBytes = indexed ? indexedLimits.catalogBytes : catalogBytes;
  if (indexed) config.keywordIndex = "0".repeat(64);
  if (Buffer.byteLength(JSON.stringify(config)) + 1 > maxBytes)
    throw Error(
      "Narrow the selection. Catalog exceeds " + maxBytes + " bytes.",
    );
  return { commit, principal, sources, skipped, grants };
}

function createCatalog(output, config, snapshot, secure) {
  const dir = mkdtempSync(join(dirname(output), ".nexus-"));
  try {
    secure?.(dir);
    const file = join(dir, "catalog");
    const flags = { mode: 0o600, flag: "wx" };
    writeFileSync(file, JSON.stringify(config) + "\n", flags);
    if (snapshot) {
      writeFileSync(file + ".keywords", snapshot, flags);
      linkSync(file + ".keywords", output + ".keywords");
    }
    try {
      linkSync(file, output);
    } catch (error) {
      if (snapshot) {
        const staged = lstatSync(file + ".keywords", { bigint: true });
        const target = lstatSync(output + ".keywords", {
          bigint: true,
          throwIfNoEntry: false,
        });
        if (target && target.ino === staged.ino && target.dev === staged.dev)
          unlinkSync(output + ".keywords");
      }
      throw error;
    }
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

export function onboard(args, { secure, signal, coverage = {} } = {}) {
  const opts = options(args);
  const deadline = performance.now() + (opts.indexed ? 60000 : 15000);
  let tree;
  try {
    tree = listGitTree(opts.repo, opts.commit, opts.include, deadline);
  } catch {
    throw Error(
      "Git discovery failed. Check the local checkout, full commit ID and scope, or narrow --include.",
    );
  }
  const { grants, ...preview } = catalogPlan(tree, opts);
  function load(name, entry) {
    try {
      const text = openGitFile(tree.repository, entry)(deadline);
      if (opts.indexed && !opts.semantic) {
        validateDocuments([{ name, text }]);
        return { text, sections: sourceSections(name, text) };
      }
      return { text, rows: passages([{ name, text }], 1) };
    } catch {
      throw Error(
        "Unreadable or invalid Git text, or read limit exceeded. Check the file or use --exclude " +
          JSON.stringify(entry.path),
      );
    }
  }
  function checkpoint() {
    signal?.throwIfAborted();
    if (performance.now() >= deadline)
      throw Error("Validation deadline expired. Narrow --include.");
  }
  const config = { principal: opts.principal, sources: grants };
  let snapshot;
  if (opts.indexed) {
    const result = buildSnapshot(tree, grants, opts, load, checkpoint);
    if (!opts.semantic) coverage.sections = result.sections;
    snapshot = result.bytes;
    config.keywordIndex = digest(snapshot);
    preview.index = result.summary;
  } else {
    for (const [name, entry] of Object.entries(grants)) load(name, entry);
  }
  checkpoint();
  if (opts.output) {
    try {
      createCatalog(opts.output, config, snapshot, secure);
    } catch {
      throw Error(
        "Could not create --output. Choose a new path in a writable private directory with hard link support.",
      );
    }
  }
  return preview;
}
