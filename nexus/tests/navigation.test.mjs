import test from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { join } from "node:path";
import { tmpdir } from "node:os";
import { mkdtempSync, writeFileSync, rmSync } from "node:fs";
import { repository } from "./repository.mjs";
import { openCatalog } from "../agents/query.mjs";
import { navigate } from "../agents/navigation.mjs";
import childProcess from "node:child_process";

test("invalid parser responses cannot silently drop files or invent citations", (t) => {
  const docs = [
    { name: "js", text: "data\nfindItem()", git: { path: "file.js" } },
  ];
  const parse = t.mock.method(childProcess, "execFileSync");
  for (const value of [
    null,
    [],
    [null],
    [[2, 2]],
    [[1]],
    [[3]],
    [[0]],
    [[1.5]],
    [[1, 2, 3, 4, 5]],
  ]) {
    parse.mock.mockImplementation(() => JSON.stringify(value));
    assert.throws(
      () => navigate(docs, "findItem", "call", performance.now() + 4000),
      /Cannot analyze/,
    );
  }
});

test("expired budgets and missing runtimes fail without returning earlier matches", (t) => {
  const js = { name: "js", text: "findItem();", git: { path: "live.js" } };
  const py = { name: "py", text: "findItem()", git: { path: "live.py" } };
  assert.throws(() => navigate([js], "findItem", "call", -1), /deadline/);
  const env = process.env;
  t.after(() => {
    process.env = env;
  });
  process.env = { ...env, PYTHON: "nexus-missing-runtime-fixture" };
  assert.throws(
    () => navigate([js, py], "findItem", "call", performance.now() + 4000),
    {
      message:
        "Cannot analyze all selected files. Check syntax, parser installation and time limits.",
    },
  );
});

function fixture(t) {
  const dir = mkdtempSync(join(tmpdir(), "nexus-navigation-"));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const repo = repository(dir);
  const js =
    "// findItem()\r\nexport function findItem() {}\r\nconst fn = findItem;\r\nfindItem();\r\n";
  const py =
    "\ufeff# déjà vu\r\ndef findItem():\r\n    return findItem\r\nfindItem()\r\nfindItem()\r\nfindItem()";
  repo.stage("items.py", py);
  repo.stage("broken.py", "findItem()\nif : # private syntax");
  repo.stage("broken.js", "findItem( ; // private syntax");
  repo.stage("data.txt", "findItem()");
  repo.stage("large.js", " ".repeat(99999));
  repo.stage("eol.py", "findItem()\rpass");
  const pin = repo.commit(js);
  const entry = (path) => ({ ...pin, path });
  const path = join(dir, "catalog.json");
  writeFileSync(
    path,
    JSON.stringify({
      principal: "reader",
      sources: {
        js: pin,
        py: entry("items.py"),
        bad: entry("broken.py"),
        badJS: entry("broken.js"),
        txt: entry("data.txt"),
        big: entry("large.js"),
        eol: entry("eol.py"),
        live: "checkout/src/sample file.js",
      },
    }),
  );
  repo.edit("findItem(dirty);");
  return { query: openCatalog(path).query, js, py, pin };
}

const request = {
  query: "findItem",
  navigation: "definition",
  source_ids: ["py", "js"],
};

test("mixed syntax results cite original UTF-8 lines in requested file order", (t) => {
  const { query, js, py, pin } = fixture(t);
  for (const [navigation, lines] of [
    ["definition", [2, 2]],
    ["reference", [3, 3]],
  ]) {
    const result = query({ ...request, navigation });
    assert.equal(result.route, "code_navigation");
    assert.equal(result.status, "complete");
    assert.deepEqual(
      result.evidence.map((e) => e.source_id),
      ["py", "js"],
    );
    const expected = [py, js].map(
      (source, i) => source.split("\r\n")[lines[i] - 1],
    );
    assert.equal(result.answer, expected.join("\n"));
    for (const [i, cite] of result.evidence.entries()) {
      const raw = Buffer.from([py, js][i]);
      assert.deepEqual(cite.git, {
        commit: pin.commit,
        path: i === 0 ? "items.py" : pin.path,
        symbol: "findItem",
        role: navigation,
      });
      assert.equal(cite.line, lines[i]);
      assert.equal(
        cite.source_sha256,
        createHash("sha256").update(raw).digest("hex"),
      );
      assert.equal(
        raw.subarray(cite.start_byte, cite.end_byte).toString(),
        expected[i],
      );
      assert.deepEqual(result.claims[i], {
        text: expected[i],
        evidence_ids: [cite.id],
      });
    }
  }
  const calls = query({
    ...request,
    navigation: "call",
    source_ids: ["js", "py"],
  });
  assert.deepEqual(
    calls.evidence.map((e) => [e.source_id, e.line]),
    [
      ["js", 4],
      ["py", 4],
      ["py", 5],
    ],
  );
  assert.match(calls.warnings[0], /first 3/i);
  const miss = query({
    ...request,
    query: "fn",
    source_ids: ["js"],
    navigation: "call",
  });
  assert.equal(miss.status, "insufficient_evidence");
  assert.equal(miss.answer, "");
  assert.deepEqual(miss.evidence, []);
  assert.deepEqual(miss.claims, []);
  const old = query({ query: "`findItem`", source_ids: ["js"] });
  assert.equal(old.route, "lexical");
  assert.equal(old.evidence[0].line, 1);
  assert.equal(Object.hasOwn(old.evidence[0].git, "role"), false);
});

test("navigation fails closed on invalid selectors, unsupported files and parser errors", (t) => {
  const { query } = fixture(t);
  for (const bad of [
    ...["name.space", "multiple words", "`findItem`", "", "a".repeat(501)].map(
      (query) => ({ query }),
    ),
    ...["calls", null, 123, [], false].map((navigation) => ({ navigation })),
    { path: "items.py" },
    ...["live", "txt", "bad", "badJS", "big", "eol"].map((id) => ({
      source_ids: ["js", id],
    })),
  ]) {
    assert.throws(
      () => query({ ...request, ...bad }),
      (e) => {
        assert.equal(e.status, 422);
        assert.doesNotMatch(
          e.message,
          /private syntax|checkout|Traceback|findItem|Error:/,
        );
        return true;
      },
    );
  }
  assert.throws(() => query({ ...request, source_ids: ["unknown"] }), {
    status: 404,
  });
});
