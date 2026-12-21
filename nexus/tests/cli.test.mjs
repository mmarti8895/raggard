import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
const path = fileURLToPath(new URL("../cli.mjs", import.meta.url));
test("redirected invocation displays help without waiting", () => {
  const result = spawnSync(process.execPath, [path], {
    encoding: "utf8",
    timeout: 5000,
  });
  assert.match(result.stdout, /Raggard.*local/i);
  assert.equal(result.status, 0);
});
import { main, terminal, safe } from "../cli-core.mjs";
import { open } from "../cli.mjs";
import { PassThrough } from "node:stream";
import { once } from "node:events";

test("basic browser binds a loopback port without loading search dependencies", async (t) => {
  let address;
  const { server } = await open.run({
    io: {
      print: (value) => (address = value.split("\n")[0].split(" ").at(-1)),
    },
  });
  t.after(() => server.close());
  assert.match(address, /^http:\/\/127\.0\.0\.1:\d+$/);
  const response = await fetch(address, { signal: AbortSignal.timeout(3000) });
  assert.match(await response.text(), /Raggard/);
});
test("terminal has no stored history and handles EOF and Ctrl+C", async () => {
  const input = new PassThrough(),
    output = new PassThrough();
  const io = terminal(input, output, output);
  io.error("error");
  io.print("line");
  assert.match(output.read().toString(), /error\nline/);
  const end = io.read("test");
  input.end();
  assert.equal(await end, null);
  const keys = new PassThrough();
  keys.isTTY = true;
  const read = terminal(keys, output, output).read("test");
  keys.write("\x03");
  assert.equal(await read, null);
});
test("prompt and explicit invocation share validation without echoing private input", async () => {
  const messages = [];
  const run = (args = [], answers = [], version) =>
    main(
      [openCommand, action],
      args,
      {
        interactive: true,
        read: async () => answers.shift(),
        print: (s) => messages.push(s),
        error: (s) => messages.push(s),
      },
      version,
    );
  const action = {
    name: "try",
    options: { json: "flag", source: "multi", mode: "value" },
    usage: "try --mode VALUE",
    guide: async (io) => ["--mode", await io.ask("Mode")],
    async run({ io, values }) {
      if (values.mode === "crash") throw Error("private!");
      if (values.mode === "confirm") await io.confirm("Confirm?");
      return { text: safe(values.mode), data: values.source };
    },
  };
  const openCommand = { ...open, run: async () => ({ server: true }) };
  assert.equal(await run([], ["1"]), 0);
  assert.equal(
    await run([], ["?", "2", ":back", "2", "confirm", "y", "2", "normal", "0"]),
    0,
  );
  assert.ok(messages.includes("normal"));
  assert.equal(await run([], [null]), 0);
  assert.equal(await run(["try", "--mode", "confirm"], [":back"]), 0);
  assert.equal(await run(["try", "--mode", "confirm", "--json"]), 2);
  assert.equal(await run(["try", "--mode", "crash"]), 4);
  assert.equal(await run(["try", "--mode", "one", "--mode", "two"]), 2);
  assert.equal(
    await run(["try", "--json", "--source", "one", "--source", "two"]),
    0,
  );
  assert.ok(messages.includes('["one","two"]'));
  assert.equal(await run(["open", "--bad"]), 2);
  assert.equal(await run(["open", "oops"]), 2);
  assert.equal(await run(["try", "--help"]), 0);
  assert.equal(await run(["unknown"]), 2);
  assert.equal(await run([], [], "20.0.0"), 4);
  assert.equal(safe("a\x1b[0m\n"), "a?[0m?");
  assert.ok(!messages.join("").includes("private!"));
});
test("private terminal accepts a line", async () => {
  const input = new PassThrough(),
    output = new PassThrough();
  input.isTTY = output.isTTY = true;
  const io = terminal(input, output, output);
  assert.equal(io.interactive, true);
  const reply = io.read("Choose");
  input.write("Hello\r");
  assert.equal(await reply, "Hello");
});
test("help cannot disguise extra switches or break JSON output", async () => {
  const action = { name: "doctor", options: { json: "flag" } };
  const io = { interactive: false, print: assert.fail, error: () => {} };
  for (const args of [
    ["--help", "--token", "bad"],
    ["doctor", "--json", "--help"],
  ])
    assert.equal(await main([action], args, io), 2);
});
