import { execFile } from "node:child_process";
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
  if (command === "query" && target && !id && source && !version && !input) {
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
      fields[pair.slice(0, separator)] = pair.slice(separator + 1);
    }
    return {
      verbs: ["node", "run", "--resource=" + id],
      body: { version, input: fields },
    };
  }
  invalid("Check the arguments with raggard check --help.");
}

async function run(
  { positionals, values, guided },
  { directory: state = directory, execFile: execute = execFile } = {},
) {
  if (guided && !positionals.length) return;
  const { verbs, body } = request(positionals, values);
  if (state(join(root, ".venv")) !== "present")
    throw new CliError(4, "Validator unavailable. Run raggard setup --checks.");
  const script =
    checkPython + "\nfrom raggard.v1.cli import main\nraise SystemExit(main())";
  const data = await new Promise((resolve, reject) => {
    const child = execute(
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
      (error, stdout) => {
        if (error) reject(error);
        else resolve(stdout);
      },
    );
    child.stdin.on("error", reject);
    child.stdin.end(JSON.stringify(body));
  });
  const result = JSON.parse(data);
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
