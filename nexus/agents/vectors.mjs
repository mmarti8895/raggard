import { dimensions, potion } from "./potion.mjs";
import { fuseRanks } from "./hybrid.mjs";

function pack(vector) {
  const bytes = Buffer.alloc(dimensions * 4);
  for (let i = 0; i < dimensions; i++) bytes.writeFloatLE(vector[i], 4 * i);
  return bytes.toString("base64");
}
export function embedRows(rows, encode) {
  return {
    model: potion.id,
    vectors: Object.fromEntries(
      rows.map(({ text, start }) => [start, pack(encode(text))]),
    ),
  };
}

function unpack(encoded) {
  if (typeof encoded !== "string") throw Error("Invalid embedding.");
  const bytes = Buffer.from(encoded, "base64");
  if (bytes.length !== dimensions * 4 || bytes.toString("base64") !== encoded)
    throw Error("Invalid embedding size.");
  const vector = new Float32Array(dimensions);
  for (let i = 0; i < dimensions; i++) vector[i] = bytes.readFloatLE(i * 4);
  const norm = Math.hypot(...vector);
  if (norm === 0) return null;
  if (!Number.isFinite(norm) || Math.abs(norm - 1) >= 0.00001)
    throw Error("Invalid embedding norm.");
  return vector;
}

function vectors(record) {
  const offsets = Object.keys(record.counts);
  if (
    record.model !== potion.id ||
    Object.keys(record.vectors).length !== offsets.length
  )
    throw Error("Incompatible vector index.");
  return new Map(
    offsets.map((start) => [Number(start), unpack(record.vectors[start])]),
  );
}

export function reusable(record, semantic) {
  if (!semantic)
    return !Object.hasOwn(record, "vectors") && !Object.hasOwn(record, "model");
  try {
    vectors(record);
    return true;
  } catch {
    return false;
  }
}

export function openVectors(index, verifiedEncoder) {
  const bySource = new Map();
  for (const [name, record] of index) bySource.set(name, vectors(record));
  if (![...bySource.values()].some((rows) => rows.values().some(Boolean)))
    throw Error("No usable passage embeddings.");
  const encode = verifiedEncoder ?? potion.load();
  return (text) => {
    const query = encode(text);
    if (!query.some(Boolean)) return undefined;
    return (rows, hits) =>
      fuseRanks(rows, hits, ({ name, start }) => {
        const vector = bySource.get(name).get(start);
        if (!vector) return undefined;
        let score = 0;
        for (let i = 0; i < dimensions; i++) score += query[i] * vector[i];
        return Math.min(1, Math.max(-1, score));
      });
  };
}
