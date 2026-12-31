import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { protect, checkPrivate } from "../cli-private.mjs";
import { onboard } from "../agents/onboarding.mjs";
import { fixtureDirectory } from "./fixture-directory.mjs";
import { repository } from "./repository.mjs";

// Owner/DACL diagnostics for fresh synthetic files only. Never emit user or
// group names, SIDs, filesystem paths, contents, or full exceptions.
assert.equal(process.platform, "win32");
let root;
const shell = join(
  process.env.SystemRoot,
  "System32/WindowsPowerShell/v1.0/powershell.exe",
);
const inspect = `
$ErrorActionPreference = 'Stop'
$user = [Security.Principal.WindowsIdentity]::GetCurrent().User
$item = Get-Item -LiteralPath $env:RAGGARD_PROBE_FILE -Force
$acl = $item.GetAccessControl()
$owner = $acl.GetOwner($user.GetType())
$rules = $acl.GetAccessRules($true, $true, $user.GetType())
[ordered]@{
  ownerIsCurrentUser = ($owner -eq $user)
  ownerIsBuiltinAdministrators = $owner.IsWellKnown([Security.Principal.WellKnownSidType]::BuiltinAdministratorsSid)
  protected = $acl.AreAccessRulesProtected
  ruleCount = $rules.Count
  rules = @($rules | ForEach-Object {
    [ordered]@{
      identityIsCurrentUser = ($_.IdentityReference -eq $user)
      allow = ($_.AccessControlType -eq 'Allow')
      rights = $_.FileSystemRights.ToString()
      inheritance = $_.InheritanceFlags.ToString()
      propagation = $_.PropagationFlags.ToString()
      inherited = $_.IsInherited
    }
  })
} | ConvertTo-Json -Compress -Depth 4
`;

function report(label, path) {
  const details = JSON.parse(
    execFileSync(
      shell,
      ["-NoProfile", "-NonInteractive", "-Command", inspect],
      {
        env: {
          SystemRoot: process.env.SystemRoot,
          PATH: process.env.PATH,
          RAGGARD_PROBE_FILE: path,
        },
        cwd: process.env.SystemRoot,
        encoding: "utf8",
        timeout: 5000,
        windowsHide: true,
        stdio: ["ignore", "pipe", "ignore"],
      },
    ),
  );
  let accepted = true;
  try {
    checkPrivate([path]);
  } catch {
    accepted = false;
  }
  console.log(JSON.stringify({ label, accepted, ...details }));
}

try {
  root = fixtureDirectory("raggard-private-probe-");
  protect(root);
  const ordinary = join(root, "ordinary.txt");
  writeFileSync(ordinary, "synthetic", { flag: "wx", mode: 0o600 });
  report("protected-directory", root);
  report("ordinary-child", ordinary);
  const repo = repository(root);
  const pin = repo.commit("Synthetic release.");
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
  report("product-catalog", catalog);
  report("product-index", catalog + ".keywords");
} catch {
  console.error("Disposable private-grant diagnostic could not complete.");
  process.exitCode = 1;
} finally {
  if (root) {
    try {
      rmSync(root, { recursive: true, force: true });
    } catch {
      console.error("Disposable private-grant cleanup failed.");
      process.exitCode = 1;
    }
  }
}
