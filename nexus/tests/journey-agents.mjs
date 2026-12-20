import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { randomBytes } from "node:crypto";
import { once } from "node:events";
import { writeFileSync } from "node:fs";
import { join } from "node:path";
import { Readable, Writable } from "node:stream";
import { text } from "node:stream/consumers";
import { createQueryServer } from "../agents/http.mjs";
import { serveStdio } from "../agents/mcp.mjs";
import { openCatalog } from "../agents/query.mjs";

export const questions = {
  lexical: "Gitlast shipped on Friday",
  hybrid: "Gitlast shipped on Friday",
  vector: "Gitlast shipped Orchid ships",
};
const pair = ["code", "plan"];

async function mcp(query, catalog, input) {
  const messages = [
    {
      id: 1,
      method: "initialize",
      params: {
        protocolVersion: "2025-06-18",
        capabilities: {},
        clientInfo: { name: "journey", version: "1" },
      },
    },
    { method: "notifications/initialized" },
    {
      id: 2,
      method: "tools/call",
      params: { name: "context_query", arguments: input },
    },
  ];
  const replies = [];
  await serveStdio(
    query,
    catalog.sourceIds,
    Readable.from(
      messages.map((m) => JSON.stringify({ jsonrpc: "2.0", ...m }) + "\n"),
    ),
    new Writable({
      write(chunk, encoding, next) {
        replies.push(JSON.parse(chunk));
        next();
      },
    }),
    catalog.current,
    catalog.repository,
    true,
  );
  assert.deepEqual(
    replies.map((r) => r.id),
    [1, 2],
  );
  return replies[1].result;
}

const sdk = `import json,sys
from nexus_eval import NexusError,query
try:
    print(json.dumps(query(**json.load(sys.stdin), port=int(sys.argv[1]))))
except NexusError as error:
    print(error.status)
`;

async function python(args, token, body, expected) {
  const child = spawn(process.env.PYTHON ?? "python", ["-B", ...args], {
    cwd: new URL("../", import.meta.url),
    env: { ...process.env, NEXUS_EVAL_TOKEN: token },
    windowsHide: true,
    timeout: 8000,
  });
  const finished = once(child, "close");
  child.stdin.end(body);
  const [stdout, stderr, [code]] = await Promise.all([
    text(child.stdout),
    text(child.stderr),
    finished,
  ]);
  assert.equal(code, expected);
  assert.equal(
    stderr.trim(),
    expected === 3 ? "Access denied or source unavailable." : "",
  );
  return stdout.trim();
}

export async function checkAgents(
  fixture,
  release,
  retrieval,
  withdrawn,
  denied = withdrawn,
) {
  const code = {
    repository: "checkout",
    commit: fixture.roots[0].commit,
    path: "z/README.md",
  };
  const sources = withdrawn ? { code } : { code, plan: "notes/README.md" };
  const path = join(fixture.dir, "agents.json");
  writeFileSync(path, JSON.stringify({ principal: "reader", sources }));
  const catalog = openCatalog(path, { semantic: true });
  async function query(input) {
    const deadline = performance.now() + 4000;
    const result = catalog.query(input);
    const approved = await release(input, result.evidence);
    if (approved === null)
      throw Object.assign(Error("Source unavailable."), { status: 404 });
    assert.deepEqual(
      approved,
      result.evidence.map((e) => e.text),
    );
    assert.deepEqual(catalog.query(input), result);
    assert.ok(
      performance.now() < deadline,
      "Agent release exceeded the query budget",
    );
    return result;
  }
  const token = randomBytes(32).toString("hex");
  const server = createQueryServer(query, token);
  try {
    server.listen(0, "127.0.0.1");
    await once(server, "listening", { signal: AbortSignal.timeout(5000) });
    const port = String(server.address().port);
    async function compare(source_ids, refuse) {
      const input = { query: questions[retrieval], source_ids, retrieval };
      const body = JSON.stringify(input);
      const response = await fetch(
        "http://127.0.0.1:" + port + "/eval/v1/query",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: "Bearer " + token,
          },
          body,
          signal: AbortSignal.timeout(5000),
        },
      );
      assert.equal(response.status, refuse ? 404 : 200);
      const result = await response.json();
      const tool = await mcp(query, catalog, input);
      const library = JSON.parse(
        await python(["-c", sdk, port], token, body, 0),
      );
      const cli = await python(
        ["nexus_eval.py", "query", "--port", port],
        token,
        body,
        refuse ? 3 : 0,
      );
      if (refuse) {
        assert.deepEqual(result, { error: "Source unavailable." });
        assert.deepEqual(tool, {
          isError: true,
          content: [{ type: "text", text: result.error }],
        });
        assert.equal(library, 404);
        assert.equal(cli, "");
        return;
      }
      assert.deepEqual(tool.structuredContent, result);
      assert.deepEqual(JSON.parse(tool.content[0].text), result);
      assert.deepEqual(library, result);
      assert.deepEqual(JSON.parse(cli), result);
      assert.equal(result.route, retrieval);
      assert.deepEqual(
        result.evidence.map((e) => e.source_id),
        source_ids,
      );
      assert.deepEqual(result.evidence[0].git, {
        commit: code.commit,
        path: code.path,
      });
      const lines = [
        "Gitlast shipped on Monday.",
        "Orchid ships on Friday.",
      ].slice(0, source_ids.length);
      assert.equal(result.answer, lines.join("\n"));
      for (const [i, row] of result.evidence.entries()) {
        assert.equal(row.text, lines[i]);
        assert.equal(row.line, 2);
        assert.equal(row.start_byte, 14);
        assert.equal(row.end_byte, 14 + Buffer.byteLength(row.text));
      }
      return result;
    }
    if (denied) await compare(pair, true);
    return await compare(denied ? ["code"] : pair, false);
  } finally {
    await new Promise((resolve) => server.close(resolve));
  }
}
