import {
  keywordCounts,
  passageRows,
  repositoryKeywords,
  rankRepository,
} from "./engine.mjs";
import { createHash, randomBytes } from "node:crypto";
import { redact } from "./policy.mjs";
import { isDeepStrictEqual } from "node:util";
const fields = {
  test: [],
  discover: [],
  preview: ["name", "view", "columns"],
  page: ["review", "page"],
  approve: ["review"],
  search: ["source", "snapshot", "query"],
  cite: ["source", "snapshot", "citation"],
  count: ["source", "snapshot"],
  refresh: ["source", "snapshot"],
  status: [],
  cancel: [],
  withdraw: [],
};
const codes = {
  INVALID: 400,
  DENIED: 403,
  STALE: 409,
  BUSY: 409,
  CANCELLED: 409,
  LIMIT: 413,
  UNAVAILABLE: 503,
  CLEANUP_UNCONFIRMED: 503,
  WITHDRAWAL_UNCONFIRMED: 503,
  TIMEOUT: 504,
};
const failure = (code, retryable = false) => ({
  status: "error",
  code,
  retryable,
});
const handle = (value) =>
  typeof value === "string" && /^[A-Za-z0-9_-]{1,64}$/.test(value);
const checks = {
  operationId: (v) => typeof v === "string" && /^[a-f0-9]{32}$/.test(v),
  name: (v) =>
    typeof v === "string" &&
    v === v.trim() &&
    /^[^\p{Cc}\p{Cf}\p{Cs}]{1,64}$/u.test(v),
  columns: (v) =>
    Array.isArray(v) &&
    v.length > 0 &&
    v.every(handle) &&
    new Set(v).size === v.length,
  query: (v) => typeof v === "string" && v.length <= 500 && v.trim().length > 0,
};
function validCommand(data) {
  const { op } = data;
  if (typeof op !== "string" || !Object.hasOwn(fields, op)) return false;
  const keys = [...fields[op]];
  if (!["withdraw", "status"].includes(op)) keys.push("operationId");
  return (
    Object.keys(data).length === keys.length + 1 &&
    keys.every((key) => (checks[key] ?? handle)(data[key]))
  );
}
export function pairedOperations(adapter) {
  const seen = new Set();
  return async (body, valid) => {
    let result;
    if (!validCommand(body)) result = failure("INVALID");
    else if (body.op !== "cancel" && body.operationId) {
      if (seen.has(body.operationId)) result = failure("STALE");
      else if (seen.size >= 64) result = failure("LIMIT");
      else seen.add(body.operationId);
    }
    try {
      result ??= await adapter.dispatch(body, valid);
    } catch {
      result = failure("UNAVAILABLE");
    }
    if (!valid()) result = failure("DENIED");
    return [codes[result.code] ?? 200, result];
  };
}

class Refusal extends Error {}
const limits = { rows: 4, pageRows: 2 };
const ok = (body) => ({ status: "ok", ...body });
const token = () => randomBytes(16).toString("hex");
const digest = (value) =>
  createHash("sha256").update(JSON.stringify(value)).digest("hex");

export function project(rows, { scope, mode, offset, sampled }) {
  if (rows.length > limits.rows) throw new Refusal("LIMIT");
  let previous = 0n,
    size = 0;
  const records = rows.map((raw, index) => {
    const key = raw.key;
    if (
      typeof key !== "string" ||
      !/^[1-9][0-9]{0,18}$/.test(key) ||
      BigInt(key) <= previous ||
      BigInt(key) > 9223372036854775807n
    )
      throw new Refusal("DENIED");
    previous = BigInt(key);
    const values = scope.columns.map((column) => {
      const text = raw[column];
      if (typeof text !== "string" || !text.isWellFormed())
        throw new Refusal("DENIED");
      const bytes = Buffer.byteLength(text);
      size += bytes;
      if (bytes > 256 || size > 1024) throw new Refusal("LIMIT");
      if (redact(text, true) !== text) throw new Refusal("DENIED");
      return [column, text];
    });
    return {
      key,
      record: "Record " + String.fromCharCode(65 + index),
      values,
      hash: digest(["row-v1", scope, key, values]),
    };
  });
  const binding = digest([
    "projection-v1",
    scope,
    records.map((row) => row.hash),
  ]);
  if (mode === "sample") {
    const page = records.slice(offset, Math.min(3, offset + limits.pageRows));
    for (const { key } of page) {
      if (!sampled.has(key) && sampled.size >= 3) throw new Refusal("LIMIT");
      sampled.add(key);
    }
    const sample = page.map(({ record, values }) => ({
      record,
      ...Object.fromEntries(values),
    }));
    return { binding, sample, total: records.length };
  }
  return { binding, records };
}
function verified(data, request) {
  const { scope, mode, offset } = request;
  if (mode === "sample") {
    const { binding, sample, total } = data;
    if (
      !/^[a-f0-9]{64}$/.test(binding) ||
      !Number.isInteger(total) ||
      total < 0 ||
      total > limits.rows ||
      sample.length !== Math.min(limits.pageRows, 3 - offset, total - offset)
    )
      throw new Refusal("DENIED");
    const rows = sample.map((row, i) => ({ ...row, key: String(i + 1) }));
    const expected = project(rows, { scope, mode: "read" }).records.map(
      ({ values }, i) => ({
        record: "Record " + String.fromCharCode(65 + offset + i),
        ...Object.fromEntries(values),
      }),
    );
    if (!isDeepStrictEqual(sample, expected)) throw new Refusal("DENIED");
    return { binding, sample: expected, total };
  }
  const rows = data.records.map(({ key, values }) => ({
    ...Object.fromEntries(values),
    key,
  }));
  const checked = project(rows, request);
  if (!isDeepStrictEqual(data, checked)) throw new Refusal("DENIED");
  return checked;
}
function differences(previous, records) {
  const old = new Map(previous.map((r) => [r.key, r.hash]));
  const result = { added: 0, changed: 0, missing: 0, unchanged: 0 };
  for (const row of records) {
    if (!old.has(row.key)) result.added++;
    else if (old.get(row.key) === row.hash) result.unchanged++;
    else result.changed++;
    old.delete(row.key);
  }
  result.missing = old.size;
  return result;
}
function buildIndex(records, previous) {
  let reused = 0;
  const index = new Map();
  for (const row of records) {
    for (const [column, text] of row.values) {
      const key = row.key + "_" + column;
      const prior = previous?.get(key);
      if (prior?.text === text) {
        index.set(key, { ...prior, hash: row.hash, record: row.record });
        reused++;
        continue;
      }
      const passages = new Map(),
        counts = {};
      for (const part of passageRows(key, text)) {
        const begin = Buffer.byteLength(text.slice(0, part.start));
        const end = begin + Buffer.byteLength(part.text);
        passages.set(part.start, { excerpt: part.text, range: [begin, end] });
        counts[part.start] = keywordCounts(part.text);
      }
      index.set(key, {
        column,
        text,
        counts,
        passages,
        key: row.key,
        hash: row.hash,
        record: row.record,
      });
    }
  }
  return { index, metrics: { built: index.size - reused, reused } };
}
export function postgresSession(reader) {
  const epoch = reader.epoch;
  const choice = structuredClone(reader.choice);
  let running,
    uncertain = false;
  const cancelled = new Set();
  let retirement;
  function requireCleanup(action) {
    try {
      if (action() !== true) uncertain = true;
    } catch {
      uncertain = true;
    }
  }
  function retire() {
    if (!closed) {
      closed = true;
      interrupt("DENIED");
      active = undefined;
      retired.clear();
      cancelled.clear();
      retirement = "unconfirmed";
      requireCleanup(() => reader.dispose());
      retirement =
        reader.epoch === epoch &&
        reader.current === true &&
        reader.audit === true &&
        reader.rights.has("retire") &&
        !uncertain
          ? "withdrawn"
          : "unconfirmed";
    }
    return retirement === "withdrawn"
      ? ok({ state: retirement, cleanup: "confirmed" })
      : failure("WITHDRAWAL_UNCONFIRMED");
  }
  function interrupt(reason) {
    invalidate();
    if (running && !running.signal.aborted) {
      running.abort(reason);
      requireCleanup(
        () =>
          reader.stop(running.signal) === true &&
          reader.clock() <= running.deadline + 1000,
      );
    }
  }
  function currentStatus() {
    let state = "draft";
    if (active) state = active.stale ? "stale" : "active";
    return ok({
      state: retirement ?? state,
      phase: running?.op ?? "idle",
      cleanup: uncertain ? "uncertain" : "confirmed",
      checkedAt: active?.observedAt ?? null,
    });
  }
  async function frame(op, request) {
    const { signal, deadline } = running;
    signal.throwIfAborted();
    const aborted = Promise.withResolvers();
    const stop = () => aborted.reject(signal.reason);
    signal.addEventListener("abort", stop, { once: true });
    try {
      const packet = await Promise.race([
        reader.execute(op, request, signal),
        aborted.promise,
      ]);
      if (packet.closed !== true || packet.rollback !== true) {
        uncertain = true;
        invalidate();
        throw new Refusal("CLEANUP_UNCONFIRMED");
      }
      if (reader.clock() >= deadline) throw new Refusal("TIMEOUT");
      if (
        packet.exit !== 0 ||
        packet.frames.length !== 1 ||
        typeof packet.frames[0] !== "string" ||
        Buffer.byteLength(packet.frames[0]) > 16384
      )
        throw new Refusal("UNAVAILABLE");
      const data = JSON.parse(packet.frames[0]);
      if (!request && !isDeepStrictEqual(data, { view: data.view }))
        throw new Refusal("DENIED");
      return data;
    } finally {
      signal.removeEventListener("abort", stop);
    }
  }
  let staged;
  const retired = new Set();
  let closed = false,
    pending,
    active;
  const source = token();
  const citations = new Map();
  const canIndex = () =>
    reader.rights.has("index") && reader.rights.has("read");
  function invalidate(discard = true) {
    staged = undefined;
    pending = undefined;
    if (active) {
      active.stale = true;
      if (discard) active.index.clear();
      delete active.calculation;
    }
    citations.clear();
  }
  function authorize(required) {
    const saved = pending ?? active;
    if (
      saved &&
      (reader.visible !== true ||
        !isDeepStrictEqual(saved.scope.rights, [...reader.rights].sort()))
    )
      invalidate();
    if (
      closed ||
      reader.epoch !== epoch ||
      !isDeepStrictEqual(choice, reader.choice) ||
      reader.approved !== true ||
      reader.pinned !== true ||
      reader.readOnly !== true ||
      reader.allowlisted !== true ||
      reader.rowPolicy !== true ||
      reader.current !== true ||
      !required.every((right) => reader.rights.has(right))
    ) {
      invalidate();
      throw new Refusal("DENIED");
    }
    if (reader.audit !== true) {
      invalidate();
      throw new Refusal("UNAVAILABLE");
    }
  }
  async function observe(op, scope, mode, offset) {
    const rights = [
      "scan",
      ...(mode === "sample" ? ["sample"] : ["index", "read"]),
    ];
    const check = () => {
      authorize(rights);
      if (!isDeepStrictEqual(scope.rights, [...reader.rights].sort()))
        throw new Refusal("DENIED");
      if (reader.visible !== true) throw new Refusal("DENIED");
    };
    check();
    const request = { scope, mode, offset };
    const data = await frame(op, structuredClone(request));
    check();
    return verified(data, request);
  }
  async function verifyCurrent(op, scope, binding) {
    if ((await observe(op, scope, "read")).binding !== binding)
      throw new Refusal("STALE");
  }
  async function preview({ name, view, columns }) {
    pending = undefined;
    if (
      active ||
      view !== choice.view ||
      !choice.projections.some((p) => isDeepStrictEqual(p, columns))
    )
      throw new Refusal("DENIED");
    const scope = {
      source,
      name,
      view,
      columns,
      epoch,
      rights: [...reader.rights].sort(),
    };
    const { binding, sample, total } = await observe(
      "preview",
      scope,
      "sample",
      0,
    );
    const review = token(),
      next = total > limits.pageRows ? token() : null;
    pending = { scope, binding, review, next };
    const actions = [];
    if (canIndex()) actions.push("approve");
    if (next) actions.push("page");
    return ok({
      source,
      review,
      observedAt: reader.now(),
      sample,
      next,
      actions,
      limits,
      exclusions: [],
      ...(reader.rights.has("compare") && reader.rights.has("count")
        ? { total }
        : {}),
    });
  }
  async function refresh(body) {
    if (!active || body.source !== source) throw new Refusal("DENIED");
    if (body.snapshot !== active.snapshot) throw new Refusal("STALE");
    invalidate(false);
    const { scope, records } = active;
    const next = await observe("refresh", scope, "read");
    if (next.records.some((row) => retired.has(row.key)))
      throw new Refusal("DENIED");
    const changes = differences(records, next.records);
    await verifyCurrent("refresh", scope, next.binding);
    const review = token();
    pending = { review, scope, binding: next.binding };
    return ok({
      review,
      observedAt: reader.now(),
      ...(reader.rights.has("count") && reader.rights.has("compare")
        ? { changes }
        : {}),
    });
  }
  async function confirm({ op, review, page }) {
    const draft = pending;
    pending = undefined;
    if (draft?.review !== review) throw new Refusal("STALE");
    const { scope, binding } = draft;
    if (op === "page") {
      if (page !== draft.next) throw new Refusal("STALE");
      const data = await observe(op, scope, "sample", limits.pageRows);
      if (data.binding !== binding) throw new Refusal("STALE");
      pending = { ...draft, next: null };
      return ok({ sample: data.sample, next: null });
    }
    const data = await observe(op, scope, "read");
    if (data.binding !== binding) throw new Refusal("STALE");
    if (active) {
      const prior = new Map(active.records.map((r) => [r.key, r.record]));
      for (const row of data.records)
        row.record = prior.get(row.key) ?? "Record " + token().slice(0, 12);
    }
    const { index, metrics } = buildIndex(data.records, active?.index);
    await verifyCurrent(op, scope, binding);
    const snapshot = token(),
      observedAt = reader.now();
    reader.reportIndex(metrics);
    staged = {
      scope,
      binding,
      snapshot,
      observedAt,
      records: data.records,
      index,
      stale: false,
    };
    return ok({
      source,
      snapshot,
      observedAt,
      state: "active",
      actions: [
        "search",
        ...(reader.rights.has("count") ? ["count"] : []),
        "refresh",
        "withdraw",
      ],
    });
  }
  function keywords({ query }) {
    citations.clear();
    let words;
    try {
      words = repositoryKeywords(query);
    } catch {
      throw new Refusal("INVALID");
    }
    return words;
  }
  function search(words) {
    const { index } = active;
    const hits = rankRepository([...index.keys()], index, words).map(
      ({ name, start }) => {
        const cell = index.get(name);
        const field = choice.columns.find((c) => c.id === cell.column).label;
        const { excerpt, range } = cell.passages.get(start);
        const citation = token(),
          record = cell.record;
        citations.set(citation, {
          key: cell.key,
          hash: cell.hash,
          column: cell.column,
          details: {
            record,
            field,
            excerpt,
            range,
            view: choice.label,
            snapshot: active.snapshot,
          },
        });
        return { citation, record, field, excerpt };
      },
    );
    return hits.length
      ? ok({ hits })
      : { status: "insufficient_evidence", hits: [] };
  }
  function inspect({ citation }) {
    const hit = citations.get(citation);
    if (!hit) throw new Refusal("DENIED");
    return ok({ ...hit.details, observedAt: reader.now() });
  }
  async function retrieve(body) {
    if (!active || body.source !== source) throw new Refusal("DENIED");
    if (body.snapshot !== active.snapshot || active.stale)
      throw new Refusal("STALE");
    const { scope, binding } = active;
    const check = async () => {
      try {
        await verifyCurrent(body.op, scope, binding);
      } catch (error) {
        invalidate();
        throw error;
      }
    };
    if (body.op === "count") {
      authorize(["count"]);
      await check();
      const { snapshot, records } = active;
      const value = records.length,
        operation = "count-visible-v1",
        observedAt = reader.now(),
        proof = token();
      const input = digest([
        "count-input-v1",
        binding,
        snapshot,
        operation,
        [],
      ]);
      const output = digest(["count-output-v1", input, "integer", value]);
      await check();
      active.calculation = {
        operation,
        input,
        output,
        proof,
        value,
        observedAt,
        snapshot,
      };
      return ok({ value, operation, snapshot, observedAt, proof });
    }
    const input = body.op === "search" ? keywords(body) : inspect(body);
    await check();
    const result = body.op === "search" ? search(input) : input;
    await check();
    return result;
  }
  function release(body, result) {
    if (result.status === "error" || ["status", "cancel"].includes(body.op))
      return result;
    try {
      if (["test", "discover"].includes(body.op)) {
        authorize([body.op]);
        if (
          body.op === "discover" &&
          (reader.visible === true) !== result.choices.length > 0
        )
          throw new Refusal("DENIED");
      } else {
        authorize([]);
        const scope = (staged ?? pending ?? active)?.scope;
        if (
          reader.visible !== true ||
          !scope ||
          !isDeepStrictEqual(scope.rights, [...reader.rights].sort())
        )
          throw new Refusal("DENIED");
      }
      return result;
    } catch (error) {
      invalidate();
      return failure(error.message);
    }
  }
  function complete(body, result) {
    if (running?.body !== body) return result;
    const job = running;
    job.clear();
    if (reader.clock() >= job.deadline) interrupt("TIMEOUT");
    running = undefined;
    if (closed) return failure("DENIED");
    if (uncertain) return failure("CLEANUP_UNCONFIRMED");
    if (job.signal.aborted)
      return failure(
        job.signal.reason.message,
        job.signal.reason.message !== "UNAVAILABLE",
      );
    return publish(release(body, result));
  }
  function publish(result) {
    if (
      result.status === "ok" &&
      result.snapshot &&
      result.state === "active"
    ) {
      if (active) {
        const present = new Set(staged.records.map((r) => r.key));
        for (const row of active.records)
          if (!present.has(row.key)) retired.add(row.key);
      }
      active = staged;
      staged = undefined;
    }
    return result;
  }
  async function perform(body) {
    const { op } = body;
    try {
      if (op === "search" || op === "cite" || op === "count")
        return await retrieve(body);
      if (op === "refresh") return await refresh(body);
      if (op === "preview") return await preview(body);
      if (op === "approve" || op === "page") return await confirm(body);
      if (!["discover", "test"].includes(op)) throw new Refusal("DENIED");
      authorize([op]);
      const data = await frame(op);
      authorize([op]);
      if (op === "test")
        return ok({ checkedAt: reader.now(), availability: "available" });
      if (data.view !== (reader.visible === true ? choice.view : null))
        throw new Refusal("DENIED");
      const choices = data.view ? [structuredClone(choice)] : [];
      return ok({
        choices,
        actions:
          choices.length &&
          reader.rights.has("scan") &&
          reader.rights.has("sample")
            ? ["preview"]
            : [],
        limits,
      });
    } catch (error) {
      if (!(error instanceof Refusal)) interrupt("UNAVAILABLE");
      return failure(error instanceof Refusal ? error.message : "UNAVAILABLE");
    }
  }
  return {
    label: reader.label,
    async dispatch(body, defer) {
      const { op, operationId } = body;
      if (op === "status") return currentStatus();
      if (op === "withdraw") return retire();
      if (closed) return failure("DENIED");
      if (uncertain) return failure("CLEANUP_UNCONFIRMED");
      if (op === "cancel") {
        if (running?.id === operationId) interrupt("CANCELLED");
        else {
          if (cancelled.size >= 64) return failure("LIMIT");
          cancelled.add(operationId);
        }
        return uncertain
          ? failure("CLEANUP_UNCONFIRMED")
          : ok({ state: "cancelled", cleanup: "confirmed" });
      }
      if (cancelled.has(operationId)) return failure("CANCELLED", true);
      if (running) return failure("BUSY", true);
      const work = ["search", "cite", "count"].includes(op) ? 4000 : 8000;
      const controller = new AbortController();
      running = {
        body,
        id: operationId,
        op,
        deadline: reader.clock() + work,
        signal: controller.signal,
        abort: (reason) => controller.abort(new Refusal(reason)),
      };
      running.clear = reader.arm(work, () => interrupt("TIMEOUT"));
      const result = await perform(body);
      return defer ? result : complete(body, result);
    },
    disconnect(body) {
      if (running?.body === body) interrupt("CANCELLED");
    },
    finish(body, status, result) {
      const final = complete(body, result);
      return [codes[final.code] ?? status, final];
    },
    close: retire,
  };
}
