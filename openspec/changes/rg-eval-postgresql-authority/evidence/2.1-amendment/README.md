# Task 2.1 supervisor amendment for review

**Decision requested.** Approve [the patch](proposed.patch) for offline development only after security, database and resource-owner review. The first missing proof is an authenticated runner binding the confirmed local operator to one approved synthetic principal and tenant through independently protected inputs. No actual Q execution is authorized or ready. [Readiness](../2.1-supervisor/readiness.md) and [prior results](../2.1-supervisor/results.md) remain historical evidence.

| Option | Decision |
|---|---|
| Reuse a qualified local runner | Prefer this if one is identified. No approved binding was established in the reviewed inputs. The present lab account can change the retained files. |
| Single protected Windows initiator and disposable WSL supervisor | Recommend one standard-library Python entry point plus its tests. Reuse the policy, harness, packaged interpreters, existing WSL distro and private pipes. Independent observation and durable custody are necessary even if inspection terminates early. |
| Shared UID, writable script or in-memory lock only | Reject. Another caller could substitute the approval or retry after a crash. |
| New service, database, VM or general identity store | Exclude. None is needed to compare static inputs. The custody record belongs to the external lab operator. [ADR 0009](../../../../../docs/adr/0009-postgresql-only.md) still governs Raggard persistence. |

## Implementation and permission boundary

The five patch targets are design, tasks, the existing delta spec, verification and review. They add five scenarios within PA01, PA04 and PA07. Only Task 2.1 changes. The proposed new code paths are `nexus/tests/postgres_authority_supervisor.py` and `nexus/tests/test_postgres_authority_supervisor.py`. Keep [the harness](../../../../../nexus/tests/postgres_authority_lab.py), [authority](../../../../../nexus/postgres_authority.py), ordinary launcher refusal, CLI, HTTP, MCP, SDK, UI and workflows unchanged. No protected data transfer, source operation or A/L authority. There is no supervisor executable hash yet.

1. **Development.** Approve the exact patch and named files, synthetic tests, offline O and V, temporary test files and change-local evidence. Require complete line, branch and function coverage. No actual token use, privilege, live proof, staging, runtime activation or security decision follows from this approval.
2. **Custody.** Separately designate an independent issuer, exclusive Windows logon and distro owner, protected launch environment, mapping and current revocation source. Require out-of-band protected pins and fresh evidence of effective ACLs, all executable bytes and actual loaded closure. Reject an untrusted actor with equivalent access. [Microsoft documents root selection through WSL](https://learn.microsoft.com/en-us/windows/wsl/basic-commands). Linux ownership alone cannot exclude the Windows distro owner. Use [process-token access](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-openprocesstoken) and [token information](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-gettokeninformation) for the Windows binding. A relayed pipe alone cannot prove a SID. Prove relay exclusivity before transferring the one-use value. Its creation, restricted delivery and disposal require credential approval.
3. **Protected execution.** Request separately approved custodian creation of protected Windows code and permit paths outside the checkout and root-owned Linux code, slot and unique run tree beneath `/var/lib/raggard-q21`. Require the exact path map, generation, independently pinned code and observer, protected nonce commitment, role identities and a reviewed relocation pin. Never reuse the writable source as the protected copy. Restrict any privileged launch, private mount visibility, capability drop, process-local [filesystem](https://docs.kernel.org/userspace-api/landlock.html) and [system call](https://docs.kernel.org/userspace-api/seccomp_filter.html) controls to owned processes. A required missing control blocks execution. No global changes or automatic setup.
4. **Per run.** Operator and owners approve the exact sealed manifest, host dispositions, staging, deadlines, individual enforced resource allocations, [process identity checks](https://man7.org/linux/man-pages/man2/pidfd_open.2.html), interruption, disposal and retention. Separate permits for ordinary inspection and the held interruption control. Reconcile each before the next. No automatic retries. Prove [file and directory durability](https://man7.org/linux/man-pages/man2/fsync.2.html), witness the final receipt independently and leave unresolved custody blocked. A signed report, development digest or prior permit grants no new run.

The proposed ceilings are in Q1 of the patch. They carry forward the [prior sizing rationale](../2.1-supervisor/readiness.md#proposed-single-run-ceilings-for-owner-review) with explicit approval required for logical I/O accounting. Test aggregated bounds before dispatch and retain capacity for disposal. [Windows jobs](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects) do not establish Linux resource containment. Linux [resource limits](https://man7.org/linux/man-pages/man2/getrlimit.2.html) cannot directly enforce aggregate RSS using RLIMIT_RSS. [Cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) memory charges and I/O rates do not prove summed resident peaks or cumulative device bytes. Require enforceable conservative bounds and independent measurements on both sides. No assumption of cgroup delegation, no silent substitution. If these limits cannot be proved with existing tools, report the precise gap and stop before staging.

## Read-only observations on 2026-12-23

Checked system file metadata and raw SHA-256. Windows package and system launcher owners matched a protected OS owner class. The Store alias did not expose readable image bytes. The package installation path did. Pin and check the actual process image and dependencies again before any use. These are investigation results, never executable approvals.

| Windows identity | SHA-256 |
|---|---|
| System32/wsl.exe 10.0.26100.8737 | 51d92e6e565162f4a84f2c9b34cc320ae24f3d5a2c6141fac4b8d122b05146fc |
| PythonSoftwareFoundation.Python.3.12_3.12.2800.0_x64__qbz5n2kfra8p0/python.exe | 5365b422ee178f691988eb937b7abca5f48910b148f76fcce6dbaf5585c948d0 |
| Same package python312.dll | 9a0e3435aaa680d868150f87ab3e388ad2eebc22f87e036155c7b4eda8cd2120 |

Ubuntu 24.04.5 LTS, WSL 2 kernel 6.6.87.2-microsoft-standard-WSL2. The checked Linux tools and loader were root-owned. The lab user could not write /var/lib or the cgroup root. The proposed slot was absent. The cgroup v2 root exposed cpu, memory, pids and io among other controllers. Subtree control listed cpu, memory and pids. Python exposed pidfd_open. No delegation, active limits, OS policy, isolated roles or protected Windows launcher were established.

| Linux identity | SHA-256 |
|---|---|
| /usr/bin/python3.12 3.12.3-1ubuntu0.19 | 665275d9e92ca17f6d04903b20c235ff1071d121c0a920ce1e08b6f234c7091a |
| /usr/lib/x86_64-linux-gnu/ld-linux-x86-64.so.2, libc6 2.39-0ubuntu8.13 | bc3a160bc03c5b3d03f8eefada00cc99cb9dee5b0c1057565551b667e087df64 |
| /usr/bin/env for clean environment inspection | 886e5fa8be716b03eeda48856e0f04493f2969fc148fb7812594ffac647fa050 |
| /usr/bin/gpgv 2.4.4-2ubuntu17.6 for prior provenance | f14d026b9eae172c432e015bce227483293b4966f2f3fdcfa582f71d3dbb2ae8 |
| /usr/bin/dpkg-deb, inventory only | f0f00941a4e3701121e31aa2f7d185d6149da05466238e4bbcd819397c9c2084 |
| libcrypto.so.3 | 2785b623b3867b92d9c996b65b475a2e7ea048fd62155b80db5fbc1ead88b05e |
| libssl.so.3 | 4d1e02ad7927d724df5b3d59d6ec4f5a04e871fb74daf01c18d0714e2fafed2f |
| libxml2.so.2.9.14 | 209e941be9eb2eb9ab36caaa0b81d1c6b36c8f5d7268c24f19e81039137e6485 |

Repeat the [read-only comparison](../2.1-supervisor/results.md#reproduce-the-artifact-comparison) and use [the six package pins](../2.1/inventory.md). Matched 26 WSL renders, 12 in-memory overlays, 49 host files, 18 replacements and the retained 75,400,100-byte archive with all six package hashes. All four historical temporary roots were absent. Matched 1,945 native members with no extras or omissions, including link targets. The retained prefix and checked executables remained writable by the lab user. Eight exact Git blobs matched. Offline gpgv verified the expected historical signer, both signed indexes and three package records. No unpacking or candidate execution. These results establish availability, not a current issuer or a trusted staged copy.

## Dependency decisions

| Finding | Disposition and reachability |
|---|---|
| [Ubuntu CVE-2026-120666](https://ubuntu.com/security/CVE-2026-120666) | Noble still lists a fix in progress at 3.0.13-0ubuntu3.19~surge1. The inspected libssl3t64 is 3.0.13-0ubuntu3.18. [OpenSSL's advisory](https://openssl-library.org/news/secadv/20261201.txt) identifies an AES-SIV application call sequence involving late authenticated data and upstream 3.0.24. SHA-256 and static package inspection do not request that operation. The Ubuntu package remains open under repository policy. |
| [Ubuntu CVE-2026-137073](https://ubuntu.com/security/CVE-2026-137073) | Noble lists a deferred fix. The inspected libxml2 is 2.9.14+dfsg-1.3ubuntu3.10. The relevant behavior requires reuse of a closed XML reader through xmlReaderNewWalker. The proposed bounded binary and metadata comparison has no XML reader. Require independent non-applicability evidence on the complete preflight closure or signed remediation. [Debian's tracker](https://security-tracker.debian.org/tracker/CVE-2026-137073) notes upstream disagreement. The Ubuntu status still governs these inputs. |

An isolated system Python inspection with -I -S -B, hashlib, json, threading, dataclasses and typing showed libcrypto.so.3 in /proc/self/maps. The installed libssl3t64 file inventory includes it. No libssl, libxml2 or libpq appeared in that process. This is a partial import observation. No implemented supervisor exists whose complete lifetime maps can be certified. Include startup, OS adapters, observer and both hosts in the final review. Reject unexpected maps or transient loads.

**Keep Q blocked on the host OpenSSL disposition.** [Security remediation](../../../../../docs/phase0/SECURITY_REMEDIATION.md) requires accepted signed fixed bytes and isolated linkage, TLS and regression checks. No package substitution, advisory waiver or release clearance. The [clean-loader contract](../../../../../evaluation/dependencies/postgres_controls/PGDG16-ALIAS-CONTRACT.md) keeps candidate libraries inactive at preflight. Later fixture and reader execution separately require actual psycopg and libpq loads, transitive native closure, TLS and XML applicability, server checks and current dispositions. A socket-only design or static receipt cannot close those gates.
