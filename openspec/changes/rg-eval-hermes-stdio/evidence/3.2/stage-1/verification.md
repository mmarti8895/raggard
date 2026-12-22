# Task 3.2 stage 1 | Endpoint isolation

21 December 2026 • RG-EVAL-HERMES-STDIO • FR-08/09, SCN-07 • **BLOCKED before bind on both hosts**. First unmet criterion is enforced separation of listener, client and unauthorized roles at guest 127.0.0.1 port 18181. Neither a disabled external adapter nor an unused port proves that separation. No synthetic listener was started. No inference, grants, profiles, Hermes launch, software acquisition or host policy change. The IDE's stage 2 selection was outside this authorization.

## Recovery and scope

At Git `6c31cae17cb10382e8db34757a5b66f2cb904322` the seven live planning files reproduced [the original review](../../../review.sha256) `46b0ae31bb5b988f83be4323dda23183f4776f879bfa29a433f2944471c1ac1b`. The original [partial manifest](../inputs.sha256) hashed to `c151def639c1c852664f18abceb7ae7c8b2ce2c01e7f6c5867df44b4cb0b8628`. All 51 raw inputs matched before and after amendment. Completed checkboxes were normalized only in memory. The prior [Windows](../../3.1/windows/verification.md) and [WSL](../../3.1/recheck/verification.md) P trials remain historical discovery proof.

Verified the [patch](../prerequisites/proposed.patch) SHA-256 `efac1d9eda40556a9d6ec065322455698569f5ac239827a159884467fc794f96`. Checked forward application and disposable reversal before editing. Applied once with `git -c core.autocrlf=false apply --whitespace=error` and that exact patch path. Only [design](../../../design.md) and the [existing capability delta](../../../specs/nexus-agent-eval/spec.md) changed. The [amended aggregate](../prerequisites/candidate.sha256) is `76a5681e67b1e0d0606697ad1f949c3c04aabd63c89ea0fe520e7b4ea29cb68a`. Both records stay in place. On resume compare the seven file set and hashes, including hidden metadata, by the [original algorithm](../../../todo.md). When the amended aggregate matches, skip application. Reverse only in a disposable tree with the same Git option, --no-index and --reverse. Require the original aggregate and all seven original hashes. Check the 51 historical inputs and [new partial manifest](inputs.sha256) separately. No open task was marked complete.

## Host evidence

| Observation | Windows Sandbox | WSL2 Ubuntu 24.04 |
|---|---|---|
| Execution boundary | Client 0.8.114.0, host build 26300, guest build 26100. One tracked Sandbox with logon via ExistingLogin. No System execution. | 6.6.87.2-microsoft-standard-WSL2 x86_64. Fresh user, mount, PID and network namespaces, private proc, PID 1, no inherited socket descriptors observed, all five capability masks zero and NoNewPrivs 1. |
| Isolation | Disconnected, clipboard, vGPU, audio and video input and printers disabled. Read-only input write rejected, ordinary host home absent, only the inventory command staged. Guest output treated as untrusted. No up non-loopback interfaces, default routes or non-loopback routes. | Only lo visible. All-table IPv4 and IPv6 route checks returned empty arrays. No TCP entries. Loopback never brought up. No application, agent or catalog staged. The inventory namespaces were not a full chroot or a qualified T environment. |
| Enforcement | BFE and Windows Firewall running, fwpuclnt present. One enabled local account, operating as administrator. 405 active-store port filters, zero exact 18181 entries and zero rules named for Raggard, Hermes or llama. No attested role policy or isolated role identities. | Read-only Landlock version query returned ABI 3. No nft, iptables, ip6tables or bpftool on system PATH. Unprivileged BPF setting 2. Seccomp API 6 supports a blanket socket denial in the child control only. |
| Compute | Ryzen 9 5900X, AMD64, 24 logical CPUs. Guest limit 16,384 MiB, reported 16,776,132 KiB total, 14,786,840 KiB available. Guest C volume reported 79,250 MiB free. | 24 CPUs in affinity mask, AVX, AVX2, FMA and F16C reported. 16,332,960 KiB total, 15,671,840 KiB available. |
| Result | **BLOCKED**. Port unoccupied. No bind attempted. | **BLOCKED**. No bind attempted. |

[Windows observations](windows.jsonl) contain two one-line reports with LF. With a CRLF terminator per record the original ASCII reports reproduce SHA-256 `505082ab8a4e4fdd1363d2edd65009d9e29f2f947279eaf16722b044ce05cf28` and `9cb361a2377f83a392220e546aa96c10d63ad91fc37011413432eacb4ccd8683`. The shell entry is the guest PowerShell executable digest. Disabled guest sharing settings were inspected in the launch configuration. No clipboard content was read. A first command before interactive logon failed with 0x80070520. Connecting the same tracked disconnected guest allowed the inventory to complete. The active-store count is a diagnostic, not a complete WFP filter audit.

### Limits of the controls and exact next decisions

- Windows requires approval to establish and test a guest-only policy with protected, distinct client and server identities. Review [Windows Filtering Platform ALE](https://learn.microsoft.com/en-us/windows/win32/fwp/ale-layers) and [filter conditions](https://learn.microsoft.com/en-us/windows/win32/fwp/filtering-conditions-available-at-each-filtering-layer). Require effective controls on the server's bind and listen, client connect and server accept, blocking unrelated processes, aliases, alternate ports, IPv6 and external paths. Preserve the client's ephemeral source port and required internal event-loop wakeups. A shared elevated process or executable name cannot establish role separation. Prove reviewable policy installation and denial before attempting a listener. Ensure process shutdown precedes filter removal, including loss of the policy owner. No host firewall changes.
- Linux requires a separately approved WSL environment with [Landlock TCP bind and connect rights](https://docs.kernel.org/userspace-api/landlock.html) from ABI 4 or an equivalent reviewed policy. Combine port enforcement with private loopback, exact address controls, independent role restrictions and capability drop. [Classic seccomp](https://docs.kernel.org/userspace-api/seccomp_filter.html) cannot inspect a pointer to a socket address. Do not substitute a port check in the client. A kernel or host feature upgrade requires a separate decision. No host changes requested for this checkpoint.
- Request only the missing role-control prerequisites first. Keep all [T preconditions](../prerequisites/README.md), P exclusions, isolated filesystem staging, budgets and negative controls. Require independent review and renewed authority before resuming guest trials. No approval for model provisioning follows from a partial manifest.

### Model-free reproduction under renewed authorization

1. Use `wsb.exe --version` and `wsb.exe list --raw`. Require a unique owned ID. Pass [Windows Sandbox XML](https://learn.microsoft.com/en-us/windows/security/application-security/application-isolation/windows-sandbox/windows-sandbox-configure-using-wsb-file) via `wsb.exe start --id <owned-id> --config <xml> --raw`. Use the disabled settings above and two fresh mappings, reviewed read-only inventory input and empty output. Connect the owned ID only. Use `wsb.exe exec --run-as ExistingLogin` for the extra guest checks. Verify identity, access boundaries, Get-NetRoute, Get-NetIPInterface, Get-LocalUser, Get-Service BFE and MpsSvc, Get-NetFirewallPortFilter and Get-NetFirewallRule with ActiveStore, and IPGlobalProperties.GetActiveTcpListeners. Check enforcement independently of rule counts. Stop before binding if unproven. Stop only the owned ID and inspect the final list. The trial ended with zero guests and the exact temporary staging root absent. No unrelated process was stopped.
2. From WSL run the following prefix with `/usr/bin/python3 -I -S -B -` and the trusted read-only checks described below. The outer working directory was / for inventory. Repeat in a fresh namespace per control.

~~~sh
/usr/bin/env -i PATH=/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin \
  /usr/bin/timeout 15 /usr/bin/unshare --user --map-root-user --mount --net \
  --pid --fork --kill-child --mount-proc --propagation private \
  /usr/bin/setpriv --no-new-privs --bounding-set=-all --inh-caps=-all \
  --ambient-caps=-all --securebits=+noroot,+noroot_locked
~~~

3. Check /proc/self/status, PID, namespace identity, /proc/net/dev, /proc/net/tcp and tcp6. Read CPU and memory from proc. On x86_64 query landlock_create_ruleset with NULL, size 0 and LANDLOCK_CREATE_RULESET_VERSION. Verify `ip -4 -j route show table all` and its -6 counterpart. A first check expected a header in the empty proc IPv4 route file and failed before the test. The two explicit route queries removed that ambiguity.
4. **Behavioral red and green.** In the isolated namespace with capabilities dropped, fork one disposable child and require socket creation to fail with EPERM. Without the filter the child reported `AF_INET expected EPERM, socket creation succeeded`, closed the unbound descriptor and exited 9. In a fresh namespace repeat with libseccomp.so.2 loaded before fork, default allow and EPERM for socket, connect, bind, listen, sendmmsg and sendto. AF_INET, AF_INET6 and AF_UNIX stream socket creation each returned EPERM. Child reaped, exit 0. Both TCP tables stayed empty. Inventory and probe namespace processes exited. No persistent namespace was created. This stricter, synthetic denial control is independent of the existing P event-loop filter. It establishes neither client-only reachability nor real MCP or Git child enforcement.
5. **Unrun on both hosts.** Positive client traffic, substitution and wrong-destination trials, proxy and redirect handling, attempted unauthorized access to a listener, actual MCP child checks, listener ownership, interruption and closure. No service or grant existed to exercise these cases. General guest cleanup passed separately. No live model or turn evidence.

## Offline staging and regressions

The [artifact inventory](../prerequisites/artifacts.md) remains conditional. No model files were opened. Sizes and hashes of the Linux b13368 archive, libgomp1 and gcc-14-base matched the existing runtime manifest again. No extraction or installation. The guest inventory exposed only one read-only command file. There was no guest Git or Node on PATH. The WSL restricted system PATH resolved Git 2.43.0 and no Node. Requalify the historical S1 portable versions and psutil wheel before staging. No Windows inference archive, replacement model, signature chain or guest loader closure was verified. The projected 9 GiB KV plus about 2.33 GiB model excludes application, OS and scratch allocations. Measured free memory does not establish capacity or a deadline pass.

| File identity | SHA-256 |
|---|---|
| Windows host Node 24.14.0 | 63c259c81e5d472b5f11c8d506070130cb04a1ecf84b80377a34ed6ec9048088 |
| Windows host Git 2.53.0.windows.1 launcher | da240fe9bc24895b3e04150a4990b8a6ff329ecabcd8f19684c2cc310da5ef3f |
| Bundled Windows Python executable, file version 3.14.9 | 8d863639d09becc920eba1ab96b33bff2c97d92a12ad9a8a505f8ccb2a97c67b |
| WSL Python 3.12.3 | 665275d9e92ca17f6d04903b20c235ff1071d121c0a920ce1e08b6f234c7091a |
| WSL system Git | 2aec6b5c6b431d8d8dee3ef02158dc01547392f57c6255a27c6d77ecacd2308a |
| WSL unshare | b1c4c685b5b3967076692dc0525894bf975b2b743284374ab591fd326f373043 |
| WSL setpriv | df1abac5f27232153047484a2cf4394aed047a6ca6be55a7654cc0311bae6265 |

Bundled metadata names identify hermes-agent 1.0.6, mcp 2.3.0 and psutil 7.2.2. No client execution to recheck CLI 1.0.8. Measured Windows executable hashes are host candidates only.

All of the following returned 0. No application or executable test code changed. Temporary diagnostic commands ran only for this checkpoint.

- From the root with the Windows venv and an isolated coverage file, `python -I -B -m coverage run --branch -m unittest discover -s nexus/tests -p test_hermes_discovery.py` passed 13 cases. `python -I -B -m coverage report --include="*hermes_discovery.py" --fail-under=100` measured 182 statements, 52 branches, zero missed in two modules. Removed the coverage file. WSL ran the same discovery pattern without coverage using the namespace prefix with -I -S -B and passed 13.
- `python -I -B -S -m unittest discover -s evaluation/dependencies/cache_exclusion` passed 6. Ruff check, format check and mypy passed for the six [U files](../verification.md). `node --test nexus/tests/mcp.test.mjs nexus/tests/evidence-journey.test.mjs` passed 19, skipped 0. `npm.cmd --offline --prefix nexus run lint` passed.
- `python -B -X utf8 -m unittest scripts.test_tracks scripts.test_sandbox` passed 16. `python -I -B scripts/sandbox.py` passed 178 requirements and 67 tasks. Offline OpenSpec 2.4.1 with telemetry off validated the amended change and all 29 items strictly.
- Native reviewers independently reviewed both digests, the missing enforcement prerequisites and eligible suites. Regression review excluded host-listening Node suites and temporary catalog fixtures. No broad R, browser, live SDK, P, T or Task 3.3 run. Independent review did not rerun a guest. No production qualification.

See the [decision record](decisions.tsv). Only the role isolation prerequisites are eligible for further review. Inference remains blocked. Verify the partial manifest by comparing the operator-confirmed SHA-256 of its raw bytes, then each listed repository-relative file before Git conversion.
