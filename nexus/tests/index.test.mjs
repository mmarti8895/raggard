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
