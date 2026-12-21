import { execFileSync } from "node:child_process";
import { lstatSync } from "node:fs";
import { join } from "node:path";
import { windows, environment } from "./cli-tools.mjs";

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
