import test from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, readdirSync, rmSync } from "node:fs";
import { join } from "node:path";
import { tmpdir } from "node:os";
import { repository } from "./repository.mjs";
import { onboard, catalogPlan } from "../agents/onboarding.mjs";
import { openCatalog } from "../agents/query.mjs";

function fixture(t) {
  const dir = mkdtempSync(join(tmpdir(), "nexus onboarding-"));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const repo = repository(dir);
  return {
    ...repo,
    dir,
    out: join(dir, "grant.json"),
    args: ["--repo", repo.root, "--include", "src"],
  };
}

test("reviewed paths and IDs survive branch and checkout changes without overwriting grants", (t) => {
  const { args, out, stage, commit, edit, dir } = fixture(t);
  stage("src/é/read me.md", "approved");
  stage("src/other/read me.md", "approved");
  stage("src/private/key.txt", Buffer.from([0]));
  stage("src/private2/show.py", "print(1)");
  stage("src/cache.txt", "hidden");
  stage("src/.env/a.js", "hidden");
  stage("src/node_modules/a.js", "hidden");
  stage("src/secrets.txt", "hidden");
  stage("src/link.txt", "hidden", "120000");
  stage("src/data.png", "hidden");
  stage("src2/missing.py", "hidden");
  stage("tool.cjs", "module.exports = 1;");
  const pin = commit("// original\nfunction save() {}");
  args.push(
    "--include",
    "tool.cjs",
    "--exclude",
    "src/private",
    "--exclude",
    "src/cache.txt",
    "--principal",
    "team",
  );
  const preview = onboard(args);
  assert.deepEqual(preview, onboard(args));
  assert.equal(preview.commit, pin.commit);
  assert.equal(preview.principal, "team");
  assert.deepEqual(preview.skipped, {
    excluded: 2,
    ignored: 3,
    nonregular: 1,
    unsupported: 1,
  });
  assert.doesNotMatch(
    JSON.stringify(preview),
    /approved|hidden|original|checkout/,
  );
  assert.deepEqual(
    preview.sources.map((s) => s.path),
    [
      "src/other/read me.md",
      "src/private2/show.py",
      pin.path,
      "src/é/read me.md",
      "tool.cjs",
    ],
  );
  const ids = preview.sources.map((s) => s.id);
  assert.equal(new Set(ids).size, 5);
  commit("function changed() {}");
  edit("function dirty() {}");
  assert.deepEqual(
    onboard(args).sources.map((s) => s.id),
    ids,
  );
  args.push("--commit", pin.commit, "--output", out);
  assert.deepEqual(onboard(args), preview);
  const original = readFileSync(out, "utf8");
  assert.equal(JSON.parse(original).principal, "team");
  const catalog = openCatalog(out);
  assert.deepEqual(catalog.sourceIds, ids);
  const [hit] = catalog.query({
    query: "save",
    source_ids: [ids[2]],
    navigation: "definition",
  }).evidence;
  assert.equal(hit.line, 2);
  assert.equal(hit.git.commit, pin.commit);
  assert.equal(hit.text, "function save() {}");
  assert.throws(
    () => catalog.query({ query: "hidden", source_ids: ["missing"] }),
    /unavailable/,
  );
  assert.throws(() => onboard(args), /output/);
  assert.equal(readFileSync(out, "utf8"), original);
  assert.deepEqual(readdirSync(dir).sort(), ["checkout", "grant.json"]);
});

test("invalid options and unmatched scopes fail closed", (t) => {
  const { root, args, out, commit, dir } = fixture(t);
  const pin = commit("safe");
  for (const invalid of [
    [],
    ["--repo", root],
    ["--include", "src"],
    ["--unknown"],
    [...args, "--repo", root],
    [...args, "--principal", "!"],
    [...args, "--exclude", "../src"],
    [...args, "--include", "./x"],
    [...args, "--include", "*.js"],
    [...args, "--output", out],
    [...args, "--commit", pin.commit, "--output="],
  ]) {
    assert.throws(() => onboard(invalid), /--include/);
  }
  assert.throws(() => onboard([...args, "--commit", "HEAD"]), /Git/);
  assert.throws(() => onboard([...args, "--include", "typo"]), /match/);
  assert.throws(() => onboard([...args, "--exclude", "src/missing"]), /match/);
  assert.throws(() => onboard([...args, "--exclude", "src"]), /No eligible/);
  assert.deepEqual(readdirSync(dir), ["checkout"]);
});

test("invalid blobs cannot leave a partial catalog", (t) => {
  const { commit, dir, args, out, stage } = fixture(t);
  stage("src/a.js", "valid");
  for (const value of [
    "  ",
    Buffer.from([0]),
    "x".repeat(100001),
    "a\n".repeat(1001),
  ]) {
    const pin = commit(value);
    assert.throws(
      () => onboard([...args, "--output", out, "--commit", pin.commit]),
      /--exclude.*sample file/,
    );
    assert.deepEqual(readdirSync(dir), ["checkout"]);
  }
});

test("generated directory rules preserve build scripts and supported extensions", () => {
  const paths = [
    "src/build.js",
    "src/target.py",
    "vendor.txt",
    "coverage.py",
    "build/ignored.js",
    "src/dist/app.py",
    "src/unsupported.JS",
  ];
  const plan = catalogPlan(
    {
      repository: "repo",
      commit: "0".repeat(40),
      entries: paths.map((path) => ({ path, regular: true })),
    },
    { principal: "reader", include: ["."], exclude: [] },
  );
  assert.deepEqual(
    plan.sources.map((s) => s.path),
    paths.slice(0, 4),
  );
  assert.equal(plan.skipped.ignored, 2);
  assert.equal(plan.skipped.unsupported, 1);
});

test("network output is rejected before attempting Git discovery", () => {
  assert.throws(
    () =>
      onboard([
        "--repo",
        "missing-checkout",
        "--include",
        ".",
        "--commit",
        "0".repeat(40),
        "--output",
        "//example.invalid/grant.json",
      ]),
    /Use --repo/,
  );
});

test("no truncation, ambiguous IDs or scope expansion", () => {
  const files = Array.from({ length: 21 }, (_, i) => ({
    path: "src/" + i + ".txt",
    regular: true,
    size: 3,
  }));
  const plan = (entries, include = ["."]) =>
    catalogPlan(
      { repository: "repo", commit: "0".repeat(40), entries },
      { principal: "reader", include, exclude: [] },
    );
  assert.equal(plan(files.slice(0, 20)).sources.length, 20);
  assert.throws(() => plan(files), /21.*--include/);
  assert.throws(() => plan(files, ["src2"]), /scope|match/);
  assert.throws(() => plan(files, [files[0].path]), /outside scope/);
  assert.throws(() => plan([files[0], files[0]]), /collision/);
  assert.throws(
    () => plan([{ ...files[0], path: "é".repeat(8200) + ".md" }]),
    /16384/,
  );
});

test("command reports preview JSON and a safe error on failure", async (t) => {
  const { root, commit } = fixture(t);
  const pin = commit("private text");
  const { argv, exitCode } = process;
  t.after(() => {
    process.argv = argv;
    process.exitCode = exitCode;
  });
  const log = t.mock.method(console, "log", () => {});
  const error = t.mock.method(console, "error", () => {});
  process.argv = [...argv.slice(0, 2), "--repo", root, "--include", "."];
  const { main } = await import("../onboard.mjs");
  const output = JSON.parse(log.mock.calls[0].arguments[0]);
  assert.equal(output.commit, pin.commit);
  assert.equal(output.principal, "local-reader");
  main([...process.argv.slice(2), "--commit", "bad"]);
  assert.equal(process.exitCode, 1);
  assert.match(error.mock.calls[0].arguments[0], /Git/);
  assert.equal(error.mock.calls[0].arguments[0].includes(root), false);
  assert.doesNotMatch(
    error.mock.calls[0].arguments[0],
    /private text|nexus onboarding-/,
  );
});

test("indexed Git accepts the complete 999, 1000 and 1001 passage blobs", (t) => {
  const { args, stage, commit, out } = fixture(t);
  for (const n of [999, 1000, 1001]) {
    stage("src/" + n + ".md", "Résumé.\r\n".repeat(n - 1) + "Finalmarker.");
  }
  const pin = commit("short");
  const preview = onboard([
    ...args,
    "--indexed",
    "--commit",
    pin.commit,
    "--output",
    out,
  ]);
  const snapshot = JSON.parse(readFileSync(out + ".keywords", "utf8"));
  assert.equal(snapshot.version, 1);
  for (const n of [999, 1000, 1001]) {
    const { id } = preview.sources.find((s) => s.path === "src/" + n + ".md");
    const offsets = Object.keys(snapshot.records[id].counts).map(Number);
    assert.deepEqual(
      offsets,
      Array.from({ length: n }, (_, i) => i * "Résumé.\r\n".length),
    );
  }
});
