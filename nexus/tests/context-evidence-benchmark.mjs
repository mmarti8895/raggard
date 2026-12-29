// Small reproducible discovery/read transport comparison; synthetic data only.
// Not an LLM correctness, token, or product-superiority benchmark.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { once } from "node:events";
import {
  mkdtempSync,
  readFileSync,
  writeFileSync,
  rmSync,
  unlinkSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { createInterface } from "node:readline";
import { repository } from "./repository.mjs";

const dir = mkdtempSync(join(tmpdir(), "raggard-ace-benchmark-"));
const digest = (s) => createHash("sha256").update(s).digest("hex");
const bytes = (value) => Buffer.byteLength(JSON.stringify(value));
const approved = {
  release_code: "Orchid release target is Monday.",
  incident_record: "Orchid service recovered at 15:00 UTC.",
  archived_ticket: "Orchid release target was previously Friday.",
};
const hidden = "Orchid secret never disclosed.";
let child;
try {
  const repo = repository(dir);
  const pinned = repo.commit(approved.release_code);
  repo.edit("Orchid uncommitted changed to Saturday.");
  const incident = join(dir, "incident.txt");
  const ticket = join(dir, "ticket.txt");
  writeFileSync(incident, approved.incident_record);
  writeFileSync(ticket, approved.archived_ticket);
  writeFileSync(join(dir, "hidden.txt"), hidden);
  const config = {
    principal: "fixture-reader",
    sources: {
      release_code: pinned,
      incident_record: "incident.txt",
      archived_ticket: "ticket.txt",
    },
  };
  const catalog = join(dir, "catalog.json");
  writeFileSync(catalog, JSON.stringify(config));
  child = spawn(
    process.execPath,
    [fileURLToPath(new URL("../stdio.mjs", import.meta.url)), catalog],
    {
      env: {
        ...process.env,
        RAGGARD_AGENT_EVIDENCE: "1",
        RAGGARD_AGENT_SEMANTIC: "0",
      },
      stdio: ["pipe", "pipe", "inherit"],
    },
  );
  const lines = createInterface({ input: child.stdout });
  const iterator = lines[Symbol.asyncIterator]();
  let id = 0;
  async function request(method, params) {
    const request = { jsonrpc: "2.0", id: ++id, method, params };
    const start = performance.now();
    child.stdin.write(JSON.stringify(request) + "\n");
    let timer;
    try {
      const line = await Promise.race([
        iterator.next(),
        new Promise((_, reject) => {
          timer = setTimeout(() => reject(Error("stdio reply timeout")), 10000);
        }),
      ]);
      assert.equal(line.done, false);
      const reply = JSON.parse(line.value);
      assert.equal(reply.id, request.id);
      assert.ok(!reply.error, JSON.stringify(reply.error));
      assert.doesNotMatch(
        JSON.stringify(reply),
        /Orchid secret|uncommitted changed/,
      );
      return {
        result: reply.result,
        wire_bytes: Buffer.byteLength(line.value) + 1,
        request_bytes: Buffer.byteLength(JSON.stringify(request)) + 1,
        ms: performance.now() - start,
      };
    } finally {
      clearTimeout(timer);
    }
  }
  const call = (name, args) => request("tools/call", { name, arguments: args });
  const data = (reply) => {
    assert.ok(!reply.result.isError, JSON.stringify(reply.result));
    return reply.result.structuredContent;
  };
  const init = await request("initialize", {
    protocolVersion: "2025-06-18",
    capabilities: {},
    clientInfo: { name: "ace-benchmark", version: "1" },
  });
  assert.equal(init.result.protocolVersion, "2025-06-18");
  child.stdin.write('{"jsonrpc":"2.0","method":"notifications/initialized"}\n');
  const tools = await request("tools/list");
  assert.deepEqual(
    tools.result.tools.map((tool) => tool.name),
    ["context_query", "context_search", "context_read"],
  );
  const labels = Object.keys(approved);
  const measure = (calls) => ({
    tool_calls: calls.length,
    request_bytes: calls.reduce((sum, c) => sum + c.request_bytes, 0),
    response_wire_bytes: calls.reduce((sum, c) => sum + c.wire_bytes, 0),
    structured_response_bytes: calls.reduce(
      (sum, c) => sum + bytes(c.result.structuredContent),
      0,
    ),
    elapsed_ms:
      Math.round(calls.reduce((sum, c) => sum + c.ms, 0) * 1000) / 1000,
  });
  const legacy = await call("context_query", {
    query: "Orchid",
    source_ids: labels,
  });
  const old = data(legacy);
  const discovery = await call("context_search", { query: "Orchid" });
  const found = data(discovery);
  assert.equal(found.status, "complete");
  assert.equal(found.coverage.exhaustive, false);
  assert.deepEqual(
    new Set(found.matches.map((m) => m.source_id)),
    new Set(labels),
  );
  assert.deepEqual(
    new Set(old.evidence.map((m) => m.source_id)),
    new Set(labels),
  );
  // Agent has an explicit source task; select by source ID rather than content.
  const picked = found.matches.find((m) => m.source_id === "release_code");
  const selected = await call("context_read", { id: picked.id });
  const allReads = [selected];
  for (const m of found.matches) {
    if (m.id !== picked.id)
      allReads.push(await call("context_read", { id: m.id }));
  }
  for (const reply of allReads) {
    const row = data(reply);
    assert.equal(row.text, approved[row.source_id]);
    assert.equal(row.source_sha256, digest(approved[row.source_id]));
    assert.equal(
      Buffer.from(approved[row.source_id])
        .subarray(row.start_byte, row.end_byte)
        .toString(),
      row.text,
    );
    assert.equal(
      old.evidence.find((e) => e.source_id === row.source_id).text,
      row.text,
    );
    if (row.source_id === "release_code")
      assert.equal(row.git.commit, pinned.commit);
  }
  const compact = await call("context_search", {
    query: "Orchid",
    include_excerpts: true,
  });
  const compactResult = data(compact);
  assert.equal(compactResult.disclosure, "exact_excerpts");
  assert.equal(compactResult.matches.length, labels.length);
  assert.equal(compactResult.answer, undefined);
  assert.equal(compactResult.claims, undefined);
  for (const row of compactResult.matches) {
    const separate = allReads.map(data).find((read) => read.id === row.id);
    assert.equal(row.text, separate.text);
    assert.equal(row.source_sha256, separate.source_sha256);
    assert.equal(row.start_byte, separate.start_byte);
    assert.equal(row.end_byte, separate.end_byte);
  }
  // Direct file/Git lookup baseline over explicitly approved inputs, not an ACL service.
  const directStart = performance.now();
  const direct = [
    ["release_code", repo.git(["show", `${pinned.commit}:${pinned.path}`])],
    ["incident_record", readFileSync(incident, "utf8")],
    ["archived_ticket", readFileSync(ticket, "utf8")],
  ].flatMap(([source_id, text]) =>
    text
      .split("\n")
      .filter((line) => line.includes("Orchid"))
      .map((line) => ({ source_id, text: line })),
  );
  const directMs = performance.now() - directStart;
  assert.deepEqual(
    Object.fromEntries(direct.map((row) => [row.source_id, row.text])),
    approved,
  );
  const miss = data(
    await call("context_search", { query: "UnmatchedBenchmarkIdentifier" }),
  );
  assert.equal(miss.status, "insufficient_evidence");
  assert.deepEqual(miss.matches, []);
  assert.equal(
    (await call("context_search", { query: "Orchid", source_ids: ["hidden"] }))
      .result.isError,
    true,
  );
  const changedId = found.matches.find(
    (m) => m.source_id === "incident_record",
  ).id;
  writeFileSync(incident, "Orchid changed after search.");
  const stale = await call("context_read", { id: changedId });
  assert.equal(stale.result.isError, true);
  assert.doesNotMatch(
    JSON.stringify(stale.result),
    /recovered|changed after search/,
  );
  unlinkSync(ticket);
  assert.equal(
    (await call("context_search", { query: "Orchid" })).result.isError,
    true,
  );
  unlinkSync(catalog);
  assert.equal(
    (await call("context_read", { id: picked.id })).result.isError,
    true,
  );
  console.log(
    JSON.stringify(
      {
        scenario:
          "synthetic Git + incident + archived ticket (text exports; not live integrations)",
        environment: { node: process.version, platform: process.platform },
        expected_source_count: labels.length,
        direct_file_git: {
          source_reads: labels.length,
          evidence_recall: direct.length / labels.length,
          json_bytes: bytes(direct),
          elapsed_ms: Math.round(directMs * 1000) / 1000,
          provenance_caveat:
            "Raw matched text only; direct reads are explicitly allowlisted by fixture, not Raggard policy protected.",
        },
        existing_query: {
          ...measure([legacy]),
          evidence_recall: old.evidence.length / labels.length,
        },
        discover_only: {
          ...measure([discovery]),
          source_discovery_recall: found.matches.length / labels.length,
          excerpt_recall: 0,
        },
        discover_and_one_read: {
          ...measure([discovery, selected]),
          excerpt_recall: 1 / labels.length,
          task_specific_excerpt_recall: 1,
        },
        discover_and_all_reads: {
          ...measure([discovery, ...allReads]),
          excerpt_recall: allReads.length / labels.length,
        },
        compact_all_excerpts: {
          ...measure([compact]),
          excerpt_recall: compactResult.matches.length / labels.length,
        },
        denial_controls: {
          unauthorized: "rejected",
          stale: "rejected",
          unavailable: "rejected",
          withdrawn: "rejected",
          no_match: "insufficient_evidence",
          pinned_worktree_change: "not returned",
        },
        caveats: [
          "One warm stdio session; calls include response JSON-RPC envelope and duplicated MCP compatibility representations, initialization and tools/list excluded.",
          "Direct JSON bytes omit provenance and transport; not comparable as a secure service or wire format.",
          "One fixture/trial; no model answer, no tokenizer or speed/cost superiority claim. Search/read trades additional calls for selective disclosure.",
        ],
      },
      null,
      2,
    ),
  );
} finally {
  if (child && child.exitCode === null) {
    const exit = once(child, "exit");
    child.stdin.end();
    const kill = setTimeout(() => child.kill(), 1000);
    try {
      await exit;
    } finally {
      clearTimeout(kill);
    }
  }
  rmSync(dir, { recursive: true, force: true });
}
