import { createHash } from "node:crypto";
import fs, {
  openSync,
  closeSync,
  fstatSync,
  realpathSync,
  statSync,
} from "node:fs";
import { resolve, dirname } from "node:path";
import { initialGraph, limits, run } from "../engine.mjs";
import { openGitFile } from "./git.mjs";

const identifier = (value) =>
  typeof value === "string" && /^[A-Za-z0-9_-]{1,64}$/.test(value);
const object = (value) =>
  value !== null && typeof value === "object" && !Array.isArray(value);
const invalid = (message) => Object.assign(new Error(message), { status: 422 });
const unavailable = () =>
  Object.assign(new Error("Source unavailable."), { status: 404 });

function read(path, maxBytes) {
  const fd = openSync(path, "r");
  try {
    const info = fstatSync(fd);
    if (!info.isFile() || info.size > maxBytes) throw unavailable();
    const bytes = Buffer.alloc(info.size);
    if (fs.readSync(fd, bytes) !== bytes.length) throw unavailable();
    return new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(
      bytes,
    );
  } finally {
    closeSync(fd);
  }
}

function openSource(base, entry) {
  if (object(entry)) {
    const load = openGitFile(base, entry);
    return {
      load,
      git: { commit: entry.commit.toLowerCase(), path: entry.path },
    };
  }
  if (typeof entry !== "string" || !entry.trim())
    throw Error("Invalid source path.");
  const location = resolve(base, entry);
  if (!statSync(location).isFile()) throw Error("Expected a regular file.");
  const target = realpathSync(location);
  return {
    load() {
      if (realpathSync(location) !== target) throw unavailable();
      return read(target, limits.characters * 4);
    },
  };
}

export function openCatalog(path) {
  const original = read(path, 16384);
  const config = JSON.parse(original);
  if (
    !object(config) ||
    !identifier(config.principal) ||
    !object(config.sources) ||
    Object.keys(config).length !== 2
  )
    throw Error("Expected a principal and sources.");
  const entries = Object.entries(config.sources);
  if (!entries.length || entries.length > limits.documents)
    throw Error("Configure 1 to 20 sources.");
  const catalog = new Map();
  for (const [id, entry] of entries) {
    if (!identifier(id)) throw Error("Invalid source ID.");
    catalog.set(id, openSource(dirname(path), entry));
  }

  function query(body) {
    if (
      !object(body) ||
      Object.keys(body).length !== 2 ||
      typeof body.query !== "string" ||
      !Array.isArray(body.source_ids)
    )
      throw invalid("Expected query and source_ids only.");
    const ids = body.source_ids;
    if (
      !ids.length ||
      ids.length > limits.documents ||
      !ids.every(identifier) ||
      new Set(ids).size !== ids.length
    )
      throw invalid("Select 1 to 20 unique source IDs.");
    const sources = new Map();
    const deadline = performance.now() + 4000;
    try {
      if (read(path, 16384) !== original) throw unavailable();
      for (const name of ids) {
        const source = catalog.get(name);
        if (!source) throw unavailable();
        sources.set(name, { name, text: source.load(deadline) });
      }
    } catch {
      throw unavailable();
    }
    let result;
    try {
      result = run(initialGraph(), [...sources.values()], body.query);
    } catch (error) {
      throw invalid(error.message);
    }
    const evidence = result.evidence
      .filter((row) => row.selected)
      .map(({ name, text, start, reason }, index) => {
        const source = sources.get(name).text;
        const before = source.slice(0, start);
        const offset = Buffer.byteLength(before);
        const citation = {
          id: "e" + (index + 1),
          source_id: name,
          source_sha256: createHash("sha256").update(source).digest("hex"),
          line: before.split("\n").length,
          start_byte: offset,
          end_byte: offset + Buffer.byteLength(text),
          text,
          reason,
        };
        const { git } = catalog.get(name);
        if (git) {
          citation.git = { ...git };
          if (result.symbol) citation.git.symbol = result.symbol;
        }
        return citation;
      });
    const matchType =
      result.strategy === "bm25" ? "keyword" : "exact " + result.strategy;
    return {
      schema_version: "nexus-eval/1",
      route: "lexical",
      status: evidence.length ? "complete" : "insufficient_evidence",
      answer: result.answer,
      claims: evidence.map(({ id, text }) => ({ text, evidence_ids: [id] })),
      evidence,
      warnings: [
        evidence.length
          ? `Verbatim ${matchType} matches. Relevance and factual accuracy are unverified.`
          : `No ${matchType} match in the selected sources.`,
      ],
    };
  }
  return { sourceIds: [...catalog.keys()], query };
}
