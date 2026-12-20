# Disposable worker qualification plan

RG-P0-DEPS 3.2, 20 December 2026. This is a candidate for independent review under [SECURITY.md](../../../../SECURITY.md). Worker execution remains closed. No cache, serialized-key experiment, recursion, model-generated code or live source access is part of this plan. Preserve the [prior rejection](../containment-scope-06/REPORT.md).

## Readiness on this machine

The Windows shell found no Get-VM command or vmms service. The Ubuntu 24.04 WSL2 guest reported kernel 6.6.87.2-microsoft-standard-WSL2 and cgroup controllers cpuset, cpu, io, memory, hugetlb, pids and rdma. Its default shell ran as UID 0. The KVM device was present and readable and writable by that user. No conclusion about unprivileged access or nested virtualization follows from this observation. Neither qemu-system-x86_64 nor its package was installed. No VM was started.

~~~powershell
Get-Command Get-VM, qemu-system-x86_64 -ErrorAction SilentlyContinue
Get-Service vmms -ErrorAction SilentlyContinue
wsl.exe -d Ubuntu-24.04 -- sh -c 'id -u; uname -r; test -r /dev/kvm && test -w /dev/kvm && echo rw; cat /sys/fs/cgroup/cgroup.controllers; command -v qemu-system-x86_64; dpkg-query -W qemu-system-x86; apt-cache show qemu-system-x86 | grep -E "^(Version:|Filename:|SHA256:)" | head -n 3'
~~~

| Candidate | Identity observed | Required before any boot |
| --- | --- | --- |
| QEMU/KVM on a dedicated Linux qualification machine | WSL local apt metadata lists qemu-system-x86 1:8.2.2+ds-0ubuntu1.20 amd64, SHA-256 `bb68e70dd706a929e517d6439a4b330728f4e48aec5a100a8d6fd8eebf102a9e` | Authenticate repository metadata and packages including firmware and all libraries. Review notices, exact runtime, host policy, unprivileged KVM and cgroup delegation. |
| Ubuntu Noble amd64 disposable guest | [20261215 sums](https://cloud-images.ubuntu.com/noble/20261215/SHA256SUMS), noble-server-cloudimg-amd64.img SHA-256 `8b30889c4dd7210ebb9a875fb57ea0a678064afcbeea2c73fc921352dacf8757` | See the preflight below for verification of the signature, image and [package manifest](https://cloud-images.ubuntu.com/noble/20261215/noble-server-cloudimg-amd64.manifest). The published manifest lists kernel 6.8.0-155.155, systemd 255.4-1ubuntu8.19, libseccomp2 2.5.5-1ubuntu3.1 and Python 3.12.3-1ubuntu0.18. |
| Guest controller and fixed synthetic worker | Neither has an accepted build | Pin reviewed binaries, dependencies, immutable boot configuration, syscall policy and broker schema. Record exact commands, hashes, independent review and the deployment-specific sandbox decision. |

These values are metadata only. A later build must receive a separate receipt. Do not repurpose the PostgreSQL lab or run as host root to satisfy this check.

## Proposed boundary

1. Start one fresh guest per synthetic run under a dedicated unprivileged host identity. Use one vCPU, 2 GiB guest RAM and an ephemeral 512 MiB overlay on a read-only base. Limit the hypervisor cgroup to one CPU, 3 GiB memory, zero swap and 64 tasks. Enforce a two-minute outer deadline including boot. No network adapter, host directory sharing, clipboard, passthrough, host management socket or cloud credentials.
2. Keep the trusted test controller in the guest separate from the worker. Worker UID/GID 65532 has no supplemental groups, Linux capabilities or privilege gain. It sees a read-only runtime, no host mounts and a private 16 MiB noexec, nodev, nosuid temporary directory. Preopen two local pipes to the synthetic broker. Give the worker only the read end for requests and the write end for bounded responses. Bound output separately. Remove inherited descriptors and environment. No network or direct file or database access.
3. Start with a fixed single-process probe. Require a reviewed default-deny syscall filter after initialization. Limit permitted operations to reading the request descriptor, writing the response descriptor, reading the monotonic clock and exiting. No new files, sockets, processes, execution, tracing or mounts. Reject admission on any missing control. The filter is specific to the probe. A real interpreter needs separate review and tests.
4. Enforce at most one second of CPU, 128 MiB memory, no swap, one task, five seconds elapsed, 16 KiB input and 32 KiB aggregate output. Apply the smaller of these values and the remaining parent limits. Give the worker one synthetic read request. Bind the grant to tenant, node version, run, resource, dispatch and expiry. Recheck access and budgets in the controller before dispatch and disclosure. Return only a bounded receipt to the host.

## Evidence needed before acceptance

Check independent observed counters against requested limits. A successful synthetic read must produce an exact citation and one debit. Require denial for wrong scope, stale grants, missing policy, exhausted parent budgets and malformed messages. Verify cancellation, deadline enforcement, output truncation with explicit failure and controller loss. Verify no subsequent read, leaked credential, duplicate billing or orphan. Keep per-case redacted receipts including the effective policy, cgroup counters, process exit and postflight evidence of VM termination and overlay disposal. Retain failed cases. Require a separate review of the real workload, isolation suite and release controls before any feature activation. The proposal alone cannot close 3.1 or 3.2.

## Additional preflight on 20 December 2026

The unprivileged Ubuntu WSL check ran as UID 65534. The user had no read/write access to /dev/kvm (root and kvm, mode 0660) or delegation at /sys/fs/cgroup. QEMU was absent. These observations concern this identity only. Provisioning a dedicated host identity, group membership or cgroup delegation would change host controls and requires an approved host setup. No VM or worker started.

The candidate guest bytes and package list matched the signed sums. The lead streamed each file from the [dated Ubuntu directory](https://cloud-images.ubuntu.com/noble/20261215/) with a 30-second socket timeout, a 1 GiB ceiling and a 120-second outer deadline. SHA256SUMS was verified first with `gpgv --keyring /usr/share/keyrings/ubuntu-cloudimage-keyring.gpg --status-fd 1 SHA256SUMS.gpg SHA256SUMS` in a private temporary directory. The installed Ubuntu cloud image keyring returned VALIDSIG for `D2EB44626FDDC30B513D5BB71A5D6C4C7DB87C81`. Neither the image nor a guest filesystem was installed, mounted or executed.

| Input | SHA-256 |
|---|---|
| SHA256SUMS | `12386ef8ffa28c53f47f380adb4d46b866101a02a84191fd2e827dfef4a5f216` |
| SHA256SUMS.gpg | `e7b1cd92dd24bda4359bae31494fc21a891997d6cbd7c35e40dd817b9a020488` |
| noble-server-cloudimg-amd64.manifest, 21,388 bytes | `0c8d4b4a51f73b0bf265d916cd2b425d22f16b72481632f400124c86dbd8d700` |
| noble-server-cloudimg-amd64.img, 607,831,552 bytes | `8b30889c4dd7210ebb9a875fb57ea0a678064afcbeea2c73fc921352dacf8757` |
