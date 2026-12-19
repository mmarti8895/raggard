import test from "node:test";
import assert from "node:assert/strict";
import {
  mkdtempSync,
  readFileSync,
  writeFileSync,
  rmSync,
  readdirSync,
  existsSync,
} from "node:fs";
import childProcess from "node:child_process";
import { join } from "node:path";
import { tmpdir } from "node:os";
import { repository } from "./repository.mjs";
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
  ]) {
    snapshot.records[id].counts = counts;
    const bytes = JSON.stringify(snapshot);
    writeFileSync(out + ".keywords", bytes);
    writeFileSync(
      out,
      JSON.stringify({ ...grant, keywordIndex: digest(bytes) }),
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
