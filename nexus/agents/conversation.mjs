import { isDeepStrictEqual } from "node:util";
import { prepare, answer } from "./turn.mjs";
import { turnUsage } from "../budget.mjs";
import { repositoryKeywords } from "../engine.mjs";
import { redact } from "../policy.mjs";

export function citation(id, row) {
  const {
    kind,
    rootLabel,
    text,
    line,
    git: { commit, path },
    start_byte,
    end_byte,
    source_sha256,
  } = row;
  return {
    id,
    kind,
    rootLabel,
    text,
    line,
    commit,
    path,
    start_byte,
    end_byte,
    source_sha256,
  };
}

export function conversation({ local, complete, sources, valid, token, read }) {
  let current, history, active;
  function reset() {
    current = history = undefined;
    active?.abort();
  }
  async function retrieve(question, files, signal) {
    const bounded = AbortSignal.any([signal, AbortSignal.timeout(5000)]);
    const rows = await sources.search(
      question,
      (data) => read(data, bounded),
      files,
    );
    bounded.throwIfAborted();
    if (!valid()) throw Error("Grant ended.");
    if (files.length === 2)
      rows.sort(
        (a, b) => files.indexOf(a.source_id) - files.indexOf(b.source_id),
      );
    return rows;
  }
  async function preview(body, signal) {
    const { files, question } = body;
    current = undefined;
    if (history && !isDeepStrictEqual(history.files, files))
      history = undefined;
    let query = question;
    let rows = await retrieve(query, files, signal);
    if (!rows.length && history) {
      query = history.query;
      rows = await retrieve(query, files, signal);
    }
    if (files.length === 2 && rows.length !== 2) rows = [];
    const plan = prepare(local, question, rows, history);
    const turn = token();
    current = { turn, files, question, query, rows, plan };
    return { turn, ...plan };
  }
  async function recheck(draft, signal) {
    const rows = await retrieve(draft.query, draft.files, signal);
    if (!isDeepStrictEqual(rows, draft.rows)) throw Error("Evidence changed.");
  }
  async function ask(draft, signal) {
    const { plan, question, files } = draft;
    draft.used = true;
    const attempt = AbortSignal.any([signal, AbortSignal.timeout(8000)]);
    let completion;
    try {
      completion = await complete(
        local,
        attempt,
        JSON.parse(plan.request),
        () => recheck(draft, attempt),
      );
      attempt.throwIfAborted();
    } catch {
      signal.throwIfAborted();
      await recheck(draft, signal);
      return {
        status: "offline",
        answer: "",
        citations: [],
        usage: turnUsage(),
      };
    }
    await recheck(draft, signal);
    const result = answer(plan, completion);
    if (result.status === "answered")
      history = { files, question, query: draft.query, answer: result.answer };
    return result;
  }
  async function handle(action, body, selection, res, send, fail) {
    const fields = Object.keys(body).length;
    const draft = current;
    if (!selection.model) return fail(409);
    if (action === "preview") {
      const { files, version, question } = body;
      if (
        fields !== 3 ||
        version !== selection.version ||
        !Array.isArray(files) ||
        (files.length !== 1 && files.length !== 2)
      )
        return fail(400);
      try {
        repositoryKeywords(question);
        if (redact(question, true) !== question) return fail(400);
      } catch {
        return fail(400);
      }
    } else {
      if (action === "stop") {
        if (
          fields !== 1 ||
          typeof body.turn !== "string" ||
          !/^[a-f0-9]{32}$/.test(body.turn)
        )
          return fail(400);
        if (draft?.turn === body.turn) {
          current = undefined;
          active?.abort();
        }
        return send({});
      }
      if (!draft || body.turn !== draft.turn) return fail(409);
      if (action === "ask" && fields === 1) {
        if (draft.used || draft.plan.status !== "ready") return fail(409);
      } else if (
        action !== "citation" ||
        fields !== 2 ||
        !draft.plan.evidence.some((row) => row.id === body.id)
      )
        return fail(400);
    }
    if (active) return fail(409);
    const controller = (active = new AbortController());
    const stop = () => controller.abort();
    res.once("close", stop);
    try {
      let result;
      if (action === "preview") result = await preview(body, controller.signal);
      else if (action === "ask") result = await ask(draft, controller.signal);
      else {
        await recheck(draft, controller.signal);
        result = citation(body.id, draft.rows[Number(body.id) - 1]);
      }
      controller.signal.throwIfAborted();
      return send(result);
    } catch {
      current = undefined;
      if (!controller.signal.aborted) history = undefined;
      fail(valid() ? 409 : 403);
    } finally {
      res.off("close", stop);
      active = undefined;
    }
  }
  return { handle, reset };
}
