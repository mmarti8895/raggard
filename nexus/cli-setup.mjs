import {
  closeSync,
  openSync,
  unlinkSync,
  lstatSync,
  existsSync,
} from "node:fs";
import { dirname, join } from "node:path";
import { devNull } from "node:os";
import { spawn } from "node:child_process";
import { CliError, invalid, safe } from "./cli-core.mjs";
import { inspect, root, environment, npmAt, probe } from "./cli-tools.mjs";

export function installEnv(exe, cwd) {
  const env = environment();
  if (exe === "uv") env.UV_PROJECT_ENVIRONMENT = join(cwd, ".venv");
  return env;
}
export async function install(
  exe,
  args,
  cwd,
  timeout = 300000,
  signals = process,
) {
  const env = installEnv(exe, cwd);
  const child = spawn(exe, args, {
    cwd,
    env,
    stdio: "ignore",
    windowsHide: true,
  });
  let stopped = false;
  function cancel() {
    stopped = true;
    child.kill("SIGKILL");
  }
  signals.on("SIGINT", cancel);
  signals.on("SIGTERM", cancel);
  const timer = setTimeout(cancel, timeout);
  try {
    const status = await new Promise((resolve) => {
      child.once("error", () => resolve(null));
      child.once("close", resolve);
    });
    return !stopped && status === 0;
  } finally {
    clearTimeout(timer);
    signals.off("SIGINT", cancel);
    signals.off("SIGTERM", cancel);
  }
}
export async function prepare(
  { values, io },
  project = root,
  run = install,
  check = inspect,
  available = probe,
) {
  if (!io.interactive) invalid("Run setup in a private terminal.");
  const checks = Boolean(values.checks);
  const name = checks ? "Request checks" : "Nexus";
  const cwd = checks ? project : join(project, "nexus");
  const target = checks ? ".venv" : "node_modules";
  const lock = join(cwd, ".raggard-setup.lock");
  const recovery =
    " Run doctor and inspect " +
    target +
    " before retrying. Use a fresh checkout if unsure.";
  const conflict = () => new CliError(6, name + " setup conflict." + recovery);
  if (existsSync(lock)) throw conflict();
  const state = check(project, checks);
  if (state === "ready")
    return { text: name + " ready. No installation needed." };
  if (state !== "absent") throw conflict();
  function verifyOwner() {
    if (checks) {
      for (let parent = dirname(project); ; parent = dirname(parent)) {
        if (
          lstatSync(join(parent, "pyproject.toml"), { throwIfNoEntry: false })
        )
          throw new CliError(
            6,
            "Another Python project encloses this checkout. Use a standalone checkout for setup --checks.",
          );
        if (dirname(parent) === parent) break;
      }
    }
    const inputs = checks
      ? ["pyproject.toml", "uv.lock"]
      : ["package.json", "package-lock.json"];
    if (
      !inputs.every((file) =>
        lstatSync(join(cwd, file), { throwIfNoEntry: false })?.isFile(),
      ) ||
      (!checks && existsSync(join(cwd, ".npmrc")))
    )
      throw conflict();
  }
  verifyOwner();
  const exe = checks ? "uv" : process.execPath;
  const args = checks
    ? [
        "sync",
        "--no-config",
        "--project",
        project,
        "--frozen",
        "--extra",
        "qualification",
        "--no-dev",
        "--no-python-downloads",
      ]
    : [
        npmAt(),
        "ci",
        "--prefix",
        cwd,
        "--workspaces=false",
        "--ignore-scripts",
        "--no-audit",
        "--no-fund",
        "--no-update-notifier",
        "--userconfig",
        devNull,
      ];
  if (
    !available(
      exe,
      checks
        ? ["--version"]
        : [npmAt(), "--logs-max=0", "--no-update-notifier", "--version"],
      cwd,
    )
  )
    throw new CliError(
      4,
      name +
        " needs " +
        (checks ? "uv and Python 3.12" : "npm") +
        ". Run doctor.",
    );
  io.print(
    name +
      " will download locked packages if needed and write to " +
      safe(join(cwd, target)),
  );
  if (!(await io.confirm("Install now?"))) return;
  verifyOwner();
  try {
    closeSync(openSync(lock, "wx", 0o600));
  } catch {
    throw conflict();
  }
  try {
    if (check(project, checks) !== "absent") throw conflict();
    if (!(await run(exe, args, cwd)) || check(project, checks) !== "ready")
      throw new CliError(4, name + " setup stopped or failed." + recovery);
    return { text: name + " ready." };
  } finally {
    unlinkSync(lock);
  }
}
export const setup = {
  name: "setup",
  title: "Set up local tools",
  usage: "setup [--checks] (interactive only)",
  options: { checks: "flag" },
  run: prepare,
};
export async function toolsMenu(io) {
  const choice = await io.ask(
    "1 Check this computer, 2 Set up search, 3 Set up request checks",
  );
  if (choice === "1") return ["doctor"];
  if (choice === "2") return ["setup"];
  if (choice === "3") return ["setup", "--checks"];
  invalid("Choose 1, 2 or 3.");
}
