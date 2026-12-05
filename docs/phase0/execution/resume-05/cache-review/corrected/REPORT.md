# CACHE-05 corrected-source review

Pre-Landing Review: No unresolved issues found in the repair. Status: DONE. Gate edits: none; read-only review. This supersedes the open CLI blocker in the initial review only; it does not turn the bounded experiment into production/security acceptance.

The early preliminary-boundary return at `qualify.py:269` now maps `behavior_mismatch` to exit 1 and `setup_failure` to exit 2. The owning test now runs actual main orchestration with injected child records and synthetic sockets, then independently checks persisted status, case outcome and exit for both cases. It adds no production seam and does not claim OS or cache evidence. The retained failing-before result was an assertion failure (`1 != 2`), not collection/setup failure.

The only other CLI change is capture-limit metadata. README now accurately distinguishes 131072 raw pipe bytes from the 393216-byte maximum for UTF-8 replacement text and names decoded output. The implementation of capture, the launcher, source verification and worker are unchanged. Reversing exactly the mapping and metadata changes reconstructs the prior CLI byte-for-byte (`a2a1489fe6bb9080ac2fa9b7318d1c9611729f49a8815e3a8aed8a2f0935f338`).

Actual independent verification, retained in `verification.json` and named stdout/stderr files:

- 18 tests pass normally; 18 pass under `-O`.
- The reviewer's original exit reproduction now passes with persisted `setup_failure` and exit 2. Its only adaptations direct owned output/scratch into this corrected review directory and retain the prior live observation as test data. Main and classifiers are real; source inventory, child capture, synthetic sockets and scratch allocation remain injected as in the original probe.
- Both unconditional-exit mutations are killed by the new orchestration assertions: returning 1 fails the setup-failure subcase; returning 2 fails the behavior-mismatch subcase. The initial test-audit survivor is now covered.
- All 36 artifact-manifest entries match; all 12 historical execution/receipt artifacts match their original expected hashes.
- Worker bytes are unchanged. All scoped source hashes were unchanged before and after review.
- AST/token audit of qualify.py, worker.py and test_qualification.py found zero code comments and zero docstrings. The prior no-comments conclusion remains clean.

Commands:

```sh
python3 -I -B /tmp/raggard-resume-05/cache-review/corrected/verify.py
```

The verification record retains exact subcommands, outputs, source and evidence hashes. CLI SHA-256: `4d0e2e841ee4a7081a359fcfb5b727810bbce541f9fb7aa00ace8abfd6954ab8`. Test SHA-256: `5631f1da7da9c2858e5d612cffd2395999d2f31ae41adcc9e59e246590c02200`. Worker SHA-256: `c8815894715421afe699976deccbd62227648af90d28f4fe94ea6836741021b0`. Artifact-manifest SHA-256: `0b49e677b8681d9b92d5356a7472db1863d92302637b0c784e8781b08cdffac4`.

Review scope is the complete changed CLI/test/README diff and the owner handoff/red/green evidence, building on the previous full source review and fresh native adversarial reader. No new subagent ran because the parent reported no free slots. The original native adversarial pass independently confirmed the now-fixed issue; no corrected-source fresh-agent or outside-model review is claimed. No new live cache replay ran: worker, launcher, source checks and capture algorithm are unchanged, and the independently replayed 12-case experiment remains historical evidence tied to its original CLI hash. No relabeling of old evidence as a run of repaired code occurred.

Full hostile-code, syscall/cgroup containment, tenant/resource authorization, context isolation and all-consumer reachability remain unqualified. Product caching and recursion remain disabled. No source/main files were edited by this reviewer. Lead integration remains next.
