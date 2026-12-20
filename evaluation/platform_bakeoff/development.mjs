import { performance } from "node:perf_hooks";
import { cpuUsage, memoryUsage } from "node:process";
import { digest } from "../../nexus/agents/keywords.mjs";
import { potion } from "../../nexus/agents/potion.mjs";
import { indexFile, searchFiles } from "../../nexus/agents/sections.mjs";

function identity(id, { kind, text }) {
  const sha256 = digest(text);
  return { id, kind, sha256, version: sha256, path: id + ".md" };
}

export function verify({ sources }, item, hit) {
  const id = hit.source_id;
  if (!item.allowed.includes(id)) throw Error("Invalid evidence scope");
  const source = sources[id];
  const file = identity(id, source);
  const lines = source.text.split("\n");
  const start =
    Buffer.byteLength(lines.slice(0, hit.line - 1).join("\n")) +
    Number(hit.line > 1);
  if (
    !Number.isSafeInteger(hit.line) ||
    hit.line < 1 ||
    hit.source_sha256 !== file.sha256 ||
    hit.kind !== file.kind ||
    hit.git.commit !== file.version ||
    hit.git.path !== file.path ||
    hit.text !== lines[hit.line - 1] ||
    start !== hit.start_byte ||
    hit.end_byte !== start + Buffer.byteLength(hit.text)
  )
    throw Error("Invalid evidence locator");
  return id + ":" + hit.line;
}

export function measure(corpus, mode) {
  const encode = mode === "lexical" ? undefined : potion.load();
  return corpus.cases.map((item) => {
    const begin = performance.now();
    const files = item.allowed.map((id) => {
      const source = corpus.sources[id];
      return {
        ...identity(id, source),
        sections: indexFile(source.text, encode),
      };
    });
    const built = performance.now();
    const cpu = cpuUsage();
    const results = files.length
      ? searchFiles(
          files,
          item.query,
          (file) => corpus.sources[file.id].text,
          false,
          mode,
        )
      : [];
    const ms = performance.now() - built;
    const used = cpuUsage(cpu);
    const rss = memoryUsage.rss();
    const found = new Set(results.map((hit) => verify(corpus, item, hit)));
    const recall = item.expected.length
      ? item.expected.filter((key) => found.has(key)).length /
        item.expected.length
      : null;
    return {
      case: item.id,
      status: !files.length
        ? "denied"
        : results.length
          ? "returned"
          : "no_match",
      expected: item.expected,
      verified: results.length,
      indexMs: built - begin,
      ms,
      cpuUs: used.user + used.system,
      rss,
      recall,
      results,
    };
  });
}

export function report(content, pin) {
  if (digest(content) !== pin) throw Error("Manifest digest mismatch");
  const corpus = JSON.parse(content);
  const ids = new Set();
  for (const item of corpus.cases) {
    const labels = new Set(
      item.allowed.flatMap((id) =>
        corpus.sources[id].text.split("\n").map((_, i) => id + ":" + (i + 1)),
      ),
    );
    if (ids.has(item.id) || item.expected.some((key) => !labels.has(key)))
      throw Error("Invalid case");
    ids.add(item.id);
  }
  const modes = ["lexical", "vector", "hybrid"];
  const runs = [];
  for (let round = 0; round < 6; round++) {
    for (let i = 0; i < modes.length; i++) {
      const mode = modes[(i + round) % modes.length];
      runs.push({ round, mode, rows: measure(corpus, mode) });
    }
  }
  return { manifest: pin, model: potion.id, runs };
}
