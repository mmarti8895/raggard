import test from "node:test";
import assert from "node:assert/strict";
import { JSDOM } from "jsdom";
import { readFileSync } from "node:fs";
import { setImmediate as settle } from "node:timers/promises";

const row = {
  id: "opaque",
  text: "<img> Read only",
  line: 12,
  commit: "a".repeat(40),
};
const citation = {
  ...row,
  path: "docs/manual.md",
  start_byte: 33,
  end_byte: 48,
  source_sha256: "b".repeat(64),
};
const $ = (id) => document.querySelector(id);
let client;
async function setup(t) {
  const html = readFileSync(
    new URL("../workspace.html", import.meta.url),
    "utf8",
  );
  const { window } = new JSDOM(html, { url: "http://127.0.0.1:8766" });
  Object.assign(globalThis, { window, document: window.document });
  t.after(() => window.close());
  t.mock.timers.enable({ apis: ["setTimeout"] });
  const pending = [];
  t.mock.method(globalThis, "fetch", (url, options) => {
    const req = Promise.withResolvers();
    pending.push({ ...req, url, options });
    return req.promise;
  });
  if (client) client.mount();
  else client = await import("../workspace.mjs");
  return pending;
}
function request(pending, route, body) {
  const req = pending.shift();
  assert.equal(req.url, "/workspace/" + route);
  assert.equal(req.options.method, "POST");
  const headers = new Headers(req.options.headers);
  assert.equal(headers.get("content-type"), "application/json");
  assert.equal(
    headers.get("x-workspace-csrf"),
    route === "session" ? null : "nonce",
  );
  assert.deepEqual(JSON.parse(req.options.body), body);
  return req;
}
async function reply(req, body, status = 200) {
  req.resolve(Response.json(body, { status }));
  await settle();
}
function pair(pending) {
  $("#code").value = "one-time";
  $("#connect").click();
  assert.equal($("#code").value, "");
  return request(pending, "session", { code: "one-time" });
}
async function connect(t) {
  const pending = await setup(t);
  await reply(pair(pending), { csrf: "nonce", expiresIn: 900 });
  assert.equal(document.activeElement, $("#query"));
  return pending;
}
function search(pending) {
  $("#query").value = "read";
  $("#search").click();
  return request(pending, "search", { query: "read" });
}
async function check(pending) {
  await reply(search(pending), { evidence: [row] });
  assert.match($("#results").textContent, /<img> Read only/);
  assert.equal($("#results img"), null);
  $("#results article button").click();
  return request(pending, "citation", { id: row.id });
}
test("Operator pairs once, searches and verifies the pinned excerpt by opaque ID", async (t) => {
  const pending = await connect(t);
  await reply(await check(pending), citation);
  for (const value of [
    citation.path,
    row.text,
    row.commit,
    citation.source_sha256,
    "33",
    "48",
    "12",
  ])
    assert.ok($("#citation").textContent.includes(value), value);
  assert.equal(document.activeElement, $("#dismiss"));
  $("#results article button").click();
  assert.equal($("#citation"), null);
  await reply(request(pending, "citation", { id: row.id }), citation);
  $("#dismiss").click();
  assert.equal(document.activeElement, $("#results article button"));
  await reply(search(pending), { evidence: [] });
  assert.match($("#status").textContent, /no matches/i);
  $("input#query").value = "again";
  $("#close").click();
  assert.equal($("#query").value, "");
  await reply(request(pending, "close", {}), {});
  assert.match($("#status").textContent, /closed/i);
});
test("A bad code and a withdrawn grant expose no response content", async (t) => {
  const pending = await setup(t);
  $("#code").value = "discard";
  window.dispatchEvent(new window.Event("pagehide"));
  assert.equal($("#code").value, "");
  await reply(pair(pending), { reason: "private" }, 403);
  assert.match($("#status").textContent, /code/i);
  await reply(pair(pending), { csrf: "nonce", expiresIn: 900 });
  await reply(await check(pending), { reason: "private" }, 403);
  assert.match($("#status").textContent, /access|expired/i);
  assert.doesNotMatch(document.body.textContent, /Read only|private/);
  assert.equal($("#query").value, "");
});
test("Stop ignores late results and errors allow retry", async (t) => {
  const pending = await connect(t);
  const first = search(pending);
  $("#find").requestSubmit();
  assert.equal(pending.length, 0);
  $("#stop").click();
  assert.ok(first.options.signal.aborted);
  assert.equal(document.activeElement, $("#query"));
  const again = search(pending);
  await reply(first, { evidence: [row] });
  assert.equal($("#results article"), null);
  await reply(again, {}, 400);
  assert.match($("#status").textContent, /keyword/i);
  await reply(search(pending), {}, 503);
  assert.match($("#status").textContent, /unavailable/i);
  search(pending).reject(Error());
  await settle();
  assert.match($("#status").textContent, /connection|reach/i);
  const timeout = search(pending);
  t.mock.timers.tick(30000);
  assert.ok(timeout.options.signal.aborted);
  timeout.reject(Error());
  await settle();
  assert.match($("#status").textContent, /timed out/i);
});
test("Expiry clears evidence and query without waiting for another request", async (t) => {
  const pending = await connect(t);
  await reply(await check(pending), citation);
  t.mock.timers.tick(900000);
  assert.doesNotMatch(document.body.textContent, /Read only|manual\.md/);
  assert.equal($("#query").value, "");
  assert.match($("#status").textContent, /expired/i);
});
test("Leaving closes the session and cancels in-flight work", async (t) => {
  const pending = await connect(t);
  const req = search(pending);
  window.dispatchEvent(new window.Event("pagehide"));
  assert.ok(req.options.signal.aborted);
  req.reject(Error());
  assert.ok(request(pending, "close", {}).options.keepalive);
  assert.equal($("#query").value, "");
  await settle();
});
