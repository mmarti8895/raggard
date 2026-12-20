import assert from "node:assert/strict";
import { once } from "node:events";
import http from "node:http";
import { test } from "node:test";
import { createQueryServer } from "../agents/http.mjs";

const token = "aB-_".repeat(8);
const auth = "Bearer " + token;
const json = "application/json";
const input = { query: "Where is café?", source_ids: ["guide"] };

async function start(t, query) {
  const server = createQueryServer(query, token);
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  t.after(() => server.close());
  const port = server.address().port;
  return async ({
    path = "/eval/v1/query",
    method = "POST",
    headers = {},
    body = JSON.stringify(input),
    chunks = [],
  } = {}) => {
    const req = http.request({
      host: "127.0.0.1",
      port,
      method,
      path,
      agent: false,
      headers: { authorization: auth, "content-type": json, ...headers },
      signal: AbortSignal.timeout(3000),
    });
    for (const field of ["authorization", "content-type"]) {
      if (req.getHeader(field) === "") req.removeHeader(field);
    }
    const ready = once(req, "response");
    for (const chunk of chunks) req.write(chunk);
    req.end(body);
    const [res] = await ready;
    assert.equal(res.headers["cache-control"], "no-store");
    assert.equal(res.headers["x-content-type-options"], "nosniff");
    assert.equal(res.headers["access-control-allow-origin"], undefined);
    assert.match(
      res.headers["content-type"],
      /^application\/json; charset=utf-8$/,
    );
    res.setEncoding("utf8");
    let raw = "";
    for await (const chunk of res) raw += chunk;
    return {
      status: res.statusCode,
      data: JSON.parse(raw),
      headers: res.headers,
    };
  };
}

test("requires a configured URL-safe bearer token before listening", () => {
  for (const bad of [
    undefined,
    10,
    "a".repeat(31),
    token + " ",
    "x".repeat(129),
  ]) {
    assert.throws(() => createQueryServer(null, bad), /token/i);
  }
  assert.equal(createQueryServer(null, token.repeat(4)).listening, false);
});

test("decodes one UTF-8 request at the byte limit and returns the engine envelope", async (t) => {
  const result = { answer: "café", evidence: [{ source_id: "guide" }] };
  const seen = [];
  const send = await start(t, (request) => {
    seen.push(request);
    return result;
  });
  const text = Buffer.from(JSON.stringify(input));
  const index = text.indexOf(0xc3) + 1;
  const response = await send({
    headers: { "content-type": "application/json; charset=UTF-8" },
    chunks: [text.subarray(0, index), text.subarray(index)],
    body: " ".repeat(16384 - text.length),
  });
  assert.equal(response.status, 200);
  assert.deepEqual(response.data, result);
  assert.deepEqual(seen, [input]);
});

test("rejects invalid transport requests before invoking the engine", async (t) => {
  const query = t.mock.fn();
  const send = await start(t, query);
  for (const [status, options] of [
    [404, { method: "PUT" }],
    [404, { path: "/eval/v1/query?debug" }],
    [403, { headers: { host: "example.invalid" } }],
    [403, { headers: { origin: "null" } }],
    [401, { headers: { authorization: "" } }],
    [401, { headers: { authorization: [auth, auth] } }],
    [401, { headers: { authorization: auth.slice(0, -1) + "x" } }],
    [415, { headers: { "content-type": "" } }],
    [415, { headers: { "content-type": "application/json; charset=ascii" } }],
    [415, { headers: { "content-encoding": "gzip" } }],
    [400, { body: "{" }],
    [400, { body: Buffer.from([34, 255, 34]) }],
    [413, { body: "x".repeat(16385) }],
    [413, { chunks: [" ".repeat(16000)], body: "é".repeat(193) }],
  ]) {
    const response = await send(options);
    assert.equal(response.status, status);
    assert.deepEqual(Object.keys(response.data), ["error"]);
    assert.equal(typeof response.data.error, "string");
    if (status === 401)
      assert.equal(response.headers["www-authenticate"], "Bearer");
  }
  assert.equal(query.mock.callCount(), 0);
});

test("reports expected domain errors and hides unexpected details", async (t) => {
  const send = await start(t, ({ query }) => {
    throw Object.assign(new Error("internal details"), { status: query });
  });
  for (const status of [404, 422, 500, 503]) {
    const response = await send({ body: JSON.stringify({ query: status }) });
    assert.equal(response.status, status);
    assert.deepEqual(response.data, {
      error:
        status === 503
          ? "Local embeddings unavailable."
          : status === 500
            ? "Query failed."
            : "internal details",
    });
  }
});

test("awaits the evidence handoff and masks its internal failures", async (t) => {
  const request = await start(t, async () => ({ answer: "checked" }));
  assert.deepEqual((await request()).data, { answer: "checked" });
  const denied = await start(t, async () => {
    throw new Error("private reason");
  });
  const result = await denied();
  assert.equal(result.status, 500);
  assert.deepEqual(result.data, { error: "Query failed." });
});
