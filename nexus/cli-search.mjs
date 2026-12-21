import { safe } from "./cli-core.mjs";

async function repeated(io, key, label) {
  const args = [];
  for (;;) {
    const value = await io.ask(label + " (blank to finish)");
    if (!value) return args;
    args.push("--" + key + "=" + value);
  }
}

async function guideQuery(io) {
  const args = ["--catalog=" + (await io.ask("Approved catalog path"))];
  const question = await io.ask("Question or identifier");
  if (await io.confirm("Search the entire indexed repository?")) {
    args.push("--repository");
    const mode = await io.ask("Ranking (Enter for keywords, or hybrid)");
    if (mode) args.push("--retrieval=" + mode);
  } else {
    args.push(...(await repeated(io, "source", "Source ID")));
    const mode = await io.ask(
      "Mode (Enter for default, lexical, vector, hybrid, definition, call or reference)",
    );
    const { roles } = await import("./agents/navigation.mjs");
    if (mode)
      args.push(
        (roles.includes(mode) ? "--navigation=" : "--retrieval=") + mode,
      );
  }
  return [...args, "--", question];
}

function describeQuery(data) {
  const lines = [data.status + " (" + data.route + ")"];
  for (const row of data.evidence) {
    const git = row.git
      ? " " + safe(row.git.path) + " @ " + row.git.commit
      : "";
    lines.push(
      row.source_id +
        git +
        ", line " +
        row.line +
        ", SHA-256 " +
        row.source_sha256,
      safe(row.text),
    );
  }
  return [...lines, ...data.warnings.map(safe)].join("\n");
}

function search(catalog, request, platform) {
  if (!request.navigation) return catalog.query(request);
  const previous = process.env.PYTHON;
  try {
    process.env.PYTHON = platform === "win32" ? "python" : "python3";
    return catalog.query(request);
  } finally {
    if (previous === undefined) delete process.env.PYTHON;
    else process.env.PYTHON = previous;
  }
}

export const query = {
  name: "query",
  title: "Search an approved catalog",
  usage:
    "query QUESTION --catalog FILE (--source ID ... | --repository) [--retrieval lexical|vector|hybrid | --navigation definition|call|reference] [--json]\nUse --repository with an indexed Git catalog and optional --retrieval hybrid only.",
  arguments: true,
  options: {
    catalog: "value",
    source: "multi",
    repository: "flag",
    retrieval: "value",
    navigation: "value",
    json: "flag",
  },
  guide: guideQuery,
  async run({ values, positionals, platform = process.platform }) {
    const { catalog, source, repository, retrieval, navigation } = values;
    const request = { query: positionals[0] };
    if (repository) request.scope = "repository";
    else request.source_ids = source;
    if (navigation !== undefined) request.navigation = navigation;
    if (retrieval !== undefined)
      request[repository ? "mode" : "retrieval"] = retrieval;

    const { openCatalog } = await import("./agents/query.mjs");
    const semantic = ["vector", "hybrid"].includes(retrieval);
    const data = search(openCatalog(catalog, { semantic }), request, platform);
    return { data, text: describeQuery(data) };
  },
};
