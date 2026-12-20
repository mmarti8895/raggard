import assert from "node:assert/strict";
import { spawn, execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { once } from "node:events";
import { readFileSync } from "node:fs";
import { createInterface } from "node:readline";
import { fileURLToPath } from "node:url";
import { join } from "node:path";

const cwd = fileURLToPath(new URL("../../", import.meta.url));
const wsl = ["-d", "Ubuntu-24.04", "-u", "raggard", "--exec"];
const python = ["/usr/bin/python3.12", "-I", "-B", "-S"];
const procedure = readFileSync(
  join(cwd, "docs/phase0/execution/postgres-portability-45/REPRODUCE.md"),
  "utf8",
).replaceAll("\r\n", "\n");
assert.equal(
  createHash("sha256").update(procedure).digest("hex"),
  "fb5fd6ce559abcefa26c04e2b8e4164f56a0f1a1ed6a9efdbd105c0087908040",
);
const start = procedure.indexOf("from pathlib import Path\nimport hashlib");
const end = procedure.indexOf(
  "run=tmp/'raggard-resume-02/pgdg16-namespace-portability45'",
  start,
);
const launch = [
  "-c",
  procedure.slice(start, end) +
    "import runpy\nrunpy.run_path('database/tests/lab.py')['launch'](globals())",
];
const options = { cwd, windowsHide: true, timeout: 60000, encoding: "utf8" };

export async function withDatabase(review) {
  const archives = execFileSync(
    "wsl.exe",
    [
      ...wsl,
      "wslpath",
      "-a",
      join(
        process.env.LOCALAPPDATA,
        "Raggard",
        "qualification",
        "native-33",
        "rg-archive33",
      ),
    ],
    options,
  ).trim();
  function verify() {
    const report = execFileSync(
      "wsl.exe",
      [
        ...wsl,
        "/usr/bin/timeout",
        "55",
        ...python,
        ...launch,
        "check",
        "check",
        archives,
      ],
      options,
    );
    assert.equal(
      report.trim(),
      "original lab, profile, host and archives verified",
    );
  }
  verify();
  const enter =
    "import os,sys; os.execv('/usr/bin/unshare',['unshare','--map-root-user','--mount','--net','--fork','--kill-child',*sys.argv[1:-1],os.readlink('/proc/self/ns/mnt'),os.readlink('/proc/self/ns/net'),sys.argv[-1]])";
  const child = spawn(
    "wsl.exe",
    [
      ...wsl,
      "/usr/bin/timeout",
      "235",
      ...python,
      "-c",
      enter,
      ...python,
      ...launch,
      archives,
    ],
    {
      cwd,
      windowsHide: true,
      timeout: 240000,
      stdio: ["pipe", "pipe", "inherit"],
    },
  );
  const exit = once(child, "exit");
  const lines = createInterface({ input: child.stdout })[
    Symbol.asyncIterator
  ]();
  async function read() {
    const { value, done } = await lines.next();
    assert.equal(done, false, "PostgreSQL lab stopped");
    return value;
  }
  let busy = false;
  async function send(message) {
    assert.equal(busy, false, "One outstanding request per lab");
    busy = true;
    const frame = JSON.stringify(message);
    assert.ok(Buffer.byteLength(frame) < 32768);
    child.stdin.write(frame + "\n");
    const started = performance.now();
    const timeout = AbortSignal.timeout(5000);
    const raw = await Promise.race([read(), once(timeout, "abort")]);
    timeout.throwIfAborted();
    assert.ok(
      performance.now() - started < 5000,
      "Database reply arrived too late",
    );
    const response = JSON.parse(raw);
    busy = false;
    return response;
  }
  try {
    const scripts = Object.fromEntries(
      ["001_projection.sql", "002_rank.sql", "refresh.sql", "revoke.sql"].map(
        (name) => [name, readFileSync(join(cwd, "database", name), "utf8")],
      ),
    );
    child.stdin.write(JSON.stringify([scripts, "journey"]) + "\n");
    for (const expected of [
      "49 host paths verified, 26 staged replacements, 26 lab files verified",
      "driver-pre passed",
      "ns-pre passed",
      "index-pre passed",
      "ready",
    ])
      assert.equal(await read(), expected);
    await review(send);
    const receipt = await send(["stop"]);
    assert.deepEqual(receipt.stops, ["reaped"]);
    assert.deepEqual(await exit, [0, null]);
    console.log(
      "Private PostgreSQL",
      receipt.checks.length,
      "operations",
      receipt.stops,
    );
  } finally {
    child.stdin.end();
    await exit;
    verify();
  }
}
