# Proposed W1 pre-export checks

**Review only.** Keep the existing authorization wire format, all twelve checks and all downstream denials. Do not alter the reviewed inputs in place. Bind any new collector to its reviewed digest and the fresh run. A historical pass cannot prove which collector ran. The controller must verify the pinned command and collector before dispatch and enforce fresh directory, marker and disposal checks separately. The report format alone cannot establish freshness or producer identity.

The current [host validator](../../../../../../nexus/tests/w1_control_report.py) also accepts structurally valid failure records. Require `stage == "ok"` before projecting the exact baseline. Keep partial evidence for diagnosis only.

**Replay boundary.** Two byte-identical reports are indistinguishable to the parser, even in a new folder. Require exclusive protected writer ownership and independent evidence tying the exact output to the current trusted collector invocation. A readable challenge or timestamp alone cannot do that. Test by copying a prior success into fresh output. If trusted provenance cannot distinguish it, reject both as authority. The existing marker and post-disposal reader have no release authority. A new attestation channel or payload would need separate review.

## Two gaps to close before trusting a new candidate

1. The [original reader](../w1-controls/commands.md) selects directories only. The [diagnostic](../w1-measurement/commands.md) counts every non-excluded top-level entry. For the next test-only collector, inspect only the root and immediate metadata without following links. Preserve the exact exclusions. Require a complete, empty unexpected set. Fail closed on regular files, directories, flagged or reparse entries, unknown attributes, overflow, partial reads and enumeration failure. Never use zero bucket counts from an incomplete read as proof of absence.
2. The [original privilege lookup](../../../../../../nexus/tests/W1Controls.ps1) uses case-insensitive keys. The [measurement helper](../../../../../../nexus/tests/W1Measurement.ps1) rejects noncanonical spellings for the two required names. Use the existing bounded parsing rules and require exact names and a complete successful native read. Reject duplicates, malformed or ambiguous input and partial output. Continue requiring both assignment and quota. Impersonation does not contribute to acceptance.

## Required synthetic cases

Use the same positive fixture for all unaffected controls. Change one input at a time. Exercise the guest decision and the independent host validation. No native export or OS inventory. An injected counter records calls to a fake exporter.

| Input | Expected disposition | Fake export calls |
| --- | --- | ---: |
| Exact rights, complete empty enumeration and ten other passes | Eligible for simulated policy inspection only | 1 |
| Missing assignment, quota present, two ordinary entries | Record both failures independently | 0 |
| Both rights but any one non-excluded file or directory | Reject homes even with valid privileges | 0 |
| Link, unreadable entry, overflow, partial enumeration or unknown attributes | Block on unexpected or incomplete input | 0 |
| Either required privilege absent, with or without impersonation | Reject privileges even with empty homes | 0 |
| Noncanonical capitalization of either name, duplicate, malformed or detectably truncated rows | Reject ambiguous or incomplete privilege inspection | 0 |
| Any other failed control, invalid identity or mismatched challenge | Stop before export | 0 |
| Diagnostic frame, stale report, changed collector or inconsistent success fields | Reject as authority at the host boundary | No authorization |

Preserve bounded status codes and counts only. No names, paths, raw rows, XML, identifiers or exception messages in diagnostic output. Require failing tests for the differences first. Reuse the original tests unchanged, measure all changed helper code at 100%, and obtain independent review. A synthetic pass cannot qualify either host.

## Why this is the next scope

The measured guest would still fail after these checks. The changes protect a future candidate against false acceptance. If the checks require a new report schema, changes to approved code or a new trust boundary, stop and present the smallest reviewable delta before proceeding.
