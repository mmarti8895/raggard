import { isDeepStrictEqual } from "node:util";
import {
  defaultAnswers,
  keywordCounts,
  limits,
  passages,
  rankRepository,
  repositoryKeywords,
  splitPassages,
} from "../engine.mjs";
import { digest } from "./keywords.mjs";

const sectionSize = Math.floor(limits.sentences / defaultAnswers);

export function indexFile(text) {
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
    sections.push({ start, end, counts, sourceLength: text.length });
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

export function searchFiles(files, query, load, paired = false) {
  const keywords = repositoryKeywords(query);
  function rank(selection, limit) {
    const index = new Map();
    for (const file of selection) {
      for (const section of file.sections)
        index.set({ file, section }, section);
    }
    return rankRepository(index.keys(), index, keywords, undefined, limit);
  }
  const hits = paired
    ? files.flatMap((file) => rank([file], 1))
    : rank(files, limits.sentences);
  const sources = new Map(),
    checked = new Map();
  const evidence = new Map();
  let characters = 0;
  for (const { name, start } of hits) {
    const { file, section } = name;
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
      citation(file, sources.get(file), section.start + start, row.text),
    );
    if (evidence.size === defaultAnswers) break;
  }
  return [...evidence.values()];
}
