import test from "node:test";
import assert from "node:assert/strict";
import { Readable, Writable } from "node:stream";
import { serveStdio } from "../agents/mcp.mjs";
import { readFileSync } from "node:fs";

const request = (id, method, params) => ({
  jsonrpc: "2.0",
  id,
  method,
  params,
});
const initialize = request(0, "initialize", {
  protocolVersion: "2025-06-18",
  capabilities: {},
  clientInfo: { name: "fixture", version: "1" },
});
const ready = request(undefined, "notifications/initialized");
const args = { query: "What is café?", source_ids: ["manual"] };
const call = request("q", "tools/call", {
  name: "context_query",
  arguments: args,
});
const line = (object) => JSON.stringify(object) + "\n";

async function session(
  input,
  query,
  highWaterMark = 65536,
  current,
  repository,
  semantic,
) {
  const replies = [];
  const output = new Writable({
    highWaterMark,
    write(chunk, encoding, done) {
      assert.equal(chunk.at(-1), 10);
      replies.push(JSON.parse(chunk));
      queueMicrotask(done);
    },
  });
  await serveStdio(
    query,
    ["manual", "notes"],
    Readable.from(input),
    output,
    current,
    repository,
    semantic,
  );
  return replies;
}

test("repository keyword scope is advertised only for indexed Git grants and agrees with OpenAPI", async () => {
  const frame = Buffer.from(
    [initialize, ready, request(1, "tools/list")].map(line).join(""),
  );
  const list = async (enabled) =>
    (await session([frame], assert.fail, 65536, () => true, enabled))[1].result
      .tools[0];
  assert.equal((await list(false)).inputSchema.properties.scope, undefined);
  assert.equal((await list(false)).inputSchema.properties.mode, undefined);
  const tool = await list(true);
  const schema = tool.inputSchema;
  const api = JSON.parse(
    readFileSync(new URL("../openapi.json", import.meta.url)),
  ).components.schemas.Query;
  assert.match(tool.description, /repository/);
  assert.deepEqual(schema.required, ["query"]);
  assert.deepEqual(schema.oneOf, [
    { required: ["source_ids"] },
    { required: ["scope"] },
  ]);
  assert.deepEqual(schema.not, { required: ["scope", "navigation"] });
  assert.equal(schema.properties.scope.const, "repository");
  assert.equal(schema.properties.mode.const, "hybrid");
  assert.equal(api.properties.mode.const, "hybrid");
  assert.deepEqual(schema.dependentRequired, { mode: ["scope"] });
  for (const key of ["required", "oneOf", "not", "dependentRequired"])
    assert.deepEqual(schema[key], api[key]);
  assert.equal(api.properties.scope.const, "repository");
});

test("a revoked catalog stops advertising its source IDs", async () => {
  const frame = Buffer.from(
    [initialize, ready, request(1, "tools/list")].map(line).join(""),
  );
  const replies = await session([frame], assert.fail, 65536, () => false);
  assert.deepEqual(replies[1].result.tools, []);
});

test("stdio advertises one read-only query and returns identical structured and text evidence", async () => {
  const result = { status: "complete", answer: "A café.\nNext sentence." };
  const seen = [];
  const stream = Buffer.from(
    [initialize, ready, request(1, "tools/list"), call, request(3, "ping")]
      .map(line)
      .join(""),
  );
  const cut = stream.indexOf("é") + 1;
  const replies = await session(
    [stream.subarray(0, cut), stream.subarray(cut)],
    (input) => {
      seen.push(input);
      return result;
    },
    1,
  );
  assert.deepEqual(seen, [args]);
  assert.deepEqual(
    replies.map((r) => r.id),
    [0, 1, "q", 3],
  );
  assert.equal(replies[0].result.protocolVersion, "2025-06-18");
  assert.deepEqual(replies[0].result.capabilities, { tools: {} });
  assert.equal(replies[1].result.tools.length, 1);
  const [tool] = replies[1].result.tools;
  assert.equal(tool.name, "context_query");
  assert.match(tool.description, /backtick/i);
  assert.match(tool.description, /double quote/i);
  assert.match(tool.description, /dotted names/i);
  assert.equal(tool.annotations.readOnlyHint, true);
  assert.equal(tool.inputSchema.additionalProperties, false);
  assert.deepEqual(tool.inputSchema.required, ["query", "source_ids"]);
  assert.equal(tool.inputSchema.properties.query.maxLength, 500);
  assert.deepEqual(tool.inputSchema.properties.navigation.enum, [
    "definition",
    "call",
    "reference",
  ]);
  assert.match(tool.description, /pinned/i);
  assert.deepEqual(tool.inputSchema.properties.source_ids, {
    type: "array",
    minItems: 1,
    maxItems: 20,
    uniqueItems: true,
    items: { type: "string", enum: ["manual", "notes"] },
  });
  assert.deepEqual(replies[2].result.structuredContent, result);
  assert.deepEqual(replies[2].result.content, [
    { type: "text", text: JSON.stringify(result) },
  ]);
  assert.deepEqual(replies[3], { jsonrpc: "2.0", id: 3, result: {} });
});

test("negotiates supported version, enforces initialization, and ignores notifications", async () => {
  const messages = [
    ready,
    call,
    request(1, "initialize"),
    request(2, "initialize", { protocolVersion: 3 }),
    request(3, "initialize", {
      ...initialize.params,
      protocolVersion: "unknown",
    }),
    call,
    ready,
    initialize,
    request(undefined, "tools/call", call.params),
    request(undefined, "notifications/cancelled"),
    request(4, "missing"),
    request(5, "tools/call"),
    request(6, "tools/call", { name: "write" }),
    request(7, "tools/call", { name: "context_query" }),
  ];
  const responses = await session(messages.map(line), assert.fail);
  assert.deepEqual(
    responses.map((r) => r.id),
    ["q", 1, 2, 3, "q", 0, 4, 5, 6, 7],
  );
  assert.equal(responses[3].result.protocolVersion, "2025-06-18");
  assert.deepEqual(
    responses.filter((r) => r.error).map((r) => r.error.code),
    [-32002, -32602, -32602, -32002, -32600, -32601, -32602, -32602, -32602],
  );
});

test("rejects malformed and oversize records, then resumes after newline", async () => {
  const [first, ...rest] = await session(
    [
      " ".repeat(16384),
      "x".repeat(4096),
      "\n",
      "{\n",
      Buffer.from([255, 10]),
      line(null),
      line({ jsonrpc: "1.0" }),
      line({ jsonrpc: "2.0" }),
      line(request({}, "ping")),
      line(request(null, "ping")),
      line(request(8, "ping")).replace("\n", "\r\n"),
    ],
    assert.fail,
  );
  assert.equal(first.error.code, -32600);
  assert.deepEqual(
    rest.slice(0, -1).map((r) => [r.id, r.error.code]),
    [
      [null, -32700],
      [null, -32700],
      [null, -32600],
      [null, -32600],
      [null, -32600],
      [null, -32600],
      [null, -32600],
    ],
  );
  assert.deepEqual(rest.at(-1), { jsonrpc: "2.0", id: 8, result: {} });
});

test("tool errors expose safe query failures only", async () => {
  const failures = [
    Object.assign(Error("Select a source."), { status: 422 }),
    Object.assign(Error("private path"), { status: 500 }),
    Error("private data"),
    Object.assign(Error("private model"), { status: 503 }),
  ];
  const replies = await session(
    [initialize, ready, call, call, call, call].map(line),
    () => {
      throw failures.shift();
    },
  );
  assert.equal(replies.length, 5);
  assert.equal(
    replies[4].result.content[0].text,
    "Local embeddings unavailable.",
  );
  for (const r of replies.slice(1)) assert.equal(r.result.isError, true);
  assert.equal(replies[1].result.content[0].text, "Select a source.");
  assert.doesNotMatch(JSON.stringify(replies), /private/);
});

test("agent retrieval discovery reflects the server's model opt-in", async () => {
  const frames = Buffer.from(
    [initialize, ready, request(1, "tools/list")].map(line).join(""),
  );
  for (const enabled of [false, true]) {
    const schema = (
      await session([frames], assert.fail, 65536, () => true, false, enabled)
    )[1].result.tools[0].inputSchema;
    assert.deepEqual(
      schema.properties.retrieval.enum,
      enabled ? ["lexical", "vector", "hybrid"] : ["lexical"],
    );
    assert.deepEqual(schema.if, { required: ["retrieval"] });
    assert.deepEqual(schema.then, {
      required: ["source_ids"],
      not: { required: ["navigation"] },
    });
  }
});

test("waits for each authorization result before writing a tool response", async () => {
  const frames = [initialize, ready, call].map(line);
  const replies = await session(frames, async () => ({ answer: "checked" }));
  assert.deepEqual(replies[1].result.structuredContent, { answer: "checked" });
  const denied = await session(frames, async () => {
    throw new Error("private reason");
  });
  assert.deepEqual(denied[1].result, {
    isError: true,
    content: [{ type: "text", text: "Query failed" }],
  });
});
