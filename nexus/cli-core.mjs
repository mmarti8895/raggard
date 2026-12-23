import { createInterface } from "node:readline/promises";
import { parseArgs } from "node:util";

export class CliError extends Error {
  constructor(code, message) {
    super(message);
    this.code = code;
  }
}
export function invalid(message) {
  throw new CliError(2, message);
}
export function safe(value) {
  return String(value).replace(
    /[\x00-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]/g,
    "?",
  );
}
export function terminal(
  input = process.stdin,
  output = process.stdout,
  error = process.stderr,
) {
  return {
    interactive: Boolean(input.isTTY && output.isTTY && error.isTTY),
    print: (line) => output.write(line + "\n"),
    error: (line) => error.write(line + "\n"),
    async read(prompt) {
      const reader = createInterface({
        input,
        output,
        terminal: Boolean(input.isTTY),
        historySize: 0,
      });
      const cancel = new AbortController();
      reader.once("close", () => cancel.abort());
      reader.once("SIGINT", () => reader.close());
      try {
        const line = await reader.question(prompt, { signal: cancel.signal });
        reader.close();
        return line;
      } catch {
        return null;
      }
    },
  };
}
const back = Symbol("back");
const quit = Symbol("quit");
function prompts(io) {
  async function ask(label) {
    if (!io.interactive) invalid("Interactive terminal required.");
    const value = await io.read(label + " > ");
    if (value === null || value === ":cancel") throw quit;
    if (value === ":back") throw back;
    return value;
  }
  return {
    ...io,
    ask,
    async confirm(question) {
      return (await ask(question + " [y/N]")).trim().toLowerCase() === "y";
    },
  };
}
function parse(command, args) {
  const options = { help: { type: "boolean", short: "h" } };
  for (const [key, type] of Object.entries(command.options ?? {})) {
    options[key] = {
      type: type === "flag" ? "boolean" : "string",
      multiple: type === "multi",
    };
  }
  let parsed;
  try {
    parsed = parseArgs({ args, options, allowPositionals: true, tokens: true });
  } catch {
    invalid("Invalid arguments. Use raggard " + command.name + " --help.");
  }
  const seen = new Set();
  for (const token of parsed.tokens) {
    if (token.kind === "option" && !options[token.name].multiple) {
      if (seen.has(token.name)) invalid("Duplicate option.");
      seen.add(token.name);
    }
  }
  return parsed;
}
export async function main(
  commands,
  argv,
  streams,
  version = process.versions.node,
) {
  const io = prompts(streams);
  if (Number(version.split(".")[0]) < 24) {
    io.error("Install Node.js 24 or newer and retry.");
    return 4;
  }
  const guided = !argv.length && io.interactive;
  const visible = commands.filter((c) => !c.hidden);
  const menu = visible
    .map((c, i) => i + 1 + "  " + c.title + "  (" + c.name + ")")
    .join("\n");
  do {
    try {
      let args = argv;
      if (guided) {
        io.print(
          "\nRaggard   Local workspace\n\n" +
            menu +
            "\n0  Quit\n:back returns to the menu. :cancel exits.",
        );
        const choice = await io.ask("Choose");
        if (choice === "0") return 0;
        const selected = visible.find((c, i) => String(i + 1) === choice);
        if (!selected) invalid("Choose a listed number.");
        args = selected.choose
          ? await selected.choose(io)
          : [
              ...selected.name.split(" "),
              ...(selected.guide ? await selected.guide(io) : []),
            ];
      }
      if (
        !args.length ||
        (args.length === 1 && ["help", "-h", "--help"].includes(args[0]))
      ) {
        io.print(
          "Raggard   Local workspace\n" +
            commands.map((c) => c.name + "  " + c.title).join("\n") +
            "\nRun raggard COMMAND --help for options.",
        );
        return 0;
      }
      const cmd = commands.find((c) =>
        c.name.split(" ").every((word, i) => args[i] === word),
      );
      if (!cmd) invalid("Unknown command. Use raggard --help.");
      const { values, positionals } = parse(
        cmd,
        args.slice(cmd.name.split(" ").length),
      );
      if (values.help) {
        if (values.json) invalid("Use --help without --json.");
        io.print("raggard " + cmd.usage);
        return 0;
      }
      if (!cmd.arguments && positionals.length)
        invalid("Unexpected argument. Use --help.");
      const result = await cmd.run({
        values,
        positionals,
        io: values.json ? prompts({ ...streams, interactive: false }) : io,
        guided,
      });
      if (result?.server) return 0;
      if (result)
        io.print(values.json ? JSON.stringify(result.data) : result.text);
    } catch (e) {
      if (e === quit) return 0;
      if (e === back) {
        if (guided) continue;
        return 0;
      }
      const known = e instanceof CliError;
      io.error(
        known
          ? (argv[0] === "sources" && e.code === 2 ? "INVALID " : "") +
              e.message
          : "Local operation unavailable. Check prerequisites and retry.",
      );
      if (!guided) return known ? e.code : 4;
    }
  } while (guided);
  return 0;
}
