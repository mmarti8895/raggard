import { realpathSync, statSync } from "node:fs";
import { read, readSnapshot, indexedLimits, digest } from "./keywords.mjs";
import { resolve, dirname } from "node:path";
import { initialGraph, isSymbol, limits, run } from "../engine.mjs";
import { openGitFile } from "./git.mjs";
import { navigate, roles } from "./navigation.mjs";

export const catalogBytes = 16384;
export const identifier = (value) =>
  typeof value === "string" && /^[A-Za-z0-9_-]{1,64}$/.test(value);
const object = (value) =>
  value !== null && typeof value === "object" && !Array.isArray(value);
const invalid = (message) => Object.assign(new Error(message), { status: 422 });
const unavailable = () =>
  Object.assign(new Error("Source unavailable."), { status: 404 });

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

function optionalIndex(path, config) {
  try {
    const snapshot = readSnapshot(path, config);
    return new Map(
      Object.entries(snapshot.records).filter(([id, record]) => {
        const entry = config.sources[id];
        return (
          entry?.repository === snapshot.repository &&
          entry.path === record.path
        );
      }),
    );
  } catch {
    return new Map();
  }
}

export function openCatalog(path) {
  const original = read(path, indexedLimits.catalogBytes);
  const config = JSON.parse(original);
  const indexed = object(config) && Object.hasOwn(config, "keywordIndex");
  if (
    !object(config) ||
    !identifier(config.principal) ||
    !object(config.sources) ||
    Object.keys(config).length !== (indexed ? 3 : 2) ||
    (indexed
      ? typeof config.keywordIndex !== "string" ||
        !/^[a-f0-9]{64}$/.test(config.keywordIndex)
      : Buffer.byteLength(original) > catalogBytes)
  )
    throw Error("Expected a principal and sources.");
  const entries = Object.entries(config.sources);
  const maxFiles = indexed ? indexedLimits.files : limits.documents;
  if (!entries.length || entries.length > maxFiles)
    throw Error("Configure 1 to " + maxFiles + " sources.");
  const catalog = new Map();
  for (const [id, entry] of entries) {
    if (!identifier(id)) throw Error("Invalid source ID.");
    if (indexed && !object(entry))
      throw Error("Indexing requires pinned Git sources.");
    catalog.set(id, openSource(dirname(path), entry));
  }
  const index = indexed ? optionalIndex(path, config) : new Map();
  function current() {
    try {
      return read(path, indexedLimits.catalogBytes) === original;
    } catch {
      return false;
    }
  }

  function query(body) {
    if (
      !object(body) ||
      Object.keys(body).some(
        (key) => !["query", "source_ids", "navigation"].includes(key),
      ) ||
      typeof body.query !== "string" ||
      !Array.isArray(body.source_ids)
    )
      throw invalid("Expected query, source_ids and optional navigation.");
    const navigation = Object.hasOwn(body, "navigation");
    if (
      navigation &&
      (!roles.includes(body.navigation) ||
        body.query.length > limits.question ||
        !isSymbol(body.query))
    )
      throw invalid("Provide a bare identifier and a valid navigation role.");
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
    if (!current()) throw unavailable();
    const counts = new Map();
    try {
      for (const name of ids) {
        const source = catalog.get(name);
        if (!source) throw unavailable();
        const text = source.load(deadline);
        const sha256 = digest(text);
        const cached = index.get(name);
        if (cached?.sha256 === sha256) counts.set(name, cached.counts);
        sources.set(name, {
          name,
          text,
          sha256,
          git: source.git,
        });
      }
    } catch {
      throw unavailable();
    }
    let result;
    try {
      const docs = [...sources.values()];
      result = navigation
        ? navigate(docs, body.query, body.navigation, deadline)
        : run(
            initialGraph(),
            docs,
            body.query,
            ({ name, start }) => counts.get(name)?.[start],
          );
    } catch (error) {
      throw invalid(error.message);
    }
    const evidence = result.evidence
      .filter((row) => row.selected)
      .map(({ name, text, start, reason }, index) => {
        const { text: source, git, sha256 } = sources.get(name);
        const before = source.slice(0, start);
        const offset = Buffer.byteLength(before);
        const citation = {
          id: "e" + (index + 1),
          source_id: name,
          source_sha256: sha256,
          line: before.split("\n").length,
          start_byte: offset,
          end_byte: offset + Buffer.byteLength(text),
          text,
          reason,
        };
        if (git) {
          citation.git = { ...git };
          if (result.symbol) citation.git.symbol = result.symbol;
          if (navigation) citation.git.role = body.navigation;
        }
        return citation;
      });
    const matchType =
      result.strategy === "bm25" ? "keyword" : "exact " + result.strategy;
    if (!current()) throw unavailable();
    return {
      schema_version: "nexus-eval/1",
      route: navigation ? "code_navigation" : "lexical",
      status: evidence.length ? "complete" : "insufficient_evidence",
      answer: result.answer,
      claims: evidence.map(({ id, text }) => ({ text, evidence_ids: [id] })),
      evidence,
      warnings: [
        result.warning ??
          (evidence.length
            ? `Verbatim ${matchType} matches. Relevance and factual accuracy are unverified.`
            : `No ${matchType} match in the selected sources.`),
      ],
    };
  }
  return { sourceIds: [...catalog.keys()], query, current };
}
