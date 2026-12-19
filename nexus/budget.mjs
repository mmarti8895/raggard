import { packEvidence } from "./packing.mjs";
import { limits } from "./engine.mjs";

const valid = (n) => Number.isSafeInteger(n) && n >= 0;
const show = (n) => n.toLocaleString("en-US");

export function turnUsage({ input, output } = {}) {
  return {
    input: valid(input) ? input : null,
    output: valid(output) ? output : null,
    total:
      valid(input) && valid(output) && valid(input + output)
        ? input + output
        : null,
  };
}

// Keep the highest-ranked whole excerpt. Masked text cannot safely be sliced by source byte offsets.
function select(spans) {
  if (spans.length > limits.sentences) throw Error("Too many passages.");
  const kept = [],
    omitted = [];
  for (const span of spans) {
    if (
      kept.some(
        (other) =>
          other.source_id === span.source_id &&
          other.source_sha256 === span.source_sha256 &&
          other.git?.commit === span.git?.commit &&
          other.git?.path === span.git?.path &&
          other.start_byte < span.end_byte &&
          span.start_byte < other.end_byte,
      )
    ) {
      omitted.push(span.id);
    } else kept.push(span);
  }
  return { kept, omitted };
}

// format supplies the complete chat template, including policy, history, tools and question.
export function planTurn(model, spans = []) {
  const unknown = {
    status: "unknown",
    summary: "Tokens: Unknown",
    detail: model
      ? "Model limits or tokenizer unavailable."
      : "No model connected. Search stays in this tab.",
  };
  if (!model) return unknown;
  const {
    window,
    reserve: requested,
    outputLimit,
    remainingInput,
    remainingOutput,
    count,
    format,
  } = model;
  if (
    ![window, requested, outputLimit, remainingInput, remainingOutput].every(
      valid,
    ) ||
    !window ||
    !remainingOutput ||
    !outputLimit ||
    !requested ||
    typeof count !== "function" ||
    typeof format !== "function"
  )
    return unknown;
  const reserve = Math.min(requested, outputLimit, remainingOutput);
  const ceiling = Math.min(remainingInput, window - reserve);
  const { kept, omitted } = select(spans);
  const unavailable = new Error("Template or tokenizer unavailable");
  function measure(evidence) {
    try {
      const request = format(evidence);
      const tokens = count(request);
      if (typeof request === "string" && valid(tokens))
        return { request, tokens };
    } catch {
      throw unavailable;
    }
    throw unavailable;
  }
  let fixed, request, input;
  try {
    fixed = measure("").tokens;
    const packed = kept.length
      ? packEvidence(kept, (text) => measure(text).tokens).serialized
      : "";
    ({ request, tokens: input } = measure(packed));
  } catch (error) {
    if (error !== unavailable) throw error;
    return unknown;
  }
  if (fixed > ceiling || input > ceiling) {
    return {
      status: "blocked",
      omitted,
      summary: "Over budget",
      detail: "Reduce sources or history before sending.",
    };
  }
  const allocated = input + reserve;
  const percent = Math.round((allocated / window) * 100);
  const available = ceiling - input;
  return {
    status: "fits",
    request,
    omitted,
    fixed,
    input,
    reserve,
    allocated,
    available,
    percent,
    summary:
      show(allocated) +
      " / " +
      show(window) +
      " tokens allocated (" +
      percent +
      "%)",
    detail:
      show(input) +
      " estimated input · " +
      show(reserve) +
      " reply reserve · " +
      show(available) +
      " available · " +
      omitted.length +
      " overlapping excerpts omitted",
  };
}
