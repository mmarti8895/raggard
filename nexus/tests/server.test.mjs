import { test } from "node:test";
import assert from "node:assert/strict";
import { createServer } from "../server.mjs";
import { once } from "node:events";
import http from "node:http";

test("launcher binds only loopback and advertises the correct URL", async (t) => {
  const log = t.mock.method(console, "log", () => {});
  const listen = t.mock.method(
    http.Server.prototype,
    "listen",
    (port, host, ready) => ready(),
  );
  await import("../start.mjs");
  assert.deepEqual(listen.mock.calls[0].arguments.slice(0, 2), [
    8766,
    "127.0.0.1",
  ]);
  assert.match(log.mock.calls[0].arguments[0], /http:\/\/127\.0\.0\.1:8766/);
});

test("serves only the client to the loopback origin", async (t) => {
  const server = createServer();
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  t.after(() => server.close());
  const port = server.address().port;
  const base = "http://127.0.0.1:" + port;
  const page = await fetch(base);
  assert.match(await page.text(), /Raggard/);
  assert.match(
    page.headers.get("content-security-policy"),
    /connect-src 'none'/,
  );
  assert.match(
    (await fetch(base + "/app.mjs")).headers.get("content-type"),
    /javascript/,
  );
  assert.match(
    (await fetch(base + "/app.css")).headers.get("content-type"),
    /css/,
  );
  const manager = await fetch(base + "/source-manager.mjs");
  assert.equal(manager.status, 200);
  assert.match(manager.headers.get("content-type"), /javascript/);
  assert.match(
    manager.headers.get("content-security-policy"),
    /connect-src 'none'/,
  );
  assert.equal((await fetch(base + "/source-manager.mjs?path=x")).status, 404);
  assert.equal(
    (await fetch(base + "/source-manager.mjs", { method: "POST" })).status,
    404,
  );
  assert.equal((await fetch(base + "/collection.mjs")).status, 200);
  assert.equal(
    (await fetch(base + "/collection.mjs", { method: "POST" })).status,
    404,
  );
  assert.equal((await fetch(base + "/collection.mjs?folder=x")).status, 404);
  for (const path of [
    "/server.mjs",
    "/../README.md",
    "/tests/server.test.mjs",
    "/app.mjs?file=other",
  ]) {
    assert.equal((await fetch(base + path)).status, 404);
  }
  assert.equal((await fetch(base, { method: "POST" })).status, 404);
  const req = http.get(base, { headers: { host: "elsewhere.invalid" } });
  const [res] = await once(req, "response");
  res.resume();
  assert.equal(res.statusCode, 404);
});
