import { lstatSync, realpathSync } from "node:fs";
import { basename, dirname, join, sep } from "node:path";
import { isDeepStrictEqual } from "node:util";
import { protect } from "./cli-private.mjs";
import { safe, CliError, invalid } from "./cli-core.mjs";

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
  usage: String.raw`query QUESTION --catalog FILE (--source ID ... | --repository) [--retrieval lexical|vector|hybrid | --navigation definition|call|reference] [--json]
Use --repository with an indexed Git catalog and optional --retrieval hybrid only.

MCP stdio preview for Hermes or another client (examples only, no connection)
Use absolute paths. Pass each argument separately, including spaces.

Windows
Node: C:\Program Files\nodejs\node.exe
Arg 1: C:\Raggard lab\nexus\stdio.mjs
Arg 2: C:\Orchid lab\agent catalog.json

Linux
Node: /usr/bin/node
Arg 1: /srv/Raggard lab/nexus/stdio.mjs
Arg 2: /srv/Orchid lab/agent catalog.json

context_query reads keywords from the approved pinned Git selection.
Browser imports give no agent access. Use only an authorized disposable profile.
Stop before sharing results unless the model destination is approved.

Missing client? Check the executable path. Do not install automatically.
Handshake failed? Check client support for MCP 2025-06-18.
Catalog unavailable? Check the grant and file. Request review if withdrawn.
No repository scope? Verify the matching .keywords index and commit.
To undo, stop the session and remove only its test registration.
See nexus/README.md for setup and verification.`,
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
    const { validLocalPath } = await import("./agents/git.mjs");
    const { limits } = await import("./engine.mjs");
    const { openCatalog, selection } = await import("./agents/query.mjs");
    const question = positionals[0];
    if (
      positionals.length !== 1 ||
      !question.trim() ||
      question.length > limits.question ||
      !validLocalPath(catalog)
    )
      invalid(
        "Provide one question of up to 500 characters and a local --catalog file.",
      );
    const request = { query: question };
    if (repository) request.scope = "repository";
    if (source) request.source_ids = source;
    if (navigation !== undefined) request.navigation = navigation;
    if (retrieval !== undefined)
      request[repository ? "mode" : "retrieval"] = retrieval;
    const semantic = ["vector", "hybrid"].includes(retrieval);
    let data;
    try {
      // Check syntax before opening the grant. The engine then checks the real index and permissions.
      selection(request, true, semantic);
      data = search(openCatalog(catalog, { semantic }), request, platform);
    } catch (error) {
      if (error.status === 422)
        invalid(
          "Check query syntax, mode and catalog compatibility. See query --help.",
        );
      if (error.status !== 503)
        throw new CliError(
          3,
          "Catalog or source unavailable. Check the current grants and files.",
        );
    }
    if (!data || (!repository && semantic && data.route !== retrieval))
      throw new CliError(
        4,
        "Semantic search unavailable. Check the local embedding model and query.",
      );
    return { data, text: describeQuery(data) };
  },
};

async function guideCatalog(io) {
  const args = [
    "--repo=" + (await io.ask("Git checkout")),
    ...(await repeated(io, "include", "Include a literal path or . for all")),
    ...(await repeated(io, "exclude", "Exclude a literal path")),
  ];
  if (await io.confirm("Build a repository index?")) {
    args.push("--indexed");
    if (
      await io.confirm("Add vectors with the prepared local embedding model?")
    )
      args.push("--semantic");
    const reuse = await io.ask(
      "Previous catalog for reuse (blank for a fresh index)",
    );
    if (reuse) args.push("--reuse=" + reuse);
  }
  return args;
}

function describeCatalog(data, coverage) {
  const { commit, sources, skipped, index } = data;
  const lines = ["Commit " + commit, "Eligible files " + sources.length];
  for (const { id, path } of sources) lines.push(id + "  " + safe(path));
  lines.push(
    "Skipped " +
      Object.entries(skipped)
        .map(([reason, count]) => reason + " " + count)
        .join(", "),
  );
  if (index)
    lines.push(
      "Index built " +
        index.built +
        ", reused " +
        index.reused +
        ", removed " +
        index.removed,
    );
  if (coverage.sections !== undefined)
    lines.push(
      "Complete coverage. " +
        coverage.sections +
        (coverage.sections === 1 ? " section" : " sections") +
        " indexed in newly built files, 0 failed.",
    );
  return lines.join("\n");
}

function destination(path, validLocalPath) {
  if (!validLocalPath(path) || /[\\/]$/.test(path))
    invalid("Choose a new file in a private local directory.");
  let output;
  try {
    output = join(realpathSync.native(dirname(path)), basename(path));
  } catch {
    invalid("Choose an existing private directory.");
  }
  if (output.split(sep).some((part) => /^\.git[ .]*$/i.test(part)))
    invalid("Choose a destination outside Git metadata.");
  if (
    lstatSync(output, { throwIfNoEntry: false }) ||
    lstatSync(output + ".keywords", { throwIfNoEntry: false })
  )
    throw new CliError(6, "Destination already exists. Choose a new name.");
  return output;
}

function prepare(onboard, args, secure, coverage) {
  try {
    return onboard(args, { secure, coverage });
  } catch (e) {
    if (e.message.startsWith("Local model unavailable"))
      throw new CliError(
        4,
        "Check the local embedding model before using --semantic.",
      );
    if (e.message.startsWith("Could not create"))
      throw new CliError(
        4,
        "Publication failed. Choose a writable private directory supporting hard links.",
      );
    if (/^(Index|Keyword index) exceeds /.test(e.message))
      invalid(
        "Coverage incomplete. Keep the index within 128,000 passages and 16 MiB. Narrow --include.",
      );
    if (e.message.startsWith("Unreadable or invalid Git text"))
      invalid(
        "Coverage incomplete. Check UTF-8 text and the limit of 100,000 UTF-16 units per file. For more than 1,000 passages use --indexed without --semantic, or narrow the selection with --exclude.",
      );
    if (e.message.startsWith("Git discovery failed"))
      throw new CliError(
        4,
        "Check Git, the local checkout and the requested commit.",
      );
    invalid(
      "Check the literal Git paths, selection limits and index options. See catalog --help.",
    );
  }
}

export const catalog = {
  name: "catalog",
  title: "Prepare a Git catalog for an assistant",
  usage:
    "catalog --repo PATH --include PATH ... [--exclude PATH ...] [--indexed [--semantic] [--reuse FILE]] [--commit FULL_ID [--output NEW_FILE]] [--json]\nPreview reads selected files. Save only to a new file in a private directory. Previous catalogs remain active.\nUse --indexed for lexical sections up to 128,000 passages across the catalog. Search long files with query --repository.",
  options: {
    repo: "value",
    include: "multi",
    exclude: "multi",
    indexed: "flag",
    semantic: "flag",
    reuse: "value",
    commit: "value",
    output: "value",
    json: "flag",
  },
  guide: guideCatalog,
  async run({ values, io }, { secure = protect } = {}) {
    const { output, json, ...selection } = values;
    const { validLocalPath } = await import("./agents/git.mjs");
    const { onboard } = await import("./agents/onboarding.mjs");
    if (!validLocalPath(selection.repo) || !selection.include)
      invalid("Provide --repo and one or more literal --include paths.");
    if (
      (output !== undefined || selection.commit !== undefined) &&
      !/^[a-f0-9]{40}(?:[a-f0-9]{24})?$/i.test(selection.commit)
    )
      invalid(
        "Provide the full --commit for the reviewed selection before saving.",
      );
    const args = [];
    for (const [key, value] of Object.entries(selection)) {
      for (const item of [value].flat())
        args.push("--" + key + (item === true ? "" : "=" + item));
    }
    if (!json)
      io.print(
        "Preview reads the selected Git files. Previous catalogs remain active.",
      );
    const coverage = {};
    let path = output;
    if (path === undefined) {
      const data = prepare(onboard, args, undefined, coverage);
      const text = describeCatalog(data, coverage);
      if (!io.interactive) return { data, text };
      io.print(text);
      if (
        !(await io.confirm(
          "Save this exact selection and commit in a new private catalog?",
        ))
      )
        return;
      path = await io.ask("New file path in a private directory");
      if (!isDeepStrictEqual(data, prepare(onboard, args)))
        throw new CliError(
          6,
          "Selection changed. Preview again before saving.",
        );
      if (!selection.commit) args.push("--commit=" + data.commit);
    }
    args.push("--output=" + destination(path, validLocalPath));
    const data = prepare(onboard, args, secure, coverage);
    return {
      data,
      text:
        "Saved. Previous catalogs remain active.\n" +
        describeCatalog(data, coverage),
    };
  },
};

export const sources = {
  name: "sources",
  title: "Review access to a local catalog",
  usage:
    "sources --catalog FILE [--include PATH ... [--exclude PATH ...] [--commit FULL_ID] | --withdraw-to NEW_SIBLING_DIR [--confirm REVIEW]] [--json]\nInspect read-only sources or compare a literal selection without saving. Verification reads approved data. Git pins exclude uncommitted edits.\nWithdraw only a private agent grant. Retained files can restore access. Review before confirming.",
  options: {
    catalog: "value",
    json: "flag",
    include: "multi",
    exclude: "multi",
    commit: "value",
    "withdraw-to": "value",
    confirm: "value",
  },
  guide: async (io) => [
    "--catalog=" + (await io.ask("Approved local catalog")),
  ],
  async run({ values, io }) {
    if (!values.catalog) invalid("Select a catalog with --catalog.");
    const { manage } = await import("./cli-sources.mjs");
    return manage(values, io);
  },
};
