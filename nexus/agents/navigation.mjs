import childProcess from "node:child_process";
import { extname } from "node:path";
import { fileURLToPath } from "node:url";
import { limits } from "../engine.mjs";

export const roles = Object.freeze(["definition", "call", "reference"]);

function parseGroup(files, query, navigation, deadline) {
  const timeout = Math.ceil(deadline - performance.now());
  if (timeout <= 0) throw Error("Navigation deadline expired.");
  const python = files[0].extension === ".py";
  const command = python ? process.env.PYTHON || "python" : process.execPath;
  const args = python
    ? ["-I", "-S", "-B", "python_symbols.py"]
    : ["--max-old-space-size=96", "parse-javascript.mjs"];
  try {
    const input = JSON.stringify({
      query,
      navigation,
      files: files.map(({ text, extension }) => ({ text, extension })),
    });
    const output = childProcess.execFileSync(command, args, {
      cwd: fileURLToPath(new URL(".", import.meta.url)),
      env: { PATH: process.env.PATH, SystemRoot: process.env.SystemRoot },
      input,
      encoding: "utf8",
      timeout,
      windowsHide: true,
      maxBuffer: 16384,
      stdio: "pipe",
    });
    const matches = JSON.parse(output);
    if (!Array.isArray(matches) || matches.length !== files.length)
      throw Error("Missing parser result.");
    return matches.map((lines, i) => {
      if (!Array.isArray(lines) || lines.length > 4)
        throw Error("Invalid parser result.");
      let previous = 0;
      for (const line of lines) {
        if (
          !Number.isInteger(line) ||
          line <= previous ||
          !files[i].lines[line - 1]?.includes(query)
        )
          throw Error("Invalid source location.");
        previous = line;
      }
      return new Set(lines);
    });
  } catch {
    throw Error(
      "Cannot analyze all selected files. Check syntax, parser installation and time limits.",
    );
  }
}

export function navigate(docs, query, navigation, deadline) {
  const size = docs.reduce((sum, doc) => sum + doc.text.length, 0);
  if (size > limits.characters)
    throw Error("Reduce document text to 100,000 characters in total.");
  const files = docs.map(({ name, text, git }) => {
    const extension = extname(git?.path ?? "");
    if (![".js", ".mjs", ".cjs", ".py"].includes(extension))
      throw Error("Navigation requires pinned JavaScript or Python files.");
    if (/\r(?!\n)|[\u2028\u2029]/u.test(text))
      throw Error("Navigation requires LF or CRLF lines.");
    return { name, text, extension, lines: text.split("\n") };
  });
  const groups = Map.groupBy(files, (file) => file.extension === ".py");
  const hits = new Map();
  for (const group of groups.values()) {
    const lines = parseGroup(group, query, navigation, deadline);
    group.forEach((file, i) => hits.set(file.name, lines[i]));
  }
  const evidence = [];
  for (const { name, lines } of files) {
    const matches = hits.get(name);
    let start = 0;
    for (const [index, line] of lines.entries()) {
      if (matches.has(index + 1))
        evidence.push({
          name,
          text: line.replace(/\r$/, ""),
          start,
          selected: true,
          reason: "Syntactic " + navigation,
        });
      start += line.length + 1;
    }
  }
  const selected = evidence.slice(0, 3);
  return {
    symbol: query,
    answer: selected.map((row) => row.text).join("\n"),
    evidence: selected,
    warning:
      (evidence.length > 3 ? "Showing the first 3 matching lines. " : "") +
      "Syntax only. Identical names may belong to different scopes.",
  };
}
