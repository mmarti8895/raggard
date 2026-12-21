import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { main } from "../cli-core.mjs";
import { query } from "../cli-search.mjs";
import { openCatalog } from "../agents/query.mjs";
import { onboard } from "../agents/onboarding.mjs";
import { potion, dimensions } from "../agents/potion.mjs";
import { repository } from "./repository.mjs";

const example = join(import.meta.dirname, "../example.json");

function fixture(t) {
  const dir = mkdtempSync(join(tmpdir(), "cli search "));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  return { dir, file: join(dir, "review.json") };
}

async function cli(argv, answers) {
  const output = [],
    errors = [];
  const code = await main([query], argv, {
    interactive: Boolean(answers),
    print: (line) => output.push(line),
    error: (line) => errors.push(line),
    read: async () => {
      assert.ok(answers.length, "unexpected prompt");
      return answers.shift();
    },
  });
  return { code, out: output.join("\n"), error: errors.join("\n") };
}

async function parity(path, request, flags) {
  const args = ["query", request.query, "--catalog", path, ...flags];
  const expected = openCatalog(path, { semantic: true }).query(request);
  assert.deepEqual(await cli([...args, "--json"], []), {
    code: 0,
    out: JSON.stringify(expected),
    error: "",
  });
  const human = await cli(args);
  assert.equal(human.code, 0);
  for (const value of [expected.status, expected.route, ...expected.warnings])
    assert.ok(human.out.includes(value), value);
  for (const row of expected.evidence) {
    for (const value of [
      row.source_id,
      "line " + row.line,
      row.source_sha256,
      row.text,
    ])
      assert.ok(human.out.includes(value), value);
    if (row.git) {
      assert.ok(human.out.includes(row.git.commit));
      assert.ok(human.out.includes(row.git.path));
    }
  }
  return expected;
}

test("explicit and guided search preserve the existing result and citations", async () => {
  assert.equal((await cli(["query", "--tenant", "unknown"])).code, 2);
  const request = { query: "RAGFlow", source_ids: ["requirements"] };
  const result = await parity(example, request, ["--source", "requirements"]);
  assert.deepEqual(
    result.evidence.map((row) => row.line),
    [286, 68, 94],
  );
  const guided = await cli(
    [],
    ["1", example, "RAGFlow", "n", "requirements", "", "", "0"],
  );
  assert.ok(guided.out.includes(result.evidence[0].text));
  assert.equal(guided.error, "");
});

function encode() {
  const v = new Float32Array(dimensions);
  v[0] = 1;
  return v;
}

test("explicit ranking only uses the two chosen files", async (t) => {
  t.mock.method(potion, "load", () => encode);
  const { dir, file } = fixture(t);
  const ids = ["guide", "code"];
  writeFileSync(
    file,
    JSON.stringify({
      principal: "reader",
      sources: { guide: "guide.md", code: "code.js", other: "other.md" },
    }),
  );
  writeFileSync(join(dir, "guide.md"), "Release notes.");
  writeFileSync(join(dir, "code.js"), "// Release tomorrow.");
  writeFileSync(join(dir, "other.md"), "Release secrets.");
  for (const retrieval of ["lexical", "vector", "hybrid"]) {
    const result = await parity(
      file,
      { query: "Release", source_ids: ids, retrieval },
      ["--source", ids[0], "--source", ids[1], "--retrieval", retrieval],
    );
    assert.equal(result.route, retrieval);
    assert.equal(result.evidence.length, 2);
    assert.doesNotMatch(result.answer, /secrets/);
  }
});

test("Git navigation and both repository modes match the indexed client", async (t) => {
  const { dir, file } = fixture(t);
  const repo = repository(dir);
  const { commit } = repo.commit(
    "function deadline() {}\ndeadline();\nconst f = deadline;",
  );
  const {
    sources: [{ id }],
  } = onboard([
    "--repo",
    repo.root,
    "--include",
    ".",
    "--indexed",
    "--commit",
    commit,
    "--output",
    file,
  ]);
  for (const navigation of ["definition", "call", "reference"]) {
    const result = await parity(
      file,
      { query: "deadline", source_ids: [id], navigation },
      ["--source", id, "--navigation", navigation],
    );
    assert.equal(result.evidence[0].git.role, navigation);
  }
  const request = { query: "deadline", scope: "repository" };
  await parity(file, request, ["--repository"]);
  const hybrid = await parity(file, { ...request, mode: "hybrid" }, [
    "--repository",
    "--retrieval",
    "hybrid",
  ]);
  assert.match(hybrid.warnings[0], /Used keyword search/);
  const guided = await cli(
    [],
    [
      "1",
      file,
      "deadline",
      "y",
      "hybrid",
      "1",
      file,
      "deadline",
      "n",
      id,
      "",
      "definition",
      "1",
      file,
      "deadline",
      "n",
      id,
      "",
      "lexical",
      "0",
    ],
  );
  assert.match(guided.out, /Used keyword search/);
  assert.match(guided.out, /code_navigation/);
  assert.equal(guided.error, "");
});

test("Python navigation uses the trusted platform command and restores the environment", async (t) => {
  const { dir, file } = fixture(t);
  const repo = repository(dir);
  repo.stage("script.py", "def deadline(): pass\n");
  const { commit } = repo.commit("// Skip this file.");
  const {
    sources: [{ id }],
  } = onboard([
    "--repo",
    repo.root,
    "--include",
    "script.py",
    "--commit",
    commit,
    "--output",
    file,
  ]);
  const original = Object.fromEntries(
    Object.entries(process.env).filter(
      ([name]) => name.toUpperCase() === "PYTHON",
    ),
  );
  t.after(() => {
    Reflect.deleteProperty(process.env, "PYTHON");
    Object.assign(process.env, original);
  });
  process.env.PYTHON = "missing-private-python";
  const result = await cli([
    "query",
    "deadline",
    "--catalog",
    file,
    "--source",
    id,
    "--navigation",
    "definition",
  ]);
  assert.match(result.out, /def deadline/);
  assert.equal(process.env.PYTHON, "missing-private-python");
  const child = (await import("node:child_process")).default;
  const exec = child.execFileSync;
  const parsers = [];
  t.mock.method(child, "execFileSync", (command, ...rest) => {
    if (command === "git") return exec(command, ...rest);
    parsers.push(command);
    return "[[1]]";
  });
  delete process.env.PYTHON;
  for (const platform of ["linux", "win32"]) {
    const { data } = await query.run({
      platform,
      positionals: ["deadline"],
      values: { catalog: file, source: [id], navigation: "definition" },
    });
    assert.match(data.answer, /def deadline/);
    assert.equal(process.env.PYTHON, undefined);
  }
  assert.deepEqual(parsers, ["python3", "python"]);
});

test("invalid selectors, missing arguments and excess IDs cannot open or widen a grant", async () => {
  const source = ["--source", "requirements"];
  const path = ["--catalog", example];
  const excess = Array.from({ length: 21 }, (_, i) => "--source=file" + i);
  for (const args of [
    [...path, ...source],
    ["RAGFlow", "extra", ...path, ...source],
    ["RAGFlow", ...source],
    ["RAGFlow", ...path],
    ["RAGFlow", ...path, ...source, "--repository"],
    ["RAGFlow", ...path, ...excess],
    ["RAGFlow", ...path, ...source, ...source],
    [
      "RAGFlow",
      ...path,
      ...source,
      "--retrieval",
      "hybrid",
      "--navigation",
      "definition",
    ],
    ["RAGFlow", ...path, "--repository", "--navigation", "call"],
    ["RAGFlow", ...path, "--repository", "--retrieval", "vector"],
    ["RAGFlow", ...path, "--repository"],
    ["RAGFlow", ...path, ...source, "--retrieval", "other"],
    ["RAGFlow", ...path, ...source, "--navigation", "definition"],
    ["x".repeat(501), ...path, ...source],
    [" ", "--catalog", "missing", ...source],
    ["RAGFlow", "--catalog", "//private/share", ...source],
  ]) {
    const result = await cli(["query", ...args, "--json"]);
    assert.equal(result.code, 2);
    assert.equal(result.out, "");
    assert.doesNotMatch(result.error, /RAGFlow|private|requirements/);
  }
  const guided = await cli(
    [],
    ["1", example, "--help", "n", "requirements", "", "", "0"],
  );
  assert.doesNotMatch(guided.out, /raggard query QUESTION/);
});

test("no match succeeds and human excerpts escape terminal controls", async (t) => {
  const { dir, file } = fixture(t);
  const ids = Array.from({ length: 20 }, (_, i) => "item" + i);
  writeFileSync(
    file,
    JSON.stringify({
      principal: "reader",
      sources: Object.fromEntries(ids.map((id) => [id, "note.txt"])),
    }),
  );
  writeFileSync(join(dir, "note.txt"), "Release \x1b[2Jnote.");
  const result = await parity(
    file,
    { query: "unmatched", source_ids: ids },
    ids.map((id) => "--source=" + id),
  );
  assert.equal(result.status, "insufficient_evidence");
  assert.deepEqual(result.evidence, []);
  const human = await cli([
    "query",
    "Release",
    "--catalog",
    file,
    "--source",
    ids[0],
  ]);
  assert.match(human.out, /Release \?\[2Jnote/);
  assert.doesNotMatch(human.out, /\x1b/);
});

test("semantic failures, missing sources and withdrawn grants release no content", async (t) => {
  const { dir, file } = fixture(t);
  const input = join(dir, "private.txt");
  const args = [
    "query",
    "Release",
    "--catalog",
    file,
    "--source",
    "private",
    "--json",
  ];
  async function fails(argv, code) {
    const result = await cli(argv);
    assert.equal(result.code, code);
    assert.equal(result.out, "");
    assert.doesNotMatch(
      result.error,
      /Release|private|review.json|hidden|secret/,
    );
  }
  await fails(args, 3);
  writeFileSync(
    file,
    JSON.stringify({
      principal: "reader",
      sources: { private: "private.txt" },
    }),
  );
  await fails(args, 3);
  writeFileSync(input, "Release hidden secrets.");
  await fails([...args, "--source", "hidden"], 3);
  const model = t.mock.method(potion, "load", () => {
    throw Error("secret path");
  });
  for (const mode of ["vector", "hybrid"])
    await fails([...args, "--retrieval", mode], 4);
  const hybrid = [...args, "--retrieval", "hybrid"];
  model.mock.mockImplementation(
    () => (text) =>
      text === "Release" ? new Float32Array(dimensions) : encode(),
  );
  await fails(hybrid, 4);
  model.mock.mockImplementation(() => {
    writeFileSync(file, "{}");
    return encode;
  });
  await fails(hybrid, 3);
});
