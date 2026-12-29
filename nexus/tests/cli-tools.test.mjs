import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { join } from "node:path";

test("doctor reports local feature readiness without contacting providers", () => {
  const result = spawnSync(
    process.execPath,
    [join(import.meta.dirname, "../cli.mjs"), "doctor", "--json"],
    { encoding: "utf8", timeout: 20000 },
  );
  assert.equal(result.status, 0, result.stderr);
  assert.equal(JSON.parse(result.stdout).browser, "ready");
});
import {
  diagnose,
  inspect,
  environment,
  pythonAt,
  npmAt,
  doctor,
} from "../cli-tools.mjs";
import { tmpdir } from "node:os";
import { mkdtempSync, mkdirSync, rmSync, writeFileSync } from "node:fs";
test("offline checks distinguish missing, broken and healthy installs", (t) => {
  const project = mkdtempSync(join(tmpdir(), "cli tools "));
  t.after(() => rmSync(project, { recursive: true, force: true }));
  const nexus = join(project, "nexus"),
    modules = join(nexus, "node_modules");
  const no = () => false,
    yes = () => true;
  assert.match(diagnose(project, no, project + "absent").text, /conflict/);
  // Cover both readiness outcomes independent of what Python/uv happen to
  // be installed on the machine running the tests.
  const syntheticReady = diagnose(project, yes, project + "absent").data;
  for (const tool of ["npm", "git", "uv", "python"])
    assert.equal(syntheticReady[tool], "ready");
  mkdirSync(nexus);
  const missing = diagnose(project, no, project, () => {
    throw Error();
  });
  assert.match(missing.text, /run setup --checks/);
  assert.match(missing.text, /integrity/);
  mkdirSync(join(project, ".venv"));
  mkdirSync(modules);
  assert.match(diagnose(project, no, project, yes).text, /conflict/);
  assert.equal(inspect(project, true, yes), "ready");
  writeFileSync(
    join(nexus, "package-lock.json"),
    JSON.stringify({
      packages: { "": {}, "node_modules/a": { version: "1" } },
    }),
  );
  mkdirSync(join(modules, "a"));
  const file = join(modules, "a/package.json");
  writeFileSync(file, '{"version":"0"}');
  assert.equal(inspect(project, false, yes), "conflict");
  writeFileSync(file, '{"version":"1"}');
  assert.equal(inspect(project, false, no), "conflict");
  assert.equal(inspect(project, false, yes), "ready");
  const fileTarget = join(project, "bad");
  mkdirSync(fileTarget);
  writeFileSync(join(fileTarget, ".venv"), "");
  assert.equal(inspect(fileTarget, true, no), "conflict");
  assert.ok(pythonAt(project, false).endsWith("python"));
  assert.ok(pythonAt(project, true).endsWith("python.exe"));
  for (const win of [true, false])
    assert.ok(npmAt(process.execPath, win).endsWith("npm-cli.js"));
  assert.deepEqual(
    environment({
      UV_PROJECT: "bad",
      NPM_CONFIG_PREFIX: "bad",
      Path: ".",
      HOME: project,
    }),
    { PATH: "", HOME: project },
  );
  assert.equal(doctor.run().data.browser, "ready");
});
test("setup rejects redirected installs", () => {
  const result = spawnSync(
    process.execPath,
    [join(import.meta.dirname, "../cli.mjs"), "setup"],
    { encoding: "utf8", timeout: 10000 },
  );
  assert.equal(result.status, 2);
  assert.match(result.stderr, /terminal/);
});
import { prepare, install, installEnv, toolsMenu } from "../cli-setup.mjs";
import { EventEmitter } from "node:events";
import { main } from "../cli-core.mjs";
import { commands } from "../cli.mjs";
import { existsSync } from "node:fs";
test("tools menu covers both targets and returns to main", async () => {
  const options = commands.filter((x) => !x.hidden);
  const answers = [
    String(options.findIndex((x) => x.name === "doctor") + 1),
    "1",
    "0",
  ];
  const logs = [];
  assert.equal(
    await main(commands, [], {
      interactive: true,
      read: async () => answers.shift(),
      print: (s) => logs.push(s),
    }),
    0,
  );
  assert.match(logs.join(""), /Local readiness/);
  for (const [value, expected] of [
    ["2", ["setup"]],
    ["3", ["setup", "--checks"]],
  ])
    assert.deepEqual(await toolsMenu({ ask: () => value }), expected);
  await assert.rejects(toolsMenu({ ask: () => "" }), { code: 2 });
});
test("setup requires consent and refuses races or partial installs", async (t) => {
  const dir = mkdtempSync(join(tmpdir(), "setup "));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const yes = () => true,
    no = () => false;
  const io = {
    interactive: true,
    print: (s) => assert.match(s, /download/),
    confirm: yes,
  };
  for (const checks of [false, true]) {
    const cwd = checks ? dir : join(dir, "nexus");
    mkdirSync(cwd, { recursive: true });
    const lock = join(cwd, ".raggard-setup.lock");
    const invoke = (run = yes, check = () => "absent", available = yes) =>
      prepare({ values: { checks }, io }, dir, run, check, available);
    await assert.rejects(invoke(), { code: 6 });
    for (const name of checks
      ? ["pyproject.toml", "uv.lock"]
      : ["package.json", "package-lock.json"])
      writeFileSync(join(cwd, name), "");
    await assert.rejects(invoke(yes, undefined, no), { code: 4 });
    assert.match((await invoke(no, () => "ready")).text, /No installation/);
    await assert.rejects(
      invoke(no, () => "conflict"),
      { code: 6 },
    );
    io.confirm = no;
    assert.equal(await invoke(), undefined);
    io.confirm = () => {
      writeFileSync(lock, "");
      return true;
    };
    await assert.rejects(invoke(), { code: 6 });
    io.confirm = yes;
    await assert.rejects(invoke(), { code: 6 });
    rmSync(lock);
    const race = ["absent", "present"];
    await assert.rejects(
      invoke(no, () => race.shift()),
      { code: 6 },
    );
    await assert.rejects(invoke(no), { code: 4 });
    await assert.rejects(invoke(yes), { code: 4 });
    let installed = false;
    const result = await invoke(
      async (exe, args, path) => {
        assert.equal(path, cwd);
        assert.ok(args.includes(checks ? "--frozen" : "--ignore-scripts"));
        await assert.rejects(invoke(), { code: 6 });
        return (installed = true);
      },
      () => (installed ? "ready" : "absent"),
    );
    assert.match(result.text, /ready/);
    assert.equal(existsSync(lock), false);
  }
});
test("install reaps an interrupted, timed out or missing child", async () => {
  const events = new EventEmitter();
  const args = ["-e", "setInterval(()=>{},10000)"];
  const task = install(process.execPath, args, process.cwd(), 10000, events);
  events.emit("SIGINT");
  assert.equal(await task, false);
  assert.equal(events.listenerCount("SIGINT"), 0);
  assert.equal(await install(process.execPath, args, process.cwd(), 10), false);
  assert.equal(
    await install("missing-executable-rg", [], process.cwd()),
    false,
  );
  assert.equal(
    await install(process.execPath, ["--version"], process.cwd()),
    true,
  );
});
test("setup never joins a parent Python workspace, even after consent", async (t) => {
  const parent = mkdtempSync(join(tmpdir(), "workspace "));
  t.after(() => rmSync(parent, { force: true, recursive: true }));
  const dir = join(parent, "child");
  mkdirSync(dir);
  assert.equal(
    installEnv("uv", dir).UV_PROJECT_ENVIRONMENT,
    join(dir, ".venv"),
  );
  for (const name of ["pyproject.toml", "uv.lock"])
    writeFileSync(join(dir, name), "");
  let count = 0;
  const io = {
    interactive: true,
    print() {},
    confirm() {
      count++;
      writeFileSync(
        join(parent, "pyproject.toml"),
        '[tool.uv.workspace]\nmembers = ["child"]',
      );
      return true;
    },
  };
  const attempt = () =>
    prepare(
      { io, values: { checks: true } },
      dir,
      assert.fail,
      undefined,
      () => true,
    );
  await assert.rejects(attempt(), { code: 6 });
  await assert.rejects(attempt(), { code: 6 });
  assert.equal(count, 1);
});
