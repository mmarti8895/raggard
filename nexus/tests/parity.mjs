import assert from "node:assert/strict";
import { spawn, execFileSync } from "node:child_process";
import { createHash, randomBytes } from "node:crypto";
import { once } from "node:events";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { createInterface } from "node:readline";
import { repository } from "./repository.mjs";

const dir = mkdtempSync(join(tmpdir(), "nexus-parity-"));
function onboard(...args) {
  return JSON.parse(
    execFileSync(process.execPath, ["onboard.mjs", ...args], {
      timeout: 20000,
      encoding: "utf8",
    }),
  );
}

async function verify(path, inputs, onReady) {
  const token = randomBytes(32).toString("hex");
  const env = { ...process.env, NEXUS_EVAL_TOKEN: token };
  const server = spawn(process.execPath, ["http.mjs", path, "0"], {
    env,
    stdio: ["ignore", "pipe", "inherit"],
    timeout: 30000,
  });
  const exited = once(server, "exit");
  const lines = createInterface({ input: server.stdout });
  try {
    const [url] = await once(lines, "line", {
      signal: AbortSignal.timeout(8000),
    });
    assert.match(url, /^http:\/\/127\.0\.0\.1:\d+\/eval\/v1\/query$/);
    onReady?.();
    await compare({ path, token, env, url, ...inputs });
  } finally {
    lines.close();
    server.kill();
    await exited;
  }
}

try {
  const path = join(dir, "sources.json");
  const repo = repository(dir);
  const original =
    "// Résumé\r\nexport function selectFiles() { return 1; }\r\n";
  const programs = {
    js: {
      path: "src/navigate.mjs",
      text: "// café: loadItem()\r\nfunction loadItem() {}\r\nloadItem();\r\nconst value = loadItem;",
    },
    py: {
      path: "src/navigate.py",
      text: "# café: loadItem()\r\ndef loadItem(): pass\r\nloadItem()\r\nvalue = loadItem",
    },
  };
  for (const file of Object.values(programs)) repo.stage(file.path, file.text);
  repo.stage("bad.py", "loadItem()\nif : # private detail");
  const pin = repo.commit(original);
  const scope = ["--repo", repo.root, "--include", "src"];
  const full = onboard(...scope);
  const excluded = full.sources.find((s) => s.path === pin.path);
  scope.push("--exclude", pin.path);
  const preview = onboard(...scope);
  assert.equal(preview.commit, pin.commit);
  assert.deepEqual(
    preview.sources.map((s) => s.path),
    [programs.js.path, programs.py.path],
  );
  const text = [
    "Résumé.",
    "Launch on Friday.",
    "Source and IDs.",
    "old_source_ids = 1",
    "const source_ids = selectFiles();",
    "forEach(item)",
    "for (const item of items) {}",
  ].join("\r\n");
  writeFileSync(join(dir, "plan.md"), text);
  writeFileSync(
    path,
    JSON.stringify({
      principal: "reader",
      sources: {
        plan: "plan.md",
        code: pin,
        missing: { ...pin, commit: "0".repeat(40) },
        js: { ...pin, path: programs.js.path },
        py: { ...pin, path: programs.py.path },
        bad: { ...pin, path: "bad.py" },
      },
    }),
  );
  function advance() {
    for (const file of Object.values(programs)) repo.stage(file.path, "");
    const next = repo.commit("export function selectFiles() { return 2; }");
    repo.edit("export function selectFiles() { return 3; }");
    assert.notEqual(pin.commit, next.commit);
    assert.equal(repo.git(["rev-parse", "HEAD"]), next.commit);
  }
  const cases = [
    { query: "launch", line: 2 },
    { query: "penguin", line: null },
    { query: "launch", source_ids: ["hidden"], status: 404 },
    { query: "launch", source_ids: ["plan", "missing"], status: 404 },
    { query: "launch", source_ids: [], status: 422 },
    { query: "source_ids", line: 5 },
    { query: "missing_ids", line: null },
    { query: "`for`", line: 7 },
    { query: '"on Friday"', line: 2 },
    { query: '"on friday"', line: null },
    { query: "`selectFiles`", source_ids: ["code"], line: 2 },
    { query: '"return 1"', source_ids: ["code"], line: 2 },
    { query: '"return 2"', source_ids: ["code"], line: null },
    { query: '"return 3"', source_ids: ["code"], line: null },
    { query: "`selectFiles`", line: 5 },
    ...Object.keys(programs).flatMap((id) => [
      {
        query: "loadItem",
        source_ids: [id],
        navigation: "definition",
        line: 2,
      },
      { query: "loadItem", source_ids: [id], navigation: "call", line: 3 },
      { query: "loadItem", source_ids: [id], navigation: "reference", line: 4 },
      { query: "value", source_ids: [id], navigation: "call", line: null },
    ]),
    {
      query: "loadItem",
      source_ids: ["js", "bad"],
      navigation: "call",
      status: 422,
    },
    {
      query: "loadItem",
      source_ids: ["plan"],
      navigation: "call",
      status: 422,
    },
  ];
  await verify(
    path,
    {
      cases,
      programs,
      text,
      original,
      pin,
      ids: ["plan", "code", "missing", "js", "py", "bad"],
    },
    advance,
  );

  const generated = join(dir, "generated.json");
  assert.deepEqual(
    onboard(...scope, "--commit", preview.commit, "--output", generated),
    preview,
  );
  const ids = preview.sources.map((s) => s.id);
  await verify(generated, {
    pin,
    ids,
    programs: { [ids[0]]: programs.js, [ids[1]]: programs.py },
    cases: [
      {
        query: "loadItem",
        source_ids: [ids[0]],
        navigation: "definition",
        line: 2,
      },
      { query: "loadItem", source_ids: [ids[1]], navigation: "call", line: 3 },
      { query: "selectFiles", source_ids: [excluded.id], status: 404 },
      { query: "loadItem", source_ids: [ids[0], excluded.id], status: 404 },
    ],
  });

  const indexed = join(dir, "indexed.json");
  const files = new Map();
  for (let i = 0; i < 21; i++) {
    const file = "docs/guide-" + String(i).padStart(2, "0") + ".md";
    const body = "Résumé.\r\n" + (i === 20 ? "Orchid blooms." : "Other guide.");
    repo.stage(file, body);
    files.set(file, { path: file, text: body });
  }
  const latest = repo.commit("Different version.");
  const selection = onboard(
    "--indexed",
    "--repo",
    repo.root,
    "--include",
    "docs",
    "--commit",
    latest.commit,
    "--output",
    indexed,
  );
  const all = selection.sources.map((s) => s.id);
  assert.equal(all.length, 21);
  const target = selection.sources.find(
    (s) => s.path === "docs/guide-20.md",
  ).id;
  assert.equal(target, all[20]);
  await verify(indexed, {
    pin: latest,
    ids: all,
    programs: Object.fromEntries(
      selection.sources.map((s) => [s.id, files.get(s.path)]),
    ),
    cases: [
      { query: "orchid", source_ids: [target], line: 2 },
      { query: "orchid", source_ids: [all[0]], line: null },
      { query: '"Orchid blooms"', source_ids: [target], line: 2 },
      { query: "orchid", source_ids: all, status: 422 },
      { query: "orchid", source_ids: [target, ids[0]], status: 404 },
      { query: "orchid", scope: "repository", expectedId: target, line: 2 },
      { query: "zinnia", scope: "repository", line: null },
      {
        query: "orchid",
        scope: "repository",
        source_ids: [target],
        status: 422,
      },
      { query: "orchid", scope: "repository", navigation: "call", status: 422 },
      { query: "orchid", scope: "all", status: 422 },
      { query: '"Orchid blooms"', scope: "repository", status: 422 },
    ],
  });
} finally {
  rmSync(dir, { recursive: true, force: true });
}

async function compare({
  path,
  token,
  env,
  url,
  cases,
  programs,
  text,
  original,
  pin,
  ids,
}) {
  const requests = cases.map(
    ({
      query,
      scope,
      source_ids = scope ? undefined : ["plan"],
      navigation,
    }) => ({
      query,
      scope,
      source_ids,
      navigation,
    }),
  );
  const responses = [];
  for (const [index, input] of requests.entries()) {
    const response = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: "Bearer " + token,
      },
      body: JSON.stringify(input),
      signal: AbortSignal.timeout(5000),
    });
    const { status = 200, line } = cases[index];
    assert.equal(response.status, status, input.query);
    const body = await response.json();
    if (status === 404)
      assert.deepEqual(body, { error: "Source unavailable." });
    if (status === 422) {
      assert.deepEqual(Object.keys(body), ["error"]);
      assert.doesNotMatch(body.error, /private detail|Traceback|checkout/);
    }
    responses.push({ status, body });
    if (status !== 200) continue;
    assert.equal(body.route, input.navigation ? "code_navigation" : "lexical");
    if (line === null) {
      assert.equal(body.status, "insufficient_evidence");
      assert.equal(body.answer, "");
      assert.deepEqual(body.claims, []);
      assert.deepEqual(body.evidence, []);
      continue;
    }
    assert.equal(body.status, "complete");
    const id = cases[index].expectedId ?? input.source_ids[0];
    const source = programs[id]?.text ?? (id === "code" ? original : text);
    assert.equal(body.answer, source.split("\r\n")[line - 1]);
    assert.equal(body.evidence.length, 1);
    const [citation] = body.evidence;
    assert.equal(citation.source_id, id);
    assert.deepEqual(body.claims, [
      { text: body.answer, evidence_ids: [citation.id] },
    ]);
    if (id !== "plan") {
      const expected = {
        commit: pin.commit,
        path: programs[id]?.path ?? pin.path,
      };
      if (input.query === "`selectFiles`") expected.symbol = "selectFiles";
      if (input.navigation) {
        expected.symbol = input.query;
        expected.role = input.navigation;
      }
      assert.deepEqual(citation.git, expected);
    } else {
      assert.equal(Object.hasOwn(citation, "git"), false);
    }
    assert.equal(citation.line, line);
    assert.equal(
      citation.source_sha256,
      createHash("sha256").update(source).digest("hex"),
    );
    assert.equal(
      Buffer.from(source)
        .subarray(citation.start_byte, citation.end_byte)
        .toString(),
      body.answer,
    );
  }
  const messages = [
    {
      id: 1,
      method: "initialize",
      params: {
        protocolVersion: "2025-06-18",
        capabilities: {},
        clientInfo: { name: "parity", version: "1" },
      },
    },
    { method: "notifications/initialized" },
    { id: 2, method: "tools/list" },
    ...requests.map((input, i) => ({
      id: i + 3,
      method: "tools/call",
      params: { name: "context_query", arguments: input },
    })),
  ];
  const mcp = execFileSync(process.execPath, ["stdio.mjs", path], {
    timeout: 8000,
    encoding: "utf8",
    input: messages
      .map((m) => JSON.stringify({ jsonrpc: "2.0", ...m }) + "\n")
      .join(""),
  })
    .trim()
    .split("\n")
    .map((line) => JSON.parse(line));
  assert.deepEqual(
    mcp.map((m) => m.id),
    [1, 2, ...requests.map((_, i) => i + 3)],
  );
  assert.deepEqual(
    mcp[1].result.tools[0].inputSchema.properties.source_ids.items.enum,
    ids,
  );
  assert.equal(
    mcp[1].result.tools[0].inputSchema.properties.scope?.const,
    cases.some((c) => c.scope) ? "repository" : undefined,
  );
  const python = execFileSync(
    process.env.PYTHON || "python",
    [
      "-B",
      "-c",
      `import sys,json
from nexus_eval import query,NexusError
for request in json.load(sys.stdin):
    try:
        print(json.dumps(query(**request,port=int(sys.argv[1]))))
    except NexusError as exc:
        print(json.dumps(exc.status))
`,
      new URL(url).port,
    ],
    { env, encoding: "utf8", timeout: 10000, input: JSON.stringify(requests) },
  )
    .trim()
    .split("\n")
    .map((line) => JSON.parse(line));
  assert.equal(python.length, requests.length);
  for (const [i, { body, status }] of responses.entries()) {
    const { result } = mcp[i + 2];
    if (status === 200) {
      assert.deepEqual(result.structuredContent, body);
      assert.deepEqual(JSON.parse(result.content[0].text), body);
      assert.deepEqual(python[i], body);
    } else {
      assert.equal(result.isError, true);
      assert.deepEqual(result.content, [{ type: "text", text: body.error }]);
      assert.equal(result.structuredContent, undefined);
      assert.equal(python[i], status);
    }
  }
  console.log(
    `HTTP, MCP stdio and Python agree on ${requests.length} lexical, source selection, pinned Git and code navigation cases.`,
  );
}
