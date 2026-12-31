import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { protect, checkPrivate } from "../cli-private.mjs";
import { environment } from "../cli-tools.mjs";
import { onboard } from "../agents/onboarding.mjs";
import { fixtureDirectory } from "./fixture-directory.mjs";
import { repository } from "./repository.mjs";

// Owner/DACL diagnostics for fresh synthetic files only. Never emit user or
// group names, SIDs, filesystem paths, contents, or full exceptions.
assert.equal(process.platform, "win32");
let root;
let phase = "fixture";
const shell = join(
  process.env.SystemRoot,
  "System32/WindowsPowerShell/v1.0/powershell.exe",
);
const stages = new Set(["attributes", "acl", "owner", "rules", "serialize"]);
const inspect = `
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$phase = 'attributes'
try {
  $user = [Security.Principal.WindowsIdentity]::GetCurrent().User
  $path = $env:RAGGARD_PROBE_FILE
  $attributes = [IO.File]::GetAttributes($path)
  $directory = $attributes -band [IO.FileAttributes]::Directory
  $phase = 'acl'
  $item = if ($directory) { [IO.DirectoryInfo]::new($path) } else { [IO.FileInfo]::new($path) }
  $acl = $item.GetAccessControl()
  $phase = 'owner'
  $owner = $acl.GetOwner($user.GetType())
  $ownerIsCurrentUser = ($owner -eq $user)
  $ownerIsBuiltinAdministrators = $owner.IsWellKnown([Security.Principal.WellKnownSidType]::BuiltinAdministratorsSid)
  $phase = 'rules'
  $rules = $acl.GetAccessRules($true, $true, $user.GetType())
  $details = [ordered]@{
    ownerIsCurrentUser = $ownerIsCurrentUser
    ownerIsBuiltinAdministrators = $ownerIsBuiltinAdministrators
    protected = $acl.AreAccessRulesProtected
    ruleCount = $rules.Count
    rules = @($rules | ForEach-Object {
      [ordered]@{
        identityIsCurrentUser = ($_.IdentityReference -eq $user)
        allow = ($_.AccessControlType -eq 'Allow')
        rights = [int]$_.FileSystemRights
        fullControl = ($_.FileSystemRights -eq 'FullControl')
        inheritance = [int]$_.InheritanceFlags
        propagation = [int]$_.PropagationFlags
        inherited = $_.IsInherited
      }
    })
  }
  $phase = 'serialize'
  $details | ConvertTo-Json -Compress -Depth 4
} catch {
  [ordered]@{ failurePhase = $phase } | ConvertTo-Json -Compress
  exit 2
}
`;
const encoded = Buffer.from(inspect, "utf16le").toString("base64");

function done(name) {
  console.log(JSON.stringify({ completed: name }));
}

function report(label, path) {
  const result = spawnSync(
    shell,
    ["-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
    {
      env: { ...environment(), RAGGARD_PROBE_FILE: path },
      cwd: process.env.SystemRoot,
      encoding: "utf8",
      timeout: 10000,
      windowsHide: true,
      stdio: ["ignore", "pipe", "ignore"],
    },
  );
  const code = ["ETIMEDOUT", "ENOENT", "EACCES", "EPERM"].includes(
    result.error?.code,
  )
    ? result.error.code
    : result.error
      ? "other"
      : null;
  let details;
  try {
    details = JSON.parse(result.stdout?.trim().replace(/^\uFEFF/, ""));
  } catch {
    // Do not log unrecognized output from the shell.
  }
  if (result.status !== 0 || !details || !Array.isArray(details.rules)) {
    console.log(
      JSON.stringify({
        label,
        shellStatus: result.status,
        code,
        failurePhase: stages.has(details?.failurePhase)
          ? details.failurePhase
          : "shell-or-json",
      }),
    );
    throw Error("Metadata probe failed");
  }
  let accepted = true;
  try {
    checkPrivate([path]);
  } catch {
    accepted = false;
  }
  const bool = (value) => {
    assert.equal(typeof value, "boolean");
    return value;
  };
  const integer = (value) => {
    assert.ok(Number.isSafeInteger(value));
    return value;
  };
  // Project only expected typed fields; never forward arbitrary shell data.
  console.log(
    JSON.stringify({
      label,
      accepted,
      ownerIsCurrentUser: bool(details.ownerIsCurrentUser),
      ownerIsBuiltinAdministrators: bool(details.ownerIsBuiltinAdministrators),
      protected: bool(details.protected),
      ruleCount: integer(details.ruleCount),
      rules: details.rules.map((rule) => ({
        identityIsCurrentUser: bool(rule.identityIsCurrentUser),
        allow: bool(rule.allow),
        rights: integer(rule.rights),
        fullControl: bool(rule.fullControl),
        inheritance: integer(rule.inheritance),
        propagation: integer(rule.propagation),
        inherited: bool(rule.inherited),
      })),
    }),
  );
}

try {
  root = fixtureDirectory("raggard-private-probe-");
  done(phase);
  phase = "protect";
  protect(root);
  done(phase);
  phase = "protected-directory-metadata";
  report("protected-directory", root);
  done(phase);
  phase = "ordinary-child";
  const ordinary = join(root, "ordinary.txt");
  writeFileSync(ordinary, "synthetic", { flag: "wx", mode: 0o600 });
  done(phase);
  phase = "ordinary-child-metadata";
  report("ordinary-child", ordinary);
  done(phase);
  phase = "repository";
  const repo = repository(root);
  const pin = repo.commit("Synthetic release.");
  done(phase);
  phase = "indexed-onboarding";
  const catalog = join(root, "catalog.json");
  onboard(
    [
      "--repo",
      repo.root,
      "--include",
      "src",
      "--commit",
      pin.commit,
      "--output",
      catalog,
      "--indexed",
    ],
    { secure: protect },
  );
  done(phase);
  phase = "product-catalog-metadata";
  report("product-catalog", catalog);
  done(phase);
  phase = "product-index-metadata";
  report("product-index", catalog + ".keywords");
  done(phase);
} catch (error) {
  const status = Number.isInteger(error.status) ? error.status : null;
  const code = ["ETIMEDOUT", "ENOENT", "EACCES", "EPERM"].includes(error.code)
    ? error.code
    : error.code
      ? "other"
      : null;
  console.log(JSON.stringify({ failed: phase, status, code }));
  process.exitCode = 1;
} finally {
  if (root) {
    try {
      rmSync(root, { recursive: true, force: true });
      done("cleanup");
    } catch {
      console.log("Disposable private-grant cleanup failed.");
      process.exitCode = 1;
    }
  }
}
