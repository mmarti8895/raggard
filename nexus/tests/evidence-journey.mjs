import { createHash } from "node:crypto";
import { isDeepStrictEqual } from "node:util";

function check(client, field, actual, expected) {
  if (!isDeepStrictEqual(actual, expected)) throw Error(client + ": " + field);
}

export function checkJourney(
  { blob, commit, source, observations },
  platform,
  withBrowser,
) {
  const digest = createHash("sha256").update(blob).digest("hex");
  check(
    "fixture",
    "digest",
    digest,
    "612648759f511e22cc41c413c296235bf5622750b880721fd8e67856b6ececd2",
  );
  const text = blob.subarray(11, 25).toString("utf8");
  const location = {
    path: "docs/guide-20.md",
    commit,
    source_sha256: digest,
    line: 2,
    start_byte: 11,
    end_byte: 25,
    text,
  };
  const launchers =
    platform === "win32" ? ["raggard.cmd", "raggard.ps1"] : ["raggard"];
  const clients = ["http", "python", "mcp", ...launchers];
  if (withBrowser) clients.push("browser");
  for (const client of clients) {
    const body = observations[client];
    check(client, "missing", Boolean(body), true);
    const browser = client === "browser";
    const rows = browser ? body : body.evidence;
    check(client, "citation", rows.length, 1);
    const [row] = rows;
    const actual = browser ? row : { ...row, ...row.git };
    for (const [field, value] of Object.entries(location))
      check(client, field, actual[field], value);
    if (browser) continue;
    check(client, "source", row.source_id, source);
    check(client, "claims", body.claims, [{ text, evidence_ids: [row.id] }]);
    check(client, "warnings", body.warnings, [
      "Verbatim keyword matches. Relevance and factual accuracy are unverified.",
    ]);
    check(client, "answer", body.answer, text);
    check(client, "status", body.status, "complete");
    check(client, "schema", body.schema_version, "nexus-eval/1");
    check(client, "route", body.route, "lexical");
    check(client, "result", body, observations.http);
  }
}
