import { test } from "node:test";
import http from "node:http";
import assert from "node:assert/strict";
import { Readable } from "node:stream";
import { fileURLToPath } from "node:url";

test("JavaScript parser accepts data on stdin and returns only matching lines", async (t) => {
  const request = JSON.stringify({
    query: "compute",
    navigation: "call",
    files: [
      { text: "throw Error('never execute');\ncompute();", extension: ".mjs" },
    ],
  });
  t.mock.getter(process, "stdin", () => Readable.from([request]));
  const log = t.mock.method(console, "log", () => {});
  await import("../agents/parse-javascript.mjs");
  assert.deepEqual(
    log.mock.calls.map(({ arguments: args }) => args),
    [["[[2]]"]],
  );
});

test("launchers use the operator catalog and HTTP stays on IPv4 loopback", async (t) => {
  const args = process.argv;
  const env = process.env;
  process.argv = [
    "node",
    "launcher",
    fileURLToPath(new URL("../example.json", import.meta.url)),
  ];
  process.env = { ...env, NEXUS_EVAL_TOKEN: "a".repeat(32) };
  t.after(() => {
    process.argv = args;
    process.env = env;
  });
  const log = t.mock.method(console, "log", () => {});
  const listen = t.mock.method(
    http.Server.prototype,
    "listen",
    function (port, host, ready) {
      this.address = () => ({ port });
      ready();
    },
  );
  await import("../http.mjs");
  process.argv.push("8876");
  await import("../http.mjs?port");
  assert.deepEqual(
    listen.mock.calls.map((c) => c.arguments.slice(0, 2)),
    [
      [8767, "127.0.0.1"],
      [8876, "127.0.0.1"],
    ],
  );
  assert.equal(
    log.mock.calls[0].arguments[0],
    "http://127.0.0.1:8767/eval/v1/query",
  );
  const stdin = t.mock.getter(process, "stdin", () => Readable.from([]));
  await import("../stdio.mjs");
  assert.equal(stdin.mock.callCount(), 1);
});
