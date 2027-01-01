import { createHash } from "node:crypto";
import fs, { openSync, closeSync, fstatSync } from "node:fs";
import { keywordCounts, limits } from "../engine.mjs";
import { potion } from "./potion.mjs";
import { embedRows, reusable } from "./vectors.mjs";

export const indexedLimits = Object.freeze({
  files: 128,
  catalogBytes: 128 * 1024,
  indexBytes: 16 * 1024 * 1024,
});
export const digest = (text) => createHash("sha256").update(text).digest("hex");

export function read(path, maxBytes) {
  // Never wait for a writer when an approved local file becomes a FIFO.
  // O_NONBLOCK is ignored for ordinary POSIX files; absent flags coerce to 0.
  const fd = openSync(path, fs.constants.O_RDONLY | fs.constants.O_NONBLOCK);
  try {
    const info = fstatSync(fd);
    if (!info.isFile() || info.size > maxBytes)
      throw Error("Invalid input size.");
    const bytes = Buffer.alloc(info.size);
    if (fs.readSync(fd, bytes) !== bytes.length)
      throw Error("Incomplete read.");
    return new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(
      bytes,
    );
  } finally {
    closeSync(fd);
  }
}

const object = (value) =>
  value !== null && typeof value === "object" && !Array.isArray(value);

function validCounts(counts) {
  if (!object(counts) || !Object.keys(counts).length) return false;
  let total = 0;
  for (const [start, words] of Object.entries(counts)) {
    if (!/^(?:0|[1-9]\d{0,4})$/.test(start) || !Array.isArray(words))
      return false;
    const seen = new Set();
    for (const pair of words) {
      if (!Array.isArray(pair) || pair.length !== 2) return false;
      const [word, n] = pair;
      if (
        typeof word !== "string" ||
        !/^[\p{L}\p{M}\p{N}]+$/u.test(word) ||
        seen.has(word) ||
        !Number.isSafeInteger(n) ||
        n <= 0
      )
        return false;
      total += n;
      seen.add(word);
    }
  }
  return total <= limits.characters;
}

function checkOffsets(total) {
  if (total > indexedLimits.files * limits.sentences)
    throw Error("Index exceeds 128,000 passages. Narrow --include.");
  return total;
}

export function readSnapshot(path, grant, strict = false) {
  const bytes = read(path + ".keywords", indexedLimits.indexBytes);
  if (digest(bytes) !== grant.keywordIndex)
    throw Error("Index digest mismatch.");
  const snapshot = JSON.parse(bytes);
  if (
    snapshot.version !== 1 ||
    snapshot.principal !== grant.principal ||
    !object(snapshot.records)
  )
    throw Error("Incompatible keyword index.");
  const records = new Map();
  let offsets = 0;
  for (const [id, record] of Object.entries(snapshot.records)) {
    const entry = grant.sources[id];
    if (
      !entry ||
      entry.repository !== snapshot.repository ||
      entry.path !== record.path
    ) {
      if (strict) throw Error("Unexpected snapshot entry.");
      continue;
    }
    if (
      !/^[a-f0-9]{64}$/.test(record.sha256) ||
      !/^[a-f0-9]{40}(?:[a-f0-9]{24})?$/.test(record.objectId) ||
      !validCounts(record.counts)
    )
      throw Error("Invalid keyword record.");
    offsets = checkOffsets(offsets + Object.keys(record.counts).length);
    records.set(id, record);
  }
  return { repository: snapshot.repository, records };
}

function previousRecords(path, principal, repository) {
  if (!path) return new Map();
  try {
    const grant = JSON.parse(read(path, indexedLimits.catalogBytes));
    const snapshot = readSnapshot(path, grant);
    if (principal !== grant.principal || snapshot.repository !== repository)
      throw Error();
    return snapshot.records;
  } catch {
    throw Error(
      "Cannot reuse this index. Check the prior catalog, checkout and principal or rebuild without --reuse.",
    );
  }
}

function checkSize(size) {
  if (size > indexedLimits.indexBytes)
    throw Error("Keyword index exceeds 16 MiB. Narrow --include.");
}

export function encodeSnapshot(snapshot) {
  const bytes = JSON.stringify(snapshot) + "\n";
  checkSize(Buffer.byteLength(bytes));
  return bytes;
}

export function buildSnapshot(tree, grants, opts, load, checkpoint) {
  const { principal, reuse } = opts;
  const { repository, entries } = tree;
  const previous = previousRecords(reuse, principal, repository);
  const encode = opts.semantic ? potion.load() : null;
  const blobs = new Map(entries.map((e) => [e.path, e.objectId]));
  const records = Object.create(null);
  let offsets = 0;
  let sections = 0;
  let builtBytes = 0;
  let built = 0,
    reused = 0;
  for (const [id, entry] of Object.entries(grants)) {
    const { path } = entry;
    const objectId = blobs.get(path);
    const old = previous.get(id);
    if (
      old?.objectId === objectId &&
      old.path === path &&
      reusable(old, opts.semantic)
    ) {
      checkpoint();
      offsets = checkOffsets(offsets + Object.keys(old.counts).length);
      records[id] = old;
      reused++;
      continue;
    }
    const { text, rows, sections: parts } = load(id, entry);
    const counts = {};
    for (const part of parts ?? [rows]) {
      checkpoint();
      offsets = checkOffsets(offsets + part.length);
      for (const row of part) counts[row.start] = keywordCounts(row.text);
      sections++;
    }
    records[id] = { path, objectId, sha256: digest(text), counts };
    if (encode) {
      Object.assign(records[id], embedRows(rows, encode));
      builtBytes += Buffer.byteLength(JSON.stringify(records[id]));
      checkSize(builtBytes);
    }
    built++;
  }
  const removed = [...previous.keys()].filter(
    (id) => !Object.hasOwn(records, id),
  ).length;
  const bytes = encodeSnapshot({ version: 1, principal, repository, records });
  return { bytes, sections, summary: { built, reused, removed } };
}
