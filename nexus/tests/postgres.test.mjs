import { request } from "node:http";
import { test } from "node:test";
import assert from "node:assert/strict";
import { once } from "node:events";
import { createWorkspace } from "../connected.mjs";
import contract from "../workspace-openapi.json" with { type: "json" };

const id = (n) => n.toString(16).padStart(32, "0");
async function pair(t, postgres, options = {}) {
  const { server, code } = createWorkspace(undefined, { postgres, ...options });
  t.after(() => server.close());
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  const origin = "http://127.0.0.1:" + server.address().port;
  const headers = { origin, "Content-Type": "application/json" };
  const post = (body, path = "postgres/v1", extra = {}) =>
    fetch(origin + "/workspace/" + path, {
      method: "POST",
      headers: { ...headers, ...extra },
      body:
        Buffer.isBuffer(body) || typeof body === "string"
          ? body
          : JSON.stringify(body),
      signal: AbortSignal.timeout(4000),
    });
  assert.equal((await post({ op: "status" })).status, 403);
  const res = await post({ code }, "session");
  const session = await res.json();
  headers.cookie = res.headers.get("set-cookie").split(";")[0];
  headers["x-workspace-csrf"] = session.csrf;
  assert.deepEqual(session.postgres, { version: 1, label: "Lab export" });
  assert.equal(session.sources, undefined);
  return { post, headers };
}
test("paired PostgreSQL rejects ambiguous requests, duplicate operations and foreign sessions before dispatch", async (t) => {
  const calls = [];
  let time = 0;
  function adapter() {
    return {
      label: "Lab export",
      close() {},
      async dispatch(body) {
        calls.push(body);
        return { status: "ok" };
      },
    };
  }
  const { post, headers } = await pair(t, adapter(), { now: () => time });
  const other = await pair(t, adapter());
  const query = { op: "test", operationId: id(1) };
  assert.equal((await post(query, "postgres/v1", other.headers)).status, 403);
  for (const extra of [
    { cookie: other.headers.cookie },
    { origin: other.headers.origin },
    { "content-encoding": "gzip" },
  ])
    assert.equal((await post(query, "postgres/v1", extra)).status, 403);
  const foreign = request(headers.origin + "/workspace/postgres/v1", {
    method: "POST",
    headers: { ...headers, host: "example.invalid" },
    signal: AbortSignal.timeout(3000),
  });
  foreign.end(JSON.stringify(query));
  const [denied] = await once(foreign, "response");
  denied.resume();
  assert.equal(denied.statusCode, 403);
  assert.equal((await post(query, "search")).status, 403);
  assert.equal(
    (await post(query, "postgres/v1", { "x-workspace-csrf": "bad" })).status,
    403,
  );
  for (const body of [
    Buffer.concat([
      Buffer.from(
        '{"op":"search","source":"s","snapshot":"v","operationId":"' +
          id(8) +
          '","query":"',
      ),
      Buffer.from([255]),
      Buffer.from('"}'),
    ]),
    '{"op":"status","\\u006fp":"status"}',
    JSON.stringify(query).padEnd(4097),
    "{}{}",
    "[]",
  ]) {
    assert.equal((await post(body)).status, 400);
  }
  for (const body of [
    { ...query, sql: "select" },
    {},
    { op: "toString" },
    { ...query, operationId: "bad" },
    {
      op: "preview",
      operationId: id(4),
      name: " bad",
      columns: ["a"],
      view: "v",
    },
    {
      op: "preview",
      operationId: id(5),
      name: "x",
      columns: ["a", "a"],
      view: "v",
    },
    { op: "preview", operationId: id(6), name: "x", columns: null, view: "v" },
    { op: "approve", operationId: id(7), review: 1 },
  ]) {
    assert.equal((await post(body)).status, 400);
  }
  assert.deepEqual(calls, []);
  assert.equal((await post(JSON.stringify(query).padEnd(4096))).status, 200);
  assert.equal((await post(query)).status, 409);
  assert.deepEqual(calls, [query]);
  time = 900000;
  assert.equal((await post({ op: "status" })).status, 403);
  assert.ok(contract.paths["/workspace/postgres/v1"]);
});

test("profile mode excludes file and model modes and reserves controls when full", async (t) => {
  const adapter = {
    label: "Lab export",
    close() {},
    async dispatch() {
      return { status: "ok" };
    },
  };
  for (const options of [{ generatorPort: 3000 }, { retrieval: "vector" }])
    assert.throws(
      () => createWorkspace(undefined, { postgres: adapter, ...options }),
      /exclusive/,
    );
  assert.throws(
    () => createWorkspace("path", { postgres: adapter }),
    /exclusive/,
  );
  const { post } = await pair(t, adapter);
  for (let i = 0; i < 64; i++)
    assert.equal((await post({ op: "test", operationId: id(i) })).status, 200);
  assert.equal((await post({ op: "test", operationId: id(100) })).status, 413);
  for (const op of ["status", "withdraw"])
    assert.equal((await post({ op })).status, 200);
  assert.equal((await post({ op: "cancel", operationId: id(1) })).status, 200);
  assert.equal((await post({}, "close")).status, 200);
});

test("dispatch rechecks session before release and hides failures", async (t) => {
  let time = 0;
  const { post } = await pair(
    t,
    {
      label: "Lab export",
      close() {},
      async dispatch(body) {
        if (body.op === "search") throw Error("sensitive");
        time = 900000;
        return { status: "ok" };
      },
    },
    { now: () => time },
  );
  const body = {
    op: "search",
    query: "Orchid",
    source: "x",
    snapshot: "v",
    operationId: id(90),
  };
  assert.equal((await post({ ...body, query: " " })).status, 400);
  assert.equal(
    (await post({ ...body, columns: [], query: "x".repeat(501) })).status,
    400,
  );
  assert.equal((await post({ ...body, query: 1 })).status, 400);
  assert.equal((await post({ ...body, query: "x".repeat(501) })).status, 400);
  assert.deepEqual(await (await post(body)).json(), {
    status: "error",
    code: "UNAVAILABLE",
    retryable: false,
  });
  assert.equal(
    (
      await post({
        op: "preview",
        name: "Lab",
        view: "v",
        columns: ["note"],
        operationId: id(2),
      })
    ).status,
    403,
  );
});

async function lab(t, settings = {}) {
  const { fixture } = await import("./postgres-fixture.mjs");
  const { postgresSession } = await import("../postgres.mjs");
  const reader = fixture(settings);
  const { post } = await pair(t, postgresSession(reader));
  let sequence = 1000;
  async function call(op, args = {}) {
    const command = ["status", "withdraw", "cancel"].includes(op)
      ? {}
      : { operationId: id(++sequence) };
    const res = await post({ op, ...command, ...args });
    const data = await res.json();
    assert.equal(res.ok, data.status !== "error");
    return data;
  }
  return { reader, call };
}
test("test and discover have independent decisions and release only permitted view choices", async (t) => {
  const { call, reader } = await lab(t);
  assert.equal((await call("test")).availability, "available");
  assert.deepEqual(reader.calls, ["test"]);
  const overview = await call("discover");
  assert.deepEqual(overview.choices, [
    {
      schema: "Reporting",
      table: "Orders",
      view: "notes",
      label: "Public notes",
      columns: [
        { id: "note", label: "Note" },
        { id: "area", label: "Area" },
      ],
      projections: [["note"], ["note", "area"]],
    },
  ]);
  reader.rights.delete("discover");
  assert.equal((await call("discover")).code, "DENIED");
  reader.rights.add("discover");
  reader.visible = false;
  assert.deepEqual((await call("discover")).choices, []);
  reader.visible = true;
  reader.audit = false;
  assert.equal((await call("test")).code, "UNAVAILABLE");
  assert.deepEqual(reader.calls, ["test", "discover", "discover"]);
});
test("deny untrusted profile, plan, destination, role and policy changes before observation", async (t) => {
  for (const key of [
    "approved",
    "readOnly",
    "pinned",
    "allowlisted",
    "rowPolicy",
    "current",
  ]) {
    const { call, reader } = await lab(t, { [key]: false });
    assert.equal((await call("discover")).code, "DENIED");
    assert.deepEqual(reader.calls, []);
  }
  const { call, reader } = await lab(t);
  reader.after = () => reader.epoch++;
  assert.equal((await call("discover")).code, "DENIED");
});

test("worker failures cannot expose diagnostics and discovery actions follow authority", async (t) => {
  const { call, reader } = await lab(t);
  assert.deepEqual((await call("discover")).actions, ["preview"]);
  reader.rights.delete("sample");
  assert.deepEqual((await call("discover")).actions, []);
  reader.after = () => {
    throw Object.assign(new Error("private"), { detail: "private" });
  };
  assert.deepEqual(await call("test"), {
    status: "error",
    code: "UNAVAILABLE",
    retryable: false,
  });
});

test("discovery rejects malformed policy, wrong operations, changed visibility and untrusted metadata", async (t) => {
  const { call, reader } = await lab(t);
  reader.rights.delete("discover");
  assert.notEqual(
    (await call("count", { source: "s", snapshot: "v" })).status,
    "ok",
  );
  reader.rights.add("discover");
  reader.readOnly = "false";
  assert.equal((await call("test")).code, "DENIED");
  reader.readOnly = true;
  reader.after = () => {
    reader.visible = false;
  };
  assert.equal((await call("discover")).code, "DENIED");
  reader.visible = true;
  reader.observe = async () => ({
    choices: Array(5).fill({ table: "private" }),
  });
  assert.equal((await call("discover")).code, "DENIED");
});

test("nested column drift between admission and release blocks all labels", async (t) => {
  const { reader, call } = await lab(t);
  reader.after = () =>
    reader.choice.columns.push({ id: "foreign", label: "restricted" });
  assert.equal((await call("discover")).code, "DENIED");
});

const selection = { name: "Lab notes", view: "notes", columns: ["note"] };
async function activate(call, scope = selection) {
  const { review } = await call("preview", scope);
  return call("approve", { review });
}
test("preview is a separate, bounded scan with one-use page and publication", async (t) => {
  const { call, reader } = await lab(t);
  for (const key of ["scan", "sample"]) {
    reader.rights.delete(key);
    assert.equal((await call("preview", selection)).code, "DENIED");
    reader.rights.add(key);
  }
  for (const values of [{ view: "private" }, { columns: ["key"] }])
    assert.equal(
      (await call("preview", { ...selection, ...values })).code,
      "DENIED",
    );
  assert.deepEqual(reader.calls, []);
  const first = await call("preview", selection);
  assert.deepEqual(first.sample, [
    { record: "Record A", note: "Cedar" },
    { record: "Record B", note: "Café. Orchid." },
  ]);
  assert.equal(first.total, 3);
  assert.doesNotMatch(JSON.stringify(reader.frames), /Fern|excluded|blue|101"/);
  const req = { review: first.review, page: first.next };
  const page = await call("page", req);
  assert.deepEqual(page.sample, [{ record: "Record C", note: "Fern" }]);
  assert.equal(page.next, null);
  assert.equal((await call("page", req)).code, "STALE");
  const review = await call("preview", selection);
  const confirmed = await call("approve", { review: review.review });
  assert.equal(confirmed.state, "active");
  assert.equal(confirmed.source, review.source);
  assert.equal(
    (await call("approve", { review: review.review })).code,
    "STALE",
  );
});
test("approval binds the current selection and cannot be retried after lost permission or change", async (t) => {
  const { call, reader } = await lab(t);
  reader.rights.delete("index");
  reader.rights.delete("compare");
  const first = await call("preview", selection);
  assert.deepEqual(first.actions, ["page"]);
  assert.equal(first.total, undefined);
  assert.equal(
    (await call("approve", { review: first.review })).code,
    "DENIED",
  );
  reader.rights.add("index");
  assert.equal((await call("approve", { review: first.review })).code, "STALE");
  const old = await call("preview", selection);
  await call("preview", { ...selection, name: "Replacement" });
  assert.equal((await call("approve", { review: old.review })).code, "STALE");
  const pending = await call("preview", selection);
  reader.rows[2].note = "Edit";
  assert.equal(
    (await call("approve", { review: pending.review })).code,
    "STALE",
  );
  const next = await call("preview", selection);
  reader.rows[1].note = "Else";
  assert.equal(
    (await call("page", { review: next.review, page: next.next })).code,
    "STALE",
  );
  reader.visible = false;
  assert.equal((await call("preview", selection)).code, "DENIED");
});
test("reject duplicate or unstable keys, malformed fields, masking and byte or row overflow without partial data", async (t) => {
  const { call, reader } = await lab(t);
  const row = { tenant: "red", key: "1", note: "A", area: "B" };
  for (const rows of [
    [row, row],
    [{ ...row, key: "0" }],
    [{ ...row, key: "9223372036854775808" }],
    [{ ...row, key: 1 }],
    [{ ...row, note: null }],
    [{ ...row, note: "\ud800" }],
    [{ ...row, note: "è".repeat(129) }],
    Array.from({ length: 5 }, (_, i) => ({ ...row, key: String(i + 1) })),
    Array.from({ length: 4 }, (_, i) => ({
      ...row,
      key: String(i + 1),
      note: "x".repeat(256),
    })),
  ]) {
    reader.rows = rows;
    const refused = await call("preview", {
      ...selection,
      columns: ["note", "area"],
    });
    assert.ok(["LIMIT", "DENIED"].includes(refused.code));
    assert.equal(refused.sample, undefined);
  }
  reader.rows = [{ ...row, key: "9223372036854775807", note: "è".repeat(128) }];
  assert.equal((await call("preview", selection)).sample.length, 1);
  reader.rows = [];
  assert.equal((await activate(call)).state, "active");
});

test("reselection cannot disclose a fourth distinct sampled record or masked values", async (t) => {
  const { reader, call } = await lab(t);
  reader.rows[0].note = "private@example.test";
  assert.equal((await call("preview", selection)).code, "DENIED");
  reader.rows[0].note = "Cedar";
  const { review, next } = await call("preview", selection);
  await call("page", { review, page: next });
  reader.rows = [{ tenant: "red", key: "104", note: "Mint" }];
  assert.equal((await call("preview", selection)).code, "LIMIT");
});

test("approval requires the reviewed authority and two consistent reads", async (t) => {
  for (const key of ["sample", "index"]) {
    const { call, reader } = await lab(t);
    if (key === "index") reader.rights.delete(key);
    const { review } = await call("preview", selection);
    if (key === "sample") reader.rights.delete(key);
    else reader.rights.add(key);
    assert.equal((await call("approve", { review })).code, "DENIED");
  }
  const { call, reader } = await lab(t);
  Object.defineProperty(reader.rows[0], "forbidden", {
    enumerable: true,
    get() {
      throw Error("unselected");
    },
  });
  const { review } = await call("preview", selection);
  assert.ok(review);
  reader.after = () => {
    reader.rows[2].note = "Replaced";
  };
  assert.equal((await call("approve", { review })).code, "STALE");
});
test("malformed frames never authorize preview or publication", async (t) => {
  for (const [index, damage] of [
    (x) => (x.sample[0].secret = "extra"),
    (x) => (x.total = 99),
    (x) => x.sample.pop(),
    (x) => (x.sample[0].note = null),
    (x) => (x.binding = "bad"),
    (x) => (x.records = []),
  ].entries()) {
    const { call, reader } = await lab(t);
    const run = reader.observe.bind(reader);
    reader.observe = async (...args) => {
      const x = await run(...args);
      if ((index === 5) === !!x.records) damage(x);
      return x;
    };
    const result = await call("preview", selection);
    if (index === 5)
      assert.equal(
        (await call("approve", { review: result.review })).code,
        "DENIED",
      );
    else assert.equal(result.code, "DENIED");
  }
});

function ref({ source, snapshot }) {
  return { source, snapshot };
}
test("search maps the original multibyte cell and refuses another source, stale handle or field", async (t) => {
  const { call, reader } = await lab(t);
  const target = ref(await activate(call));
  const query = { ...target, query: "Which note mentions Orchid?" };
  const hit = await call("search", query);
  assert.equal(hit.hits?.length, 1);
  const [{ citation }] = hit.hits;
  const result = await call("cite", { ...target, citation });
  assert.deepEqual(
    [result.view, result.record, result.field, result.excerpt, result.range],
    ["Public notes", "Record B", "Note", "Orchid.", [7, 14]],
  );
  assert.equal(
    Buffer.from(reader.rows[1].note)
      .subarray(...result.range)
      .toString(),
    result.excerpt,
  );
  reader.rows[3].note = "Orchid";
  reader.rows[1].area = "Orchid";
  assert.equal((await call("search", query)).hits.length, 1);
  assert.equal((await call("cite", { ...target, citation })).code, "DENIED");
  for (const term of ["excluded", "West", "NoSuchIdentifierQWZT99"]) {
    assert.deepEqual(await call("search", { ...target, query: term }), {
      status: "insufficient_evidence",
      hits: [],
    });
  }
  assert.equal(
    (await call("search", { ...query, query: '"exact"' })).code,
    "INVALID",
  );
  assert.equal(
    (await call("search", { ...query, source: "unknown" })).code,
    "DENIED",
  );
  assert.equal(
    (await call("search", { ...query, snapshot: "old" })).code,
    "STALE",
  );
});
test("nonwinning drift invalidates citation and ranking even after byte restoration", async (t) => {
  const { call, reader } = await lab(t);
  const target = ref(
    await activate(call, { ...selection, columns: ["note", "area"] }),
  );
  const query = { ...target, query: "West" };
  const result = await call("search", query);
  assert.equal(result.hits?.length, 2);
  assert.equal(result.hits[0].field, "Area");
  reader.rows[0].note = "Basil";
  assert.equal(
    (await call("cite", { ...target, citation: result.hits[0].citation })).code,
    "STALE",
  );
  reader.rows[0].note = "Cedar";
  assert.equal((await call("search", query)).code, "STALE");
});
test("empty search and drift after ranking never release previous results", async (t) => {
  const empty = await lab(t, { rows: [] });
  assert.deepEqual(
    await empty.call("search", {
      ...ref(await activate(empty.call)),
      query: "Fern",
    }),
    { status: "insufficient_evidence", hits: [] },
  );
  const { call, reader } = await lab(t);
  const target = ref(await activate(call));
  reader.after = () => (reader.rows[0].note = "Basil");
  assert.equal(
    (await call("search", { ...target, query: "Fern" })).code,
    "STALE",
  );
});

test("late and known role loss block release even if policy is restored", async (t) => {
  const { reader, call } = await lab(t);
  const target = ref(await activate(call));
  const count = reader.calls.length;
  assert.equal(
    (await call("search", { ...target, query: '"invalid"' })).code,
    "INVALID",
  );
  assert.equal(
    (await call("cite", { ...target, citation: "fake" })).code,
    "DENIED",
  );
  assert.equal(reader.calls.length, count);
  const { hits } = await call("search", { ...target, query: "Fern" });
  reader.readOnly = false;
  assert.equal((await call("discover")).code, "DENIED");
  reader.readOnly = true;
  assert.equal(
    (await call("cite", { ...target, citation: hits[0].citation })).code,
    "STALE",
  );
  const race = await lab(t);
  const other = ref(await activate(race.call));
  let n = 0;
  race.reader.after = () => {
    if (++n === 2)
      queueMicrotask(() =>
        queueMicrotask(() => race.reader.rights.delete("read")),
      );
  };
  assert.equal(
    (await race.call("search", { ...other, query: "Fern" })).code,
    "DENIED",
  );
});

test("exact count binds complete inputs independently of ranked hits", async (t) => {
  const { reader, call } = await lab(t);
  const approved = await activate(call);
  const args = ref(approved);
  assert.equal(
    (await call("search", { ...args, query: "Fern" })).hits.length,
    1,
  );
  const result = await call("count", args);
  assert.equal(result.value, 3);
  assert.ok(approved.actions.includes("count"));
  assert.equal(result.operation, "count-visible-v1");
  assert.equal(result.snapshot, args.snapshot);
  assert.match(result.proof, /^[0-9a-f]{32}$/);
  assert.doesNotMatch(JSON.stringify(result), /Fern|key|hash/);
  reader.rows[0].note = "Changed";
  assert.equal((await call("count", args)).code, "STALE");
  const empty = await lab(t, { rows: [] });
  assert.equal(
    (await empty.call("count", ref(await activate(empty.call)))).value,
    0,
  );
});
test("count requires its own permission at admission and release", async (t) => {
  const { call, reader } = await lab(t);
  reader.rights.delete("count");
  const active = await activate(call);
  assert.ok(!active.actions.includes("count"));
  const n = reader.calls.length;
  assert.equal((await call("count", ref(active))).code, "DENIED");
  assert.equal(reader.calls.length, n);
  const late = await lab(t);
  const args = ref(await activate(late.call));
  late.reader.after = () => late.reader.rights.delete("count");
  assert.equal((await late.call("count", args)).code, "DENIED");
});

test("no other operation can fall through to metadata discovery", async (t) => {
  const { call } = await lab(t);
  const result = await call("refresh", {
    source: "unknown",
    snapshot: "unknown",
  });
  assert.equal(result.code, "DENIED");
});

test("no exact totals without count permission and no restoration after observed authority changes", async (t) => {
  const { reader, call } = await lab(t);
  reader.rights.delete("count");
  assert.equal((await call("preview", selection)).total, undefined);
  for (const key of ["visible", "count"]) {
    const session = await lab(t);
    const args = ref(await activate(session.call));
    if (key === "visible") session.reader.visible = false;
    else session.reader.rights.delete("count");
    await session.call("discover");
    session.reader.visible = true;
    session.reader.rights.add("count");
    assert.equal((await session.call("count", args)).code, "STALE");
  }
});

function edit(reader) {
  reader.rows[1].note = "Café. Violet.";
  reader.rows[2] = { tenant: "red", key: "104", note: "Mint", area: "East" };
}
test("refresh reviews the whole delta and reuses only unchanged cells", async (t) => {
  const { call, reader } = await lab(t);
  const old = ref(
    await activate(call, { ...selection, columns: ["note", "area"] }),
  );
  const { hits } = await call("search", { ...old, query: "Orchid" });
  edit(reader);
  const plan = await call("refresh", old);
  assert.deepEqual(plan.changes, {
    added: 1,
    changed: 1,
    missing: 1,
    unchanged: 1,
  });
  assert.equal(
    (await call("search", { ...old, query: "Cedar" })).code,
    "STALE",
  );
  const latest = await call("approve", { review: plan.review });
  assert.notEqual(latest.snapshot, old.snapshot);
  assert.equal(latest.source, old.source);
  assert.deepEqual(reader.indexed.at(-1), { built: 3, reused: 3 });
  assert.equal(
    (await call("cite", { ...old, citation: hits[0].citation })).code,
    "STALE",
  );
  assert.equal(
    (await call("cite", { ...ref(latest), citation: hits[0].citation })).code,
    "DENIED",
  );
  for (const query of ["Orchid", "Fern"])
    assert.equal(
      (await call("search", { ...ref(latest), query })).status,
      "insufficient_evidence",
    );
  assert.equal(
    (await call("search", { ...ref(latest), query: "Violet" })).hits[0].record,
    "Record B",
  );
  const same = await call("refresh", ref(latest));
  assert.equal(same.changes.unchanged, 3);
  const renewed = await call("approve", { review: same.review });
  assert.notEqual(renewed.snapshot, latest.snapshot);
  assert.deepEqual(reader.indexed.at(-1), { built: 0, reused: 6 });
  assert.equal((await call("refresh", old)).code, "STALE");
});
test("refresh never publishes drift and requires independent comparative permissions", async (t) => {
  const { call, reader } = await lab(t);
  reader.rights.delete("count");
  const args = ref(await activate(call));
  const plan = await call("refresh", args);
  assert.equal(plan.changes, undefined);
  edit(reader);
  assert.equal((await call("approve", { review: plan.review })).code, "STALE");
  const next = await call("refresh", args);
  reader.epoch++;
  assert.equal((await call("approve", { review: next.review })).code, "DENIED");
  assert.equal((await call("refresh", args)).code, "DENIED");
});

test("unsupported actions rejected even behind the decoder", async () => {
  const { postgresSession } = await import("../postgres.mjs");
  const { fixture } = await import("./postgres-fixture.mjs");
  const reader = fixture();
  assert.equal(
    (await postgresSession(reader).dispatch({ op: "sql" })).code,
    "DENIED",
  );
  assert.deepEqual(reader.calls, []);
});

test("stable record labels survive insertion and retired keys cannot be recycled", async (t) => {
  const { reader, call } = await lab(t);
  let args = ref(await activate(call));
  const earlier = { tenant: "red", key: "100", note: "Mint" };
  reader.rows.unshift(earlier);
  async function publish() {
    const { review } = await call("refresh", args);
    args = ref(await call("approve", { review }));
  }
  await publish();
  assert.equal(
    (await call("search", { ...args, query: "Cedar" })).hits[0].record,
    "Record A",
  );
  reader.rows.shift();
  await publish();
  reader.rows.unshift({ ...earlier, note: "Another" });
  assert.equal((await call("refresh", args)).code, "DENIED");
});
test("audit loss before swap preserves acknowledged identity, blocks index reuse", async (t) => {
  const { reader, call } = await lab(t);
  const args = ref(await activate(call));
  const { review } = await call("refresh", args);
  const report = reader.reportIndex;
  reader.reportIndex = () => (reader.audit = false);
  assert.equal((await call("approve", { review })).code, "UNAVAILABLE");
  reader.reportIndex = report;
  reader.audit = true;
  const retry = await call("refresh", args);
  assert.ok(retry.review);
  await call("approve", { review: retry.review });
  assert.deepEqual(reader.indexed.at(-1), { built: 3, reused: 0 });
});

test("cancel interrupts only the matching operation and prevents early or late release", async (t) => {
  const { reader, call } = await lab(t);
  const started = Promise.withResolvers(),
    held = Promise.withResolvers();
  reader.wait = () => {
    started.resolve();
    return held.promise;
  };
  const operationId = id(700);
  const result = call("preview", { ...selection, operationId });
  await Promise.race([
    started.promise,
    result.then(() => {
      throw Error("operation completed before barrier");
    }),
  ]);
  assert.equal((await call("status")).phase, "preview");
  assert.equal((await call("test")).code, "BUSY");
  assert.equal((await call("cancel", { operationId })).state, "cancelled");
  assert.equal((await result).code, "CANCELLED");
  held.resolve();
  reader.wait = async () => {};
  const later = id(701);
  assert.equal(
    (await call("cancel", { operationId: later })).state,
    "cancelled",
  );
  assert.equal(
    (await call("preview", { ...selection, operationId: later })).code,
    "CANCELLED",
  );
  assert.ok((await call("preview", selection)).review);
});
test("injected deadlines reserve cleanup, discard late results and require fresh review", async (t) => {
  const { reader, call } = await lab(t);
  const active = ref(await activate(call));
  for (const op of ["search", "refresh"]) {
    const started = Promise.withResolvers(),
      held = Promise.withResolvers();
    reader.wait = () => {
      started.resolve();
      return held.promise;
    };
    const result = call(
      op,
      op === "search" ? { ...active, query: "Fern" } : active,
    );
    await Promise.race([
      started.promise,
      result.then(() => {
        throw Error("operation completed before barrier");
      }),
    ]);
    assert.equal(reader.timer.ms, op === "search" ? 4000 : 8000);
    reader.timer.fire();
    assert.equal((await result).code, "TIMEOUT");
    held.resolve();
    reader.wait = async () => {};
    assert.equal(
      (await call("search", { ...active, query: "Fern" })).code,
      "STALE",
    );
  }
  const { review } = await call("refresh", active);
  assert.ok((await call("approve", { review })).snapshot);
});
test("failed frames, excess bytes and unproven cleanup block disclosure", async (t) => {
  const { reader, call } = await lab(t);
  for (const reply of [
    { exit: 1 },
    { frames: [] },
    { frames: ["{}", "{}"] },
    { frames: [Buffer.from([255])] },
    { frames: ["x".repeat(16385)] },
  ]) {
    reader.fault = reply;
    assert.equal((await call("test")).code, "UNAVAILABLE");
  }
  reader.fault = { closed: false };
  assert.equal((await call("test")).code, "CLEANUP_UNCONFIRMED");
  reader.fault = {};
  assert.equal((await call("test")).code, "CLEANUP_UNCONFIRMED");
  assert.equal((await call("status")).cleanup, "uncertain");
});

test("status contains only progress metadata and early cancellation is bounded", async (t) => {
  const { call, reader } = await lab(t);
  assert.equal((await call("status")).state, "draft");
  const target = ref(await activate(call));
  assert.equal((await call("status")).state, "active");
  let time = 0;
  reader.clock = () => time;
  reader.after = () => {
    time = 4001;
  };
  assert.equal(
    (await call("search", { ...target, query: "Cedar" })).code,
    "TIMEOUT",
  );
  assert.equal((await call("status")).state, "stale");
  for (let i = 0; i < 64; i++)
    assert.equal(
      (await call("cancel", { operationId: id(i) })).state,
      "cancelled",
    );
  assert.equal((await call("cancel", { operationId: id(65) })).code, "LIMIT");
});
test("pending sample cannot be sent after permission loss at the clock boundary", async (t) => {
  const { reader, call } = await lab(t);
  reader.now = () => {
    reader.visible = false;
    return "2026-12-22T12:00:00Z";
  };
  assert.equal((await call("preview", selection)).code, "DENIED");
});

test("unproved cleanup on worker rejection blocks retry and invalid frame bytes never succeed", async (t) => {
  const { reader, call } = await lab(t);
  reader.fault = {
    frames: [
      Buffer.concat([
        Buffer.from('{"view":"'),
        Buffer.from([255]),
        Buffer.from('"}'),
      ]),
    ],
  };
  assert.equal((await call("test")).code, "UNAVAILABLE");
  reader.fault = { frames: ['{"view":"notes","extra":true}'] };
  assert.equal((await call("test")).code, "DENIED");
  reader.execute = async () => {
    throw Error("closed?");
  };
  reader.stop = () => false;
  assert.equal((await call("test")).code, "CLEANUP_UNCONFIRMED");
  assert.equal((await call("test")).retryable, false);
});
test("deadline and cancellation are rechecked up to final publication", async () => {
  const { postgresSession, pairedOperations } = await import("../postgres.mjs");
  const { fixture } = await import("./postgres-fixture.mjs");
  for (const late of ["time", "cancel", "disconnect", "uncertain"]) {
    let time = 0;
    const reader = fixture({ clock: () => time });
    const session = postgresSession(reader);
    const send = pairedOperations(session);
    const command = { op: "preview", operationId: id(1), ...selection };
    const reply = await send(command, () => true);
    if (late === "time") time = 8100;
    else if (late === "disconnect") session.disconnect(command);
    else {
      if (late === "uncertain") reader.stop = () => false;
      const [, control] = await send(
        { op: "cancel", operationId: id(1) },
        () => true,
      );
      if (late === "uncertain")
        assert.equal(control.code, "CLEANUP_UNCONFIRMED");
    }
    const [, result] = session.finish(command, ...reply);
    assert.equal(
      result.code,
      late === "time"
        ? "TIMEOUT"
        : late === "uncertain"
          ? "CLEANUP_UNCONFIRMED"
          : "CANCELLED",
    );
  }
});
test("disconnect during observation signals the worker and discards the draft", async (t) => {
  const { postgresSession } = await import("../postgres.mjs");
  const { fixture } = await import("./postgres-fixture.mjs");
  const barrier = Promise.withResolvers(),
    stopped = Promise.withResolvers();
  const reader = fixture({
    wait: (signal) => {
      barrier.resolve();
      signal.addEventListener("abort", () => stopped.resolve());
      return stopped.promise;
    },
  });
  const { headers } = await pair(t, postgresSession(reader));
  const req = request(headers.origin + "/workspace/postgres/v1", {
    method: "POST",
    headers,
  });
  req.on("error", () => {});
  req.end(JSON.stringify({ op: "preview", operationId: id(1), ...selection }));
  await barrier.promise;
  req.destroy();
  await stopped.promise;
  assert.deepEqual(reader.calls, []);
});

test("withdraw is immediate, idempotent, supersedes a pending scan and never restores", async (t) => {
  const { call, reader } = await lab(t);
  const target = ref(await activate(call));
  const { hits } = await call("search", { ...target, query: "Fern" });
  const started = Promise.withResolvers(),
    held = Promise.withResolvers();
  reader.wait = () => {
    started.resolve();
    return held.promise;
  };
  const pending = call("search", { ...target, query: "Fern" });
  await started.promise;
  const retired = await call("withdraw");
  held.resolve();
  assert.equal(retired.state, "withdrawn");
  assert.equal((await pending).code, "DENIED");
  assert.deepEqual(await call("withdraw"), retired);
  assert.equal((await call("status")).state, "withdrawn");
  assert.equal(
    (await call("cite", { ...target, citation: hits[0].citation })).code,
    "DENIED",
  );
  assert.equal((await call("preview", selection)).code, "DENIED");
  assert.equal(reader.frames.length, 0);
  assert.equal(reader.disposed, true);
});
test("withdraw before first review and unconfirmed retirement remain fail closed", async (t) => {
  for (const issue of ["audit", "retire", "cleanup", "none"]) {
    const { reader, call } = await lab(t);
    if (issue === "audit") reader.audit = false;
    if (issue === "retire") reader.rights.delete("retire");
    if (issue === "cleanup") reader.fault = { closed: false };
    const result = await call("withdraw");
    if (issue === "none") assert.equal(result.state, "withdrawn");
    else {
      assert.equal(result.code, "WITHDRAWAL_UNCONFIRMED");
      reader.audit = true;
      reader.rights.add("retire");
      assert.equal((await call("status")).state, "unconfirmed");
      assert.equal((await call("withdraw")).code, "WITHDRAWAL_UNCONFIRMED");
    }
    assert.equal((await call("test")).code, "DENIED");
  }
});
test("withdraw at final boundary discards a staged publication", async () => {
  const { postgresSession, pairedOperations } = await import("../postgres.mjs");
  const { fixture } = await import("./postgres-fixture.mjs");
  const reader = fixture(),
    session = postgresSession(reader);
  const { review } = await session.dispatch({ op: "preview", ...selection });
  const body = { op: "approve", review, operationId: id(8) };
  const response = await pairedOperations(session)(body, () => true);
  await session.dispatch({ op: "withdraw" });
  assert.equal(session.finish(body, ...response)[1].code, "DENIED");
  assert.equal(reader.disposed, true);
});

test("withdrawal never claims success on cleanup exceptions or lost retirement authority", async (t) => {
  for (const error of ["epoch", "dispose"]) {
    const { reader, call } = await lab(t);
    if (error === "epoch") reader.epoch++;
    else
      reader.dispose = () => {
        throw Error("private");
      };
    assert.equal((await call("withdraw")).code, "WITHDRAWAL_UNCONFIRMED");
    const status = await call("status");
    assert.equal(status.state, "unconfirmed");
    if (error === "dispose") assert.equal(status.cleanup, "uncertain");
  }
});
test("final discovery visibility and disposal are checked after observation", async () => {
  const { postgresSession, pairedOperations } = await import("../postgres.mjs");
  const { fixture } = await import("./postgres-fixture.mjs");
  const reader = fixture();
  const session = postgresSession(reader);
  const command = { op: "discover", operationId: id(1) };
  const response = await pairedOperations(session)(command, () => true);
  reader.visible = false;
  assert.equal(session.finish(command, ...response)[0], 403);
  reader.visible = true;
  reader.after = () => session.close();
  assert.equal(
    (await session.dispatch({ op: "preview", ...selection })).code,
    "DENIED",
  );
  assert.equal(reader.frames.length, 0);
});
test("throwing stop cannot confirm cancellation", async () => {
  const { postgresSession, pairedOperations } = await import("../postgres.mjs");
  const { fixture } = await import("./postgres-fixture.mjs");
  const reader = fixture({
    stop() {
      throw Error("uncertain");
    },
  });
  const session = postgresSession(reader);
  const command = { op: "test", operationId: id(3) };
  const response = await pairedOperations(session)(command, () => true);
  assert.equal(
    (await session.dispatch({ op: "withdraw" })).code,
    "WITHDRAWAL_UNCONFIRMED",
  );
  assert.equal(session.finish(command, ...response)[0], 403);
});
