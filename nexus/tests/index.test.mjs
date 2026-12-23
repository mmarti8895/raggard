import fs from "node:fs";
import { syncBuiltinESMExports } from "node:module";
import test from "node:test";
import assert from "node:assert/strict";
import {
  mkdtempSync,
  readFileSync,
  writeFileSync,
  rmSync,
  readdirSync,
  renameSync,
  existsSync,
} from "node:fs";
import childProcess from "node:child_process";
import { join } from "node:path";
import { tmpdir } from "node:os";
import { repository } from "./repository.mjs";
import { potion } from "../agents/potion.mjs";
import { onboard, catalogPlan } from "../agents/onboarding.mjs";
import { openCatalog } from "../agents/query.mjs";
import { digest, encodeSnapshot, indexedLimits } from "../agents/keywords.mjs";

function fixture(t) {
  const dir = mkdtempSync(join(tmpdir(), "nexus index-"));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const repo = repository(dir);
  const out = join(dir, "grant.json");
  const args = ["--repo", repo.root, "--include", "src", "--indexed"];
  const write = (pin, output = out, ...extra) =>
    onboard([...args, ...extra, "--commit", pin.commit, "--output", output]);
  return { ...repo, dir, out, args, write };
}

const json = (path) => JSON.parse(readFileSync(path, "utf8"));

const repositoryRequest = { scope: "repository", query: "orchid" };

const hybrid = { query: "automobile", scope: "repository", mode: "hybrid" };

test("repeated excerpts leave room for conflicting support without a model", (t) => {
  const { out, commit, write, stage } = fixture(t);
  stage("src/a.md", "Orchid open.\nOrchid open.\nOrchid open.");
  const pin = commit("Orchid closed until Friday.");
  write(pin);
  const { query } = openCatalog(out);
  const result = query(repositoryRequest);
  assert.equal(result.answer, "Orchid open.\nOrchid closed until Friday.");
  assert.deepEqual(
    result.evidence.map((e) => e.git.path),
    ["src/a.md", pin.path],
  );
  assert.deepEqual(
    result.claims.map((e) => e.evidence_ids),
    [["e1"], ["e2"]],
  );
  assert.equal(
    query({ ...repositoryRequest, mode: "hybrid" }).answer,
    result.answer,
  );
  assert.equal(
    query({ ...repositoryRequest, query: "lilac" }).status,
    "insufficient_evidence",
  );
});

test("withdrawing the grant during a duplicate refill withholds the complete answer", (t) => {
  const { out, commit, write, stage } = fixture(t);
  stage("src/a.md", "Orchid open.\nOrchid open.\nOrchid open.");
  write(commit("Orchid closed until Friday."));
  const { query } = openCatalog(out);
  const run = childProcess.execFileSync;
  let reads = 0;
  t.mock.method(childProcess, "execFileSync", (cmd, args, opts) => {
    const value = run(cmd, args, opts);
    if (args.includes("blob") && ++reads === 2) rmSync(out);
    return value;
  });
  assert.throws(() => query(repositoryRequest), { status: 404 });
});

test("duplicate refill never opens more than three files", (t) => {
  const { out, commit, write, stage } = fixture(t);
  for (const id of ["a", "b", "c"]) stage("src/" + id + ".md", "Orchid open.");
  write(commit("Orchid closed until Friday."));
  const { query } = openCatalog(out);
  const spy = t.mock.method(childProcess, "execFileSync");
  assert.equal(query(repositoryRequest).answer, "Orchid open.");
  assert.equal(
    spy.mock.calls.filter((c) => c.arguments[1].includes("blob")).length,
    3,
  );
});
function installFake(t) {
  const load = t.mock.method(potion, "load", () => (text) => {
    const vector = new Float32Array(256);
    if (!text.startsWith("unrecognized"))
      vector[/car|automobile/i.test(text) ? 0 : 1] = 1;
    return vector;
  });
  return load;
}

test("hybrid returns pinned bytes without lexical overlap and respects withdrawal", (t) => {
  const { out, stage, commit, write, args } = fixture(t);
  const load = installFake(t);
  assert.throws(
    () => onboard([...args.slice(0, -1), "--semantic"]),
    /--indexed/,
  );
  stage("src/hidden.md", "automobile");
  const pin = commit("Résumé.\nCar repairs.\nunrecognized passage");
  write(pin, out, "--semantic", "--exclude", "src/hidden.md");
  const { query } = openCatalog(out);
  assert.equal(
    query({ ...repositoryRequest, query: "automobile" }).status,
    "insufficient_evidence",
  );
  assert.equal(load.mock.callCount(), 1);
  const result = query(hybrid);
  assert.equal(result.route, "hybrid");
  assert.equal(result.answer, "Car repairs.");
  assert.match(result.warnings[0], /unverified/);
  assert.match(result.evidence[0].reason, /cosine 1.0000.*RRF/);
  assert.equal(result.evidence[0].start_byte, Buffer.byteLength("Résumé.\n"));
  assert.equal(result.evidence[0].git.commit, pin.commit);
  assert.equal(query(hybrid).answer, result.answer);
  const unknown = query({ ...hybrid, query: "unrecognized" });
  assert.equal(unknown.route, "lexical");
  assert.match(unknown.warnings[0], /keyword search/);
  const missing = query({ ...hybrid, query: "passage" });
  assert.match(
    missing.evidence.find((hit) => hit.line === 3).reason,
    /cosine - rank -/,
  );
  assert.equal(load.mock.callCount(), 2);
  for (const request of [
    { ...hybrid, mode: "other" },
    { ...hybrid, navigation: "call" },
    { ...hybrid, source_ids: ["x"] },
    { query: "a", mode: "hybrid", source_ids: ["x"] },
  ]) {
    assert.throws(() => query(request), { status: 422 });
  }
  rmSync(out);
  assert.throws(() => query(hybrid), { status: 404 });
});

test("model failure or incompatible vectors falls back only on a valid keyword index", (t) => {
  const { out, commit, write } = fixture(t);
  const load = installFake(t);
  const pin = commit("Automobile.");
  const { sources } = write(pin, out, "--semantic");
  const grant = json(out);
  const file = out + ".keywords";
  const original = json(file);
  const id = sources[0].id;
  function fallback() {
    const result = openCatalog(out).query(hybrid);
    assert.equal(result.route, "lexical");
    assert.match(result.warnings[0], /keyword search/);
    assert.equal(result.answer, "Automobile.");
  }
  load.mock.mockImplementationOnce(() => {
    throw Error("missing");
  });
  fallback();
  for (const patch of [
    { model: "stale" },
    { vectors: {} },
    { vectors: { 0: null } },
    { vectors: { 0: "bad" } },
    { vectors: { 0: Buffer.alloc(1024, 255).toString("base64") } },
    { vectors: { 0: Buffer.alloc(1024, 1).toString("base64") } },
  ]) {
    const snapshot = structuredClone(original);
    Object.assign(snapshot.records[id], patch);
    const bytes = JSON.stringify(snapshot);
    writeFileSync(file, bytes);
    writeFileSync(
      out,
      JSON.stringify({ ...grant, keywordIndex: digest(bytes) }),
    );
    fallback();
  }
  writeFileSync(file, "{}");
  assert.throws(() => openCatalog(out).query(hybrid), { status: 404 });
});

test("reuse binds embeddings to model, grant selection, indexing mode and Git blob", (t) => {
  const { out, commit, write, stage } = fixture(t);
  const load = installFake(t);
  stage("src/b.md", "Car.");
  const pin = commit("Orchid.");
  write(pin);
  assert.match(openCatalog(out).query(hybrid).warnings[0], /keyword search/);
  assert.equal(load.mock.callCount(), 0);
  load.mock.mockImplementationOnce(() => {
    throw Error("missing");
  });
  assert.throws(() => write(pin, out + "1", "--semantic"), /missing/);
  assert.ok(!existsSync(out + "1"));
  const build = (pin, n, ...extra) =>
    write(pin, out + n, "--reuse", out + (n === 1 ? "" : n - 1), ...extra)
      .index;
  assert.equal(build(pin, 1, "--semantic").built, 2);
  assert.equal(build(pin, 2, "--semantic").reused, 2);
  const changed = commit("New text.");
  assert.deepEqual(build(changed, 3, "--semantic", "--exclude", "src/b.md"), {
    built: 1,
    reused: 0,
    removed: 1,
  });
  assert.equal(
    openCatalog(out + "3").query(hybrid).status,
    "insufficient_evidence",
  );
  assert.equal(build(changed, 4).built, 2);
  assert.ok(!readFileSync(out + "4.keywords", "utf8").includes("vectors"));
});

test("a catalog without any usable passage vectors reports lexical fallback", (t) => {
  const { out, write, commit } = fixture(t);
  installFake(t);
  write(commit("unrecognized automobile"), out, "--semantic");
  const result = openCatalog(out).query(hybrid);
  assert.equal(result.answer, "unrecognized automobile");
  assert.equal(result.route, "lexical");
  assert.match(result.warnings[0], /keyword search/);
});

test("repository results verify only winning blobs, preserve global order and cite pinned bytes", (t) => {
  const { out, stage, commit, write } = fixture(t);
  const text = "Résumé.\r\nOrchid blooms!\r\nOrchid again.";
  stage("src/a.md", text);
  stage("src/b.md", "Other.");
  stage("src/hidden.md", "orchid orchid orchid orchid");
  const pin = commit("Orchid orchid!");
  const { sources } = write(pin, out, "--exclude", "src/hidden.md");
  const { query } = openCatalog(out);
  commit("edited");
  const ordinary = query({
    query: "orchid",
    source_ids: sources.map((s) => s.id),
  });
  const spy = t.mock.method(childProcess, "execFileSync");
  const result = query(repositoryRequest);
  assert.deepEqual(result, ordinary);
  assert.equal(result.answer, "Orchid orchid!\nOrchid blooms!\nOrchid again.");
  assert.deepEqual(
    result.evidence.map((e) => e.line),
    [1, 2, 3],
  );
  assert.equal(result.evidence[1].start_byte, Buffer.byteLength("Résumé.\r\n"));
  assert.equal(result.evidence[1].source_sha256, digest(text));
  assert.equal(result.evidence[0].git.commit, pin.commit);
  const miss = query({ ...repositoryRequest, query: "absent" });
  assert.equal(miss.status, "insufficient_evidence");
  assert.equal(miss.answer, "");
  assert.deepEqual(miss.claims, []);
  assert.deepEqual(miss.evidence, []);
  assert.equal(
    spy.mock.calls.filter((c) => c.arguments[1].includes("blob")).length,
    2,
  );
});

test("repository scope is explicit and limited to indexed Git catalogs", (t) => {
  const { out, commit, write } = fixture(t);
  write(commit("Orchid."));
  const { query } = openCatalog(out);
  for (const request of [
    { query: "orchid" },
    { query: "orchid", scope: "all" },
    { scope: "repository" },
    { ...repositoryRequest, source_ids: [] },
    { ...repositoryRequest, source_ids: ["x"] },
    { ...repositoryRequest, navigation: "call" },
    { ...repositoryRequest, principal: "other" },
    { ...repositoryRequest, query: "the" },
    { ...repositoryRequest, query: '"exact"' },
    { ...repositoryRequest, query: "x".repeat(501) },
  ])
    assert.throws(() => query(request), { status: 422 });
  const config = json(out);
  delete config.keywordIndex;
  writeFileSync(out, JSON.stringify(config));
  assert.throws(() => openCatalog(out).query(repositoryRequest), {
    status: 422,
  });
});

test("missing, incomplete or mismatched snapshots cannot return a hit or a false miss", (t) => {
  const { out, stage, commit, write } = fixture(t);
  stage("src/b.md", "no match");
  const { sources } = write(commit("Orchid."));
  const grant = json(out);
  const file = out + ".keywords";
  const original = json(file);
  const id = sources[1].id;
  const bad = () =>
    assert.throws(() => openCatalog(out).query(repositoryRequest), {
      status: 404,
      message: "Source unavailable.",
    });
  rmSync(file);
  bad();
  for (const patch of [
    { sha256: "0".repeat(64) },
    { counts: { 5: [["orchid", 1]] } },
    { counts: { 0: [["orchid", 2]] } },
  ]) {
    const snapshot = structuredClone(original);
    Object.assign(snapshot.records[id], patch);
    const bytes = JSON.stringify(snapshot);
    writeFileSync(file, bytes);
    writeFileSync(
      out,
      JSON.stringify({ ...grant, keywordIndex: digest(bytes) }),
    );
    bad();
  }
  const bytes = JSON.stringify(original);
  writeFileSync(file, bytes);
  stage("src/b.md", "newly matching");
  const later = commit("Orchid.");
  for (const entry of Object.values(grant.sources)) entry.commit = later.commit;
  writeFileSync(out, JSON.stringify({ ...grant, keywordIndex: digest(bytes) }));
  bad();
  assert.throws(
    () => openCatalog(out).query({ ...repositoryRequest, query: "newly" }),
    { status: 404 },
  );
});

test("a mid-read withdrawal or deadline withholds all repository results", (t) => {
  const { out, commit, write } = fixture(t);
  write(commit("Orchid."));
  const { query } = openCatalog(out);
  let now = 0;
  t.mock.method(performance, "now", () => now);
  const run = childProcess.execFileSync;
  let revoke = false;
  t.mock.method(childProcess, "execFileSync", (cmd, args, opts) => {
    const value = run(cmd, args, opts);
    if (args.includes("blob")) {
      if (revoke) rmSync(out);
      else now += 4100;
    }
    return value;
  });
  assert.throws(() => query(repositoryRequest), { status: 404 });
  revoke = true;
  assert.throws(() => query(repositoryRequest), { status: 404 });
});

test("repository scope enforces combined materialization limits", (t) => {
  const { out, stage, commit, write } = fixture(t);
  const text = "Orchid " + "x".repeat(51000);
  stage("src/b.md", text);
  write(commit(text));
  assert.throws(() => openCatalog(out).query(repositoryRequest), {
    status: 422,
  });
});

test("malformed versioned counts fall back on read and cannot be reused", (t) => {
  const { out, commit, write, args } = fixture(t);
  const {
    sources: [{ id }],
  } = write(commit("Launch now."));
  const grant = json(out);
  const snapshot = json(out + ".keywords");
  for (const counts of [
    {},
    { 0: {} },
    { 0: [["launch", 0]] },
    { 0: [["launch"]] },
    { 0: [["bad word", 2]] },
    {
      0: [
        ["tea", 1],
        ["tea", 1],
      ],
    },
    { 0: [["tea", 100001]] },
    {
      0: [
        ["launch", 1],
        ["now", 1],
      ],
      "00": [["other", 1]],
    },
  ]) {
    snapshot.records[id].counts = counts;
    const bytes = JSON.stringify(snapshot);
    writeFileSync(out + ".keywords", bytes);
    writeFileSync(
      out,
      JSON.stringify({ ...grant, keywordIndex: digest(bytes) }),
    );
    assert.throws(
      () => openCatalog(out).query({ query: "launch", scope: "repository" }),
      { status: 404 },
    );
    assert.equal(
      openCatalog(out).query({ query: "launch", source_ids: [id] }).answer,
      "Launch now.",
    );
    assert.throws(() => onboard([...args, "--reuse", out]), /reuse/);
  }
  delete grant.sources[id];
  grant.sources.another = json(out).sources[id];
  writeFileSync(
    out,
    JSON.stringify({
      ...grant,
      keywordIndex: digest(readFileSync(out + ".keywords")),
    }),
  );
  assert.equal(
    openCatalog(out).query({ query: "launch", source_ids: ["another"] }).answer,
    "Launch now.",
  );
});

test("expiry after Git finishes prevents publishing even a reuse-only build", (t) => {
  const { out, commit, write, dir } = fixture(t);
  const pin = commit("timing");
  const previous = join(dir, "previous.json");
  write(pin, previous);
  const run = childProcess.execFileSync;
  let now = 0;
  let last = "blob";
  t.mock.method(performance, "now", () => now);
  t.mock.method(childProcess, "execFileSync", (cmd, args, opts) => {
    const result = run(cmd, args, opts);
    if (args.includes(last)) now += 61000;
    return result;
  });
  assert.throws(() => write(pin), /deadline/);
  last = "ls-tree";
  assert.throws(() => write(pin, out, "--reuse", previous), /deadline/);
  assert.equal(existsSync(out), false);
  assert.equal(existsSync(out + ".keywords"), false);
});

test("keyword search uses verified counts while evidence and authority come from live inputs", (t) => {
  const { stage, commit, out, write, dir } = fixture(t);
  stage("src/hidden.md", "Orchid private.");
  const pin = commit("Résumé.\r\nOrchid orchid moss!\r\nOther.");
  const preview = write(pin);
  const id = preview.sources.find((s) => s.path === pin.path).id;
  const body = { query: "orchid", source_ids: [id] };
  const plain = join(dir, "plain.json");
  const grant = json(out);
  writeFileSync(
    plain,
    JSON.stringify({ principal: grant.principal, sources: grant.sources }),
  );
  const expected = openCatalog(plain).query(body);
  const catalog = openCatalog(out);
  const spy = t.mock.method(String.prototype, "normalize");
  assert.deepEqual(catalog.query(body), expected);
  assert.deepEqual(
    spy.mock.calls.map((c) => String(c.this)),
    ["orchid"],
  );
  spy.mock.restore();
  assert.equal(expected.evidence[0].line, 2);
  assert.equal(expected.evidence.length, 1);
  const file = out + ".keywords";
  writeFileSync(file, "corrupt");
  assert.deepEqual(openCatalog(out).query(body), expected);
  rmSync(file);
  assert.deepEqual(openCatalog(out).query(body), expected);
  const current = commit("No orchids.\nDaffodil.");
  grant.sources[id].commit = current.commit;
  writeFileSync(out, JSON.stringify(grant));
  assert.throws(() => catalog.query(body), { status: 404 });
  assert.equal(
    openCatalog(out).query({ ...body, query: "Daffodil" }).answer,
    "Daffodil.",
  );
  rmSync(out);
  assert.throws(() => catalog.query(body), { status: 404 });
});

test("stale terms, missing Git objects and mid-read revocation never supply evidence", (t) => {
  const { commit, write, out } = fixture(t);
  const pin = commit("Before.");
  const {
    sources: [{ id }],
  } = write(pin);
  const grant = json(out);
  const body = { query: "after", source_ids: [id] };
  const change = (rev) => {
    grant.sources[id].commit = rev;
    writeFileSync(out, JSON.stringify(grant));
    return openCatalog(out);
  };
  const updated = commit("After.");
  const current = change(updated.commit);
  assert.equal(current.query(body).answer, "After.");
  assert.throws(() => change("0".repeat(40)).query(body), { status: 404 });
  const active = change(pin.commit);
  const run = childProcess.execFileSync;
  t.mock.method(childProcess, "execFileSync", (cmd, args, opts) => {
    const result = run(cmd, args, opts);
    if (args.includes("blob")) writeFileSync(out, "{}");
    return result;
  });
  assert.throws(() => active.query({ ...body, query: "before" }), {
    status: 404,
  });
});

test("only indexed Git catalogs get the larger grant budget", (t) => {
  const { out, commit, write, stage } = fixture(t);
  const text = "z".repeat(51000);
  stage("src/large.txt", text);
  const { sources } = write(commit(text));
  const ids = sources.map((s) => s.id);
  const { query } = openCatalog(out);
  assert.throws(() => query({ query: "z", source_ids: ids }), { status: 422 });
  const grant = json(out);
  for (const bad of [
    { ...grant, keywordIndex: "bad" },
    { ...grant, sources: { doc: "grant.json" } },
    { ...grant, extra: true },
    {
      ...grant,
      sources: Object.fromEntries(
        Array.from({ length: 129 }, (_, i) => [i, grant.sources[ids[0]]]),
      ),
    },
  ]) {
    writeFileSync(out, JSON.stringify(bad));
    assert.throws(() => openCatalog(out));
  }
  writeFileSync(
    out,
    " ".repeat(16385) +
      JSON.stringify({ principal: "me", sources: grant.sources }),
  );
  assert.throws(() => openCatalog(out));
  writeFileSync(out, " ".repeat(indexedLimits.catalogBytes + 1));
  assert.throws(() => openCatalog(out), /size/);
});

test("refresh reuses unchanged Git blobs and forgets deleted and excluded terms", (t) => {
  const { stage, git, commit, args, write, out, dir } = fixture(t);
  stage("src/stable.py", "Frozen frozen ice.\nSnow!");
  stage("src/gone.md", "obsolete");
  stage("src/revoked.txt", "sensitive");
  const first = commit("yesterday");
  const preview = onboard(args);
  assert.deepEqual(preview.index, { built: 4, reused: 0, removed: 0 });
  assert.deepEqual(write(first), preview);
  assert.doesNotMatch(JSON.stringify(preview), /frozen|yesterday|sensitive/i);
  git(["update-index", "--force-remove", "src/gone.md"]);
  stage("src/new.md", "tomorrow");
  const pin = commit("today");
  const file = join(dir, "new.json");
  const flags = ["--reuse", out, "--exclude", "src/revoked.txt"];
  const spy = t.mock.method(childProcess, "execFileSync");
  const next = write(pin, file, ...flags);
  const blobReads = () =>
    spy.mock.calls.filter(({ arguments: [, args] }) => args.includes("blob"))
      .length;
  assert.equal(blobReads(), 2);
  assert.deepEqual(next.index, { built: 2, reused: 1, removed: 2 });
  assert.equal(next.sources.length, 3);
  const ids = next.sources.map((s) => s.id);
  const data = json(file + ".keywords");
  assert.deepEqual(Object.keys(data.records), ids);
  assert.doesNotMatch(JSON.stringify(data), /obsolete|sensitive|yesterday/);
  assert.deepEqual(data.records[ids[2]].counts[0], [
    ["frozen", 2],
    ["ice", 1],
  ]);
  assert.equal(json(file).sources[ids[2]].commit, pin.commit);
  const repeat = join(dir, "repeat.json");
  assert.deepEqual(
    write(pin, repeat, "--reuse", file, "--exclude", "src/revoked.txt").index,
    { built: 0, reused: 3, removed: 0 },
  );
  assert.equal(blobReads(), 2);
  for (const suffix of ["", ".keywords"])
    assert.deepEqual(
      readFileSync(file + suffix),
      readFileSync(repeat + suffix),
    );
});

test("index encoding counts UTF-8 bytes", () => {
  assert.throws(
    () => encodeSnapshot({ text: "é".repeat(indexedLimits.indexBytes / 2) }),
    /16 MiB/,
  );
});

test("indexing requires explicit permission and bounded grants", (t) => {
  const { commit, args, out } = fixture(t);
  commit("launch");
  assert.throws(
    () => onboard([...args.slice(0, -1), "--reuse", out]),
    /--indexed/,
  );
  assert.throws(
    () => onboard([...args, "--reuse", "//server/share"]),
    /--indexed/,
  );
  const entries = Array.from({ length: 129 }, (_, i) => ({
    path: i + ".txt",
    regular: true,
  }));
  const plan = (entries) =>
    catalogPlan(
      { entries, repository: "repo", commit: "1".repeat(40) },
      { include: ["."], exclude: [], principal: "reader", indexed: true },
    );
  assert.equal(plan(entries.slice(1)).sources.length, 128);
  assert.throws(() => plan(entries), /128/);
  assert.throws(
    () => plan([{ path: "a".repeat(131072) + ".py", regular: true }]),
    /131072/,
  );
});

test("unusable previous snapshots cannot grant access or overwrite existing files", (t) => {
  const { commit, write, out, dir, args } = fixture(t);
  const other = fixture(t);
  const pin = commit("news");
  other.commit("news");
  const reuse = ["--reuse", out];
  assert.throws(() => onboard([...args, ...reuse]), /reuse/);
  write(pin);
  const original = readFileSync(out + ".keywords");
  assert.throws(() => write(pin), /output/);
  assert.deepEqual(readFileSync(out + ".keywords"), original);
  const blocked = join(dir, "blocked");
  writeFileSync(blocked, "keep");
  assert.throws(() => write(pin, blocked), /output/);
  assert.equal(readFileSync(blocked, "utf8"), "keep");
  assert.equal(existsSync(blocked + ".keywords"), false);
  assert.throws(
    () => onboard([...args, ...reuse, "--principal", "another"]),
    /reuse/,
  );
  assert.throws(() => onboard([...other.args, ...reuse]), /reuse/);
  writeFileSync(out + ".keywords", "{}");
  assert.throws(() => onboard([...args, ...reuse]), /reuse/);
  writeFileSync(
    out,
    JSON.stringify({ ...json(out), keywordIndex: digest("{}") }),
  );
  assert.throws(() => onboard([...args, ...reuse]), /reuse/);
  assert.deepEqual(readdirSync(dir).sort(), [
    "blocked",
    "checkout",
    "grant.json",
    "grant.json.keywords",
  ]);
});

test("section ranking verifies both sides, repeated offsets, late evidence and valid misses", (t) => {
  const { stage, write, commit, out, git } = fixture(t);
  const pre = "🏵 Résumé.\r\n".repeat(330);
  const text =
    pre +
    "Beforemarker.\r\n## Overview\r\n" +
    "Same.\r\n".repeat(668) +
    "Finalmarker.";
  stage("src/guide.md", text);
  const pin = commit("Other.");
  write(pin);
  const { query } = openCatalog(out);
  const blob = Buffer.from(
    git(["cat-file", "blob", pin.commit + ":src/guide.md"]),
  );
  for (const [term, line] of [
    ["Beforemarker", 331],
    ["Overview", 332],
    ["Finalmarker", 1001],
  ]) {
    const result = query({ scope: "repository", query: term });
    assert.equal(result.status, "complete");
    const [hit] = result.evidence;
    assert.equal(hit.line, line);
    assert.equal(hit.git.commit, pin.commit);
    assert.equal(hit.source_sha256, digest(text));
    assert.equal(hit.start_byte, blob.indexOf(hit.text));
    assert.equal(
      blob.subarray(hit.start_byte, hit.end_byte).toString(),
      hit.text,
    );
    assert.deepEqual(
      query({ scope: "repository", mode: "hybrid", query: term }).evidence,
      result.evidence,
    );
  }
  const miss = query({ scope: "repository", query: "absentkeyword" });
  assert.equal(miss.status, "insufficient_evidence");
  assert.deepEqual(miss.evidence, []);
  assert.deepEqual(miss.claims, []);
});
test("section ranking keeps global ties and refills duplicate passages beyond three sections", (t) => {
  const { stage, write, commit, out } = fixture(t);
  stage("src/a.md", "## Orchid pink.\n".repeat(998) + "## Orchid gold.\n");
  write(commit("## Orchid blue.\n## Orchid red."));
  const hits = openCatalog(out).query(repositoryRequest).evidence;
  assert.deepEqual(
    hits.map((e) => e.text),
    ["## Orchid pink.", "## Orchid gold.", "## Orchid blue."],
  );
});

test("combined offset ceiling applies to preview, publish, reuse and supplied indexes", (t) => {
  const { dir, stage, write, commit, out, args } = fixture(t);
  stage("src/a.md", "a\n".repeat(50000));
  stage("src/b.md", "a\n".repeat(50000));
  const allowed = commit("a\n".repeat(27999) + "Finalmarker.");
  const preview = onboard(args);
  assert.deepEqual(write(allowed), preview);
  assert.equal(
    openCatalog(out).query({ scope: "repository", query: "Finalmarker" })
      .evidence[0].line,
    28000,
  );
  const extra = commit("a\n".repeat(28000) + "Finalmarker.");
  const next = join(dir, "next.json");
  assert.throws(() => onboard(args), /128,000/);
  assert.throws(() => write(extra, next, "--reuse", out), /128,000/);
  assert.ok(!existsSync(next) && !existsSync(next + ".keywords"));
  const grant = json(out);
  const snapshot = json(out + ".keywords");
  Object.values(snapshot.records).find(
    (r) => r.path === allowed.path,
  ).counts[70000] = [];
  const bytes = encodeSnapshot(snapshot);
  writeFileSync(out + ".keywords", bytes);
  writeFileSync(out, JSON.stringify({ ...grant, keywordIndex: digest(bytes) }));
  assert.throws(() => openCatalog(out).query(repositoryRequest), {
    status: 404,
  });
});

test("stop opening blobs at the first aggregate overrun", (t) => {
  const { args, stage, commit } = fixture(t);
  stage("src/a.md", "a\n".repeat(50000));
  stage("src/b.md", "b\n".repeat(50000));
  stage("src/c.md", "c\n".repeat(28001));
  commit("Must not load.");
  let opened = 0;
  const run = childProcess.execFileSync;
  t.mock.method(childProcess, "execFileSync", (cmd, argv, opts) => {
    if (argv.includes("blob")) opened++;
    return run(cmd, argv, opts);
  });
  assert.throws(() => onboard(args), /128,000/);
  assert.equal(opened, 3);
});

test("section cancellation stops between groups and a fresh retry preserves the snapshot", (t) => {
  const { dir, args, out, commit, write } = fixture(t);
  const pin = commit("orchid.\n".repeat(1000) + "Finalmarker.");
  const controller = new AbortController();
  const signal = controller.signal;
  let checkpoints = 0;
  const check = signal.throwIfAborted.bind(signal);
  t.mock.method(signal, "throwIfAborted", () => {
    if (++checkpoints === 2) controller.abort();
    check();
  });
  assert.throws(
    () =>
      onboard([...args, "--commit", pin.commit, "--output", out], { signal }),
    { name: "AbortError" },
  );
  assert.ok(!existsSync(out) && !existsSync(out + ".keywords"));
  write(pin);
  const clean = join(dir, "second.json");
  write(pin, clean);
  assert.deepEqual(
    readFileSync(clean + ".keywords"),
    readFileSync(out + ".keywords"),
  );
  assert.equal(
    openCatalog(out).query({ query: "Finalmarker", scope: "repository" })
      .evidence[0].line,
    1001,
  );
});
test("long refresh preserves clean equivalence and never restores a withdrawn grant", (t) => {
  const { stage, write, commit, git, dir, out } = fixture(t);
  stage("src/keep.md", "Same.\n".repeat(1001));
  stage("src/removed.md", "gone");
  stage("src/excluded.md", "ignored");
  write(commit("old."));
  const old = openCatalog(out);
  const revoked = join(dir, "withdrawn.json");

  renameSync(out, revoked);
  renameSync(out + ".keywords", revoked + ".keywords");
  git(["update-index", "--force-remove", "src/removed.md"]);
  const next = commit("new.\n".repeat(1000) + "Orchid.");
  const fresh = join(dir, "fresh.json");
  const clean = join(dir, "clean.json");
  const exclude = ["--exclude", "src/excluded.md"];
  const preview = write(next, fresh, ...exclude, "--reuse", revoked);
  assert.deepEqual(preview.index, { built: 1, reused: 1, removed: 2 });
  write(next, clean, ...exclude);
  assert.deepEqual(
    readFileSync(clean + ".keywords"),
    readFileSync(fresh + ".keywords"),
  );
  assert.throws(() => old.query(repositoryRequest), { status: 404 });
  assert.equal(
    openCatalog(fresh).query(repositoryRequest).evidence[0].line,
    1001,
  );
});

test("sources validates the full lexical snapshot and keeps independent ID reads", async (t) => {
  const { out, stage, commit, write } = fixture(t);
  stage("src/other.md", "Topsecret.");
  write(commit("orchid.\n".repeat(1000) + "Tail."));
  const { manage } = await import("../cli-sources.mjs");
  const check = async () => (await manage({ catalog: out })).data.index;
  assert.equal(await check(), "ready");
  const grant = json(out),
    snapshot = json(out + ".keywords"),
    id = Object.keys(snapshot.records)[0];
  for (const [mutate, expected] of [
    [(r) => (r[id].counts[99999] = []), "invalid"],
    [(r) => (r[id].counts[0] = [["wrong", 1]]), "invalid"],
    [(r) => delete r[id], "invalid"],
    [(r) => (r.extra = r[id]), "invalid"],
    [(r) => (r[id].sha256 = "0".repeat(64)), "invalid"],
    [(r) => (r[id].objectId = "0".repeat(40)), "invalid"],
    [(r) => (r[id].vectors = []), "unchecked"],
  ]) {
    const draft = structuredClone(snapshot);
    mutate(draft.records);
    const bytes = encodeSnapshot(draft);
    writeFileSync(out + ".keywords", bytes);
    writeFileSync(
      out,
      JSON.stringify({ ...grant, keywordIndex: digest(bytes) }),
    );
    assert.equal(await check(), expected);
  }
  await assert.rejects(manage({ catalog: out, include: ["src"] }), { code: 3 });
  await assert.rejects(manage({ catalog: out, "withdraw-to": "other" }), {
    code: 3,
  });
  writeFileSync(out, JSON.stringify(grant));
  renameSync(out + ".keywords", out + ".gone");
  assert.equal(await check(), "invalid");
  assert.equal(
    openCatalog(out).query({ query: "Topsecret", source_ids: [id] }).status,
    "complete",
  );
});
test("publisher leaves a competing companion untouched when the grant link fails", (t) => {
  const { out, commit, write } = fixture(t);
  const link = fs.linkSync;
  const mock = t.mock.method(fs, "linkSync", (from, to) => {
    if (to !== out) return link(from, to);
    renameSync(out + ".keywords", out + ".aside");
    writeFileSync(out + ".keywords", "other writer");
    throw Error("conflict");
  });
  syncBuiltinESMExports();
  t.after(() => {
    mock.mock.restore();
    syncBuiltinESMExports();
  });
  assert.throws(() => write(commit("Orchid.")), /Could not create/);
  assert.equal(existsSync(out), false);
  assert.equal(readFileSync(out + ".keywords", "utf8"), "other writer");
});
test("sources refuses readiness if the companion changes during verification", async (t) => {
  const { out, commit, write } = fixture(t);
  write(commit("Orchid."));
  const { manage } = await import("../cli-sources.mjs");
  const key = out + ".keywords";
  const read = fs.readSync;
  t.mock.method(fs, "readSync", (...args) => {
    const n = read(...args);
    if (args[1].toString().includes('"records"')) {
      renameSync(key, key + ".old");
      writeFileSync(key, args[1]);
    }
    return n;
  });
  assert.equal((await manage({ catalog: out })).data.index, "invalid");
});

test("sources refuses a rehashed index beyond the character limit", async (t) => {
  const { out, commit, write, git } = fixture(t);
  const text = "Orchid.".padEnd(100000);
  write(commit(text));
  const grant = json(out),
    snap = json(out + ".keywords");
  const [id] = Object.keys(grant.sources);
  const pin = commit(text + " ");
  grant.sources[id].commit = pin.commit;
  snap.records[id].sha256 = digest(text + " ");
  snap.records[id].objectId = git(["rev-parse", pin.commit + ":" + pin.path]);
  const bytes = encodeSnapshot(snap);
  writeFileSync(out + ".keywords", bytes);
  writeFileSync(out, JSON.stringify({ ...grant, keywordIndex: digest(bytes) }));
  const { manage } = await import("../cli-sources.mjs");
  assert.equal((await manage({ catalog: out })).data.index, "invalid");
});

test("in-flight repository hits and misses refuse withdrawal at the final authority read", (t) => {
  const { out, write, commit } = fixture(t);
  const pin = commit("Orchid.");
  const open = fs.openSync;
  for (const query of ["Orchid", "Absent"]) {
    const path = out + query;
    write(pin, path);
    const reader = openCatalog(path);
    let reads = 0;
    const mock = t.mock.method(fs, "openSync", (target, ...args) => {
      if (target === path && ++reads === 2) renameSync(path, path + ".retired");
      return open(target, ...args);
    });
    syncBuiltinESMExports();
    try {
      assert.throws(() => reader.query({ query, scope: "repository" }), {
        status: 404,
      });
      assert.equal(reads, 2);
      assert.equal(reader.current(), false);
    } finally {
      mock.mock.restore();
      syncBuiltinESMExports();
    }
  }
});
