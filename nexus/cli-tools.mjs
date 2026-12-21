import { spawnSync } from "node:child_process";
import { existsSync, lstatSync, readFileSync } from "node:fs";
import { dirname, join, delimiter, isAbsolute } from "node:path";
import { modelDirectory, potion } from "./agents/potion.mjs";

export const root = dirname(import.meta.dirname);
export const windows = process.platform === "win32";
export const pythonAt = (project, win = windows) =>
  join(project, ".venv", win ? "Scripts/python.exe" : "bin/python");
export function npmAt(node = process.execPath, win = windows) {
  return join(
    dirname(node),
    win ? "." : "../lib",
    "node_modules/npm/bin/npm-cli.js",
  );
}
export function environment(source = process.env) {
  const env = {};
  for (const [name, value] of Object.entries(source)) {
    if (
      /^(systemroot|windir|comspec|localappdata|appdata|userprofile|home|tmp|temp|tmpdir|lang|lc_all)$/i.test(
        name,
      )
    )
      env[name] = value;
    if (/^path$/i.test(name))
      env.PATH = value.split(delimiter).filter(isAbsolute).join(delimiter);
  }
  return env;
}
export function probe(exe, args, cwd) {
  return (
    spawnSync(exe, args, {
      cwd,
      env: environment(),
      timeout: 10000,
      stdio: "ignore",
      windowsHide: true,
    }).status === 0
  );
}
export function directory(path) {
  const entry = lstatSync(path, { throwIfNoEntry: false });
  if (!entry) return "absent";
  return entry.isDirectory() ? "present" : "conflict";
}
export const checkPython = `
import sys, tomllib, importlib.metadata as metadata, json
from pathlib import Path
root = Path.cwd()
if sys.version_info[:2] != (3,12) or Path(sys.prefix) != root/'.venv':
    sys.exit(1)
project = tomllib.loads(Path('pyproject.toml').read_text(encoding='utf8'))['project']
dist = metadata.distribution('raggard')
if dist.version != project['version'] or json.loads(dist.read_text('direct_url.json'))['url'] != root.as_uri():
    sys.exit(1)
for spec in project['optional-dependencies']['qualification']:
    name, version = spec.split('==')
    if metadata.version(name.split('[')[0]) != version:
        sys.exit(1)
import raggard.v1.cli, pydantic, jwt, cryptography
if not Path(raggard.v1.cli.__file__).resolve().is_relative_to(root/'src'):
    sys.exit(1)
`;
export function inspect(project, checks, run = probe) {
  const nexus = join(project, "nexus");
  if (!checks && directory(nexus) !== "present") return "conflict";
  const target = checks ? join(project, ".venv") : join(nexus, "node_modules");
  const state = directory(target);
  if (state !== "present") return state;
  if (checks)
    return run(pythonAt(project), ["-I", "-B", "-c", checkPython], project)
      ? "ready"
      : "conflict";
  try {
    const read = (path) => JSON.parse(readFileSync(path, "utf8"));
    const lock = read(join(nexus, "package-lock.json"));
    for (const [path, entry] of Object.entries(lock.packages)) {
      if (!path || entry.optional) continue;
      if (read(join(nexus, path, "package.json")).version !== entry.version)
        return "conflict";
    }
    if (
      run(
        process.execPath,
        [
          "--input-type=module",
          "-e",
          'import "acorn"; import "@huggingface/tokenizers"',
        ],
        nexus,
      )
    )
      return "ready";
  } catch {
    return "conflict";
  }
  return "conflict";
}
export function diagnose(
  project = root,
  run = probe,
  models = modelDirectory(),
  load = potion.load,
) {
  const data = {
    browser: "ready",
    npm: run(
      process.execPath,
      [npmAt(), "--logs-max=0", "--no-update-notifier", "--version"],
      project,
    )
      ? "ready"
      : "install npm with Node",
    git: run("git", ["--no-lazy-fetch", "--version"], project)
      ? "ready"
      : "install Git with local-only object reads",
    uv: run("uv", ["--version"], project)
      ? "ready"
      : "install uv for setup --checks",
    python: run(
      "uv",
      [
        "python",
        "find",
        "--no-config",
        "--offline",
        "--no-python-downloads",
        "3.12",
      ],
      project,
    )
      ? "ready"
      : "check uv and Python 3.12",
  };
  for (const checks of [false, true]) {
    const state = inspect(project, checks, run);
    data[checks ? "checks" : "search"] =
      state === "absent"
        ? "run setup" + (checks ? " --checks" : "")
        : state === "ready"
          ? "ready"
          : "conflict, inspect the existing installation";
  }
  data.embeddings = "optional, prepare the pinned model";
  if (existsSync(models)) {
    try {
      load(models);
      data.embeddings = "ready";
    } catch {
      data.embeddings = "unavailable, check packages and model integrity";
    }
  }
  return {
    data,
    text: [
      "Local readiness only. No production approval.",
      ...Object.entries(data).map(([k, v]) => k + "  " + v),
    ].join("\n"),
  };
}
export const doctor = {
  name: "doctor",
  title: "Check this computer",
  usage: "doctor [--json]",
  options: { json: "flag" },
  run: () => diagnose(),
};
