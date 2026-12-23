import { isDeepStrictEqual } from "node:util";
import {
  defaultAnswers,
  keywordCounts,
  limits,
  passages,
  rankRepository,
  repositoryKeywords,
  splitPassages,
  passageRows,
} from "../engine.mjs";
import { digest } from "./keywords.mjs";
import { potion } from "./potion.mjs";
import { embedRows, openVectors } from "./vectors.mjs";

export function encoder(mode) {
  if (mode === "lexical") return undefined;
  if (mode !== "vector" && mode !== "hybrid")
    throw Error("Unknown retrieval mode.");
  return potion.load();
}

export const sectionSize = Math.floor(limits.sentences / defaultAnswers);

export function* sourceSections(name, text) {
  let part = [];
  for (const row of passageRows(name, text)) {
    if (
      part.length === sectionSize ||
      (part.length &&
        /^#{1,6}(?:[ \t]|$)/.test(row.text) &&
        /(?:^|\n)[ \t]{0,3}$/.test(
          text.slice(Math.max(0, row.start - 4), row.start),
        ))
    ) {
      yield part;
      part = [];
    }
    part.push(row);
  }
  yield part;
}

export function indexFile(text, encode) {
  if (text.length > limits.characters)
    throw Error("File exceeds the character limit.");
  const rows = splitPassages("source", text);
  if (!rows.length) throw Error("Empty source.");
  const sections = [];
  for (let i = 0; i < rows.length; i += sectionSize) {
    const chunk = rows.slice(i, i + sectionSize);
    const start = chunk[0].start;
    const last = chunk.at(-1);
    const end = last.start + last.text.length;
    const counts = Object.fromEntries(
      chunk.map((row) => [row.start - start, keywordCounts(row.text)]),
    );
    const section = { start, end, counts, sourceLength: text.length };
    if (encode) {
      const relative = chunk.map((row) => ({
        text: row.text,
        start: row.start - start,
      }));
      Object.assign(section, embedRows(relative, encode));
    }
    sections.push(section);
  }
  return sections;
}

function citation(file, source, start, text) {
  const before = source.slice(0, start);
  const start_byte = Buffer.byteLength(before);
  return {
    source_id: file.id,
    source_sha256: file.sha256,
    kind: file.kind,
    git: { commit: file.version, path: file.path },
    text,
    line: before.split("\n").length,
    start_byte,
    end_byte: start_byte + Buffer.byteLength(text),
  };
}

export function searchFiles(...args) {
  return rankedFiles(...args).evidence;
}

export function rankedFiles(
  files,
  query,
  load,
  paired = false,
  mode = "lexical",
  project = citation,
  encode,
) {
  let fallback = false;
  const keywords = repositoryKeywords(query);
  if (mode === "vector") keywords.clear();
  else if (mode !== "lexical" && mode !== "hybrid")
    throw Error("Unknown retrieval mode.");
  // The fusion key must distinguish identical offsets in different sections.
  const sections = new Map();
  function rank(selection, limit) {
    const index = new Map();
    for (const file of selection) {
      for (const section of file.sections) {
        const name = sections.size;
        sections.set(name, { file, section });
        index.set(name, section);
      }
    }
    // Unencodable queries keep keyword hits only when the mode permits them.
    const fuse =
      mode === "lexical" ? undefined : openVectors(index, encode)(query);
    if (mode === "hybrid" && !fuse) fallback = true;
    return rankRepository(index.keys(), index, keywords, fuse, limit);
  }
  const hits = paired
    ? files.flatMap((file) => rank([file], 1))
    : rank(files, limits.sentences);
  const sources = new Map(),
    checked = new Map();
  const evidence = new Map();
  let characters = 0;
  for (const { name, start, reason } of hits) {
    const { file, section } = sections.get(name);
    if (!checked.has(name)) {
      if (checked.size === defaultAnswers) continue;
      if (!sources.has(file)) {
        characters += section.sourceLength;
        if (characters > limits.characters)
          throw Error("Combined sources exceed the character limit.");
        const source = load(file);
        if (
          source.length !== section.sourceLength ||
          digest(source) !== file.sha256
        )
          throw Error("Source changed.");
        sources.set(file, source);
      }
      const text = sources.get(file).slice(section.start, section.end);
      checked.set(name, passages([{ name: file.id, text }], 1));
    }
    const row = checked.get(name).find((item) => item.start === start);
    if (
      !row ||
      !isDeepStrictEqual(keywordCounts(row.text), section.counts[start])
    )
      throw Error("Source index mismatch.");
    const key = paired ? file.id : row.text;
    if (evidence.has(key)) continue;
    evidence.set(
      key,
      project(file, sources.get(file), section.start + start, row.text, reason),
    );
    if (evidence.size === defaultAnswers) break;
  }
  return { evidence: [...evidence.values()], fallback };
}
