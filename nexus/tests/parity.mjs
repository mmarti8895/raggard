import { fixtureDirectory } from "./fixture-directory.mjs";
import assert from "node:assert/strict";
import { fork, spawn, spawnSync, execFileSync } from "node:child_process";
import { createRequire } from "node:module";
import { createHash, randomBytes } from "node:crypto";
import { once } from "node:events";
import {
  mkdirSync,
  copyFileSync,
  mkdtempSync,
  readFileSync,
  readdirSync,
  renameSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { dirname, join, resolve } from "node:path";
import { createInterface } from "node:readline";
import { chromium } from "playwright";
import { createWorkspace } from "../connected.mjs";
import { repository } from "./repository.mjs";
import { splitPassages } from "../engine.mjs";
import { checkJourney } from "./evidence-journey.mjs";
import { protect } from "../cli-private.mjs";

const agentsOnly = process.argv.includes("--evidence-agents");
const edgeLines = new Map([
  ["Leftsignal", 331],
  ["Rightsignal", 333],
]);
const misses = ["NoSuchIdentifierQWZT99", "zinnia"];
if (process.send && process.argv[2] === "--browser-session") {
  const observations = [];
  if (process.argv[4] === "restart")
    await checkedEvidence(
      process.argv[3],
      undefined,
      1440,
      "interrupt",
      process.argv[5],
    );
  for (const width of [1440, 820, 390]) {
    const checked = await checkedEvidence(
      process.argv[3],
      undefined,
      width,
      process.argv[4],
      process.argv[5],
    );
    observations.push([...checked]);
  }
  await new Promise((resolve, reject) =>
    process.send(observations, (error) => (error ? reject(error) : resolve())),
  );
  process.exit(0);
}

async function browserSession(path, scenario, term = "orchid") {
  const child = fork(
    import.meta.filename,
    ["--browser-session", path, scenario, term],
    {
      env: cleanEnv,
      timeout: 90000,
      windowsHide: true,
    },
  );
  let observations;
  child.once("message", (message) => {
    observations = message;
  });
  const [exit] = await once(child, "exit");
  assert.equal(exit, 0, "Browser session failed");
  assert.equal(observations.length, 3);
  const [wide, tablet, phone] = observations;
  assert.deepEqual(tablet, wide);
  assert.deepEqual(phone, wide);
  return new Map(wide);
}
const dir = fixtureDirectory("nexus parity ");
const launchers =
  process.platform === "win32" ? ["raggard.cmd", "raggard.ps1"] : ["raggard"];
const cleanEnv = Object.fromEntries(
  Object.entries(process.env).filter(([key]) =>
    /^(path|systemroot|temp|tmp|home|userprofile|pathext|comspec|python|lang|localappdata|playwright_browsers_path|chrome)$/i.test(
      key,
    ),
  ),
);

function launch(name, args) {
  const file = resolve("..", name);
  const options = {
    cwd: dir,
    env: cleanEnv,
    input: "",
    encoding: "utf8",
    timeout: 20000,
    windowsHide: true,
  };
  if (name === "raggard.cmd") {
    assert.ok([file, ...args].every((value) => !/["%\r\n]/.test(value)));
    const command = [file, ...args].map((value) => '"' + value + '"').join(" ");
    return spawnSync(
      join(process.env.SystemRoot, "System32/cmd.exe"),
      ["/d", "/v:off", "/s", "/c", '"' + command + '"'],
      { ...options, windowsVerbatimArguments: true },
    );
  }
  if (name === "raggard.ps1")
    return spawnSync(
      "pwsh.exe",
      ["-NoProfile", "-NonInteractive", "-File", file, ...args],
      options,
    );
  return spawnSync(file, args, options);
}

// Make multiple Node installations deterministic for Windows launchers. The
// first entry is the current pinned runtime and the second an isolated copy.
function verifyWindowsLauncher() {
  if (process.platform !== "win32") return;
  const alias = join(dir, "second node");
  mkdirSync(alias);
  copyFileSync(process.execPath, join(alias, "node.exe"));
  const pathKey = Object.keys(cleanEnv).find((key) => /^path$/i.test(key));
  assert.ok(pathKey);
  const original = cleanEnv[pathKey];
  try {
    cleanEnv[pathKey] = [dirname(process.execPath), alias, original].join(";");
    const paths = spawnSync(
      "pwsh.exe",
      [
        "-NoProfile",
        "-NonInteractive",
        "-Command",
        "@(Get-Command node.exe -CommandType Application -All).Count",
      ],
      { env: cleanEnv, encoding: "utf8", timeout: 5000, windowsHide: true },
    );
    assert.ifError(paths.error);
    assert.equal(paths.status, 0);
    assert.ok(
      Number(paths.stdout.trim()) >= 2,
      "Two Node executables required",
    );
    const result = launch("raggard.ps1", ["query", "--help"]);
    assert.ifError(result.error);
    assert.equal(result.status, 0);
    assert.equal(result.stderr, "");
    assert.match(result.stdout, /stdio preview/i);
    console.log(
      "PowerShell launcher works with multiple Node executables on PATH.",
    );
  } finally {
    cleanEnv[pathKey] = original;
    rmSync(alias, { recursive: true, force: true });
  }
}

function json(name, args) {
  const result = launch(name, [...args, "--json"]);
  assert.ifError(result.error);
  assert.equal(result.status, 0, name + " " + args[0] + " failed");
  assert.equal(result.stderr, "");
  return JSON.parse(result.stdout);
}

function approvePair(file, commit, files, root = "checkout") {
  const args = ["catalog", "--repo", root, "--include", "docs", "--indexed"];
  const name = launchers.at(-1);
  const preview = json(name, args);
  assert.equal(preview.commit, commit);
  assert.deepEqual(
    preview.sources.map((s) => s.path),
    [...files.keys()],
  );
  assert.ok(Object.values(preview.skipped).every((count) => count === 0));
  assert.deepEqual(
    json(name, [...args, "--commit", commit, "--output", file]),
    preview,
  );
  return preview;
}

function refused(name, args, code, term = "orchid") {
  const result = launch(name, ["query", term, "--catalog", ...args, "--json"]);
  assert.ifError(result.error);
  assert.equal(result.status, code);
  assert.equal(result.stdout, "");
  assert.equal(
    result.stderr.trim(),
    code === 3
      ? "Catalog or source unavailable. Check the current grants and files."
      : "Check query syntax, mode and catalog compatibility. See query --help.",
  );
  return result.status;
}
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
  const agent = { ...(inputs.journey ? cleanEnv : process.env) };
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
    if (inputs.journey) {
      server.kill();
      await exited;
      await assert.rejects(
        fetch(url, { signal: AbortSignal.timeout(5000) }),
        (e) => e.cause?.code === "ECONNREFUSED",
      );
      const [code] = pythonQueries(env, url, [
        { query: inputs.journey.term ?? "orchid", scope: "repository" },
      ]);
      inputs.journey.disconnected = code;
    }
  } finally {
    lines.close();
    server.kill();
    await exited;
  }
}

async function stopWorkspace(server) {
  if (!server.listening) return;
  const closed = once(server, "close", { signal: AbortSignal.timeout(5000) });
  server.close();
  server.closeAllConnections();
  await closed;
}

async function checkedEvidence(path, mixed, width, scenario, term = "orchid") {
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
    const page = await browser.newPage(
      width
        ? {
            viewport: {
              width,
              height: width === 390 ? 844 : width === 820 ? 1024 : 900,
            },
          }
        : {},
    );
    page.setDefaultTimeout(10000);
    if (scenario === "interrupt") await page.clock.install();
    const errors = [];
    page.on("pageerror", () => errors.push("page error"));
    page.on("request", (request) => {
      if (!request.url().startsWith(origin + "/"))
        errors.push("off-origin request");
    });
    if (width)
      await page.addInitScript({
        path: createRequire(import.meta.url).resolve("axe-core/axe.min.js"),
      });
    async function inspect(state) {
      const findings = await page.evaluate(async () => ({
        overflow: document.documentElement.scrollWidth > innerWidth,
        violations: (
          await window.axe.run({
            runOnly: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"],
          })
        ).violations.map((v) => v.id),
      }));
      assert.deepEqual(
        findings,
        { overflow: false, violations: [] },
        width + " " + state + " " + JSON.stringify(findings),
      );
      const output = join(
        "screenshots",
        term === "orchid" ? "evidence-journey" : "section-index",
        width + "-" + state + ".png",
      );
      if (state === "withdrawn") {
        await page.locator("#status").screenshot({ path: output });
        return;
      }
      await page.screenshot({
        path: output,
        fullPage: true,
        animations: "disabled",
      });
    }
    const focused = async (selector) =>
      assert.ok(
        await page
          .locator(selector)
          .evaluate(
            (el) =>
              el.matches(":focus-visible") &&
              getComputedStyle(el).outlineStyle !== "none",
          ),
        selector + " visible focus",
      );
    const status = (hasText) => page.locator("#status", { hasText }).waitFor();
    await page.goto(origin);
    await page.evaluate((value) => {
      document.getElementById("code").value = value;
    }, code);
    await page.press("#code", "Enter");
    await status("Connected");
    if (width) {
      await focused("#query");
      assert.equal(await page.getByLabel("Search approved files").count(), 1);
      assert.equal(
        await page.locator("#status").getAttribute("role"),
        "status",
      );
    }
    if (mixed) {
      await page.click("#preview");
      await page.click("#confirm");
      await status("Index ready");
    }
    for (const key of mixed
      ? ["both", "kept"]
      : [
          term,
          ...(term === "Finalmarker" ? edgeLines.keys() : []),
          ...(term === "Freshmarker" ? ["orchid"] : []),
          ...misses,
          term,
        ]) {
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
      const responseBody = await (await search).json();
      const { evidence } = responseBody;
      await status(evidence.length ? "Matching" : "No matches");
      const hits = page.locator("#results article");
      assert.equal(await hits.count(), evidence.length);
      if (width) {
        assert.equal(
          evidence.length,
          key === term || edgeLines.has(key) ? 1 : 0,
        );
        if (!evidence.length) {
          assert.deepEqual(responseBody, { evidence: [] });
          assert.equal(
            await page.locator("#status").textContent(),
            "No matches. Try a different search.",
          );
        }
        await inspect(
          evidence.length
            ? scenario === "restart"
              ? "recovery"
              : "match"
            : key === "zinnia"
              ? "excluded"
              : "empty",
        );
      }
      const rows = [];
      for (const [index, hit] of evidence.entries()) {
        const article = hits.nth(index);
        assert.equal(await article.locator("pre").textContent(), hit.text);
        const response = page.waitForResponse(origin + "/workspace/citation");
        if (width) {
          await focused("#query");
          await page.keyboard.press("Tab");
          await focused("#search");
          await page.keyboard.press("Tab");
          await focused("#results article button");
          await page.keyboard.press("Enter");
        } else await article.getByRole("button").click();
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
        if (width) {
          await focused("#dismiss");
          assert.equal(
            await article.locator("#citation pre").textContent(),
            row.text,
          );
          await inspect("citation");
          await page.keyboard.press("Enter");
          await focused("#results article button");
          await inspect("returned");
        } else await page.click("#dismiss");
      }
      if (checked.has(key)) assert.deepEqual(rows, checked.get(key));
      checked.set(key, rows);
    }
    if (width === 390 && scenario === "withdraw") {
      renameSync(path, path + ".withdrawn");
      const response = page.waitForResponse(origin + "/workspace/citation");
      await page.keyboard.press("Enter");
      const denied = await response;
      assert.equal(denied.status(), 403);
      assert.deepEqual(await denied.json(), { error: "Request refused." });
      await status("Access expired or withdrawn");
      assert.equal(await page.locator("#results article").count(), 0);
      await inspect("withdrawn");
    } else if (scenario === "interrupt") {
      for (const state of ["cancelled", "timeout"]) {
        const pending = page.waitForRequest(origin + "/workspace/search");
        await page.route(origin + "/workspace/search", () => {}, { times: 1 });
        await page.press("#query", "Enter");
        await pending;
        await status("Working");
        if (state === "cancelled") await page.press("#stop", "Enter");
        else await page.clock.fastForward(10001);
        await status(state === "cancelled" ? "Stopped" : "Request timed out");
        assert.equal(await page.locator("#results article").count(), 0);
        await inspect(state);
      }
      await stopWorkspace(server);
      await assert.rejects(
        fetch(origin, { signal: AbortSignal.timeout(5000) }),
        (e) => e.cause?.code === "ECONNREFUSED",
      );
      await page.press("#query", "Enter");
      await status("Could not reach the workspace");
      assert.equal(await page.locator("#results article").count(), 0);
      await inspect("offline");
    } else {
      await page.click("#close");
      await status("Session closed");
    }
    assert.deepEqual(errors, []);
    return checked;
  } finally {
    await Promise.all([browser?.close(), stopWorkspace(server)]);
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
  verifyWindowsLauncher();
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

  const indexed = join(dir, "agent catalog.json");
  const files = new Map();
  for (let i = 0; i < 21; i++) {
    const file = "docs/guide-" + String(i).padStart(2, "0") + ".md";
    const body = "Résumé.\r\n" + (i === 20 ? "Orchid blooms." : "Other guide.");
    repo.stage(file, body);
    files.set(file, { path: file, text: body });
  }
  repo.stage("outside.md", "Zinnia grows.\r\nOrchid is outside the grant.");
  const latest = repo.commit("Different version.");
  const selection = approvePair("agent catalog.json", latest.commit, files);
  const browserPath = join(dir, "browser catalog.json");
  assert.deepEqual(
    approvePair("browser catalog.json", latest.commit, files),
    selection,
  );
  const all = selection.sources.map((s) => s.id);
  assert.equal(all.length, 21);
  const target = selection.sources.find(
    (s) => s.path === "docs/guide-20.md",
  ).id;
  assert.equal(target, all[20]);
  const originalBlob = () =>
    execFileSync(
      "git",
      ["cat-file", "blob", latest.commit + ":docs/guide-20.md"],
      { cwd: repo.root, env: cleanEnv, timeout: 5000 },
    );
  const journey = {
    observations: {},
    misses: [],
    empty: {},
    repairs: {},
    denials: {},
    commit: latest.commit,
    source: target,
    blob: originalBlob(),
  };
  const snapshot = () => [
    readdirSync(dir).sort(),
    readFileSync(indexed),
    readFileSync(indexed + ".keywords"),
  ];
  const before = snapshot();
  for (const name of launchers) {
    const help = launch(name, ["--help"]);
    assert.equal(help.status, 0);
    assert.match(help.stdout, /query/);
    journey.observations[name] = json(name, [
      "query",
      "orchid",
      "--catalog",
      "agent catalog.json",
      "--repository",
    ]);
    refused(name, ["missing catalog.json", "--repository"], 3);
    const guidance = launch(name, ["query", "--help"]);
    assert.equal(guidance.status, 0);
    assert.match(guidance.stdout, /--catalog/);
    journey.repairs[name] = json(name, [
      "query",
      "orchid",
      "--catalog",
      "agent catalog.json",
      "--repository",
    ]);
    assert.deepEqual(snapshot(), before);
    journey.empty[name] = Object.fromEntries(
      misses.map((q) => [
        q,
        json(name, [
          "query",
          q,
          "--catalog",
          "agent catalog.json",
          "--repository",
        ]),
      ]),
    );
    journey.denials[name] = [
      refused(name, ["agent catalog.json", "--source", "hidden"], 3),
      refused(
        name,
        ["agent catalog.json", "--source", target, "--repository"],
        2,
      ),
    ];
  }
  const browserChecks = agentsOnly
    ? undefined
    : await browserSession(browserPath, "withdraw");
  if (browserChecks) {
    journey.observations.browser = browserChecks.get("orchid");
    for (const name of launchers)
      assert.deepEqual(
        json(name, [
          "query",
          "orchid",
          "--catalog",
          "agent catalog.json",
          "--repository",
        ]),
        journey.observations[name],
      );
    assert.deepEqual(
      approvePair("browser retry.json", latest.commit, files),
      selection,
    );
  }
  const indexedPrograms = Object.fromEntries(
    selection.sources.map((s) => [s.id, files.get(s.path)]),
  );
  await verify(indexed, {
    journey,
    browserChecks,
    pin: latest,
    ids: all,
    programs: indexedPrograms,
    cases: [
      { query: "orchid", source_ids: [target], line: 2 },
      { query: "orchid", source_ids: ["hidden"], status: 404 },
      { query: "orchid", source_ids: [all[0]], line: null },
      { query: '"Orchid blooms"', source_ids: [target], line: 2 },
      { query: "orchid", source_ids: all, status: 422 },
      { query: "orchid", source_ids: [target, ids[0]], status: 404 },
      { query: "orchid", scope: "repository", expectedId: target, line: 2 },
      ...misses.map((query) => ({ query, scope: "repository", line: null })),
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
  for (const name of launchers) {
    assert.deepEqual(
      journey.repairs[name],
      journey.observations.http,
      name + " repaired result",
    );
    assert.deepEqual(
      journey.denials[name],
      [3, 2],
      name + " hidden and invalid exits",
    );
  }
  assert.deepEqual(journey.boundaries, [401, 403], "HTTP bearer and origin");
  checkJourney(journey, process.platform, !agentsOnly);
  assert.deepEqual(journey.misses, misses);
  assert.deepEqual(journey.withdrawn, [404, 404, true]);
  assert.equal(journey.disconnected, 0);
  for (const name of launchers) {
    refused(name, ["agent catalog.json", "--repository"], 3);
    assert.equal(launch(name, ["--help"]).status, 0);
  }
  if (!agentsOnly) {
    const recovered = await browserSession(
      join(dir, "browser retry.json"),
      "restart",
    );
    assert.deepEqual(recovered.get("orchid"), journey.observations.browser);
  }
  const retry = "agent retry.json";
  assert.deepEqual(approvePair(retry, latest.commit, files), selection);
  for (const name of launchers) {
    assert.deepEqual(
      json(name, ["query", "orchid", "--catalog", retry, "--repository"]),
      journey.observations.http,
    );
  }
  await verify(join(dir, retry), {
    pin: latest,
    ids: all,
    programs: indexedPrograms,
    cases: [
      { query: "orchid", scope: "repository", expectedId: target, line: 2 },
    ],
  });
  assert.deepEqual(originalBlob(), journey.blob);
  console.log(
    "Verified",
    launchers.join(" + "),
    "HTTP Python MCP |",
    latest.commit,
    "| docs/guide-20.md:2 [11,25) Orchid blooms. | 21 files per grant",
  );
  console.log(
    "Absent and excluded queries empty. Live withdrawal refused. Disconnected Python status 0. Fresh agent pair verified.",
  );
  await verifySections();
  await verifyLifecycle();
  if (!agentsOnly) {
    assert.equal(browserChecks.size, 0, "uncompared browser evidence");
    console.log(
      "Chromium 1440/820/390: citation, keyboard, empty, withdrawal, cancel, timeout, offline and recovery verified across the run.",
    );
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
          {
            ...base,
            mode: "hybrid",
            query: "vehicle",
            line: 2,
            expectedId: id,
          },
        ],
      });
    }
  }
} finally {
  rmSync(dir, { recursive: true, force: true });
}

async function verifyLifecycle() {
  const lab = mkdtempSync(join(dir, "Private lab "));
  protect(lab);
  const repo = repository(lab);
  const name = launchers[0];
  const guide = "docs/guide.md",
    retained = join(lab, "Retained");
  const old = join(lab, "Agent A.json"),
    prior = join(retained, "Agent A.json");
  const browser = join(lab, "Browser A.json");
  const short = "Préface.\r\nOrchid.";
  repo.stage(guide, short);
  repo.stage("docs/stable.md", "Kept.");
  const a = repo.commit("Outside.");
  const files = new Map([
    [guide, { path: guide, text: short }],
    ["docs/stable.md", { path: "docs/stable.md", text: "Kept." }],
  ]);
  const first = approvePair(old, a.commit, files, repo.root);
  if (!agentsOnly)
    assert.deepEqual(approvePair(browser, a.commit, files, repo.root), first);
  const next = "Révision.\r\n".repeat(1000) + "Freshmarker.";
  repo.stage(guide, next);
  const b = repo.commit("Current.");
  const args = ["sources", "--catalog", old];
  const retire = [...args, "--withdraw-to", retained];
  const review = json(name, retire);
  assert.equal(review.operation, "withdraw_preview");
  assert.equal(review.count, 2);
  const journey = {
    observations: {},
    misses: [],
    retire() {
      assert.deepEqual(
        json(launchers.at(-1), [...retire, "--confirm", review.review]),
        { v: 1, operation: "withdraw", status: "withdrawn", reusable: true },
      );
      assert.deepEqual(readdirSync(retained).sort(), [
        "Agent A.json",
        "Agent A.json.keywords",
      ]);
    },
  };
  for (const launcher of launchers) {
    const check = json(launcher, args);
    assert.equal(check.index, "ready");
    assert.ok(
      check.files.every(
        (row) => row.head === "different" && row.pin === a.commit,
      ),
    );
    const result = launch(launcher, args);
    assert.equal(result.status, 0);
    assert.match(result.stdout, /Different commit/);
    assert.ok(!result.stdout.includes(lab));
    const proposal = json(launcher, [...args, "--include", "docs"]);
    assert.equal(proposal.commit, b.commit);
    assert.deepEqual(
      proposal.files.map((f) => f.change),
      ["changed", "unchanged"],
    );
    assert.deepEqual(json(launcher, retire), review);
    journey.observations[launcher] = json(launcher, [
      "query",
      "orchid",
      "--catalog",
      old,
      "--repository",
    ]);
  }
  const ids = first.sources.map((s) => s.id);
  const programs = () =>
    Object.fromEntries(first.sources.map((s) => [s.id, files.get(s.path)]));
  const hit = (query, line) => ({
    query,
    scope: "repository",
    expectedId: ids[0],
    line,
  });
  if (!agentsOnly) {
    const { checkCollection } = await import("./collection-browser.mjs");
    const { checkPostgres } = await import("./postgres-browser.mjs");
    async function compare(check, sentinel, source) {
      const phases = [];
      await check(async (phase) => {
        for (const launcher of launchers) {
          const query = (term) =>
            json(launcher, ["query", term, "--catalog", old, "--repository"]);
          assert.deepEqual(query("orchid"), journey.observations[launcher]);
          const miss = query(sentinel);
          assert.equal(miss.status, "insufficient_evidence");
          assert.deepEqual(miss.evidence, []);
          refused(launcher, [old, "--source", source], 3, sentinel);
        }
        await verify(old, {
          pin: a,
          ids,
          programs: programs(),
          cases: [
            hit("orchid", 2),
            { query: sentinel, scope: "repository", line: null },
            { query: sentinel, source_ids: [source], status: 404 },
          ],
        });
        phases.push(phase);
      });
      assert.deepEqual(phases, ["before", "during", "after"]);
      console.log(
        source + " isolation verified before, during and after withdrawal.",
      );
    }
    await compare(checkCollection, "Spare", "browser-folder");
    await compare(checkPostgres, "Cedar", "browser-postgres");
  }
  await verify(old, {
    journey,
    pin: a,
    ids,
    programs: programs(),
    cases: [hit("orchid", 2)],
  });
  assert.deepEqual(journey.withdrawn, [404, 404, true]);
  const retainedPair = () =>
    [prior, prior + ".keywords"].map((file) => readFileSync(file));
  const protectedBytes = retainedPair();
  const replay = launch(name, [
    ...retire,
    "--confirm",
    review.review,
    "--json",
  ]);
  assert.equal(replay.status, 3);
  assert.equal(replay.stdout, "");
  assert.match(replay.stderr, /^REFUSED/);
  assert.deepEqual(retainedPair(), protectedBytes);
  for (const launcher of launchers) {
    refused(launcher, [old, "--repository"], 3);
    assert.deepEqual(journey.observations[launcher], journey.observations.http);
  }
  if (!agentsOnly) {
    const allowed = await checkedEvidence(browser, undefined, 0, "independent");
    assert.equal(allowed.get("orchid")[0].commit, a.commit);
  }
  files.set(guide, { path: guide, text: next });
  const fresh = join(lab, "Agent B.json"),
    clean = join(lab, "Browser B.json");
  const publish = [
    "catalog",
    "--repo",
    repo.root,
    "--indexed",
    "--include",
    "docs",
    "--commit",
    b.commit,
    "--reuse",
    prior,
  ];
  const preview = json(name, publish);
  assert.deepEqual(preview.index, { built: 1, reused: 1, removed: 0 });
  assert.deepEqual(preview.sources, first.sources);
  assert.deepEqual(json(name, [...publish, "--output", fresh]), preview);
  approvePair(clean, b.commit, files, repo.root);
  assert.deepEqual(
    readFileSync(fresh + ".keywords"),
    readFileSync(clean + ".keywords"),
  );
  const blob = execFileSync(
    "git",
    ["cat-file", "blob", b.commit + ":" + guide],
    { cwd: repo.root, env: cleanEnv, timeout: 5000 },
  );
  assert.deepEqual(blob, Buffer.from(next));
  const browserChecks = agentsOnly
    ? undefined
    : await checkedEvidence(clean, undefined, 0, "independent", "Freshmarker");
  for (const launcher of launchers) {
    const run = (q) =>
      json(launcher, ["query", q, "--repository", "--catalog", fresh]);
    assert.equal(run("Freshmarker").evidence[0].git.commit, b.commit);
    assert.deepEqual(run("orchid").claims, []);
    refused(launcher, [old, "--repository"], 3);
  }
  await verify(fresh, {
    pin: b,
    ids,
    programs: programs(),
    browserChecks,
    cases: [
      hit("Freshmarker", 1001),
      ...misses.map((q) => hit(q, null)),
      hit("orchid", null),
    ],
  });
  if (browserChecks) assert.equal(browserChecks.size, 0);
  console.log(
    "Lifecycle",
    launchers.join(" + "),
    "A withdrawn with open readers, B verified from raw blob at line 1001, 1 rebuilt, 1 reused, old term absent.",
  );
}

async function verifySections() {
  const repo = repository(mkdtempSync(join(dir, "Guide lab ")));
  const term = "Finalmarker";
  const files = new Map();
  const rows = Array(1000).fill("Crème 🍐.");
  for (const [word, line] of edgeLines) rows[line - 1] = word + ".";
  rows[331] = "## Début";
  rows[666] = "### Suite";
  const prefix = rows.join("\r\n") + "\r\n";
  const text = prefix + term + ".";
  assert.equal(splitPassages("guide", text).length, 1001);
  for (let i = 0; i < 21; i++) {
    const path = "docs/guide-" + String(i).padStart(2, "0") + ".md";
    const body = i === 20 ? text : "Other guide.";
    repo.stage(path, body);
    files.set(path, { path, text: body });
  }
  repo.stage("outside.md", "Zinnia grows.");
  const pin = repo.commit("Not selected.");
  const blob = execFileSync(
    "git",
    ["cat-file", "blob", pin.commit + ":docs/guide-20.md"],
    { cwd: repo.root, env: cleanEnv, timeout: 5000 },
  );
  assert.deepEqual(blob, Buffer.from(text));
  let first;
  for (const scenario of ["withdraw", "restart"]) {
    const path = join(dir, scenario + " section agent.json");
    const selection = approvePair(path, pin.commit, files, repo.root);
    const ids = selection.sources.map((s) => s.id);
    const programs = Object.fromEntries(
      selection.sources.map((s) => [s.id, files.get(s.path)]),
    );
    const journey = {
      term,
      observations: {},
      edges: new Map(),
      empty: {},
      misses: [],
    };
    let browserChecks;
    if (!agentsOnly) {
      const browserPath = join(dir, scenario + " section browser.json");
      assert.deepEqual(
        approvePair(browserPath, pin.commit, files, repo.root),
        selection,
      );
      browserChecks = await browserSession(browserPath, scenario, term);
    }
    for (const name of launchers) {
      const run = (q) =>
        json(name, ["query", q, "--catalog", path, "--repository"]);
      journey.observations[name] = run(term);
      for (const word of edgeLines.keys()) {
        const result = run(word);
        if (journey.edges.has(word))
          assert.deepEqual(result, journey.edges.get(word));
        journey.edges.set(word, result);
      }
      journey.empty[name] = Object.fromEntries(misses.map((q) => [q, run(q)]));
      refused(name, [path, "--source", "hidden"], 3, term);
    }
    await verify(path, {
      journey,
      browserChecks,
      pin,
      ids,
      programs,
      cases: [
        { query: term, scope: "repository", expectedId: ids[20], line: 1001 },
        ...Array.from(edgeLines, ([query, line]) => ({
          query,
          scope: "repository",
          expectedId: ids[20],
          line,
        })),
        ...misses.map((query) => ({ query, scope: "repository", line: null })),
        { query: term, source_ids: ["hidden"], status: 404 },
      ],
    });
    if (browserChecks) assert.equal(browserChecks.size, 0);
    assert.deepEqual(journey.boundaries, [401, 403]);
    assert.deepEqual(journey.withdrawn, [404, 404, true]);
    assert.equal(journey.disconnected, 0);
    assert.deepEqual(journey.misses, misses);
    const body = journey.observations.http;
    first ??= body;
    assert.deepEqual(body, first);
    const [hit] = body.evidence;
    assert.equal(
      hit.source_sha256,
      createHash("sha256").update(blob).digest("hex"),
    );
    assert.equal(hit.start_byte, Buffer.byteLength(prefix));
    assert.equal(hit.end_byte, blob.length);
    assert.equal(
      blob.subarray(hit.start_byte, hit.end_byte).toString(),
      term + ".",
    );
    for (const name of launchers) {
      assert.deepEqual(journey.observations[name], body);
      refused(name, [path, "--repository"], 3, term);
    }
    console.log(
      "Sections",
      scenario,
      pin.commit,
      hit.git.path,
      hit.line,
      hit.start_byte,
      hit.end_byte,
      hit.text,
      hit.source_sha256,
    );
  }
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
  journey,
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
  if (journey) {
    journey.boundaries = [];
    const management = await fetch(new URL("/eval/v1/sources", url), {
      method: "POST",
      headers: { Authorization: "Bearer " + token },
      signal: AbortSignal.timeout(5000),
    });
    assert.equal(management.status, 404);
    assert.deepEqual(await management.json(), { error: "Not found." });
    for (const [headers, error] of [
      [{}, "Authorization required."],
      [
        { Origin: "http://127.0.0.1", Authorization: "Bearer " + token },
        "Local clients only.",
      ],
    ]) {
      const response = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json", ...headers },
        body: JSON.stringify({
          query: journey.term ?? "orchid",
          scope: "repository",
        }),
        signal: AbortSignal.timeout(5000),
      });
      assert.deepEqual(await response.json(), { error });
      journey.boundaries.push(response.status);
    }
  }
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
  assert.equal(
    mcp[0].result.protocolVersion,
    messages[0].params.protocolVersion,
  );
  assert.equal(mcp[1].result.tools[0].annotations.readOnlyHint, true);
  assert.deepEqual(
    mcp[1].result.tools.map((tool) => tool.name),
    ["context_query"],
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
  const python = pythonQueries(env, url, requests);
  assert.equal(python.length, requests.length);
  for (const [i, { body, status }] of responses.entries()) {
    const { result } = mcp[i + 2];
    if (status === 200) {
      assert.deepEqual(result.structuredContent, body);
      assert.deepEqual(JSON.parse(result.content[0].text), body);
      assert.deepEqual(python[i], body);
      const { query, scope, mode } = requests[i];
      if (journey?.edges?.has(query))
        assert.deepEqual(body, journey.edges.get(query));
      if (journey && scope === "repository" && misses.includes(query)) {
        assert.deepEqual(body, {
          schema_version: "nexus-eval/1",
          route: "lexical",
          status: "insufficient_evidence",
          answer: "",
          claims: [],
          evidence: [],
          warnings: ["No keyword match in the selected sources."],
        });
        for (const name of launchers)
          assert.deepEqual(journey.empty[name][query], body);
        journey.misses.push(query);
      }
      if (
        journey &&
        scope === "repository" &&
        !mode &&
        query === (journey.term ?? "orchid")
      ) {
        Object.assign(journey.observations, {
          http: body,
          python: python[i],
          mcp: result.structuredContent,
        });
      }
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
  if (journey)
    journey.withdrawn = await withdrawAgent(
      path,
      env,
      url,
      agent,
      messages.slice(0, 3),
      journey.observations.http,
      journey.term,
      journey.retire,
    );
  console.log(
    `HTTP, MCP stdio and Python agree on ${requests.length} ${requests.length === 1 ? "case" : "cases"} for ${cases.some((c) => c.mode) ? "repository search including hybrid mode" : "source selection and retrieval"}.`,
  );
}

function pythonQueries(env, url, requests) {
  return execFileSync(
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
}

async function withdrawAgent(
  path,
  env,
  url,
  agent,
  handshake,
  expected,
  term = "orchid",
  retire,
) {
  const proc = spawn(process.execPath, ["stdio.mjs", path], {
    env: agent,
    stdio: ["pipe", "pipe", "inherit"],
    timeout: 15000,
  });
  const exit = once(proc, "exit");
  const lines = createInterface({ input: proc.stdout });
  const ended = once(lines, "close");
  let replies = 0;
  lines.on("line", () => replies++);
  const request = { query: term, scope: "repository" };
  const call = {
    method: "tools/call",
    params: { name: "context_query", arguments: request },
  };
  async function send(message) {
    proc.stdin.write(JSON.stringify({ jsonrpc: "2.0", ...message }) + "\n");
    if (!message.id) return;
    const [line] = await once(lines, "line", {
      signal: AbortSignal.timeout(5000),
    });
    const reply = JSON.parse(line);
    assert.equal(reply.id, message.id);
    return reply.result;
  }
  try {
    for (const message of handshake) await send(message);
    assert.deepEqual(
      (await send({ ...call, id: 3 })).structuredContent,
      expected,
    );
    if (retire) retire();
    else renameSync(path, path + ".withdrawn");
    assert.deepEqual((await send({ id: 4, method: "tools/list" })).tools, []);
    const denial = await send({ ...call, id: 5 });
    assert.deepEqual(denial, {
      isError: true,
      content: [{ type: "text", text: "Source unavailable." }],
    });
    const response = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: "Bearer " + env.NEXUS_EVAL_TOKEN,
      },
      body: JSON.stringify(request),
      signal: AbortSignal.timeout(5000),
    });
    assert.deepEqual(await response.json(), { error: "Source unavailable." });
    const [python] = pythonQueries(env, url, [request]);
    proc.stdin.end();
    assert.equal((await exit)[0], 0);
    await ended;
    assert.equal(replies, 5, "unexpected MCP message before EOF");
    return [response.status, python, denial.isError];
  } finally {
    lines.close();
    proc.kill();
    await exit;
  }
}
