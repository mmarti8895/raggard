import { execFileSync } from "node:child_process";
import { once } from "node:events";
import {
  openSync,
  closeSync,
  fstatSync,
  lstatSync,
  mkdtempSync,
  realpathSync,
  rmdirSync,
  unlinkSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { isAbsolute, join, relative, resolve, sep } from "node:path";
import { CliError, invalid, safe } from "./cli-core.mjs";
import { windows, environment } from "./cli-tools.mjs";
import { runGit, validLocalPath } from "./agents/git.mjs";

const acl = `
$ErrorActionPreference = 'Stop'
$dir = [IO.DirectoryInfo]::new($env:RAGGARD_PRIVATE_DIR)
$user = [Security.Principal.WindowsIdentity]::GetCurrent().User
$acl = [Security.AccessControl.DirectorySecurity]::new()
$acl.SetAccessRuleProtection($true, $false)
$acl.SetOwner($user)
$acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($user,'FullControl','ContainerInherit,ObjectInherit','None','Allow'))
$dir.SetAccessControl($acl)
$actual = $dir.GetAccessControl()
$rules = $actual.GetAccessRules($true, $true, $user.GetType())
if (!$actual.AreAccessRulesProtected -or $actual.GetOwner($user.GetType()) -ne $user -or $rules.Count -ne 1 -or $rules[0].IdentityReference -ne $user -or $rules[0].InheritanceFlags -ne 'ContainerInherit,ObjectInherit') { exit 1 }
`;

export function protect(
  dir,
  {
    win = windows,
    run = execFileSync,
    system = process.env.SystemRoot,
    mode = lstatSync(dir).mode,
  } = {},
) {
  if (win) {
    const shell = join(
      system,
      "System32/WindowsPowerShell/v1.0/powershell.exe",
    );
    run(shell, ["-NoProfile", "-NonInteractive", "-Command", acl], {
      cwd: system,
      env: { ...environment(), RAGGARD_PRIVATE_DIR: dir },
      windowsHide: true,
      stdio: "ignore",
      timeout: 5000,
    });
  } else if (mode & 0o077) throw Error("Unsafe temporary directory.");
}

function contains(root, path) {
  const delta = relative(root, path);
  return !isAbsolute(delta) && delta !== ".." && !delta.startsWith(".." + sep);
}

const stat = (path) => lstatSync(path, { bigint: true, throwIfNoEntry: false });

function same(path, identity) {
  const entry = stat(path);
  return entry?.dev === identity.dev && entry.ino === identity.ino;
}

function review({ folder, repo }) {
  const roots = [];
  for (const [kind, value] of [
    ["git", repo],
    ["folder", folder],
  ]) {
    if (value === undefined) continue;
    if (!validLocalPath(value) || !stat(resolve(value))?.isDirectory())
      invalid("Select existing local directories without links.");
    const root = realpathSync.native(resolve(value));
    const source = { kind, root };
    if (kind === "git") {
      const git = join(root, ".git");
      if (!stat(git)?.isDirectory())
        invalid("Select a Git checkout with a .git directory.");
      const head = runGit(
        git,
        performance.now() + 3000,
        ["cat-file", "--batch-check"],
        "HEAD\n",
      ).toString();
      source.commit = /^([a-f0-9]{40}(?:[a-f0-9]{24})?) commit \d+\n$/.exec(
        head,
      )?.[1];
      if (!source.commit)
        invalid("Select a Git checkout with a local HEAD commit.");
    }
    if (
      roots.some(
        (prev) => contains(prev.root, root) || contains(root, prev.root),
      )
    )
      invalid("Choose disjoint source roots.");
    roots.push(source);
  }
  if (!roots.length) invalid("Supply --folder, --repo or both.");
  return roots;
}

function privateGrant(temp, roots, secure, io) {
  const parent = realpathSync.native(temp);
  if (
    !validLocalPath(parent) ||
    roots.some((item) => contains(item.root, parent))
  )
    invalid("Choose a temporary directory outside both sources.");
  const dir = mkdtempSync(join(parent, "rg-workspace-"));
  const path = join(dir, "grant.json");
  const owner = stat(dir);
  let grant;
  function release() {
    try {
      if (!same(dir, owner)) return;
      if (grant && same(path, grant)) unlinkSync(path);
      rmdirSync(dir);
    } catch {
      io.error(
        "Could not remove the temporary workspace. Check your temporary directory.",
      );
    }
  }
  try {
    secure(dir);
    const fd = openSync(path, "wx", 0o600);
    try {
      grant = fstatSync(fd, { bigint: true });
      writeFileSync(fd, JSON.stringify({ roots }));
    } finally {
      closeSync(fd);
    }
    return { path, release };
  } catch {
    release();
    throw new CliError(
      4,
      "Cannot protect the workspace grant. Check temporary directory permissions.",
    );
  }
}

const prompts = {
  folder: "Folder path (blank to skip)",
  repo: "Git checkout path (blank to skip)",
  retrieval: "Search method (lexical, vector or hybrid, blank for lexical)",
  "model-port": "Local Qwen port (blank to disable generation)",
};
export const workspace = {
  name: "workspace",
  title: "Connect a folder or Git project",
  usage:
    "workspace [--folder PATH] [--repo CHECKOUT] [--retrieval lexical|vector|hybrid] [--model-port PORT]\nChoose at least one source. Requires a private terminal.\nVector and hybrid require prepared embeddings. Set a local port from 1024 to 65535 to offer Qwen in the browser.",
  options: Object.fromEntries(
    Object.keys(prompts).map((key) => [key, "string"]),
  ),
  async guide(io) {
    const args = [];
    for (const [key, label] of Object.entries(prompts)) {
      const answer = await io.ask(label);
      if (answer) args.push("--" + key + "=" + answer);
    }
    return args;
  },
  async run(
    { io, values },
    { temp = tmpdir(), signals = process, secure = protect } = {},
  ) {
    if (!io.interactive)
      invalid("Workspace pairing requires a private terminal.");
    const { retrieval = "lexical", "model-port": generatorPort } = values;
    if (!["lexical", "vector", "hybrid"].includes(retrieval))
      invalid("Choose lexical, vector or hybrid retrieval.");
    const { generator } = await import("./agents/generator.mjs");
    try {
      generator(generatorPort);
    } catch {
      invalid("Choose a local model port from 1024 to 65535.");
    }
    const roots = review(values);
    const identities = roots.map(({ root }) => stat(root));
    for (const { kind, root, commit } of roots)
      io.print(kind + " " + safe(root) + (commit ? " at " + commit : ""));
    io.print(
      "Browser preview reads files. Review before indexing. A private temporary grant will be written outside these roots. Agent permissions stay unchanged.",
    );
    io.print(
      "Search method: " +
        retrieval +
        ". " +
        (generatorPort
          ? "Select Qwen on 127.0.0.1:" +
            generatorPort +
            " in the browser. Review excerpts before pressing Ask."
          : "Generation is off."),
    );
    if (!(await io.confirm("Start private workspace?"))) return;
    const { createWorkspace } = await import("./connected.mjs");
    if (!roots.every(({ root }, i) => same(root, identities[i])))
      invalid("Source changed. Review the roots again.");
    let server, grant;
    const shutdown = new AbortController();
    function stop() {
      if (shutdown.signal.aborted) return;
      shutdown.abort();
      signals.off("SIGINT", stop);
      signals.off("SIGTERM", stop);
      if (server?.listening) {
        const force = setTimeout(
          () => server.closeAllConnections(),
          1000,
        ).unref();
        server.close(() => clearTimeout(force));
      }
      grant?.release();
    }
    signals.once("SIGINT", stop);
    signals.once("SIGTERM", stop);
    try {
      grant = privateGrant(temp, roots, secure, io);
      const session = createWorkspace(grant.path, {
        onClose: stop,
        generatorPort,
        retrieval,
      });
      server = session.server;
      server.listen(0, "127.0.0.1");
      await once(server, "listening", {
        signal: AbortSignal.any([shutdown.signal, AbortSignal.timeout(5000)]),
      });
      io.print(
        "Raggard workspace at http://127.0.0.1:" +
          server.address().port +
          "\nPress Ctrl+C to stop.",
      );
      io.print(
        "One-time pairing code (private, valid for 15 minutes): " +
          session.code,
      );
      return { server };
    } catch (error) {
      if (shutdown.signal.aborted) return;
      stop();
      if (error instanceof CliError) throw error;
      throw new CliError(
        4,
        "Workspace unavailable. Check the approved roots and local tools. Vector and hybrid search require the prepared embedding model.",
      );
    }
  },
};
