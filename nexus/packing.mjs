import { limits } from "./engine.mjs";

function compact({ text, format }) {
  if (format === "json") {
    try {
      // Validate syntax only. Re-encoding parsed values loses duplicate keys and numeric precision.
      JSON.parse(text);
      return text.replace(/"(?:[^"\\]|\\.)*"|[ \t\r\n]+/g, (part) =>
        part.startsWith('"') ? part : "",
      );
    } catch {
      return text;
    }
  }
  if (format === "prose" && !/["'`|“”‘’]/u.test(text))
    return text.replace(/(?<=\S)[ \t]+(?=\S)/gu, " ");
  return text;
}

function measure(serialized, counter) {
  const tokens = counter(serialized);
  if (!Number.isSafeInteger(tokens) || tokens < 0)
    throw Error("Invalid token count.");
  return tokens;
}

// Only pass current, policy-approved excerpts. Never resolve a masked span against raw bytes here.
export function packEvidence(spans, countTokens) {
  if (spans.length > limits.sentences) throw Error("Too many passages.");
  const sources = {};
  const refs = new Map();
  const ids = new Set();
  let size = 0;
  let contentCharacters = 0;
  const evidence = spans.map(
    ({
      id,
      source_id,
      source_sha256,
      git,
      line,
      start_byte,
      end_byte,
      text,
    }) => {
      if (ids.has(id)) throw Error("Duplicate citation.");
      ids.add(id);
      size += text.length;
      if (size > limits.characters) throw Error("Evidence too large.");
      contentCharacters += [...text.replace(/\p{White_Space}/gu, "")].length;
      const identity = { source_id, source_sha256 };
      if (git) Object.assign(identity, { path: git.path, commit: git.commit });
      const key = JSON.stringify(identity);
      if (!refs.has(key)) {
        if (refs.size >= limits.documents) throw Error("Too many sources.");
        const ref = "s" + (refs.size + 1);
        refs.set(key, ref);
        sources[ref] = identity;
      }
      return { id, source: refs.get(key), line, start_byte, end_byte, text };
    },
  );
  const original = JSON.stringify({ sources, evidence });
  const originalTokens = countTokens ? measure(original, countTokens) : null;
  for (const [index, span] of spans.entries())
    evidence[index].text = compact(span);
  const serialized = JSON.stringify({ sources, evidence });
  const tokens = countTokens ? measure(serialized, countTokens) : null;
  if (tokens > originalTokens)
    return {
      serialized: original,
      tokens: originalTokens,
      originalTokens,
      contentCharacters,
    };
  return { serialized, tokens, originalTokens, contentCharacters };
}
