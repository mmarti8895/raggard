import http from "node:http";
import { randomBytes } from "node:crypto";
import { readFileSync } from "node:fs";
import { dirname } from "node:path";
import { Worker } from "node:worker_threads";
import { openCatalog } from "./agents/query.mjs";
import {
  digest,
  read,
  readSnapshot,
  indexedLimits,
} from "./agents/keywords.mjs";
import { openGitFile, verifyGitIndex, validLocalPath } from "./agents/git.mjs";
import { defaults, inspectName, redact } from "./policy.mjs";
import { repositoryKeywords } from "./engine.mjs";

const assets = new Map([
  ["/", ["workspace.html", "html"]],
  ["/workspace.css", ["workspace.css", "css"]],
  ["/workspace.mjs", ["workspace.mjs", "javascript"]],
]);
for (const [url, [file, type]] of assets)
  assets.set(url, [readFileSync(new URL(file, import.meta.url)), type]);
const token = () => randomBytes(16).toString("hex");
const lifetime = 900;

// Validate the whole pinned snapshot once, before listening. Masking a Git
// blob would invalidate its offsets and its keyword index. Reject it instead.
function approve(path) {
  if (!validLocalPath(path)) throw Error("Expected a local catalog.");
  const catalog = openCatalog(path);
  const original = read(path, indexedLimits.catalogBytes);
  if (!catalog.repository || digest(original) !== catalog.grantDigest)
    throw Error("Expected one indexed Git grant.");
  const config = JSON.parse(original);
  const { records } = readSnapshot(path, config);
  const deadline = performance.now() + 60000;
  verifyGitIndex(dirname(path), config.sources, records, deadline);
  for (const [id, entry] of Object.entries(config.sources)) {
    inspectName(entry.path, defaults);
    const text = openGitFile(dirname(path), entry)(deadline);
    if (redact(text, true) !== text || digest(text) !== records.get(id).sha256)
      throw Error("Review or narrow the approved files.");
  }
  return catalog;
}

export function lookup(workerData, signal) {
  return new Promise((resolve, reject) => {
    const worker = new Worker(
      new URL("./workspace-worker.mjs", import.meta.url),
      { workerData },
    );
    const stop = () => worker.terminate();
    signal.addEventListener("abort", stop, { once: true });
    let result, failure;
    worker.once("message", (rows) => {
      result = rows;
    });
    worker.once("error", (error) => {
      failure = error;
    });
    worker.once("exit", () => {
      signal.removeEventListener("abort", stop);
      if (!signal.aborted && result) resolve(result);
      else reject(failure ?? Error("Stopped."));
    });
  });
}

async function parse(req) {
  const chunks = [];
  let total = 0;
  for await (const chunk of req) {
    total += chunk.length;
    if (total > 4096) throw Error("Too large.");
    chunks.push(chunk);
  }
  const value = JSON.parse(
    new TextDecoder("utf-8", { fatal: true }).decode(Buffer.concat(chunks)),
  );
  if (!value || typeof value !== "object" || Array.isArray(value))
    throw Error("Object required.");
  return value;
}

export function createWorkspace(path, { now = Date.now, run = lookup } = {}) {
  const { current, grantDigest } = approve(path);
  const code = token(),
    csrf = token(),
    cookie = "rg_" + token() + "=" + token();
  let expires = now() + lifetime * 1000,
    paired = false,
    closed = false,
    active;
  const citations = new Map();
  function close() {
    closed = true;
    citations.clear();
    active?.abort();
  }
  function valid() {
    if (closed || now() >= expires || !current()) {
      close();
      return false;
    }
    return true;
  }
  const server = http.createServer(
    {
      requestTimeout: 10000,
      headersTimeout: 5000,
      connectionsCheckingInterval: 1000,
    },
    async (req, res) => {
      res.setHeader("Cache-Control", "no-store");
      res.setHeader("X-Content-Type-Options", "nosniff");
      res.setHeader("Referrer-Policy", "no-referrer");
      res.setHeader("Cross-Origin-Resource-Policy", "same-origin");
      res.setHeader(
        "Content-Security-Policy",
        "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; form-action 'none'; base-uri 'none'",
      );
      const fail = (status) =>
        res
          .writeHead(status, {
            Connection: "close",
            "Content-Type": "application/json",
          })
          .end('{"error":"Request refused."}');
      const host = "127.0.0.1:" + req.socket.localPort;
      const h = req.headersDistinct;
      const exact = (key, value) => h[key]?.length === 1 && h[key][0] === value;
      const same = exact("origin", "http://" + host);
      if (!exact("host", host) || (h.origin && !same) || h.authorization)
        return fail(403);
      if (req.method === "GET" && assets.has(req.url)) {
        const [data, type] = assets.get(req.url);
        return res
          .writeHead(200, {
            "Content-Type": "text/" + type + "; charset=utf-8",
          })
          .end(data);
      }
      if (
        req.method !== "POST" ||
        !same ||
        !exact("content-type", "application/json") ||
        h["content-encoding"]
      )
        return fail(403);
      const pairing = req.url === "/workspace/session";
      if (
        !pairing &&
        (!paired ||
          !exact("x-workspace-csrf", csrf) ||
          !req.headers.cookie?.split(/; */).includes(cookie))
      )
        return fail(403);
      let body;
      try {
        body = await parse(req);
      } catch {
        return fail(400);
      }
      if (!valid()) return fail(403);
      const send = (data) =>
        res
          .writeHead(200, { "Content-Type": "application/json" })
          .end(JSON.stringify(data));
      const fields = Object.keys(body).length;
      if (pairing) {
        if (paired || fields !== 1 || body.code !== code) return fail(403);
        paired = true;
        expires = now() + lifetime * 1000;
        res.setHeader(
          "Set-Cookie",
          cookie +
            "; Path=/workspace/; Secure; HttpOnly; SameSite=Strict; Max-Age=" +
            lifetime,
        );
        return send({ csrf, expiresIn: lifetime });
      }
      if (req.url === "/workspace/close" && !fields) {
        close();
        res.setHeader(
          "Set-Cookie",
          cookie +
            "; Path=/workspace/; Secure; HttpOnly; SameSite=Strict; Max-Age=0",
        );
        return send({});
      }
      if (fields !== 1) return fail(400);
      const checking = req.url === "/workspace/citation";
      const saved = citations.get(body.id);
      if (checking && !saved) return fail(403);
      if (!checking && req.url !== "/workspace/search") return fail(400);
      const query = checking ? saved.query : body.query;
      try {
        repositoryKeywords(query);
      } catch {
        return fail(400);
      }
      if (active) return fail(503);
      if (!checking) citations.clear();
      const controller = new AbortController();
      active = controller;
      const stop = () => controller.abort();
      res.once("close", stop);
      const timeout = setTimeout(stop, 5000);
      let rows;
      try {
        rows = await run({ path, grantDigest, query }, controller.signal);
      } catch {
        return fail(valid() ? 503 : 403);
      } finally {
        clearTimeout(timeout);
        res.off("close", stop);
        active = undefined;
      }
      if (!valid()) return fail(403);
      if (controller.signal.aborted) return fail(503);
      if (checking) {
        const row = rows[saved.index];
        if (!row || row.source_sha256 !== saved.hash) return fail(403);
        const {
          text,
          line,
          git: { commit, path },
          start_byte,
          end_byte,
          source_sha256,
        } = row;
        return send({
          id: body.id,
          text,
          line,
          commit,
          path,
          start_byte,
          end_byte,
          source_sha256,
        });
      }
      const evidence = rows.map(
        ({ text, line, git: { commit }, source_sha256 }, index) => {
          const id = token();
          citations.set(id, { query, index, hash: source_sha256 });
          return { id, text, line, commit };
        },
      );
      return send({ evidence });
    },
  );
  server.on("close", close);
  return { server, code };
}
