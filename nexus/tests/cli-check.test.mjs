import assert from "node:assert/strict";
import { EventEmitter } from "node:events";
import { test } from "node:test";
import { main } from "../cli-core.mjs";
import { check } from "../cli-check.mjs";
import { pythonAt, root } from "../cli-tools.mjs";

const question = "Where is token redaction implemented?";
const query = ["query", question, "--source", "repo-123"];
const node = [
  "node",
  "run",
  "security.threat-analysis",
  "--version",
  "1.2.0",
  "--input",
  "event_id=evt-123",
];
const queryResult = {
  validated: true,
  operation: "query",
  path: "/v1/query",
  method: "POST",
};
const nodeResult = {
  validated: true,
  operation: "node_run",
  path: "/v1/nodes/{id}/runs",
  method: "POST",
};

async function invoke(args, answers = [], options = {}) {
  const stdout = [],
    stderr = [],
    prompts = [],
    calls = [];
  const signals = new EventEmitter();
  const command = {
    ...check,
    run: (request) =>
      check.run(request, {
        signals,
        directory: () => "present",
        execFile(exe, argv, config, done) {
          const stdin = new EventEmitter();
          stdin.end = (value) => {
            calls.push({ exe, argv, config, value });
            done(
              null,
              JSON.stringify(argv.includes("query") ? queryResult : nodeResult),
            );
          };
          return { stdin };
        },
        ...options,
      }),
  };
  const code = await main([command], args.length ? ["check", ...args] : [], {
    interactive: answers.length > 0,
    read(prompt) {
      prompts.push(prompt);
      return answers.shift() ?? null;
    },
    print: (line) => stdout.push(line),
    error: (line) => stderr.push(line),
  });
  assert.deepEqual(signals.eventNames(), []);
  return { code, stdout, stderr, prompts, calls };
}

test("guided and explicit README checks send identical private stdin and return only validation metadata", async () => {
  for (const [args, answers, verbs, body, result] of [
    [
      query,
      ["1", question, "repo-123", ""],
      ["query"],
      { query: question, source_ids: ["repo-123"] },
      queryResult,
    ],
    [
      node,
      ["2", "security.threat-analysis", "1.2.0", "event_id", "evt-123", ""],
      ["node", "run", "--resource=security.threat-analysis"],
      { version: "1.2.0", input: { event_id: "evt-123" } },
      nodeResult,
    ],
  ]) {
    const explicit = await invoke([...args, "--json"]);
    assert.equal(explicit.code, 0);
    assert.deepEqual(explicit.stderr, []);
    assert.deepEqual(explicit.stdout, [JSON.stringify(result)]);
    assert.equal(explicit.calls.length, 1);
    const [{ exe, argv, config, value }] = explicit.calls;
    assert.equal(exe, pythonAt(root));
    assert.deepEqual(argv.slice(4), verbs);
    assert.deepEqual(argv.slice(0, 3), ["-I", "-B", "-c"]);
    assert.match(argv[3], /from raggard.v1.cli import main/);
    assert.equal(config.cwd, root);
    assert.equal(config.env.PYTHONPATH, undefined);
    assert.deepEqual(JSON.parse(value), body);
    const guided = await invoke([], ["1", ...answers, "y", "0"]);
    assert.deepEqual(guided.calls, explicit.calls);
    assert.deepEqual(guided.stderr, []);
    assert.equal(guided.stdout.length, 3);
    assert.match(guided.stdout[1], /Validated locally\. Nothing sent\./);
    assert.ok(guided.stdout[1].includes("POST " + result.path));
    assert.ok(
      !guided.stdout.join("").includes(args === node ? "evt-123" : question),
    );
    assert.match(guided.stdout[2], /Local workspace/);
    if (args === node) {
      assert.match(guided.prompts[4], /name/i);
      assert.match(guided.prompts[5], /value/i);
    }
  }
});

test("prompts distinguish data from flags, preserve repeated sources and split values only once", async () => {
  const q = await invoke(
    [],
    ["1", "1", "--help", "--json", "other", "", "y", "0"],
  );
  assert.deepEqual(JSON.parse(q.calls[0].value), {
    query: "--help",
    source_ids: ["--json", "other"],
  });
  assert.match(q.stdout[1], /Nothing sent/);
  const n = await invoke(
    [],
    [
      "1",
      "2",
      "--version",
      "--source",
      "--json",
      "false",
      "count",
      "123",
      "signature",
      "a=b=c",
      "",
      "y",
      "0",
    ],
  );
  assert.deepEqual(n.calls[0].argv.slice(4), [
    "node",
    "run",
    "--resource=--version",
  ]);
  assert.deepEqual(JSON.parse(n.calls[0].value), {
    version: "--source",
    input: { "--json": "false", count: "123", signature: "a=b=c" },
  });
  assert.match(n.stdout[1], /Nothing sent/);
});

test("checking is opt-in and can be backed out of or cancelled", async () => {
  const result = await invoke(
    [],
    [
      "1",
      "invalid",
      "1",
      ":back",
      "1",
      "1",
      "q",
      "id",
      "",
      "n",
      "1",
      "2",
      "node",
      ":cancel",
    ],
  );
  assert.equal(result.code, 0);
  assert.equal(result.stderr.length, 1);
  assert.deepEqual(result.calls, []);
  assert.match((await invoke(["--help"])).stdout[0], /check node run/);
});

test("field names cannot inject separators and incomplete forms cannot check anything", async () => {
  const invalid = await invoke(
    [],
    ["1", "2", "node", "1.2.0", "name=secret", "0"],
  );
  assert.deepEqual(invalid.calls, []);
  assert.equal(invalid.stderr.length, 1);
  assert.doesNotMatch(invalid.stderr.join(""), /secret/);
  const incomplete = await invoke(["query"]);
  assert.equal(incomplete.code, 2);
  assert.deepEqual(incomplete.calls, []);
  const eof = await invoke([], ["1"]);
  assert.equal(eof.code, 0);
  assert.deepEqual(eof.calls, []);
});

test("a missing or broken check environment cannot report successful validation", async () => {
  const missing = await invoke(query, [], { directory: () => "absent" });
  assert.equal(missing.code, 4);
  assert.match(missing.stderr[0], /raggard setup --checks/);
  assert.deepEqual(missing.stdout, []);
  const broken = await invoke(query, [], {
    execFile(exe, argv, config, done) {
      const stdin = new EventEmitter();
      stdin.end = () => done(Error("secret"));
      return { stdin };
    },
  });
  assert.equal(broken.code, 4);
  assert.doesNotMatch(broken.stderr[0], /secret/);
  assert.deepEqual(broken.stdout, []);
});
