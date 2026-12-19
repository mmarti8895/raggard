import assert from "node:assert/strict";
import { spawn, execFileSync } from "node:child_process";
import { createHash, randomBytes } from "node:crypto";
import { once } from "node:events";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { createInterface } from "node:readline";

const dir = mkdtempSync(join(tmpdir(), "nexus-parity-"));
const path = join(dir, "sources.json");
const text = [
  "Résumé.",
  "Launch on Friday.",
  "Source and IDs.",
  "old_source_ids = 1",
  "const source_ids = selectFiles();",
  "forEach(item)",
  "for (const item of items) {}",
].join("\r\n");
writeFileSync(join(dir, "plan.md"), text);
writeFileSync(
  path,
  JSON.stringify({ principal: "reader", sources: { plan: "plan.md" } }),
);
const token = randomBytes(32).toString("hex");
const env = { ...process.env, NEXUS_EVAL_TOKEN: token };
const server = spawn(process.execPath, ["http.mjs", path, "0"], {
  env,
  stdio: ["ignore", "pipe", "inherit"],
  timeout: 30000,
});
const exited = once(server, "exit");
const lines = createInterface({ input: server.stdout });
try {
  const [url] = await once(lines, "line", {
    signal: AbortSignal.timeout(8000),
  });
  assert.match(url, /^http:\/\/127\.0\.0\.1:\d+\/eval\/v1\/query$/);
  const cases = [
    { query: "launch", line: 2 },
    { query: "penguin", line: null },
    { query: "launch", source_ids: ["hidden"], status: 404 },
    { query: "launch", source_ids: [], status: 422 },
    { query: "source_ids", line: 5 },
    { query: "missing_ids", line: null },
    { query: "`for`", line: 7 },
    { query: '"on Friday"', line: 2 },
    { query: '"on friday"', line: null },
  ];
  const requests = cases.map(({ query, source_ids = ["plan"] }) => ({
    query,
    source_ids,
  }));
  const responses = [];
  for (const [index, input] of requests.entries()) {
    const response = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: "Bearer " + token,
      },
      body: JSON.stringify(input),
      signal: AbortSignal.timeout(5000),
    });
    const { status = 200, line } = cases[index];
    assert.equal(response.status, status, input.query);
    const body = await response.json();
    responses.push({ status, body });
    if (status !== 200) continue;
    if (line === null) {
      assert.equal(body.status, "insufficient_evidence");
      assert.equal(body.answer, "");
      assert.deepEqual(body.claims, []);
      assert.deepEqual(body.evidence, []);
      continue;
    }
    assert.equal(body.status, "complete");
    assert.equal(body.answer, text.split("\r\n")[line - 1]);
    assert.equal(body.evidence.length, 1);
    const [citation] = body.evidence;
    assert.equal(citation.line, line);
    assert.equal(
      citation.source_sha256,
      createHash("sha256").update(text).digest("hex"),
    );
    assert.equal(
      Buffer.from(text)
        .subarray(citation.start_byte, citation.end_byte)
        .toString(),
      body.answer,
    );
  }
  const messages = [
    {
      id: 1,
      method: "initialize",
      params: {
        protocolVersion: "2025-06-18",
        capabilities: {},
        clientInfo: { name: "parity", version: "1" },
      },
    },
    { method: "notifications/initialized" },
    { id: 2, method: "tools/list" },
    ...requests.map((input, i) => ({
      id: i + 3,
      method: "tools/call",
      params: { name: "context_query", arguments: input },
    })),
  ];
  const mcp = execFileSync(process.execPath, ["stdio.mjs", path], {
    timeout: 8000,
    encoding: "utf8",
    input: messages
      .map((m) => JSON.stringify({ jsonrpc: "2.0", ...m }) + "\n")
      .join(""),
  })
    .trim()
    .split("\n")
    .map((line) => JSON.parse(line));
  assert.deepEqual(
    mcp.map((m) => m.id),
    [1, 2, ...requests.map((_, i) => i + 3)],
  );
  assert.deepEqual(
    mcp[1].result.tools[0].inputSchema.properties.source_ids.items.enum,
    ["plan"],
  );
  const python = execFileSync(
    process.env.PYTHON || "python",
    [
      "-B",
      "-c",
      `import sys,json
from nexus_eval import query,NexusError
for request in json.load(sys.stdin):
    try:
        print(json.dumps(query(**request,port=int(sys.argv[1]))))
    except NexusError as exc:
        print(json.dumps(exc.status))
`,
      new URL(url).port,
    ],
    { env, encoding: "utf8", timeout: 10000, input: JSON.stringify(requests) },
  )
    .trim()
    .split("\n")
    .map((line) => JSON.parse(line));
  assert.equal(python.length, requests.length);
  for (const [i, { body, status }] of responses.entries()) {
    const { result } = mcp[i + 2];
    if (status === 200) {
      assert.deepEqual(result.structuredContent, body);
      assert.deepEqual(JSON.parse(result.content[0].text), body);
      assert.deepEqual(python[i], body);
    } else {
      assert.equal(result.isError, true);
      assert.equal(result.content[0].text, body.error);
      assert.equal(python[i], status);
    }
  }
  console.log(
    `HTTP, MCP stdio and Python agree on ${requests.length} keyword, exact and source selection cases.`,
  );
} finally {
  lines.close();
  server.kill();
  await exited;
  rmSync(dir, { recursive: true, force: true });
}
