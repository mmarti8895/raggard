import { createHash } from "node:crypto";
import fs, { openSync, closeSync, fstatSync } from "node:fs";
import { keywordCounts } from "../engine.mjs";

export const indexedLimits = Object.freeze({
  files: 128,
  catalogBytes: 128 * 1024,
  indexBytes: 16 * 1024 * 1024,
});
export const digest = (text) => createHash("sha256").update(text).digest("hex");

export function read(path, maxBytes) {
  const fd = openSync(path, "r");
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

export function readSnapshot(path, grant) {
  const bytes = read(path + ".keywords", indexedLimits.indexBytes);
  if (digest(bytes) !== grant.keywordIndex)
    throw Error("Index digest mismatch.");
  const snapshot = JSON.parse(bytes);
  if (snapshot.version !== 1 || snapshot.principal !== grant.principal)
    throw Error("Incompatible keyword index.");
  return snapshot;
}

function previousRecords(path, principal, repository) {
  if (!path) return {};
  try {
    const grant = JSON.parse(read(path, indexedLimits.catalogBytes));
    const snapshot = readSnapshot(path, grant);
    if (principal !== grant.principal || snapshot.repository !== repository)
      throw Error();
    return Object.fromEntries(
      Object.entries(snapshot.records).filter(([id, record]) => {
        const entry = grant.sources[id];
        return entry?.repository === repository && entry.path === record.path;
      }),
    );
  } catch {
    throw Error(
      "Cannot reuse this index. Check the prior catalog, checkout and principal or rebuild without --reuse.",
    );
  }
}

export function encodeSnapshot(snapshot) {
  const bytes = JSON.stringify(snapshot) + "\n";
  if (Buffer.byteLength(bytes) > indexedLimits.indexBytes)
    throw Error("Keyword index exceeds 16 MiB. Narrow --include.");
  return bytes;
}

export function buildSnapshot(tree, grants, opts, load) {
  const { principal, reuse } = opts;
  const { repository, entries } = tree;
  const previous = previousRecords(reuse, principal, repository);
  const blobs = new Map(entries.map((e) => [e.path, e.objectId]));
  const records = Object.create(null);
  let built = 0,
    reused = 0;
  for (const [id, entry] of Object.entries(grants)) {
    const { path } = entry;
    const objectId = blobs.get(path);
    const old = previous[id];
    if (old?.objectId === objectId && old.path === path) {
      records[id] = old;
      reused++;
      continue;
    }
    const { text, rows } = load(id, entry);
    const counts = Object.fromEntries(
      rows.map((row) => [row.start, keywordCounts(row.text)]),
    );
    records[id] = { path, objectId, sha256: digest(text), counts };
    built++;
  }
  const removed = Object.keys(previous).filter(
    (id) => !Object.hasOwn(records, id),
  ).length;
  const bytes = encodeSnapshot({ version: 1, principal, repository, records });
  return { bytes, summary: { built, reused, removed } };
}
