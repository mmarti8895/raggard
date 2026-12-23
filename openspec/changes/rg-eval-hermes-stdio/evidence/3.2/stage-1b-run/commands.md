# G1, W1 and L1 operation sheet

Planned operations only. Run only after independent review and coverage. Test commands run from the root with the approved Windows venv. Capture the start and end of each phase against a monotonic clock. One owned environment at a time. No model, agent, grant, endpoint operation or implicit retry.

## Windows preflight

Use wsb.exe 0.8.114.0. Check `list --raw` before starting. Generate a fresh GUID, two new temporary directories and only a 32-character random lowercase hexadecimal challenge in run.txt as ASCII without a newline. Pass `start --id GUID --config XML --raw` with the reviewed Sandbox settings disabled (network, clipboard, vGPU, audio/video input, printers), a 16384 MiB limit, read-only C:\RgIn and empty writable C:\RgOut. Verify the returned owned ID. Activate only that guest desktop via the Sandbox management client for ExistingLogin, as in [Stage 1](../stage-1/verification.md). No TCP client. Use `exec --id GUID --run-as ExistingLogin --raw --command` with absolute guest System32 WindowsPowerShell v1.0 powershell.exe, -NoLogo -NoProfile -NonInteractive -Command and the following fixed local inventory commands. Do not interpret output as commands.

~~~powershell
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$me=[Security.Principal.WindowsIdentity]::GetCurrent()
$admin=([Security.Principal.WindowsPrincipal]::new($me)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
$sha=(Get-FileHash -LiteralPath (Get-Process -Id $PID).Path).Hash
if ($me.Name -ne ($env:COMPUTERNAME+'\WDAGUtilityAccount') -or $me.IsSystem -or -not $admin -or $env:USERNAME -ne 'WDAGUtilityAccount' -or $sha -ne '95CE2ACBC6CD9D7F4A22759D39A8D40FC2A53CEEECF068EF856849F0D2076961') {throw 'identity'}
$run=[IO.File]::ReadAllText('C:\RgIn\run.txt')
$readOnly=$false
try { [IO.File]::WriteAllText('C:\RgIn\denied','test') } catch [UnauthorizedAccessException] { $readOnly=$true }
$priv=& C:\Windows\System32\whoami.exe /priv /fo csv
if ($LASTEXITCODE -ne 0) {throw 'privilege inventory'}
$primary=[int][bool]($priv -match 'SeAssignPrimaryTokenPrivilege')
$quota=[int][bool]($priv -match 'SeIncreaseQuotaPrivilege')
$ips=@(Get-NetIPInterface -ErrorAction Stop | Where-Object {$_.InterfaceAlias -notlike 'Loopback*' -and $_.ConnectionState -eq 'Connected'})
$routes=@(Get-NetRoute -ErrorAction Stop | Where-Object {$_.InterfaceAlias -notlike 'Loopback*'})
$ip=[Net.NetworkInformation.IPGlobalProperties]::GetIPGlobalProperties()
$used=@($ip.GetActiveTcpListeners()) + @($ip.GetActiveUdpListeners()) + @($ip.GetActiveTcpConnections().LocalEndPoint)
$state='C:\RgState.xml'
if (Test-Path -LiteralPath $state) {throw 'state already exists'}
& C:\Windows\System32\netsh.exe wfp show state file=C:\RgState.xml | Out-Null
if ($LASTEXITCODE -ne 0) {throw 'WFP state'}
[xml]$xml=Get-Content -LiteralPath $state -Raw
$pattern='^FWPM_LAYER_ALE_(RESOURCE_ASSIGNMENT|AUTH_LISTEN|AUTH_CONNECT|AUTH_RECV_ACCEPT)_V[46]$'
$layers=@($xml.SelectNodes('//layers/item/layerKey') | Where-Object { $_.InnerText -match $pattern } | Select-Object -ExpandProperty InnerText -Unique)
$filters=$xml.SelectNodes('//filters/item[layerKey]')
$hard=@($filters | Where-Object { $_.layerKey -match $pattern -and $_.action.type -eq 'FWP_ACTION_PERMIT' -and $_.SelectSingleNode('flags').InnerText -match 'CLEAR_ACTION_RIGHT' })
$redirect=@($filters | Where-Object {$_.layerKey -match '^FWPM_LAYER_ALE_(BIND|CONNECT)_REDIRECT_'})
$base=($layers.Count,$hard.Count,$redirect.Count,$primary,$quota) -join '/'
$report=[ordered]@{run=$run; digest=(Get-FileHash -LiteralPath 'C:\RgIn\run.txt').Hash.ToLowerInvariant(); shell=$sha; login=$me.Name.Split([char]92)[-1]; build=[string][Environment]::OSVersion.Version.Build; admin=$admin; readOnly=$readOnly; inputs=@(Get-ChildItem -Force C:\RgIn).Count; external=$ips.Count; routes=$routes.Count; occupied=(@($used | Where-Object {$_.Port -eq 18181}).Count + @(Get-NetTCPConnection -ErrorAction Stop | Where-Object {$_.LocalPort -eq 18181}).Count); home=(@(Get-ChildItem -Directory -Force C:\Users | Where-Object { $_.Name -notin 'All Users','Default','Default User','Public','WDAGUtilityAccount','desktop.ini' }).Count -ne 0); bfe=[string](Get-Service BFE).Status; firewall=[string](Get-Service MpsSvc).Status; wfp=((Test-Path C:\Windows\System32\fwpuclnt.dll) -and $filters.Count -gt 0); baseline=$base}
[IO.File]::Delete($state)
[IO.File]::WriteAllText('C:\RgOut\inventory.json',($report|ConvertTo-Json -Compress),[Text.Encoding]::ASCII)
~~~

The first four-layer inventory uses eight ALE layer names for IPv4 and IPv6. Baseline reports the number of relevant layers, potential hard permits, redirection filters and the presence of primary-token assignment and quota privileges. These are screening observations. Missing rights block the atomic CreateProcessAsUser route for unrelated primary tokens. Any unresolved filter or incomplete readback requires review. No privilege adjustment. Stop only the owned guest ID in finally and verify absence via list. Require 20 s startup, 10 s command, 5 s cleanup. After disposal match the original directory identities and reject reparse points before inspection or cleanup. Then validate only one bounded regular report against the independent run ID, digest and controls. Delete only owned, known staging files and empty directories. No guest output may trigger role creation or policy changes. Any mutation path requires separate helper tests and review within W1.

## Linux

Use the following argv. OUTER and INNER are individual arguments. Supply the exact reviewed linux_isolation.py followed by the short inventory call on standard input. Require verified tool identities, disposable mounts and no socket or filter calls. File bind mounts expose only the indicated existing runtime paths as read-only. No host namespace mount changes. Only trusted bootstrap and inventory code runs. No untrusted process can be released with this check.

~~~text
wsl.exe --distribution Ubuntu-24.04 --cd / --exec /usr/bin/env -i PATH=/usr/bin:/usr/sbin /usr/bin/timeout -k 1s 15s /bin/bash -euo pipefail -c OUTER l1 INNER
~~~

~~~bash
set -euo pipefail
test "$(sha256sum /usr/bin/python3.12 | cut -d' ' -f1)" = 665275d9e92ca17f6d04903b20c235ff1071d121c0a920ce1e08b6f234c7091a
test "$(sha256sum /usr/bin/unshare | cut -d' ' -f1)" = b1c4c685b5b3967076692dc0525894bf975b2b743284374ab591fd326f373043
test "$(sha256sum /usr/bin/setpriv | cut -d' ' -f1)" = df1abac5f27232153047484a2cf4394aed047a6ca6be55a7654cc0311bae6265
cg=$(sed -n 's/^0:://p' /proc/self/cgroup)
if [[ "$cg" == /* && "$cg" != *..* && -f "/sys/fs/cgroup$cg/cgroup.procs" ]]; then
  printf 'own v2 visible, cgroup.procs writable='
  if test -w "/sys/fs/cgroup$cg/cgroup.procs"; then echo yes; else echo no; fi
else echo 'own v2 visibility unknown'; fi
if grep -qw errno /proc/sys/kernel/seccomp/actions_avail; then echo 'seccomp errno available'; else echo 'seccomp errno unknown'; fi
rc=0
unshare --user --map-root-user --mount --net --pid --fork --kill-child --mount-proc --propagation private /bin/bash -eu -c "$1" l1 "$(readlink /proc/self/ns/user)" "$(readlink /proc/self/ns/mnt)" "$(readlink /proc/self/ns/pid)" "$(readlink /proc/self/ns/net)" 2>&1 | cat || rc=$?
test -z "$(jobs -p)"
held=$(find /proc/$$/fd -lname '*:\[*\]' ! -lname 'pipe:*' ! -lname 'socket:*' -print -quit)
test -z "$held"
printf 'unshare reaped, no namespace fd in parent\n'
exit "$rc"
~~~

~~~bash
set -eu
test "$$" = 1
cd /
lsm=unknown
if test -r /sys/kernel/security/lsm; then lsm=$(cat /sys/kernel/security/lsm) || lsm=unknown; fi
tools=
for n in nft iptables ip6tables bpftool; do
  if type -P "$n" >/dev/null; then tools+=1; else tools+=0; fi
done
mount -ni -t tmpfs -o size=4m,nosuid,nodev tmpfs /tmp
mkdir -p /tmp/{proc,usr/bin,usr/lib/python3.12,lib/x86_64-linux-gnu,lib64}
mount -ni -t proc -o ro,nosuid,nodev,noexec proc /tmp/proc
for f in /usr/bin/python3.12 /usr/bin/setpriv /lib64/ld-linux-x86-64.so.2; do touch "/tmp$f"; done
for f in /usr/bin/python3.12 /usr/bin/setpriv /lib64/ld-linux-x86-64.so.2 /usr/lib/python3.12 /lib/x86_64-linux-gnu; do
  mount -ni -o bind,ro,nosuid,nodev "$f" "/tmp$f"
done
exec chroot /tmp /usr/bin/setpriv --no-new-privs --bounding-set=-all --inh-caps=-all --ambient-caps=-all --securebits=+noroot,+noroot_locked /usr/bin/python3.12 -I -S -B - "$lsm" "$tools" "$@"
~~~

~~~python

import json,sys
os.closerange(3,1<<20)
os.close(0)
print(json.dumps(inventory(*sys.argv[1:])))
~~~
