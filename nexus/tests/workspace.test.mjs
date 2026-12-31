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

const preview = {
  revision: "current1",
  active: "",
  roots: [
    { name: "book", kind: "git", version: "abc123" },
    { name: "docs", kind: "folder", version: "abc777" },
  ],
  files: [
    { id: "guide", root: 0, path: "docs/README.md", bytes: 11 },
    { id: "notes", root: 1, path: "<img>/README.md", bytes: 21 },
  ],
  skipped: { binary: 1, private: 2 },
  bytes: 32,
  queued: 2,
  indexed: 0,
  failed: 0,
  reused: 0,
};
const indexed = {
  ...preview,
  active: preview.revision,
  queued: 0,
  indexed: 2,
  reused: 1,
};
const empty = {
  revision: "",
  active: "",
  queued: 0,
  indexed: 0,
  failed: 0,
  reused: 0,
  bytes: 0,
  files: [],
  roots: [],
  skipped: {},
};
async function sources(t) {
  const pending = await setup(t);
  await reply(pair(pending), { csrf: "nonce", expiresIn: 900, sources: true });
  assert.equal($("#search").disabled, true);
  assert.equal(document.activeElement, $("#preview"));
  return pending;
}
function review(
  state = preview,
  rows = state.files.map(() => "added"),
  removed = 0,
) {
  return {
    review: 1,
    state,
    changes: { rows, removed },
    searchable: rows.filter((r) => r === "unchanged").length,
  };
}
async function beginReview(pending, data = preview) {
  $("#preview").click();
  await reply(request(pending, "preview", {}), data);
  assert.equal(
    $("#confirm").hidden,
    true,
    "wait for reviewed rows before confirmation",
  );
  assert.equal($("#confirm").onclick, null);
  return request(pending, "progress", { review: 1 });
}
async function showPreview(pending, data = preview) {
  const rows = data.files.map(() => (data.active ? "unchanged" : "added"));
  await reply(await beginReview(pending, data), review(data, rows));
}
test("Primary preview mouse-down defers focus and dispatch until activation", async (t) => {
  const pending = await sources(t);
  const button = $("#preview");
  const focused = t.mock.method(button, "focus");
  const down = (buttonCode) =>
    new window.MouseEvent("mousedown", {
      button: buttonCode,
      cancelable: true,
      bubbles: true,
    });
  const right = down(2);
  button.dispatchEvent(right);
  assert.equal(right.defaultPrevented, false);
  assert.equal(focused.mock.callCount(), 0);
  const primary = down(0);
  button.dispatchEvent(primary);
  assert.equal(primary.defaultPrevented, true);
  assert.equal(focused.mock.callCount(), 0);
  assert.equal(pending.length, 0);
  await showPreview(pending);
});

test("Source review distinguishes the searchable subset and proposed files before confirmation", async (t) => {
  const pending = await sources(t);
  assert.match(
    $("#sources").textContent,
    /Changed or missing files leave search immediately\. Cancel keeps them\s+out\./,
  );
  const state = { ...preview, active: "previous" };
  await reply(
    await beginReview(pending, state),
    review(state, ["changed", "unchanged"], 1),
  );
  assert.match($("#revision").textContent, /1 file searchable/i);
  assert.match(
    $("#changes").textContent,
    /0 added.*1 changed.*1 unchanged.*1 removed/,
  );
  assert.match($("#status").textContent, /1 file searchable/);
  assert.match($("#files li").textContent, /Changed/);
  assert.match($("#files li:nth-child(2)").textContent, /Unchanged/);
  assert.equal($("#files details code").textContent, "guide");
  assert.match($("#roots details").textContent, /abc123/);
  assert.equal($("#preview").getAttribute("aria-describedby"), "prune");
  assert.equal($("#confirm").textContent, "Index 2 reviewed files");
  assert.equal($("#cancel").hidden, false);
  $("#cancel").click();
  await reply(request(pending, "cancel", {}), {
    ...indexed,
    files: [preview.files[1]],
    indexed: 1,
  });
  assert.match($("#status").textContent, /1 file searchable/);
  assert.equal($("#changes").textContent, "");
  assert.equal($("#files li").textContent.includes("guide"), false);
  assert.equal(document.activeElement, $("#preview"));
});
for (const route of ["search", "citation"]) {
  test(`A ${route} conflict invalidates a pending review and focuses Review again`, async (t) => {
    const pending = await sources(t);
    await showPreview(pending, { ...preview, active: "previous" });
    assert.equal($("#confirm").hidden, false);
    assert.equal($("#search").disabled, false);
    if (route === "citation") {
      await reply(search(pending), { evidence: [row] });
      const button = $("#results article button");
      button.focus();
      button.click();
      await reply(request(pending, "citation", { id: row.id }), {}, 409);
    } else await reply(search(pending), {}, 409);
    assert.equal($("#confirm").hidden, true);
    assert.equal($("#confirm").onclick, null);
    assert.equal($("#files ul").textContent, "");
    assert.equal($("#results").textContent, "");
    assert.equal($("#preview").textContent, "Review again");
    assert.equal(document.activeElement, $("#preview"));
    assert.equal(pending.length, 0);
  });
}
test("Search-only conflicts keep paired management hidden", async (t) => {
  const pending = await connect(t);
  await reply(search(pending), {}, 409);
  assert.equal($("#sources").hidden, true);
  assert.equal($("#query").disabled, false);
  assert.equal(document.activeElement, $("#query"));
  assert.match($("#status").textContent, /Check your sources/);
});
test("A failed batch discloses only the remaining search count and requires fresh review", async (t) => {
  const pending = await sources(t);
  const state = { ...preview, active: "previous" };
  await reply(
    await beginReview(pending, state),
    review(state, ["changed", "unchanged"], 1),
  );
  await reply(confirm(pending), {}, 409);
  await reply(
    request(pending, "progress", { review: 1 }),
    review({ ...state, failed: 2, queued: 0 }, ["changed", "unchanged"], 1),
  );
  assert.equal($("#revision code").textContent, "previous");
  assert.match($("#revision").textContent, /1 file searchable/);
  assert.equal($("#files ul").textContent, "");
  assert.equal($("#confirm").onclick, null);
  assert.equal($("#search").disabled, false);
  assert.equal(document.activeElement, $("#preview"));
});
test("Search precedes the long review list and invalid failure telemetry cannot restore active access", async (t) => {
  const pending = await sources(t);
  await showPreview(pending);
  await reply(confirm(pending), {}, 409);
  await reply(request(pending, "progress", { review: 1 }), {
    ...review(indexed),
    searchable: 4097,
  });
  assert.equal($("#search").disabled, true);
  assert.equal($("#revision").textContent, "");
  assert.equal($("#files ul").textContent, "");
  assert.equal(document.activeElement, $("#preview"));
  await showPreview(pending);
  await reply(confirm(pending), indexed);
  assert.ok(
    $("#find").compareDocumentPosition($("#sources")) &
      window.Node.DOCUMENT_POSITION_FOLLOWING,
  );
});
test("A superseded review cannot enable a stale confirmation or move focus even with the same digest", async (t) => {
  const pending = await sources(t);
  const old = await beginReview(pending);
  $("#cancel").click();
  assert.ok(old.options.signal.aborted);
  await reply(request(pending, "cancel", {}), empty);
  const fresh = await beginReview(pending);
  await reply(old, review());
  assert.equal($("#confirm").hidden, true);
  assert.notEqual(document.activeElement, $("#confirm"));
  await reply(fresh, review());
  assert.equal(document.activeElement, $("#confirm"));
  assert.equal($("#confirm").hidden, false);
});
test("A mismatched or failed review clears the draft until the next explicit preview", async (t) => {
  const pending = await sources(t);
  for (const data of [
    null,
    { ...review(), review: 2 },
    { ...review(), state: { ...preview, revision: "other" } },
    { ...review(), changes: null },
    { ...review(), state: { ...preview, files: preview.files.slice(1) } },
    { ...review(), state: { ...preview, files: preview.files.toReversed() } },
    review(preview, ["changed"]),
    review(preview, ["unchanged", "injected"]),
    { ...review(), searchable: 2 },
    { ...review(), changes: { rows: ["added", "added"], removed: -1 } },
    review({ ...preview, failed: 1 }),
    review(preview, ["changed", "changed"], 4097),
    review(preview, [["added"], "added"]),
    review({ ...preview, active: "unexpected" }),
  ]) {
    await reply(await beginReview(pending), data);
    assert.equal($("#confirm").hidden, true);
    assert.equal($("#confirm").onclick, null);
    assert.equal($("#files ul").textContent, "");
    assert.equal($("#query").disabled, true);
    assert.equal(document.activeElement, $("#preview"));
    assert.match($("#preview").textContent, /review again/i);
    assert.equal(pending.length, 0);
  }
  await reply(await beginReview(pending), {}, 409);
  assert.equal($("#confirm").onclick, null);
  assert.equal($("#preview").textContent, "Review again");
  const read = await beginReview(pending);
  t.mock.timers.tick(10000);
  await reply(read, review());
  assert.match($("#status").textContent, /timed out/i);
  assert.match($("#preview").textContent, /retry/i);
  const offline = await beginReview(pending);
  offline.reject(Error("private"));
  await settle();
  assert.match($("#status").textContent, /offline/i);
  assert.doesNotMatch($("#status").textContent, /private/);
  assert.equal(document.activeElement, $("#preview"));
  await showPreview(pending);
  await reply(confirm(pending), indexed);
  const stale = await beginReview(pending);
  assert.equal($("#files ul").textContent, "");
  await reply(stale, {}, 403);
  assert.equal(document.activeElement, $("#code"));
  assert.equal($("#sources").hidden, true);
  assert.doesNotMatch(document.body.textContent, /README.md|book|abc777/);
});
function confirm(pending, revision = preview.revision) {
  $("#confirm").click();
  return request(pending, "batch", { revision });
}
test("Preview counts and skipped reasons require confirmation before indexing multiple batches", async (t) => {
  const pending = await sources(t);
  await showPreview(pending);
  assert.equal(pending.length, 0);
  assert.equal($("#confirm").hidden, false);
  assert.equal(document.activeElement, $("#confirm"));
  assert.match($("#roots").textContent, /book.*abc123.*docs.*abc777/);
  assert.equal($("#summary").children.length, 7);
  assert.match($("#summary").textContent, /32 bytes/);
  assert.match($("#summary").textContent, /3 skipped/);
  assert.match($("#sources").textContent, /binary/);
  assert.match($("#files").textContent, /docs\/README.md/);
  assert.match($("#files").textContent, /<img>\/README.md/);
  assert.equal($("#files img"), null);
  assert.match($("#files").textContent, /same name/i);
  await reply(confirm(pending), { ...preview, indexed: 1, queued: 1 });
  assert.match($("#summary").textContent, /1 queued/);
  assert.equal($("#cancel").hidden, false);
  assert.equal($("#search").disabled, true);
  await reply(
    request(pending, "batch", { revision: preview.revision }),
    indexed,
  );
  assert.equal($("#search").disabled, false);
  assert.equal(document.activeElement, $("#query"));
  assert.match($("#summary").textContent, /1 reused/);
  assert.match($("#revision").textContent, /current1/);
  await reply(search(pending), {
    evidence: [{ ...row, kind: "folder", rootLabel: "2. docs" }],
  });
  assert.match($("#results h2").textContent, /folder/i);
  $("#results button").click();
  await reply(request(pending, "citation", { id: row.id }), {
    ...citation,
    kind: "folder",
    rootLabel: "2. docs",
  });
  assert.match($("#citation").textContent, /2\. docs/);
  assert.match($("#citation").textContent, /version/i);
  $("#files button[data-id=notes]").click();
  assert.equal($("#results").textContent, "");
  await reply(request(pending, "withdraw", { id: "notes" }), empty);
  assert.equal($("#search").disabled, true);
  assert.doesNotMatch($("#sources").textContent, /README.md/);
  $("#close").click();
  await reply(request(pending, "close", {}), {});
  assert.equal($("#sources").hidden, true);
});
test("Cancel aborts a refresh and pending responses cannot replace the active revision", async (t) => {
  const pending = await sources(t);
  await showPreview(pending);
  await reply(confirm(pending), indexed);
  await showPreview(pending, {
    ...preview,
    revision: "current2",
    active: "current1",
  });
  assert.match($("#revision").textContent, /current1/);
  const req = confirm(pending, "current2");
  assert.equal($("#search").disabled, true);
  assert.equal($("#stop").hidden, true);
  assert.equal(document.activeElement, $("#cancel"));
  $("#cancel").click();
  assert.ok(req.options.signal.aborted);
  await reply(request(pending, "cancel", {}), indexed);
  await reply(req, { ...indexed, active: "current2" });
  assert.match($("#revision").textContent, /current1/);
  assert.equal($("#search").disabled, false);
  assert.match($("#status").textContent, /cancel/i);
  await reply(search(pending), {}, 409);
  assert.match($("#status").textContent, /preview/i);
});
test("Empty imports and incomplete batches invite retry without claiming coverage", async (t) => {
  const pending = await sources(t);
  await showPreview(pending, empty);
  assert.equal($("#confirm").hidden, true);
  assert.match($("#status").textContent, /no eligible/i);
  await showPreview(pending);
  await reply(confirm(pending), {}, 503);
  assert.match($("#status").textContent, /incomplete/i);
  assert.match($("#preview").textContent, /retry/i);
  assert.equal($("#search").disabled, true);
  await showPreview(pending);
  await reply(confirm(pending), { ...preview, failed: 1, queued: 0 });
  assert.match($("#status").textContent, /incomplete/i);
  await showPreview(pending);
  await reply(confirm(pending), indexed);
  await reply(search(pending), {
    evidence: [{ ...row, kind: "git", rootLabel: "1. book" }],
  });
  assert.match($("#results h2").textContent, /Git/);
  t.mock.timers.tick(900000);
  assert.doesNotMatch(document.body.textContent, /README.md|book|abc777/);
});

test("Refresh failure reconciles failed counts and expiry interrupts requests", async (t) => {
  const pending = await sources(t);
  $("#find").requestSubmit();
  assert.equal(pending.length, 0);
  await showPreview(pending, { ...preview, files: [preview.files[0]] });
  assert.doesNotMatch($("#files").textContent, /same name/i);
  await reply(confirm(pending), {}, 409);
  await reply(
    request(pending, "progress", { review: 1 }),
    review({ ...preview, failed: 1 }),
  );
  assert.match($("#status").textContent, /incomplete/i);
  assert.match($("#summary").textContent, /1 failed/);
  $("#preview").click();
  request(pending, "preview", {}).reject(Error("broken"));
  await settle();
  assert.match($("#status").textContent, /incomplete/i);
  assert.equal(document.activeElement, $("#preview"));
  $("#preview").click();
  const late = request(pending, "preview", {});
  t.mock.timers.tick(900000);
  assert.ok(late.options.signal.aborted);
  await reply(late, preview);
  assert.equal($("#sources").hidden, true);
  assert.doesNotMatch(document.body.textContent, /README.md|book/);
});
test("Withdraw interrupts a query and cannot leak a late result", async (t) => {
  const pending = await sources(t);
  await showPreview(pending);
  await reply(confirm(pending), indexed);
  const late = search(pending);
  $("#files button[data-id=guide]").click();
  assert.ok(late.options.signal.aborted);
  await reply(request(pending, "withdraw", { id: "guide" }), {
    ...indexed,
    files: [preview.files[1]],
  });
  await reply(late, { evidence: [row] });
  assert.equal($("#results").textContent, "");
  assert.equal($("#files button[data-id=guide]"), null);
});

test("Withdrawal returns focus to the review heading and clears stale file controls", async (t) => {
  const pending = await sources(t);
  await showPreview(pending);
  const batch = confirm(pending);
  $("#files button").click();
  assert.equal(batch.options.signal.aborted, true);
  await reply(request(pending, "withdraw", { id: "guide" }), empty);
  assert.equal(document.activeElement, $("#sources-title"));
  assert.equal($("#files ul").textContent, "");
  assert.match($("#status").textContent, /0 files searchable/);
  await reply(batch, indexed);
  assert.equal($("#query").disabled, true);
});
const generator = {
  id: "qwen2.5-0.5b-instruct-q4_k_m",
  endpoint: "http://127.0.0.1:8077",
  contextTokens: 2048,
  outputTokens: 32,
  prompt: "What planet do we live on?",
  sha256: "3".repeat(64),
};

function choose(pending, model, version) {
  $("#model").value = model ?? "";
  $("#model").dispatchEvent(new window.Event("change"));
  return request(pending, "model", { model, version });
}

async function local(t) {
  const pending = await setup(t);
  await reply(pair(pending), { csrf: "nonce", expiresIn: 900, generator });
  assert.equal($("#models")?.hidden, false, "paired model settings visible");
  $("#models summary").click();
  assert.equal($("#model").value, "");
  assert.equal(pending.length, 0);
  await reply(choose(pending, generator.id, 1), {});
  return pending;
}

function probe(pending, version = 1) {
  $("#test-model").click();
  return request(pending, "model/test", { version });
}

test("Local model connection shows the fixed prompt and displays the generated reply as text", async (t) => {
  const pending = await local(t);
  for (const text of [
    generator.id,
    generator.endpoint,
    generator.prompt,
    "2048",
    "32",
  ])
    assert.ok($("#models").textContent.includes(text), text);
  assert.match($("#models").textContent, /embedding/i);
  $("#query").value = "sensitive query";
  const req = probe(pending);
  assert.equal($("#test-model").disabled, true);
  await reply(req, { text: "<img> Earth" });
  assert.equal($("#model-reply").textContent, "<img> Earth");
  assert.equal($("#model-reply img"), null);
  await reply(choose(pending, null, 2), {});
  assert.equal($("#model-reply").textContent, "");
});

test("Timeout or unavailable model keeps search usable and retry explicit", async (t) => {
  const pending = await local(t);
  for (const [status, reason] of [
    [504, /timed out/i],
    [503, /unavailable/i],
  ]) {
    const req = probe(pending);
    await reply(search(pending), { evidence: [row] });
    await reply(req, { error: "sensitive details" }, status);
    assert.match($("#model-status").textContent, reason);
    assert.doesNotMatch($("#models").textContent, /sensitive details/);
    assert.match($("#results").textContent, /Read only/);
    assert.equal(pending.length, 0);
  }
});

test("Disconnect interrupts generation and a reconnected model rejects late responses", async (t) => {
  const pending = await local(t);
  const first = probe(pending);
  $("#disconnect").click();
  assert.ok(first.options.signal.aborted);
  await reply(request(pending, "model", { model: null, version: 2 }), {});
  assert.equal($("#model").value, "");
  assert.equal(document.activeElement, $("#model"));
  await reply(choose(pending, generator.id, 3), {});
  await reply(probe(pending, 3), { text: "Fresh" });
  await reply(first, { text: "Stale" });
  assert.equal($("#model-reply").textContent, "Fresh");
});

test("A stale selection needs a new choice and lost selection requests do not enable testing", async (t) => {
  const pending = await local(t);
  await reply(probe(pending), {}, 409);
  assert.equal($("#model").value, "");
  assert.match($("#model-status").textContent, /select the model again/i);
  const failed = choose(pending, generator.id, 2);
  failed.reject(Error("no route"));
  await settle();
  assert.equal($("#model-info").hidden, true);
  assert.match($("#model-status").textContent, /unconfirmed/i);
  await reply(choose(pending, generator.id, 3), {});
  const slow = probe(pending, 3);
  t.mock.timers.tick(12000);
  assert.ok(slow.options.signal.aborted);
  await reply(slow, { text: "late" });
  assert.equal($("#model-reply").textContent, "");
  assert.match($("#model-status").textContent, /timed out/i);
  probe(pending, 3).reject(Error("lost network"));
  await settle();
  assert.match($("#model-status").textContent, /unavailable/i);
});

test("A withdrawn grant clears the model, credentials and any concurrent query", async (t) => {
  const pending = await local(t);
  const req = search(pending);
  await reply(probe(pending), {}, 403);
  assert.ok(req.options.signal.aborted);
  assert.ok($("#models").hidden);
  assert.equal($("#query").value, "");
  assert.equal($("#model-endpoint").textContent, "");
  assert.match($("#status").textContent, /withdrawn/i);
});

for (const close of [false, true]) {
  test(
    (close ? "Close" : "Expiry") + " suppresses in-flight model replies",
    async (t) => {
      const pending = await local(t);
      const req = probe(pending);
      if (close) $("#close").click();
      else t.mock.timers.tick(900000);
      assert.ok(req.options.signal.aborted);
      await reply(req, { text: "secret" });
      assert.equal($("#model-reply").textContent, "");
      assert.ok($("#models").hidden);
    },
  );
}

const question = "Where is orchid?";
const plan = {
  turn: "1".repeat(32),
  status: "ready",
  input: 510,
  reserve: 32,
  available: 1506,
  percent: 26,
  request: "<img> Orchid",
  evidence: [
    { ...row, rootLabel: "book", path: "docs/README.md", kind: "git" },
  ],
};
const completed = {
  status: "answered",
  answer: "<img> Orchid.",
  citations: [row.id],
  usage: { input: 170, output: 3, total: 173 },
};

function editQuestion(value) {
  $("#question").value = value;
  $("#question").dispatchEvent(new window.Event("input"));
}
async function chat(t) {
  const pending = await setup(t);
  await reply(pair(pending), {
    csrf: "nonce",
    expiresIn: 900,
    sources: true,
    generator,
  });
  await showPreview(pending);
  await reply(confirm(pending), indexed);
  await reply(choose(pending, generator.id, 1), {});
  assert.equal(
    $("#chat")?.hidden,
    false,
    "chat available for active files and local generation",
  );
  assert.equal($("#chat-file").value, "");
  $("#chat-file").value = "guide";
  $("#chat-file").dispatchEvent(new window.Event("change"));
  editQuestion(question);
  return pending;
}
function prepare(pending, label = "preview-turn", text = question) {
  $("#" + label).click();
  return request(pending, "chat/preview", {
    version: 1,
    files: ["guide"],
    question: text,
  });
}
function ask(pending, turn = plan.turn) {
  $("#ask").click();
  return request(pending, "chat/ask", { turn });
}
test("Chat discloses the selected request, checks inline evidence and refreshes the budget for follow-ups", async (t) => {
  const pending = await chat(t);
  await reply(prepare(pending), plan);
  assert.equal($("#turn-request").textContent, plan.request);
  assert.equal($("#turn-meter").value, plan.percent);
  assert.ok($("#turn-excerpts").textContent.includes(row.text));
  assert.ok($("#turn-excerpts").textContent.includes("docs/README.md"));
  assert.match($("#turn-budget").textContent, /510.*32.*1,?506/);
  assert.match($("#turn-heading").textContent, /1 file$/);
  assert.equal(pending.length, 0);
  await reply(ask(pending), completed);
  assert.ok($("#answer").textContent.includes(completed.answer));
  assert.equal($("#chat img"), null);
  assert.match($("#chat-usage").textContent, /173/);
  $("#chat-evidence button").click();
  await reply(
    request(pending, "chat/citation", { turn: plan.turn, id: row.id }),
    citation,
  );
  assert.match($("#chat-citation").textContent, /manual.md/);
  editQuestion("And on Friday?");
  assert.equal($("#turn-budget").textContent, "");
  assert.equal($("#turn-excerpts").textContent, "");
  assert.equal($("#chat-citation"), null);
  await reply(prepare(pending, "preview-turn", "And on Friday?"), {
    ...plan,
    turn: "next",
  });
  await reply(ask(pending, "next"), {
    ...completed,
    status: "unsupported",
    answer: "",
    citations: [],
  });
  assert.match($("#chat-status").textContent, /support|uncertain/i);
});
test("Source withdrawal interrupts a generation without releasing the late answer", async (t) => {
  const pending = await chat(t);
  await reply(prepare(pending), plan);
  const late = ask(pending);
  $("#files button[data-id=guide]").click();
  assert.ok(late.options.signal.aborted);
  await reply(request(pending, "withdraw", { id: "guide" }), empty);
  await reply(late, completed);
  assert.equal($("#chat").hidden, true);
  assert.doesNotMatch($("#chat").textContent, /Orchid/);
});
test("Stop preserves the question and Retry requires a fresh preview before search fallback", async (t) => {
  const pending = await chat(t);
  await reply(prepare(pending), plan);
  const first = ask(pending);
  $("#stop-turn").click();
  assert.ok(first.options.signal.aborted);
  await reply(request(pending, "chat/stop", { turn: plan.turn }), {});
  await reply(first, completed);
  assert.equal($("#question").value, question);
  assert.equal($("#answer").textContent, "");
  assert.match($("#chat-status").textContent, /stopped/i);
  await reply(prepare(pending, "retry"), { ...plan, turn: "again" });
  assert.equal(pending.length, 0);
  await reply(ask(pending, "again"), {
    status: "offline",
    answer: "",
    citations: [],
    usage: { input: null, output: null, total: null },
  });
  assert.match($("#chat-status").textContent, /search only/i);
  assert.match($("#chat-evidence").textContent, /Read only/);
  assert.equal($("#question").value, question);
});

test("Empty, over-budget and invalid questions keep Ask unavailable", async (t) => {
  const pending = await chat(t);
  for (const [status, reason] of [
    ["blocked", /over budget/i],
    ["empty", /no matching/i],
  ]) {
    await reply(prepare(pending), { status });
    assert.equal($("#ask").hidden, true);
    assert.match($("#chat-status").textContent, reason);
  }
  await reply(prepare(pending), {}, 400);
  assert.match($("#chat-status").textContent, /question/i);
  const lost = prepare(pending);
  lost.reject(Error("offline"));
  await settle();
  assert.match($("#chat-status").textContent, /retry/i);
  const late = prepare(pending, "retry");
  t.mock.timers.tick(22000);
  assert.ok(late.options.signal.aborted);
  await reply(late, plan);
  assert.equal($("#ask").hidden, true);
});
test("Preview invalidation rejects late requests and switching models clears evidence", async (t) => {
  const pending = await chat(t);
  const late = prepare(pending);
  editQuestion("And tomorrow?");
  assert.ok(late.options.signal.aborted);
  await reply(late, plan);
  assert.equal($("#ask").hidden, true);
  await reply(prepare(pending, "preview-turn", "And tomorrow?"), {
    ...plan,
    omitted: ["overlap"],
    evidence: [...plan.evidence, { ...row, id: "extra" }],
  });
  assert.match($("#turn-budget").textContent, /Excerpts omitted · 1/);
  await reply(ask(pending), completed);
  assert.equal($("#chat-evidence button[data-id=extra]"), null);
  $("#chat-evidence button").click();
  await reply(
    request(pending, "chat/citation", { turn: plan.turn, id: row.id }),
    {},
    409,
  );
  assert.match($("#chat-status").textContent, /changed/i);
  assert.equal($("#answer").textContent, "");
  await reply(choose(pending, null, 2), {});
  assert.equal($("#question").value, "");
  assert.equal($("#chat").hidden, true);
});
test("Chat conflicts clear search excerpts and cancel late citation responses", async (t) => {
  const pending = await chat(t);
  const late = await check(pending);
  await reply(prepare(pending), {}, 409);
  assert.equal($("#results").textContent, "");
  assert.ok(late.options.signal.aborted);
  await reply(late, citation);
  assert.equal($("#citation"), null);
  assert.match($("#status").textContent, /changed/i);
  await reply(search(pending), { evidence: [] });
  assert.match($("#status").textContent, /No matches/);
});

test("Search conflicts discard a prior chat disclosure and ignore late answers", async (t) => {
  const pending = await chat(t);
  await reply(prepare(pending), plan);
  const late = ask(pending);
  await reply(search(pending), {}, 409);
  assert.equal($("#turn-request").textContent, "");
  assert.ok(late.options.signal.aborted);
  await reply(late, completed);
  assert.equal($("#answer").textContent, "");
  assert.equal($("#ask").hidden, true);
});

test("Revoked session clears simultaneous chat and search", async (t) => {
  const pending = await chat(t);
  const req = search(pending);
  await reply(prepare(pending), {}, 403);
  assert.ok(req.options.signal.aborted);
  assert.equal($("#chat").hidden, true);
  assert.equal($("#question").value, "");
  assert.match($("#status").textContent, /expired/i);
});
test("Choosing the local model before indexing still requires a fresh active file", async (t) => {
  const pending = await setup(t);
  await reply(pair(pending), {
    csrf: "nonce",
    expiresIn: 900,
    sources: true,
    generator,
  });
  await reply(choose(pending, generator.id, 1), {});
  assert.equal($("#chat").hidden, true);
  await showPreview(pending);
  assert.equal($("#chat").hidden, true);
  await reply(confirm(pending), indexed);
  assert.equal($("#chat").hidden, false);
  assert.equal($("#chat-file").options.length, 3);
  assert.equal($("#chat-file").value, "");
  await showPreview(pending);
  assert.equal($("#chat").hidden, true);
  assert.equal($("#chat-file").options.length, 1);
});

test("Repeating citation checks only displays the latest response", async (t) => {
  const pending = await chat(t);
  await reply(prepare(pending), plan);
  await reply(ask(pending), completed);
  const checkCitation = () => {
    $("#chat-evidence button").click();
    return request(pending, "chat/citation", { turn: plan.turn, id: row.id });
  };
  await reply(checkCitation(), citation);
  const late = checkCitation();
  assert.equal($("#chat-citation"), null);
  await reply(checkCitation(), citation);
  assert.ok(late.options.signal.aborted);
  await reply(late, { ...citation, text: "late" });
  assert.doesNotMatch($("#chat-citation").textContent, /late/);
  $("#dismiss-chat").click();
  assert.equal(document.activeElement, $("#chat-evidence button"));
});

test("Index completion during a model update waits for confirmation", async (t) => {
  const pending = await setup(t);
  await reply(pair(pending), {
    csrf: "nonce",
    expiresIn: 900,
    sources: true,
    generator,
  });
  await showPreview(pending);
  const choice = choose(pending, generator.id, 1);
  await reply(confirm(pending), indexed);
  assert.equal($("#chat").hidden, true);
  await reply(choice, {});
  assert.equal($("#chat").hidden, false);
});
function selectChatFile(selector, value) {
  const select = $(selector);
  assert.ok(select, "second file selection is available");
  select.value = value;
  select.dispatchEvent(new window.Event("change"));
}
test("Joint chat discloses both selected files and checks both citations before a follow-up", async (t) => {
  const pending = await chat(t);
  const second = $("#chat-second");
  assert.equal(second?.value, "", "second file must be optional");
  assert.equal(second.closest("[hidden]"), null);
  assert.match(second.labels[0].textContent, /folder/i);
  assert.deepEqual(
    Array.from(second.options, (option) => option.value),
    ["", "notes"],
  );
  selectChatFile("#chat-second", "notes");
  const note = {
    ...row,
    id: "two",
    text: "Orchid grows in April.",
    kind: "folder",
    rootLabel: "docs",
    path: "<img>/README.md",
  };
  const joint = { ...plan, evidence: [...plan.evidence, note] };
  const files = ["guide", "notes"];
  $("#preview-turn").click();
  await reply(
    request(pending, "chat/preview", { files, version: 1, question }),
    joint,
  );
  assert.match($("#turn-excerpts").textContent, /book.*docs.*April/);
  assert.match($("#turn-heading").textContent, /2 files/);
  assert.match($("#turn-budget").textContent, /Tokens.*510.*32.*1506/i);
  assert.match($("#turn-excerpts strong").textContent, /Git/);
  assert.match($("#turn-excerpts strong:last-of-type").textContent, /Folder/);
  const req = ask(pending);
  assert.ok(second.disabled);
  const answer = row.text + "\n" + note.text;
  await reply(req, { ...completed, answer, citations: [row.id, note.id] });
  assert.equal(second.disabled, false);
  assert.equal($("#answer").textContent, answer);
  assert.match($("#chat-usage").textContent, /Attempt 1/);
  for (const source of joint.evidence) {
    $("#chat-evidence button[data-id=" + source.id + "]").click();
    await reply(
      request(pending, "chat/citation", { turn: plan.turn, id: source.id }),
      { ...citation, ...source },
    );
    assert.ok($("#chat-citation").textContent.includes(source.path));
  }
  assert.equal($("#chat img"), null);
  const follow = "And when does it grow?";
  editQuestion(follow);
  $("#preview-turn").click();
  await reply(
    request(pending, "chat/preview", { files, version: 1, question: follow }),
    joint,
  );
  selectChatFile("#chat-second", "");
  assert.ok($("#ask").hidden);
  assert.equal($("#turn-request").textContent, "");
  await reply(prepare(pending, "preview-turn", follow), plan);
});
test("Joint chat resets optional consent when switching primary files and withdrawing a source", async (t) => {
  const pending = await chat(t);
  selectChatFile("#chat-second", "notes");
  selectChatFile("#chat-file", "notes");
  const second = $("#chat-second");
  assert.equal(second.value, "");
  assert.match(second.labels[0].textContent, /Git/);
  assert.deepEqual(
    Array.from(second.options, (option) => option.value),
    ["", "guide"],
  );
  selectChatFile("#chat-file", "");
  assert.ok(second.closest("[hidden]"));
  selectChatFile("#chat-file", "notes");
  selectChatFile("#chat-second", "guide");
  $("#preview-turn").click();
  const req = request(pending, "chat/preview", {
    files: ["notes", "guide"],
    version: 1,
    question,
  });
  $("#files button[data-id=guide]").click();
  assert.ok(req.options.signal.aborted);
  await reply(request(pending, "withdraw", { id: "guide" }), {
    ...indexed,
    files: [indexed.files[1]],
    indexed: 1,
  });
  await reply(req, plan);
  assert.ok($("#ask").hidden);
  assert.equal($("#turn-request").textContent, "");
  assert.equal($("#chat-file").value, "");
  selectChatFile("#chat-file", "notes");
  assert.ok(second.closest("[hidden]"));
  assert.equal(second.options.length, 1);
  assert.doesNotMatch($("#chat").textContent, /book/);
});
test("Joint chat requires a match in both files and forgets the pair on disconnect", async (t) => {
  const pending = await chat(t);
  selectChatFile("#chat-second", "notes");
  $("#preview-turn").click();
  await reply(
    request(pending, "chat/preview", {
      files: ["guide", "notes"],
      version: 1,
      question,
    }),
    { status: "empty" },
  );
  assert.match($("#chat-status").textContent, /both files/i);
  assert.ok($("#ask").hidden);
  await reply(choose(pending, null, 2), {});
  await reply(choose(pending, generator.id, 3), {});
  assert.equal($("#chat-file").value, "");
  assert.equal($("#chat-second").value, "");
  assert.ok($("#chat-second").closest("[hidden]"));
});

async function pg(t) {
  const q = await setup(t);
  await reply(pair(q), {
    csrf: "nonce",
    expiresIn: 900,
    postgres: { version: 1, label: "Lab export" },
  });
  assert.equal(document.activeElement.id, "pg-add");
  assert.equal($("#find").hidden, true);
  $("#pg-add").click();
  $("#pg-name").value = "Lab notes";
  $("#pg-test").click();
  async function next(op, data) {
    const req = q.shift();
    assert.equal(req.url, "/workspace/postgres/v1");
    const body = JSON.parse(req.options.body);
    assert.equal(body.op, op);
    assert.equal(
      new Headers(req.options.headers).get("x-workspace-csrf"),
      "nonce",
    );
    await reply(req, { status: "ok", ...data }, data.code ? 409 : 200);
    return body;
  }
  return { next, q };
}
const choice = {
  schema: "Reporting",
  table: "Orders",
  view: "notes",
  label: "Public notes",
  columns: [
    { id: "note", label: "Note" },
    { id: "area", label: "Area" },
  ],
  projections: [["note"], ["note", "area"]],
};
async function readyPg(t) {
  const page = await pg(t);
  await page.next("test", { availability: "available", checkedAt: "now" });
  $("#pg-browse").click();
  await page.next("discover", {
    choices: [choice],
    actions: ["preview"],
    limits: { rows: 4, pageRows: 2 },
  });
  return page;
}
const sample = {
  source: "s",
  review: "r",
  observedAt: "now",
  sample: [{ record: "Record A", note: "<img>" }],
  actions: ["approve"],
  total: 1,
  next: null,
  exclusions: [],
};
const activated = {
  state: "active",
  source: "s",
  snapshot: "v1",
  observedAt: "now",
  actions: ["search", "count", "refresh", "withdraw"],
};
async function approvedPg(t) {
  const page = await readyPg(t);
  $("#pg-preview").click();
  const body = await page.next("preview", sample);
  assert.deepEqual(body.columns, ["note"]);
  assert.equal($("#pg img"), null);
  assert.match($("#pg-output").textContent, /<img>/);
  $("#pg-approve").click();
  await page.next("approve", activated);
  assert.equal(document.activeElement.id, "pg-query");
  return page;
}
test("paired record journey inspects, counts, refreshes and clears on withdrawal", async (t) => {
  const { next } = await approvedPg(t);
  $("#pg-query").value = "Orchid";
  $("#pg-search").click();
  const hit = {
    record: "Record B",
    field: "Note",
    excerpt: "Orchid.",
    citation: "c",
  };
  await next("search", { hits: [hit] });
  $("#pg-output button").click();
  await next("cite", {
    ...hit,
    range: [7, 14],
    observedAt: "now",
    snapshot: "v1",
    view: "Public notes",
  });
  assert.match($("#pg-output").textContent, /7.*14/);
  $("#pg-back").click();
  assert.equal(document.activeElement.textContent, "Inspect Note for Record B");
  $("#pg-count").click();
  await next("count", {
    value: 0,
    snapshot: "v1",
    observedAt: "now",
    proof: "p",
    operation: "count-visible-v1",
  });
  assert.match($("#pg-output").textContent, /0 visible/);
  $("#pg-refresh").click();
  await next("refresh", {
    review: "r2",
    changes: { added: 1, changed: 1, missing: 1, unchanged: 1 },
    observedAt: "then",
  });
  assert.match($("#pg-output").textContent, /no longer visible/i);
  $("#pg-approve").click();
  await next("approve", { ...activated, snapshot: "v2" });
  $("#pg-search").click();
  await next("search", { status: "insufficient_evidence", hits: [] });
  assert.match($("#pg-status").textContent, /No matching/);
  $("#pg-withdraw").click();
  $("#pg-keep").click();
  $("#pg-withdraw").click();
  $("#pg-retire").click();
  await next("withdraw", { state: "withdrawn", cleanup: "confirmed" });
  assert.equal($("#pg-output").textContent, "");
  assert.equal($("#pg-name").value, "");
  assert.match($("#pg-status").textContent, /Access withdrawn/);
});

test("review pages, selection change, empty view and refusal stay distinct", async (t) => {
  const { next } = await readyPg(t);
  $("#pg-area").click();
  $("#pg-preview").click();
  assert.deepEqual(
    (
      await next("preview", {
        ...sample,
        actions: ["page"],
        next: "p",
        total: undefined,
      })
    ).columns,
    ["note", "area"],
  );
  $("#pg-page").click();
  await next("page", { sample: [], next: null });
  assert.ok($("#pg-approve").hidden);
  $("#pg-area").click();
  assert.equal($("#pg-output").textContent, "");
  $("#pg-preview").click();
  await next("preview", { status: "error", code: "DENIED" });
  assert.match($("#pg-error").textContent, /denied/i);
  $("#pg-test").click();
  await next("test", { checkedAt: "then" });
  $("#pg-browse").click();
  await next("discover", { choices: [], actions: [] });
  assert.match($("#pg-status").textContent, /No permitted/);
});
test("cancellation fences late completion and keeps withdrawal usable when status is uncertain", async (t) => {
  const { q, next } = await approvedPg(t);
  $("#pg-refresh").click();
  const late = q.shift();
  $("#pg-cancel").click();
  const cancel = await next("cancel", {
    state: "cancelled",
    cleanup: "confirmed",
  });
  assert.equal(cancel.operationId, JSON.parse(late.options.body).operationId);
  await reply(late, { review: "r2" });
  assert.equal($("#pg-approve").hidden, true);
  $("#pg-refresh").click();
  const held = q.shift();
  $("#pg-withdraw").click();
  $("#pg-retire").click();
  await next("withdraw", { status: "error", code: "WITHDRAWAL_UNCONFIRMED" });
  await reply(held, { review: "r2" });
  assert.match($("#pg-error").textContent, /unconfirmed/);
  $("#pg-check").click();
  await next("status", { state: "unconfirmed" });
  assert.ok($("#pg-find").hidden);
  $("#pg-check").click();
  await next("status", { state: "withdrawn" });
  assert.match($("#pg-status").textContent, /Access withdrawn/);
});
test("offline, stale, timeout, late expiry and cleanup require explicit recovery", async (t) => {
  const { q, next } = await approvedPg(t);
  $("#pg-query").value = "phrase";
  $("#pg-search").click();
  await next("search", { status: "error", code: "STALE" });
  assert.ok($("#pg-find").hidden);
  $("#pg-refresh").click();
  q.shift().reject(new Error("unsafe"));
  await settle();
  assert.doesNotMatch($("#pg-error").textContent, /unsafe/);
  $("#pg-refresh").click();
  t.mock.timers.tick(10000);
  q.shift().reject(new Error("unsafe"));
  await settle();
  assert.match($("#pg-error").textContent, /time/i);
  $("#pg-refresh").click();
  await next("refresh", { review: "r2", observedAt: "now" });
  $("#pg-approve").click();
  q.shift().reject(new Error("unsafe"));
  await settle();
  assert.ok(!$("#pg-check").hidden);
  $("#pg-check").click();
  await next("status", { state: "active" });
  t.mock.timers.tick(900000);
  assert.equal($("#pg").hidden, true);
});

test("blank names, refused sessions and unconfirmed cleanup have safe focus and recovery", async (t) => {
  const { next, q } = await pg(t);
  await reply(q.shift(), { error: "unsafe" }, 403);
  assert.match($("#pg-error").textContent, /denied/i);
  $("#pg-name").value = "";
  $("#pg-name").dispatchEvent(new window.Event("input"));
  $("#pg-test").click();
  assert.equal(document.activeElement, $("#pg-name"));
  $("#pg-withdraw").click();
  assert.match($("#pg-confirm").textContent, /Lab export/);
  $("#pg-keep").click();
  $("#pg-name").value = "Notes";
  $("#pg-test").click();
  await next("test", { code: "UNAVAILABLE" });
  assert.match($("#pg-error").textContent, /unavailable/);
  $("#pg-test").click();
  await next("test", { code: "CLEANUP_UNCONFIRMED" });
  assert.equal($("#pg-work").hidden, true);
});

test("pending connection and withdrawal confirmation have stable focus", async (t) => {
  const { q } = await pg(t);
  assert.equal(document.activeElement.id, "pg-cancel");
  $("#pg-withdraw").click();
  assert.equal(document.activeElement.id, "pg-keep");
  await reply(q.shift(), { checkedAt: "now" });
  assert.equal(document.activeElement.id, "pg-keep");
});

test("lost approval permits withdrawal, rediscovery drops hidden labels, and late success is ignored", async (t) => {
  const { q, next } = await readyPg(t);
  $("#pg-browse").click();
  await next("discover", { choices: [], actions: [] });
  assert.doesNotMatch($("#pg-selection").textContent, /Public notes|Orders/);
  $("#pg-browse").click();
  await next("discover", {
    choices: [choice],
    actions: ["preview"],
    limits: { rows: 4, pageRows: 2 },
  });
  $("#pg-preview").click();
  await next("preview", sample);
  $("#pg-approve").click();
  t.mock.timers.tick(10000);
  await reply(q.shift(), activated);
  assert.equal($("#pg-check").hidden, false);
  $("#pg-check").click();
  await next("status", { state: "active" });
  assert.equal($("#pg-withdraw").hidden, false);
  $("#pg-withdraw").click();
  $("#pg-retire").click();
  await next("withdraw", { state: "withdrawn" });
  assert.equal($("#pg-withdraw").hidden, true);
});
test("invalid search retains focus for correction", async (t) => {
  const { next } = await approvedPg(t);
  $("#pg-query").value = '"exact"';
  $("#pg-search").click();
  await next("search", { code: "INVALID" });
  assert.equal($("#pg-find").hidden, false);
  assert.equal(document.activeElement.id, "pg-query");
});
