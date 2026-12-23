import { pairedOperations } from "./postgres.mjs";
import http from "node:http";
import { conversation, citation } from "./agents/conversation.mjs";
import {
  generator,
  testConnection,
  completeTurn,
} from "./agents/generator.mjs";
import { randomBytes } from "node:crypto";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { dirname, join } from "node:path";
import { tmpdir } from "node:os";
import { encoder } from "./agents/sections.mjs";
import { sourceGrant } from "./agents/sources.mjs";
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
function approve(path, valid) {
  if (!validLocalPath(path)) throw Error("Expected a local catalog.");
  const original = read(path, indexedLimits.catalogBytes);
  const config = JSON.parse(original);
  if (Object.hasOwn(config, "roots")) {
    const sources = sourceGrant(path, original, config, valid);
    return { sources, current: sources.current };
  }
  const catalog = openCatalog(path);
  if (!catalog.repository || digest(original) !== catalog.grantDigest)
    throw Error("Expected one indexed Git grant.");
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
      new URL(
        workerData.roots ? "./source-worker.mjs" : "./workspace-worker.mjs",
        import.meta.url,
      ),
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

async function parse(req, strict) {
  const chunks = [];
  let total = 0;
  for await (const chunk of req) {
    total += chunk.length;
    if (total > 4096) throw Error("Too large.");
    chunks.push(chunk);
  }
  const raw = new TextDecoder("utf-8", { fatal: true }).decode(
    Buffer.concat(chunks),
  );
  const value = JSON.parse(raw);
  if (strict) {
    const names = new Set();
    for (const [literal, colon] of raw.matchAll(/"(?:[^"\\]|\\.)*"(\s*:)?/g)) {
      if (!colon) continue;
      const key = JSON.parse(literal.slice(0, -colon.length));
      if (names.has(key)) throw Error("Repeated field");
      names.add(key);
    }
  }
  if (!value || typeof value !== "object" || Array.isArray(value))
    throw Error("Object required.");
  return value;
}

export function createWorkspace(
  path,
  {
    postgres,
    onClose,
    now = Date.now,
    run = lookup,
    generatorPort,
    retrieval = "lexical",
    generate = testConnection,
    complete = completeTurn,
  } = {},
) {
  if (
    postgres &&
    (path !== undefined ||
      generatorPort !== undefined ||
      retrieval !== "lexical")
  )
    throw Error("PostgreSQL mode is exclusive.");
  const dispatch = postgres && pairedOperations(postgres);
  const local = generator(generatorPort);
  let selection = { version: 0, model: null },
    probe;
  const { current, grantDigest, sources } = postgres
    ? { current: () => true }
    : approve(path, valid);
  if (!sources && retrieval !== "lexical")
    throw Error("Use a source grant for semantic search.");
  encoder(retrieval); // Verify local assets before opening the listener.
  const label = {
    lexical:
      "Keyword search matches the words you enter. Embeddings are off for ranking.",
    vector: "Vector search finds similar meanings using local embeddings.",
    hybrid:
      "Hybrid search looks for matching words and, when available, similar meanings.",
  }[retrieval];
  const page = assets.get("/")[0].toString().replace("<!--ranking-->", label);
  const chat =
    local && sources
      ? conversation({
          local,
          complete,
          sources,
          valid,
          token,
          read: readSources,
        })
      : null;
  async function readSources(data, signal) {
    const temp = mkdtempSync(join(tmpdir(), "rg-import-"));
    try {
      return await run({ ...data, temp, retrieval }, signal);
    } finally {
      rmSync(temp, { recursive: true, force: true });
    }
  }
  const code = token(),
    csrf = token(),
    cookie = "rg_" + token() + "=" + token();
  let expires = now() + lifetime * 1000,
    paired = false,
    closed = false,
    active;
  const citations = new Map();
  const expiry = setTimeout(close, lifetime * 1000).unref();
  function close() {
    if (closed) return;
    clearTimeout(expiry);
    closed = true;
    postgres?.close();
    citations.clear();
    sources?.reset();
    chat?.reset();
    probe?.abort();
    active?.abort();
    onClose?.();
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
          .end(req.url === "/" ? page : data);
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
        body = await parse(req, postgres);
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
        expiry.refresh();
        expires = now() + lifetime * 1000;
        res.setHeader(
          "Set-Cookie",
          cookie +
            "; Path=/workspace/; Secure; HttpOnly; SameSite=Strict; Max-Age=" +
            lifetime,
        );
        return send({
          csrf,
          expiresIn: lifetime,
          ...(postgres
            ? { postgres: { version: 1, label: postgres.label } }
            : {}),
          ...(local ? { generator: local } : {}),
          ...(sources ? { sources: true } : {}),
        });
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
      if (dispatch) {
        if (req.url !== "/workspace/postgres/v1") return fail(403);
        const disconnect = () => postgres.disconnect(body);
        res.once("close", disconnect);
        const reply = await dispatch(body, valid);
        res.off("close", disconnect);
        const [status, result] = postgres.finish
          ? postgres.finish(body, ...reply)
          : reply;
        return res
          .writeHead(status, { "Content-Type": "application/json" })
          .end(JSON.stringify(result));
      }
      if (local && req.url === "/workspace/model") {
        const { model, version } = body;
        if (
          fields !== 2 ||
          !Number.isSafeInteger(version) ||
          version <= selection.version ||
          (model !== null && model !== local.id)
        )
          return fail(400);
        chat?.reset();
        selection = { model, version };
        probe?.abort();
        return send({});
      }
      if (local && req.url === "/workspace/model/test") {
        if (
          fields !== 1 ||
          !selection.model ||
          body.version !== selection.version ||
          probe
        )
          return fail(409);
        const controller = (probe = new AbortController());
        const stop = () => controller.abort();
        res.once("close", stop);
        const deadline = setTimeout(() => controller.abort("timeout"), 8000);
        try {
          const text = await generate(local, controller.signal);
          controller.signal.throwIfAborted();
          return valid() ? send({ text }) : fail(403);
        } catch {
          if (!valid()) return fail(403);
          if (controller.signal.reason === "timeout") return fail(504);
          return fail(controller.signal.aborted ? 409 : 503);
        } finally {
          res.off("close", stop);
          clearTimeout(deadline);
          probe = undefined;
        }
      }
      if (chat && req.url.startsWith("/workspace/chat/")) {
        return chat.handle(
          req.url.slice("/workspace/chat/".length),
          body,
          selection,
          res,
          send,
          fail,
        );
      }
      async function execute(data) {
        const controller = new AbortController();
        active = controller;
        const stop = () => controller.abort();
        res.once("close", stop);
        const timeout = setTimeout(stop, data.query ? 5000 : 9000);
        try {
          const value = await (sources ? readSources : run)(
            data,
            controller.signal,
          );
          controller.signal.throwIfAborted();
          return value;
        } finally {
          clearTimeout(timeout);
          res.off("close", stop);
          active = undefined;
        }
      }
      if (
        sources &&
        req.url !== "/workspace/search" &&
        req.url !== "/workspace/citation"
      ) {
        try {
          if (req.url === "/workspace/progress") {
            if (!fields) return send(sources.progress());
            if (fields === 1 && body.review === 1)
              return send(sources.progress(true));
            return fail(400);
          }
          const cancel = req.url === "/workspace/cancel" && !fields;
          if (cancel || (req.url === "/workspace/withdraw" && fields === 1)) {
            const state = cancel ? sources.cancel() : sources.withdraw(body.id);
            chat?.reset();
            citations.clear();
            active?.abort();
            return send(state);
          }
          if (active) return fail(503);
          chat?.reset();
          citations.clear();
          let state;
          if (req.url === "/workspace/preview" && !fields)
            state = await sources.preview(execute);
          else if (req.url === "/workspace/batch" && fields === 1)
            state = await sources.batch(body.revision, execute);
          else return fail(400);
          return valid() ? send(state) : fail(403);
        } catch {
          return fail(valid() ? 409 : 403);
        }
      }
      if (fields !== 1) return fail(400);
      const checking = req.url === "/workspace/citation";
      const saved = citations.get(body.id);
      if (checking && !saved) return fail(sources ? 409 : 403);
      if (!checking && req.url !== "/workspace/search") return fail(400);
      const query = checking ? saved.query : body.query;
      try {
        repositoryKeywords(query);
      } catch {
        return fail(400);
      }
      if (active) return fail(503);
      if (!checking) citations.clear();
      let rows;
      try {
        rows = await (sources
          ? sources.search(query, execute)
          : execute({ path, grantDigest, query }));
      } catch {
        return fail(valid() ? (sources ? 409 : 503) : 403);
      }
      if (!valid()) return fail(403);
      if (checking) {
        const row = rows[saved.index];
        if (
          !row ||
          row.source_sha256 !== saved.hash ||
          row.source_id !== saved.source
        )
          return fail(403);
        return send(citation(body.id, row));
      }
      const evidence = rows.map(
        (
          {
            text,
            line,
            git: { commit },
            source_sha256,
            kind,
            source_id,
            rootLabel,
          },
          index,
        ) => {
          const id = token();
          citations.set(id, {
            query,
            index,
            hash: source_sha256,
            source: source_id,
          });
          return { id, text, line, commit, kind, rootLabel };
        },
      );
      return send({ evidence });
    },
  );
  server.on("close", close);
  return { server, code };
}
