import { execFile } from "node:child_process";
import { isDeepStrictEqual } from "node:util";
import { join } from "node:path";
import { CliError, invalid } from "./cli-core.mjs";
import {
  checkPython,
  directory,
  environment,
  pythonAt,
  root,
} from "./cli-tools.mjs";

async function guide(io) {
  const choice = await io.ask("1 Query, 2 Node run");
  const args = [];
  if (choice === "1") {
    const question = await io.ask("Question");
    args.push("query", "--source=" + (await io.ask("Source ID")));
    for (;;) {
      const source = await io.ask("Another source ID (blank to finish)");
      if (!source) break;
      args.push("--source=" + source);
    }
    args.push("--", question);
  } else if (choice === "2") {
    const node = await io.ask("Node ID");
    args.push("node", "run", "--version=" + (await io.ask("Version")));
    let key = await io.ask("Input field name");
    while (key) {
      if (key.includes("=")) invalid("Enter the field name only.");
      args.push("--input=" + key + "=" + (await io.ask("Value")));
      key = await io.ask("Another field name (blank to finish)");
    }
    args.push("--", node);
  } else invalid("Choose 1 or 2.");
  return (await io.confirm("Check locally without sending?")) ? args : [];
}

function request([command, target, id, ...extra], { source, version, input }) {
  if (
    command === "query" &&
    target &&
    id === undefined &&
    source &&
    version === undefined &&
    !input
  ) {
    if (
      source.some((id) => !id.trim()) ||
      new Set(source).size !== source.length
    )
      invalid("Provide unique nonempty source IDs.");
    return { verbs: ["query"], body: { query: target, source_ids: source } };
  }
  if (
    command === "node" &&
    target === "run" &&
    id &&
    !extra.length &&
    version &&
    input &&
    !source
  ) {
    const fields = Object.create(null);
    for (const pair of input) {
      const separator = pair.indexOf("=");
      const key = pair.slice(0, separator);
      const value = pair.slice(separator + 1);
      if (separator < 1 || !key.trim() || !value.trim())
        invalid("Use --input KEY=VALUE with a nonempty name and value.");
      if (Object.hasOwn(fields, key)) invalid("Duplicate input field.");
      if (/^(tenant|principal)([-_]?id)?$/i.test(key))
        invalid("Identity overrides are not allowed.");
      fields[key] = value;
    }
    return {
      verbs: ["node", "run", "--resource=" + id],
      body: { version, input: fields },
    };
  }
  invalid("Check the arguments with raggard check --help.");
}

const unavailable = () =>
  new CliError(4, "Validator unavailable. Run raggard setup --checks.");
const script =
  checkPython + "\nfrom raggard.v1.cli import main\nraise SystemExit(main())";

async function validate(
  verbs,
  payload,
  {
    directory: state = directory,
    execFile: execute = execFile,
    signals = process,
  },
) {
  if (state(join(root, ".venv")) !== "present") throw unavailable();
  let child,
    stopped = false;
  function stop() {
    stopped = true;
    child.kill("SIGKILL");
  }
  try {
    const { error, stdout } = await new Promise((resolve) => {
      child = execute(
        pythonAt(root),
        ["-I", "-B", "-c", script, ...verbs],
        {
          cwd: root,
          env: environment(),
          timeout: 10000,
          maxBuffer: 4096,
          killSignal: "SIGKILL",
          windowsHide: true,
        },
        (error, stdout) => resolve({ error, stdout }),
      );
      signals.on("SIGINT", stop);
      signals.on("SIGTERM", stop);
      child.stdin.on("error", stop);
      child.stdin.end(payload);
    });
    if (stopped)
      throw new CliError(4, "Local validation interrupted. Retry the check.");
    if (error?.killed)
      throw new CliError(4, "Local validation timed out. Retry the check.");
    if (error?.code === 2)
      invalid("Invalid request. Check the fields and try again.");
    if (error) throw unavailable();
    return JSON.parse(stdout);
  } finally {
    signals.off("SIGINT", stop);
    signals.off("SIGTERM", stop);
  }
}

async function run({ positionals, values, guided }, tools = {}) {
  if (guided && !positionals.length) return;
  const { verbs, body } = request(positionals, values);
  const payload = JSON.stringify(body);
  if (Buffer.byteLength(payload) > 65536)
    invalid("Request exceeds 65,536 UTF-8 bytes.");
  const result = await validate(verbs, payload, tools);
  const query = verbs[0] === "query";
  if (
    !isDeepStrictEqual(result, {
      validated: true,
      operation: query ? "query" : "node_run",
      method: "POST",
      path: query ? "/v1/query" : "/v1/nodes/{id}/runs",
    })
  )
    throw unavailable();
  return {
    data: result,
    text:
      "Validated locally. Nothing sent.\n" + result.method + " " + result.path,
  };
}

export const check = {
  name: "check",
  title: "Check a request without sending it",
  usage:
    "check query QUESTION --source ID [--source ID ...] [--json]\n" +
    "raggard check node run NODE --version VERSION --input KEY=VALUE [--input KEY=VALUE ...] [--json]",
  arguments: true,
  options: { source: "multi", version: "value", input: "multi", json: "flag" },
  guide,
  run,
};
