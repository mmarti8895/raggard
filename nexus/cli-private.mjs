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

function powershell(run, system, script, env, timeout) {
  const shell = join(system, "System32/WindowsPowerShell/v1.0/powershell.exe");
  run(shell, ["-NoProfile", "-NonInteractive", "-Command", script], {
    cwd: system,
    env: { ...environment(), ...env },
    windowsHide: true,
    stdio: "ignore",
    timeout,
  });
}

export function protect(
  dir,
  {
    win = windows,
    run = execFileSync,
    system = process.env.SystemRoot,
    mode = lstatSync(dir).mode,
    timeout = 5000,
  } = {},
) {
  if (win) {
    powershell(run, system, acl, { RAGGARD_PRIVATE_DIR: dir }, timeout);
  } else if (mode & 0o077) throw Error("Unsafe temporary directory.");
}

const inspectAcl = `
$ErrorActionPreference = 'Stop'
$user = [Security.Principal.WindowsIdentity]::GetCurrent().User
foreach ($path in $env:RAGGARD_CHECK_FILES.Split([char]10)) {
  if ([IO.DriveInfo]::new([IO.Path]::GetPathRoot($path)).DriveType -ne 'Fixed') { exit 1 }
  $attributes = [IO.File]::GetAttributes($path)
  if ($attributes -band [IO.FileAttributes]::ReparsePoint) { exit 1 }
  $directory = $attributes -band [IO.FileAttributes]::Directory
  $item = if ($directory) { [IO.DirectoryInfo]::new($path) } else { [IO.FileInfo]::new($path) }
  $acl = $item.GetAccessControl()
  $rules = $acl.GetAccessRules($true, $true, $user.GetType())
  if ($acl.GetOwner($user.GetType()) -ne $user -or $rules.Count -ne 1 -or
      $rules[0].IdentityReference -ne $user -or $rules[0].AccessControlType -ne 'Allow' -or
      $rules[0].FileSystemRights -ne 'FullControl' -or $rules[0].PropagationFlags -ne 'None') { exit 1 }
  if ($directory -and $rules[0].InheritanceFlags -ne 'ContainerInherit,ObjectInherit') { exit 1 }
}
`;

export function checkPrivate(
  paths,
  {
    win = windows,
    run = execFileSync,
    system = process.env.SystemRoot,
    timeout = 5000,
    uid = process.getuid,
    stat = lstatSync,
  } = {},
) {
  if (win) {
    powershell(
      run,
      system,
      inspectAcl,
      { RAGGARD_CHECK_FILES: paths.join("\n") },
      timeout,
    );
  } else
    for (const path of paths) {
      const info = stat(path);
      if (info.uid !== uid() || info.mode & 0o077)
        throw Error("Unsafe storage.");
    }
}
