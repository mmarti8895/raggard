# RG-P0-OAUTH-04-MEMORY verification

Implemented `protect_process() -> dict[str, int | bool]` in the assigned temporary
directory only. The implementation uses Python's standard library and libc;
no dependency was introduced and no install ran. Parent task integration and
independent review remain the lead's responsibility.

The entry point reads the current resume device, then permanently lowers the
process's core limits, disables dumpability, locks current/future memory, and
checks effective kernel lock accounting. Unsupported platforms, unavailable
controls, invalid metadata, and all ordinary exceptions return one fixed
`RuntimeError("Credential memory protection unavailable.")` with exception
chaining suppressed. No credential, path, errno, or underlying exception is
returned. The function does not log or persist anything.

## Tests and observed results

The initial implementation was an explicit unprotected `return {}` placeholder.
The seven tests failed with 14 assertion failures before protection was added;
the first real-kernel assertion observed core limits `[0, -1]` instead of `[0, 0]`.
After implementation, all seven tests passed. The existing positive test was then
strengthened to check both pre-existing and future anonymous allocations in
`/proc/self/smaps`, and all seven tests passed again. See `red-tests.txt` and
`green-tests.txt`; the logs record actual exit statuses.

Each test launches a fresh isolated-mode Python subprocess. Only children receive
irreversible core-limit and locking changes. The positive case uses real kernel
calls; the zero-memlock case uses a real `(0, 0)` resource limit. Metadata and
dumpability failures are injected within separate children; the assertions
observe fixed denial and whether the next credential step was reached.

The separate credential-free probe recorded:

- Effective core limits: `[0, 0]`; effective dumpability: `0`.
- Initial locked memory: `47388 KiB`.
- Existing allocation's containing VMA locked total: `2048 KiB`.
- Future allocation's containing VMA locked total: `3072 KiB`.
- Allocating another 1 MiB increased total locked memory by `1024 KiB`.
- Current resume device: `0:0`; memory-lock allowance: `2004369408` bytes.
- Zero allowance: fixed safe error; credential step not reached.

The VMA totals can exceed the 1 MiB allocation because Linux may merge adjacent
compatible anonymous mappings. They are kernel accounting, not allocation-size
claims. Probe results and timestamp are in `kernel-observations.json`.

## Integration and threat boundaries

Call the guard inside the final credential-handling process before any credential
is received or created. Terminate that child on failure. Do not fork/exec after
the guard; do not unlock memory or change process identity. Loading later Python
modules or allocating memory remains subject to the lock limit and may fail;
that is an availability failure, not permission to bypass locking. The lead must
test the complete client startup/import path in its actual child.

Memory locking prevents normal swapping of locked process pages. It does not
encrypt memory or guarantee Python erasure. Zero core limits plus non-dumpability
address ordinary process core/crash dumps; privileged host access, whole-system
kernel/firmware dumps, and physical attacks remain outside this bounded control.
The guard makes no file writes and does not qualify the client's separate
encrypted storage, browser, network, or audit behavior.

`/sys/power/resume == 0:0` means no resume device is configured at the instant of
the check. It is not a permanent hibernation prohibition. A privileged service,
operator, or firmware may later configure or trigger hibernation, whose RAM
snapshot bypasses memory locks. Future power/host configuration changes remain
out of scope, and the host's separately verified encrypted storage/swap evidence
must accompany any broader at-rest claim. No host-wide setting was changed.

## Primary references

- [Linux mlock manual](https://man7.org/linux/man-pages/man2/mlock.2.html):
  current/future locking, lock accounting, limit behavior, and fork/exec and
  hibernation limitations.
- [Linux PR_SET_DUMPABLE manual](https://man7.org/linux/man-pages/man2/PR_SET_DUMPABLE.2const.html):
  process dumpability and changes that can reset its state.
- [Kernel swap suspend documentation](https://docs.kernel.org/power/swsusp.html):
  resume device configuration and suspend-to-disk operation.

No real credentials were obtained or used. No network request was performed by
the implementation, tests, or probe. Primary documentation was read separately
through the web research tool.
