import { test } from "node:test";
import assert from "node:assert/strict";
import { syncBuiltinESMExports } from "node:module";
import fs, {
  existsSync,
  readdirSync,
  readFileSync,
  mkdtempSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { main } from "../cli-core.mjs";
import { query, catalog, sources } from "../cli-search.mjs";
import { commands } from "../cli.mjs";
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
  const code = await main([query, catalog, sources], argv, {
    interactive: Boolean(answers),
    print: (line) => output.push(line),
    error: (line) => errors.push(line),
    read: async () => {
      const answer = answers.shift();
      return typeof answer === "function" ? answer() : (answer ?? null);
    },
  });
  return { code, out: output.join("\n"), error: errors.join("\n") };
}

test("query help previews a local stdio connection without prompting", async () => {
  const { code, out, error } = await cli(["query", "--help"]);
  assert.equal(code, 0);
  assert.equal(error, "");
  assert.match(out, /stdio preview.*example/i);
  for (const line of [
    "Node: /usr/bin/node",
    "Arg 1: /srv/Raggard lab/nexus/stdio.mjs",
    "Arg 2: /srv/Orchid lab/agent catalog.json",
    "Node: C:\\Program Files\\nodejs\\node.exe",
    "Arg 1: C:\\Raggard lab\\nexus\\stdio.mjs",
    "Arg 2: C:\\Orchid lab\\agent catalog.json",
  ])
    assert.ok(out.split("\n").includes(line), line);
  assert.match(out, /context_query.*keyword.*pinned/i);
  assert.match(out, /missing client/i);
  assert.match(out, /handshake.*2025-06-18/i);
  assert.match(out, /catalog.*grant/i);
  assert.match(out, /repository.*\.keywords/i);
  assert.match(out, /model destination/i);
  assert.match(out, /remove.*registration/i);
});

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
    [
      "ab c",
      "--catalog",
      "missing.json",
      ...source,
      "--navigation",
      "definition",
    ],
    ["???", "--catalog", "missing.json", ...source, "--retrieval", "lexical"],
    ['"exact phrase"', "--catalog", "missing.json", "--repository"],
    [
      "RAGFlow",
      "--catalog",
      "missing.json",
      ...source,
      "--retrieval",
      "unknown",
    ],
    [
      "RAGFlow",
      "--catalog",
      "missing.json",
      ...source,
      "--navigation",
      "unknown",
    ],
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

test("catalog preview discloses reads, exclusions and counts, writing only after approval", async (t) => {
  const { dir, file } = fixture(t);
  const repo = repository(dir);
  repo.stage("skip.md", "Skip me.");
  const { commit } = repo.commit("// First release.");
  const args = [
    "catalog",
    "--repo",
    repo.root,
    "--include",
    ".",
    "--exclude",
    "skip.md",
    "--indexed",
  ];
  const preview = onboard(args.slice(1));
  const json = await cli([...args, "--json"], []);
  assert.deepEqual(JSON.parse(json.out), preview);
  const text = await cli(args);
  assert.match(text.out, /reads.*files/i);
  assert.match(text.out, /excluded 1/);
  assert.match(text.out, /built 1/);
  for (const value of [preview.sources[0].id, preview.sources[0].path, commit])
    assert.ok(text.out.includes(value));
  await cli(args, ["n"]);
  assert.deepEqual(readdirSync(dir), ["checkout"]);
  const guided = await cli(
    [],
    ["2", repo.root, ".", "", "skip.md", "", "y", "n", "", "y", file, "0"],
  );
  assert.equal(guided.error, "");
  assert.match(guided.out, /previous catalogs remain active/i);
  const saved = readFileSync(file);
  const old = openCatalog(file);
  assert.equal(old.sourceIds.length, 1);
  const next = join(dir, "next.json");
  repo.stage("more.md", "Next milestone.");
  const newer = repo.commit("// First release.");
  const publish = [
    ...args,
    "--commit",
    newer.commit,
    "--output",
    next,
    "--reuse",
    file,
  ];
  const refresh = await cli([...publish, "--json"], []);
  assert.deepEqual(JSON.parse(refresh.out).index, {
    built: 1,
    reused: 1,
    removed: 0,
  });
  assert.deepEqual(readFileSync(file), saved);
  const search = ["query", "milestone", "--repository", "--json", "--catalog"];
  assert.equal(
    JSON.parse((await cli([...search, file])).out).status,
    "insufficient_evidence",
  );
  assert.equal(
    JSON.parse((await cli([...search, next])).out).answer,
    "Next milestone.",
  );
  assert.deepEqual(
    old.query({ scope: "repository", query: "release" }).answer,
    "// First release.",
  );
  assert.equal((await cli(publish)).code, 6);
  assert.equal(openCatalog(next).sourceIds.length, 2);
});

test("interactive catalog save rejects a stale review and explicit saves honor old pins", async (t) => {
  const { dir, file } = fixture(t);
  const repo = repository(dir);
  const { commit } = repo.commit("// First.");
  const args = ["catalog", "--repo", repo.root, "--include", "src"];
  const changed = await cli(args, [
    "y",
    () => {
      repo.commit("// Second.");
      return file;
    },
  ]);
  assert.equal(changed.code, 6);
  assert.equal(existsSync(file), false);
  const pinned = await cli([...args, "--commit", commit, "--output", file]);
  assert.equal(pinned.code, 0);
  assert.ok(pinned.out.includes(commit));
  assert.match(pinned.out, /previous catalogs remain active/i);
  const scoped = await cli([], ["2", repo.root, "src", "", "", "n", ":cancel"]);
  assert.equal(scoped.error, "");
  assert.deepEqual(readdirSync(dir).sort(), ["checkout", "review.json"]);
});

test("catalog refusals leave existing grants and Git metadata intact", async (t) => {
  const { dir, file } = fixture(t);
  const repo = repository(dir);
  const { commit } = repo.commit("// Authorized.");
  const prefix = ["catalog", "--repo", repo.root, "--include", "."];
  const save = ["--commit", commit, "--output", file];
  for (const extra of [
    ["--output", file],
    ["--commit", commit, "--output", file + "/"],
    ["--commit", "HEAD", "--output", file],
    ["--semantic"],
    ["--reuse", file],
    ["--principal", "other"],
    ["--tenant", "other"],
    ["--include", "*"],
    ["--exclude", "private.txt"],
    ["--commit", commit, "--output", join(repo.root, ".git", "unauthorized")],
    ["--commit", commit, "--output", join(dir, "private", "invalid")],
    ["--commit", commit, "--output", "//private/share"],
  ]) {
    const result = await cli([...prefix, ...extra, "--json"]);
    assert.equal(result.code, 2);
    assert.equal(result.out, "");
    assert.doesNotMatch(result.error, /private\.txt|checkout\\|unauthorized/);
  }
  assert.equal((await cli(["catalog"])).code, 2);
  assert.equal(
    (await cli([...prefix, "--commit", "f".repeat(40), "--json"])).code,
    4,
  );
  assert.equal((await cli([], ["2", null])).error, "");
  const injection = await cli(
    [],
    ["2", repo.root, "--principal=other", "", "", "n", "0"],
  );
  assert.match(injection.error, /literal Git paths/);
  assert.equal(existsSync(join(repo.root, ".git", "unauthorized")), false);
  assert.equal(existsSync(file), false);
  writeFileSync(file + ".keywords", "existing");
  assert.equal((await cli([...prefix, ...save, "--indexed"])).code, 6);
  assert.equal(readFileSync(file + ".keywords", "utf8"), "existing");
  assert.equal(existsSync(file), false);
});

test("interrupted publication removes the companion file and temporary directory", async (t) => {
  const { dir, file } = fixture(t);
  const repo = repository(dir);
  const { commit } = repo.commit("// Eligible.");
  const link = fs.linkSync;
  const mock = t.mock.method(fs, "linkSync", (from, to) => {
    if (to === file) throw Error("interrupted");
    return link(from, to);
  });
  syncBuiltinESMExports();
  try {
    const failed = await cli([
      "catalog",
      "--repo",
      repo.root,
      "--include",
      ".",
      "--commit",
      commit,
      "--output",
      file,
      "--indexed",
      "--json",
    ]);
    assert.equal(failed.code, 4);
    assert.equal(failed.out, "");
    assert.equal(mock.mock.callCount(), 2);
    assert.deepEqual(readdirSync(dir), ["checkout"]);
  } finally {
    mock.mock.restore();
    syncBuiltinESMExports();
  }
});

test("guided semantic indexing supports optional reuse and reports model failure", async (t) => {
  const { dir, file } = fixture(t);
  const repo = repository(dir);
  const { commit } = repo.commit("// Milestone.");
  const loader = t.mock.method(potion, "load", () => {
    throw Error("Local model unavailable.");
  });
  const args = [
    "catalog",
    "--repo",
    repo.root,
    "--include",
    ".",
    "--indexed",
    "--semantic",
    "--commit",
    commit,
    "--output",
    file,
  ];
  assert.equal((await cli(args)).code, 4);
  assert.equal(existsSync(file), false);
  loader.mock.mockImplementation(() => encode);
  assert.equal((await cli(args)).code, 0);
  const guided = await cli(
    [],
    ["2", repo.root, ".", "", "", "y", "y", file, "n", "0"],
  );
  assert.match(guided.out, /reused 1/);
  assert.equal(guided.error, "");
  const result = await parity(
    file,
    { query: "Milestone", scope: "repository", mode: "hybrid" },
    ["--repository", "--retrieval", "hybrid"],
  );
  assert.equal(result.route, "hybrid");
});
test("catalog publication stops before writing when private staging fails", async (t) => {
  const { dir, file } = fixture(t);
  const repo = repository(dir);
  const { commit } = repo.commit("// Local only.");
  let staged;
  await assert.rejects(
    catalog.run(
      {
        values: {
          repo: repo.root,
          include: ["."],
          indexed: true,
          json: true,
          commit,
          output: file,
        },
      },
      {
        secure(path) {
          staged = readdirSync(path);
          throw Error("private access unavailable");
        },
      },
    ),
    { code: 4 },
  );
  assert.deepEqual(staged, []);
  assert.deepEqual(readdirSync(dir), ["checkout"]);
});

test("section preview explains coverage and refuses oversized Git units without leaking contents", async (t) => {
  const { dir, file } = fixture(t);
  const repo = repository(dir);
  const pin = repo.commit("x\n".repeat(1000) + "Topsecret.\n");
  const args = [
    "catalog",
    "--repo",
    repo.root,
    "--include",
    "src",
    "--indexed",
  ];
  const ordinary = await cli(args.slice(0, -1));
  assert.match(ordinary.error, /1,000 passages.*--indexed/);
  const preview = await cli(args);
  assert.match(preview.out, /4 sections indexed.*0 failed/);
  const machine = await cli([...args, "--json"]);
  assert.deepEqual(JSON.parse(machine.out), onboard(args.slice(1)));
  assert.deepEqual(JSON.parse(machine.out).index, {
    built: 1,
    reused: 0,
    removed: 0,
  });
  assert.equal((await cli(args, ["no"])).code, 0);
  assert.ok(!existsSync(file));
  const saved = await cli([...args, "--commit", pin.commit, "--output", file]);
  assert.match(saved.out, /4 sections indexed/);
  assert.match(
    (await cli([...args, "--reuse", file])).out,
    /reused 1[^]*Complete coverage.*0 sections indexed.*0 failed/,
  );
  repo.commit("x".repeat(100000));
  assert.match(
    (await cli(args)).out,
    /1 section indexed in newly built files, 0 failed/,
  );
  repo.commit("Topsecret" + "z".repeat(100000));
  const bad = await cli([...args, "--json"]);
  assert.notEqual(bad.code, 0);
  assert.equal(bad.out, "");
  assert.match(bad.error, /incomplete.*100,000 UTF-16 units.*--exclude/i);
  assert.doesNotMatch(bad.error, /Topsecret|sample file/);
});

test("oversized aggregate explains incomplete coverage with safe narrowing guidance", async (t) => {
  const { dir } = fixture(t);
  const repo = repository(dir);
  repo.stage("src/a.md", "a\n".repeat(50000));
  repo.stage("src/b.md", "b\n".repeat(50000));
  repo.commit("c\n".repeat(28001));
  const bad = await cli([
    "catalog",
    "--repo",
    repo.root,
    "--include",
    "src",
    "--indexed",
    "--json",
  ]);
  assert.equal(bad.out, "");
  assert.match(bad.error, /incomplete.*128,000.*--include/);
});

test("catalog help explains indexed section scope and aggregate budget", async () => {
  const result = await cli(["catalog", "--help"]);
  assert.equal(result.code, 0);
  assert.match(result.out, /128,000 passages/);
  assert.match(result.out, /--repository/);
});

test("sources inspects pinned, historical and live bytes without exposing content", async (t) => {
  const { dir, file } = fixture(t),
    repo = repository(dir);
  const pin = repo.commit("Confidential.");
  repo.edit("Modified.");
  const config = {
    principal: "privateuser",
    sources: { guide: pin, live: join(repo.root, pin.path) },
  };
  writeFileSync(file, JSON.stringify(config));
  const args = ["sources", "--catalog", file];
  const result = await cli([...args, "--json"]);
  assert.equal(result.code, 0, result.error);
  const git = {
    id: "guide",
    kind: "git",
    path: pin.path,
    pin: pin.commit,
    head: "matches",
    availability: "verified",
  };
  const live = {
    id: "live",
    kind: "live",
    availability: "verified",
    workingCopy: "differs_from_head_bytes",
  };
  assert.deepEqual(JSON.parse(result.out), {
    v: 1,
    operation: "inspect",
    access: "read_only",
    index: "none",
    files: [git, live],
  });
  repo.edit("Confidential.");
  const inspect = async () =>
    JSON.parse((await cli([...args, "--json"])).out).files;
  assert.equal((await inspect())[1].workingCopy, "matches_head_bytes");
  repo.commit("Next.");
  assert.deepEqual(await inspect(), [
    { ...git, head: "different" },
    { ...live, workingCopy: "unknown" },
  ]);
  const human = await cli(args);
  assert.match(human.out, /Different commit/);
  assert.match(human.out, /uncommitted/i);
  assert.doesNotMatch(
    human.out,
    /Confidential|privateuser|cli search|Modified/,
  );
  assert.match((await cli(["sources", "--help"])).out, /read.only/i);
  fs.renameSync(repo.root, join(dir, "gone"));
  assert.deepEqual(
    (await inspect()).map((x) => x.availability),
    ["unavailable", "unavailable"],
  );
});

test("sources refuses unsafe discovery and invalid requests with no output", async (t) => {
  const { dir, file } = fixture(t);
  writeFileSync(file, "secret");
  const alias = join(dir, "alias");
  fs.linkSync(file, alias);
  for (const path of [file, dir, alias, join(dir, "missing")]) {
    const r = await cli(["sources", "--catalog", path, "--json"]);
    assert.equal(r.code, 3);
    assert.equal(r.out, "");
    assert.match(r.error, /^REFUSED/);
  }
  for (const args of [
    [],
    ["--principal", "other"],
    ["--catalog", "a", "--catalog", "b"],
    ["extra"],
  ]) {
    const r = await cli(["sources", ...args, "--json"]);
    assert.equal(r.code, 2);
    assert.match(r.error, /^INVALID/);
    assert.equal(r.out, "");
  }
});

test("sources compares explicit Git selections without publishing or reading local edits", async (t) => {
  const { dir, file } = fixture(t),
    repo = repository(dir);
  for (const p of ["old.md", "gone.md", "same.md", "skip.txt"])
    repo.stage("src/" + p, p);
  const { commit } = repo.commit("New");
  const before = onboard([
    "--repo",
    repo.root,
    "--include",
    "src",
    "--commit",
    commit,
    "--output",
    file,
  ]);
  const previous = readFileSync(file);
  repo.git(["update-index", "--force-remove", "src/old.md", "src/gone.md"]);
  repo.stage("src/new.md", "old.md");
  const b = repo.commit("Old");
  repo.edit("New");
  const args = ["sources", "--catalog", file, "--json", "--include", "src"];
  const result = await cli([...args, "--exclude", "src/skip.txt"]);
  assert.equal(result.code, 0, result.error);
  const data = JSON.parse(result.out);
  assert.deepEqual(
    data.files.map((f) => [f.path, f.change]),
    [
      ["src/new.md", "added"],
      ["src/same.md", "unchanged"],
      [b.path, "changed"],
      ["src/gone.md", "removed"],
      ["src/old.md", "removed"],
      ["src/skip.txt", "removed"],
    ],
  );
  assert.equal(data.commit, b.commit);
  assert.equal(data.skipped.excluded, 1);
  assert.deepEqual(
    JSON.parse((await cli([...args, "--commit", commit])).out).files,
    before.sources.map((f) => ({ ...f, change: "unchanged" })),
  );
  assert.ok(
    JSON.parse((await cli([...args, "--exclude", "."])).out).files.every(
      (f) => f.change === "removed",
    ),
  );
  for (const more of [
    ["--exclude", "no"],
    ["--include", "*"],
    ["--include", "../bad"],
    ["--commit", "HEAD"],
    ["--withdraw-to", "other"],
  ]) {
    const r = await cli([...args, ...more]);
    assert.equal(r.code, 2);
    assert.equal(r.out, "");
  }
  assert.deepEqual(readFileSync(file), previous);
  assert.deepEqual(readdirSync(dir), ["checkout", "review.json"]);
});

test("sources limits withdrawal and comparison to supported grants", async (t) => {
  const { dir, file } = fixture(t),
    repo = repository(dir),
    entry = repo.commit("Hi");
  const args = ["sources", "--catalog", file, "--json"];
  for (const source of [
    entry,
    "local.txt",
    { ...entry, repository: repo.root },
  ]) {
    writeFileSync(
      file,
      JSON.stringify({
        principal: "local-reader",
        sources: { unknown: source },
      }),
    );
    for (const more of [
      ["--withdraw-to", join(dir, "old")],
      ["--include", "."],
    ]) {
      const r = await cli([...args, ...more]);
      assert.equal(r.code, 3);
      assert.match(r.error, /stop readers/i);
      assert.equal(r.out, "");
    }
  }
  for (const more of [
    ["--exclude", "a"],
    ["--commit", entry.commit],
    ["--confirm", "value"],
  ])
    assert.equal((await cli([...args, ...more])).code, 2);
});

test("sources withdraws a protected grant on exact confirmation only", async (t) => {
  const { protect } = await import("../cli-private.mjs");
  const { file, dir } = fixture(t);
  protect(dir);
  const repo = repository(dir);
  const pin = repo.commit("Orchid.");
  onboard([
    "--repo",
    repo.root,
    "--include",
    ".",
    "--indexed",
    "--commit",
    pin.commit,
    "--output",
    file,
  ]);
  const target = join(dir, "private retention");
  const args = ["sources", "--catalog", file, "--withdraw-to", target];
  assert.equal((await cli(args, [":cancel"])).code, 0);
  const preview = await cli([...args, "--json"]);
  assert.equal(preview.code, 0, preview.error);
  const { review } = JSON.parse(preview.out);
  assert.equal(existsSync(target), false);
  assert.equal((await cli([...args, "--confirm", "0".repeat(64)])).code, 6);
  const reader = openCatalog(file);
  const r = await cli([...args, "--confirm", review, "--json"]);
  assert.equal(r.code, 0, r.error);
  assert.deepEqual(JSON.parse(r.out), {
    v: 1,
    operation: "withdraw",
    status: "withdrawn",
    reusable: true,
  });
  assert.throws(() => reader.query({ query: "Orchid", scope: "repository" }), {
    status: 404,
  });
  assert.equal(existsSync(file), false);
});

test("sources refuses changed authority and incomplete or timed out comparisons", async (t) => {
  const { dir, file } = fixture(t),
    repo = repository(dir);
  const pin = repo.commit("Secret.");
  onboard([
    "--repo",
    repo.root,
    "--include",
    ".",
    "--commit",
    pin.commit,
    "--output",
    file,
  ]);
  const args = ["sources", "--catalog", file, "--json"];
  const original = readFileSync(file);
  assert.equal(
    (await cli([...args, "--include", ".", "--commit", "a".repeat(40)])).code,
    4,
  );
  const clock = t.mock.method(performance, "now", () => 20000);
  clock.mock.mockImplementationOnce(() => 0);
  assert.match((await cli([...args, "--include", "."])).error, /^TIMEOUT/);
  clock.mock.mockImplementationOnce(() => 0);
  assert.match((await cli(args)).error, /^TIMEOUT/);
  clock.mock.restore();
  const read = fs.readSync;
  t.mock.method(fs, "readSync", (...args) => {
    const n = read(...args);
    writeFileSync(file, original);
    return n;
  });
  const r = await cli(args);
  assert.equal(r.code, 3);
  assert.equal(r.out, "");
});

test("sources blocks redirected checkouts, allows retirement without a checkout and rejects unsafe paths", async (t) => {
  const { dir, file } = fixture(t),
    repo = repository(dir);
  const { protect } = await import("../cli-private.mjs");
  protect(dir);
  const pin = repo.commit("Orchid.");
  onboard([
    "--repo",
    repo.root,
    "--include",
    ".",
    "--commit",
    pin.commit,
    "--output",
    file,
  ]);
  const args = [
    "sources",
    "--catalog",
    file,
    "--withdraw-to",
    join(dir, "old"),
    "--json",
  ];
  const gone = join(dir, "gone");
  fs.renameSync(repo.root, gone);
  assert.equal((await cli(args)).code, 0);
  fs.symlinkSync(gone, repo.root, "junction");
  assert.equal((await cli(args)).code, 3);
  assert.equal((await cli(["sources", "--catalog", "//bad"])).code, 3);
  writeFileSync(
    file,
    JSON.stringify({ principal: "local-reader", sources: { bad: "//bad" } }),
  );
  assert.equal((await cli(["sources", "--catalog", file])).code, 3);
});
test("sources rejects a colliding ID across two separately valid scopes", async (t) => {
  const { dir, file } = fixture(t),
    repo = repository(dir);
  repo.stage("other/sample file.js", "Other");
  const pin = repo.commit("Hi");
  const { createHash } = await import("node:crypto");
  const crypto = (await import("node:crypto")).default;
  const mock = t.mock.method(crypto, "createHash", () =>
    createHashForSelection(),
  );
  function createHashForSelection() {
    const h = createHash("sha256");
    return { update: () => h };
  }
  syncBuiltinESMExports();
  t.after(() => {
    mock.mock.restore();
    syncBuiltinESMExports();
  });
  onboard([
    "--repo",
    repo.root,
    "--include",
    "src",
    "--commit",
    pin.commit,
    "--output",
    file,
  ]);
  const result = await cli([
    "sources",
    "--catalog",
    file,
    "--include",
    "other",
    "--json",
  ]);
  assert.equal(result.code, 3);
  assert.equal(result.out, "");
});

test("sources rejects a nonlocal repository before any filesystem resolution", async (t) => {
  const { file } = fixture(t);
  const unc =
    process.platform === "win32" ? "\\\\untrusted\\share\\repo" : "/bad:path";
  const real = fs.realpathSync.native;
  let attempted = 0;
  t.mock.method(fs.realpathSync, "native", (path) => {
    if (path === unc) {
      attempted++;
      throw Error("blocked");
    }
    return real(path);
  });
  writeFileSync(
    file,
    JSON.stringify({
      principal: "local-reader",
      sources: {
        guide: { repository: unc, commit: "1".repeat(40), path: "guide.md" },
      },
    }),
  );
  assert.equal(
    (await cli(["sources", "--catalog", file, "--include", "."])).code,
    3,
  );
  assert.equal(attempted, 0);
});

test("sources applies the text budget and only resolves proposed HEAD once", async (t) => {
  const { dir, file } = fixture(t),
    repo = repository(dir);
  const exact = "X".repeat(100000);
  const pin = repo.commit(exact);
  onboard([
    "--repo",
    repo.root,
    "--include",
    ".",
    "--commit",
    pin.commit,
    "--output",
    file,
    "--indexed",
  ]);
  const child = (await import("node:child_process")).default;
  const calls = t.mock.method(child, "execFileSync");
  const args = ["sources", "--catalog", file, "--json"];
  assert.equal((await cli([...args, "--include", "."])).code, 0);
  assert.equal(
    calls.mock.calls.filter((c) => c.arguments[2].input === "HEAD\n").length,
    1,
  );
  assert.equal(JSON.parse((await cli(args)).out).index, "ready");
  const huge = repo.commit(exact + "X");
  repo.edit("");
  writeFileSync(
    file,
    JSON.stringify({
      principal: "test",
      sources: { huge, live: join(repo.root, pin.path) },
    }),
  );
  assert.deepEqual(
    JSON.parse((await cli(args)).out).files.map((r) => r.availability),
    ["unavailable", "unavailable"],
  );
});

test("sources rejects malformed grants before reading any referenced content", async (t) => {
  const { file, dir } = fixture(t);
  writeFileSync(join(dir, "fixture"), "Secret.");
  writeFileSync(
    file,
    JSON.stringify({
      principal: "operator",
      sources: { ok: "fixture", bad: "//invalid" },
    }),
  );
  const reads = t.mock.method(fs, "readSync");
  assert.equal((await cli(["sources", "--catalog", file])).code, 3);
  assert.equal(reads.mock.callCount(), 1);
  assert.equal((await cli(["sources", "--catalog", "*"])).code, 2);
});
test("sources is available from the guided menu", async (t) => {
  assert.ok(commands.includes(sources));
  const { file } = fixture(t);
  writeFileSync(
    file,
    JSON.stringify({ principal: "test", sources: { guide: "missing" } }),
  );
  const result = await cli([], ["3", file, "0"]);
  assert.match(result.out, /Live file/);
  assert.equal(result.error, "");
});
