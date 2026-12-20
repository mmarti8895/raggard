import assert from "node:assert/strict";
import { spawn, spawnSync, execFileSync } from "node:child_process";
import { createHash, randomBytes } from "node:crypto";
import { once } from "node:events";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { createInterface } from "node:readline";
import { chromium } from "playwright";
import { createWorkspace } from "../connected.mjs";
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
  const agent = { ...process.env };
  delete agent.NEXUS_EVAL_TOKEN;
  delete agent.RAGGARD_AGENT_SEMANTIC;
  if (inputs.semantic) agent.RAGGARD_AGENT_SEMANTIC = "1";
  if (inputs.noModel) agent.LOCALAPPDATA = dir;
  const env = { ...agent, NEXUS_EVAL_TOKEN: token };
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
    await compare({ path, token, env, agent, url, ...inputs });
  } finally {
    lines.close();
    server.kill();
    await exited;
  }
}

async function checkedEvidence(path, mixed) {
  const { server, code } = createWorkspace(path, {
    retrieval: mixed?.retrieval,
  });
  const checked = new Map();
  let browser;
  try {
    server.listen(0, "127.0.0.1");
    await once(server, "listening", { signal: AbortSignal.timeout(5000) });
    const origin = "http://127.0.0.1:" + server.address().port;
    browser = await chromium.launch({ executablePath: process.env.CHROME });
    const page = await browser.newPage();
    page.setDefaultTimeout(10000);
    const status = (hasText) => page.locator("#status", { hasText }).waitFor();
    await page.goto(origin);
    await page.evaluate((value) => {
      document.getElementById("code").value = value;
    }, code);
    await page.click("#connect");
    await status("Connected");
    if (mixed) {
      await page.click("#preview");
      await page.click("#confirm");
      await status("Index ready");
    }
    for (const key of mixed ? ["both", "kept"] : ["orchid", "zinnia"]) {
      if (key === "kept") {
        await page.click("#files summary");
        await page
          .getByRole("button", {
            name: "Withdraw 2. notes / plan.md",
            exact: true,
          })
          .click();
        await status("File withdrawn");
      }
      const query = mixed ? mixed.query : key;
      await page.fill("#query", query);
      const search = page.waitForResponse(origin + "/workspace/search");
      await page.press("#query", "Enter");
      const { evidence } = await (await search).json();
      await status(evidence.length ? "Matching" : "No matches");
      const hits = page.locator("#results article");
      assert.equal(await hits.count(), evidence.length);
      const rows = [];
      for (const [index, hit] of evidence.entries()) {
        const article = hits.nth(index);
        assert.equal(await article.locator("pre").textContent(), hit.text);
        const response = page.waitForResponse(origin + "/workspace/citation");
        await article.getByRole("button").click();
        const { id, ...row } = await (await response).json();
        assert.equal(id, hit.id);
        assert.equal(row.text, hit.text);
        assert.equal(row.commit, hit.commit);
        assert.equal(row.line, hit.line);
        await status("Citation checked");
        assert.deepEqual(
          await article.locator("#citation dd").allTextContents(),
          [
            mixed ? row.rootLabel + " / " + row.path : row.path,
            String(row.line),
            row.start_byte + "–" + row.end_byte + " (end excluded)",
            row.commit,
            row.source_sha256,
          ],
        );
        rows.push(row);
        await page.click("#dismiss");
      }
      checked.set(key, rows);
    }
    await page.click("#close");
    await status("Session closed");
    return checked;
  } finally {
    await Promise.all([
      browser?.close(),
      new Promise((resolve) => server.close(resolve)),
    ]);
    assert.equal(server.listening, false);
  }
}

async function verifyMixed(retrieval) {
  const semantic = retrieval === "hybrid" || retrieval === "vector";
  const query = semantic ? "automobile" : "orchid";
  const base = mkdtempSync(join(dir, "mixed-"));
  const repo = repository(base);
  const original = semantic
    ? "// Résumé.\r\nCar."
    : "// Résumé.\r\nOrchid shipped.";
  const pin = repo.commit(original);
  const folder = join(base, "notes");
  mkdirSync(folder);
  const text = semantic ? "Café.\r\nVehicle." : "Café.\r\nOrchid tested.";
  writeFileSync(join(folder, "plan.md"), text);
  const grant = join(base, "grant.json");
  writeFileSync(
    grant,
    JSON.stringify({
      roots: [
        { kind: "git", root: repo.root, commit: pin.commit },
        { kind: "folder", root: folder },
      ],
    }),
  );
  const checked = await checkedEvidence(grant, { query, retrieval });
  assert.equal(checked.size, 2);
  const path = join(base, "catalog.json");
  const both = ["code", "plan"];
  for (const [key, sources] of [
    ["both", { code: pin, plan: "notes/plan.md" }],
    ["kept", { code: pin }],
  ]) {
    writeFileSync(path, JSON.stringify({ principal: "reader", sources }));
    const ids = Object.keys(sources);
    const cases = [{ query, retrieval, source_ids: ids }];
    if (semantic && key === "both")
      cases.push({
        query: "x".repeat(128),
        retrieval,
        source_ids: ids,
        line: null,
        fallback: retrieval === "hybrid",
      });
    if (retrieval === "vector" && key === "both") {
      cases.push({ query, retrieval: "lexical", source_ids: ids, line: null });
      const request = { query, retrieval, source_ids: ids };
      await verify(path, { ids, cases: [{ ...request, status: 422 }] });
      await verify(path, {
        ids,
        semantic: true,
        noModel: true,
        cases: [{ ...request, status: 503 }],
      });
    }
    if (key === "kept")
      cases.push({ query, retrieval, source_ids: both, status: 404 });
    await verify(path, {
      ids,
      cases,
      pin,
      original,
      text,
      semantic,
      mixedRows: checked.get(key),
    });
  }
  console.log(
    retrieval ?? "default",
    "mixed Git and folder citations agree before and after independent withdrawal at",
    pin.commit,
  );
}

async function verifyWorkspace() {
  const git = (...args) =>
    execFileSync("git", args, { encoding: "utf8", timeout: 5000 });
  const root = dirname(resolve(git("rev-parse", "--git-common-dir").trim()));
  const commit = "cdd3c1a17984dd1655328ba09eb8929b6a2db2c1";
  const source = Buffer.from(git("cat-file", "blob", commit + ":PRD.md"));
  const include = ["PRD.md", "ARCHITECTURE.md", "README.md"];
  const semantic = process.argv.includes("--semantic");
  for (const size of [3, 17]) {
    const path = join(dir, "workspace-" + size + ".json");
    const { sources } = onboard(
      "--repo",
      root,
      "--commit",
      commit,
      "--indexed",
      ...(semantic ? ["--semantic"] : []),
      ...include.flatMap((file) => ["--include", file]),
      "--output",
      path,
    );
    assert.equal(sources.length, size);
    const target = sources.find((s) => s.path === "PRD.md").id;
    const cases = [];
    for (const query of [
      "How does Raggard combine lexical and vector search?",
      "reciprocal rank fusion",
    ]) {
      const base = {
        query,
        scope: "repository",
        support: { target, commit, source },
      };
      cases.push(base, { ...base, mode: "hybrid", fallback: !semantic });
    }
    cases.push({ query: "qzxyunmatched", scope: "repository", line: null });
    await verify(path, { ids: sources.map((s) => s.id), cases });
    include.push("nexus/engine.mjs", "nexus/agents");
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
  repo.stage("outside.md", "Zinnia grows.\r\nOrchid is outside the grant.");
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
  const browserChecks = await checkedEvidence(indexed);
  await verify(indexed, {
    browserChecks,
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
      {
        query: "orchid",
        scope: "repository",
        mode: "hybrid",
        fallback: true,
        expectedId: target,
        line: 2,
      },
      { query: "orchid", source_ids: [target], mode: "hybrid", status: 422 },
      { query: "orchid", scope: "repository", mode: "invalid", status: 422 },
    ],
  });
  assert.equal(browserChecks.size, 0, "uncompared browser evidence");
  console.log(
    "Chromium agrees on the allowed Git citation and the excluded-only keyword at",
    latest.commit,
  );
  await verifyMixed();
  if (process.argv.includes("--workspace")) await verifyWorkspace();
  if (process.argv.includes("--semantic")) {
    for (const retrieval of ["lexical", "vector", "hybrid"])
      await verifyMixed(retrieval);
    const path = "manual/guide.md";
    const text = "Lunar eclipse\r\nVehicle repairs";
    repo.stage(path, text);
    const pin = repo.commit("Automobile repair outside the grant.");
    const catalog = join(dir, "semantic.json");
    const plan = onboard(
      "--repo",
      repo.root,
      "--include",
      path,
      "--commit",
      pin.commit,
      "--indexed",
      "--semantic",
      "--output",
      catalog,
    );
    const id = plan.sources[0].id;
    const base = { query: "automobile repair", scope: "repository" };
    await verify(catalog, {
      pin,
      ids: [id],
      programs: { [id]: { text, path } },
      cases: [
        { ...base, line: null },
        { ...base, mode: "hybrid", line: 2, expectedId: id },
        { ...base, mode: "hybrid", query: "physician", line: null },
        {
          ...base,
          mode: "hybrid",
          query: "x".repeat(128),
          line: null,
          fallback: true,
        },
        { ...base, mode: "hybrid", query: "vehicle", line: 2, expectedId: id },
      ],
    });
  }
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
  browserChecks,
  mixedRows,
  agent,
}) {
  const requests = cases.map(
    ({
      query,
      scope,
      mode,
      retrieval,
      source_ids = scope ? undefined : ["plan"],
      navigation,
    }) => ({
      query,
      scope,
      mode,
      retrieval,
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
    if (status === 503)
      assert.deepEqual(body, { error: "Local embeddings unavailable." });
    if (status === 422 || status === 503) {
      assert.deepEqual(Object.keys(body), ["error"]);
      assert.ok(!body.error.includes(token));
      assert.doesNotMatch(body.error, /Orchid|Résumé|Vehicle|Car\./);
      assert.doesNotMatch(body.error, /private detail|Traceback|checkout/);
    }
    if (input.retrieval) {
      const cli = spawnSync(
        process.env.PYTHON || "python",
        ["-B", "nexus_eval.py", "query", "--port", new URL(url).port],
        { env, input: JSON.stringify(input), timeout: 8000, encoding: "utf8" },
      );
      assert.equal(cli.status, { 200: 0, 422: 2, 404: 3, 503: 4 }[status]);
      if (status === 200) {
        assert.deepEqual(JSON.parse(cli.stdout), body);
        assert.equal(cli.stderr, "");
      } else {
        assert.equal(cli.stdout, "");
        assert.doesNotMatch(
          cli.stderr,
          /Traceback|checkout|Orchid|Vehicle|Résumé/,
        );
        assert.ok(!cli.stderr.includes(token));
      }
    } else if (mixedRows) {
      const direct = JSON.parse(
        execFileSync(
          process.execPath,
          [
            "--input-type=module",
            "-e",
            `
          import { openCatalog } from "./agents/query.mjs";
          const catalog = openCatalog(process.argv[1]);
          try {
            const body = catalog.query(JSON.parse(process.argv[2]));
            console.log(JSON.stringify({status: 200, body}));
          } catch (e) {
            console.log(JSON.stringify({status: e.status, body: {error: e.message}}));
          }`,
            path,
            JSON.stringify(input),
          ],
          { encoding: "utf8", timeout: 5000 },
        ),
      );
      assert.deepEqual(direct, { status, body });
    }
    responses.push({ status, body });
    if (status !== 200) continue;
    const hybrid = input.mode === "hybrid" && !cases[index].fallback;
    assert.equal(
      body.route,
      cases[index].fallback
        ? "lexical"
        : (input.retrieval ??
            (input.navigation
              ? "code_navigation"
              : hybrid
                ? "hybrid"
                : "lexical")),
    );
    if (cases[index].fallback) assert.match(body.warnings[0], /keyword search/);
    if (line === null) {
      assert.equal(body.status, "insufficient_evidence");
      assert.equal(body.answer, "");
      assert.deepEqual(body.claims, []);
      assert.deepEqual(body.evidence, []);
      continue;
    }
    assert.equal(body.status, "complete");
    if (mixedRows) {
      assert.deepEqual(
        body.evidence.map((row) => row.source_id),
        ids,
      );
      assert.equal(mixedRows.length, ids.length);
      assert.equal(body.claims.length, ids.length);
      assert.equal(body.answer, mixedRows.map((row) => row.text).join("\n"));
      for (const [i, row] of mixedRows.entries()) {
        const hit = body.evidence[i];
        const git = hit.source_id === "code";
        const source = git ? original : text;
        assert.equal(row.kind, git ? "git" : "folder");
        assert.equal(row.path, git ? pin.path : "plan.md");
        assert.equal(row.rootLabel, git ? "1. checkout" : "2. notes");
        if (git) {
          assert.equal(row.commit, pin.commit);
          assert.deepEqual(hit.git, { commit: pin.commit, path: pin.path });
        } else {
          assert.match(row.commit, /^[a-f0-9]{64}$/);
          assert.equal(hit.git, undefined);
        }
        for (const k of [
          "line",
          "source_sha256",
          "start_byte",
          "end_byte",
          "text",
        ])
          assert.equal(row[k], hit[k]);
        assert.equal(hit.line, 2);
        assert.equal(hit.text, source.split("\r\n")[1]);
        assert.equal(
          hit.source_sha256,
          createHash("sha256").update(source).digest("hex"),
        );
        assert.equal(
          Buffer.from(source).subarray(hit.start_byte, hit.end_byte).toString(),
          hit.text,
        );
        assert.deepEqual(body.claims[i], {
          text: hit.text,
          evidence_ids: [hit.id],
        });
      }
      continue;
    }
    const support = cases[index].support;
    if (support) {
      const { target, commit, source } = support;
      const rank = body.evidence.findIndex(
        (e) => e.source_id === target && e.line === 107,
      );
      assert.ok(
        rank >= 0 && rank < 3 && body.evidence.length <= 3,
        input.query,
      );
      const hit = body.evidence[rank];
      assert.deepEqual(hit.git, { path: "PRD.md", commit });
      assert.equal(
        hit.source_sha256,
        createHash("sha256").update(source).digest("hex"),
      );
      assert.equal(
        source.subarray(hit.start_byte, hit.end_byte).toString(),
        hit.text,
      );
      assert.equal(
        hit.text,
        source.toString().split("\n")[106].trim().replace(/ \|$/, ""),
      );
      assert.deepEqual(body.claims[rank], {
        text: hit.text,
        evidence_ids: [hit.id],
      });
      console.log(
        "CW-06",
        ids.length,
        input.query,
        body.route,
        "FR-04 rank",
        rank + 1,
        "response bytes",
        Buffer.byteLength(JSON.stringify(body)),
      );
      continue;
    }
    const id = cases[index].expectedId ?? input.source_ids[0];
    const source = programs[id]?.text ?? (id === "code" ? original : text);
    assert.equal(body.answer, source.split("\r\n")[line - 1]);
    assert.equal(body.evidence.length, 1);
    const [citation] = body.evidence;
    assert.equal(citation.text, body.answer);
    if (hybrid) assert.match(citation.reason, /cosine .*RRF/);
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
    env: agent,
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
  if (cases.some((c) => c.retrieval)) {
    const enabled =
      mcp[1].result.tools[0].inputSchema.properties.retrieval.enum;
    assert.deepEqual(
      enabled.toSorted(),
      agent.RAGGARD_AGENT_SEMANTIC
        ? ["hybrid", "lexical", "vector"]
        : ["lexical"],
    );
  }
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
      const { query, scope, mode } = requests[i];
      if (browserChecks && scope === "repository" && !mode) {
        assert.deepEqual(
          browserChecks.get(query),
          body.evidence.map(
            ({ text, line, source_sha256, start_byte, end_byte, git }) => ({
              text,
              line,
              source_sha256,
              start_byte,
              end_byte,
              ...git,
            }),
          ),
          "browser citation mismatch for " + query,
        );
        browserChecks.delete(query);
      }
    } else {
      assert.equal(result.isError, true);
      assert.deepEqual(result.content, [{ type: "text", text: body.error }]);
      assert.equal(result.structuredContent, undefined);
      assert.equal(python[i], status);
    }
  }
  console.log(
    `HTTP, MCP stdio and Python agree on ${requests.length} ${requests.length === 1 ? "case" : "cases"} for ${cases.some((c) => c.mode) ? "repository search including hybrid mode" : "source selection and retrieval"}.`,
  );
}
