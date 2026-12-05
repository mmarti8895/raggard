# CACHE-05 independent pre-landing review

PR type: mixed (Python evaluation command and documentation).

Pre-Landing Review: 1 issue (1 critical, 0 informational defects). Status: DONE_WITH_CONCERNS. The blocker remains open for the owning worker; this report does not certify repaired source.

**[CRITICAL] (confidence: 10/10, blocking: yes) `evaluation/dependencies/cache_containment/qualify.py:267`: preliminary boundary setup failures return the behavioral-mismatch exit code.** The exact source says `return 1` after lines 264–266 copy the case outcome into report status and persist it. `classify_boundary` lines 68–69 returns `setup_failure` for an unexpected nonempty network error such as `PermissionError`/errno 1. The worker catches that OSError into its boundary observation (worker.py:37–41), retains top-level `observed`, and therefore passes main's child-record guard. The early return emits exit 1 while evidence records `setup_failure`; README line 18 reserves exit 2 for setup failure. The final cache-phase return already maps setup failure to 2. This is a concrete CLI contract defect, not a demonstrated containment bypass. Practical impact is misclassification by CLI consumers.

Reproduction: `python3 -I -B /tmp/raggard-resume-05/cache-review/test_cli_exit_contract.py`. The review-only test injects the child record and synthetic socket behavior into real main orchestration. It fails in its own assertion (`1 != 2`) and retains the actual result in `exit-contract-result.json` and evidence path named there. It makes no namespace claim. The initial source is preserved in `frozen-source/`; use it if the owning worktree has since changed. Fix the early status-to-exit mapping and add the regression at main's boundary. Fresh native adversarial review independently found this same issue; deduplicated into one finding.

Gate edits: none: read-only review; lead/owner handles repairs. `precision-result.txt` retains the installed gstack precision gate's blocking verdict against the frozen source.

## Verified scope

Task RG-P0-DEPS-CACHE-05 contributes evaluation evidence to CORE-009, CORE-011, CORE-012 and HUB-024. Read AGENTS.md, qualification-grounding.md, selected design X and synthesis, scoped plan/task, all 481 non-test Python lines, all 150 test lines, README, artifact manifest and final retained live evidence. Selected scope was new untracked evaluation files, not unrelated branch changes. Scope Check: CLEAN for the explicitly bounded fixed experiment, with the CLI defect above. No requirement or production policy changed.

Loaded installed `/home/mars/tools/gstack/review/SKILL.md` and `/home/mars/tools/gstack/test-audit/SKILL.md`, shared preamble, checklist, plan-completion, review-army and adversarial sections. Helpers ran with `GSTACK_STATE_ROOT=/tmp/raggard-resume-05/cache-review/gstack-state`, `GSTACK_SESSION_KIND=spawned`, `GSTACK_ACTIVE_HOST=codex`; telemetry reported off, artifact sync off. No external model, package installation, upgrade, push, telemetry transmission or global settings change was performed. Native review only; CODEX_MODE under_codex means outside/cross-model coverage unavailable. Lease helper reported no workflow lease; no upgrade was attempted.

Dispatching 1 specialist: red-team. A fresh native Codex reader also performed the required adversarial lens, with no candidate/payload execution. Its report is `adversarial/REPORT.md`; tests were reviewed by that reader in supplied summary mode only. Core reviewer read the complete test file and performed behavioral/mutation audit. Full gstack specialist fan-out was adapted to the parent's explicit one-reader/four-slot budget; no separate testing/security/performance specialist coverage is claimed.

## Actual verification

- Frozen verifier: 17/17 pass under normal Python and 17/17 under `-O`. Retained commands, stdout/stderr hashes and outputs: `audit-results.json`, `unit-normal.*`, `unit-optimized.*`.
- Ten local mutation probes: nine killed by assertion failures. Removed positive controls, inverted canary expectation, ignored storage/tamper, ignored private namespace identity, allowed writable assets/root, ignored capabilities/rlimits and weakened capture ceiling all failed. Changing the uncovered preliminary exit to unconditional 2 survived; this mutation is wrong for behavior mismatches and demonstrates orchestration is absent from the original suite. Not a complete mutation score. All mutated source is under this report's `mutations/`; no candidate source changed.
- Actual CLI in default tool sandbox: exit 2, `PermissionError: [Errno 1] Operation not permitted` before any child/canary. Evidence: `/tmp/raggard-resume-05/cache-lab/review-01-sandbox/evidence.json`.
- Exact CLI under narrow approved outer escalation: exit 0. Strict child profile unchanged. Two child processes exited 0, both raw stdout/stderr hashes match, all 12 case outcomes observed. Evidence: `/tmp/raggard-resume-05/cache-lab/review-02-approved/evidence.json`. Private namespace, filesystem, network positive/denied observations and ten actual Cache/Fanout cases independently replayed. This does not turn observed unsafe bare/named fallback behavior into acceptance.
- All 28 artifact-manifest entries matched exact SHA-256 when checked. Both replay script hash sets matched frozen source. Details and raw-output hash checks are in `audit-results.json`.
- Review-only malformed UTF-8 probe: exactly 131072 raw pipe bytes decode to 393216 UTF-8 bytes after replacement, with capture_failure null. Evidence: `invalid-utf8-capture.json`. This remains finite and actual workers emit ASCII JSON. Advisory wording clarification: call the ceiling raw pipe bytes; persisted replacement text may expand. No generic binary recorder required by this fixed experiment.
- Real quiet-child timeout check completed in 30.050 seconds: `capture_failure=wall_timeout`, exit -9, no output. `timeout-capture.json` records the frozen capture function terminating an owned Python sleep; this is not hostile process creation.

Actual CLI command (distinct fresh output directories above):

```sh
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 timeout --kill-after=2s 75s \
  /usr/bin/python3 -I -B /tmp/raggard-resume-05/cache/evaluation/dependencies/cache_containment/qualify.py \
  --python /tmp/raggard-resume-02/candidate-venv/bin/python \
  --evidence-dir /tmp/raggard-resume-05/cache-lab/review-02-approved
```

Source SHA-256: qualify.py `a2a1489fe6bb9080ac2fa9b7318d1c9611729f49a8815e3a8aed8a2f0935f338`; worker.py `c8815894715421afe699976deccbd62227648af90d28f4fe94ea6836741021b0`; test_qualification.py `c18a5e91190390f3d36f074962e38eecad40f437cb71bc19241a0400ec8574d7`; manifest `5ae1ce9ec612ff879f6acfd6a833054b98b293943be30c0fd159a44926fb2905`. Full hashes and replay evidence hashes: `audit-results.json`.

## Limits and follow-up

No tenant/resource authorization, credential broker, prompt injection, context-memory isolation or audit-store implementation exists in this scoped addition; none is accepted by these probes. Cleared child environment, hidden home, synthetic sentinel and narrow cache values are concrete controls. External content is intentionally used as a fixed harmless pickle canary; no LLM prompt or arbitrary retrieved instruction execution is introduced. Product caching and recursion stay disabled.

Actual workers report Seccomp 0. There is no selected syscall filter, aggregate cgroup isolation, arbitrary hostile code, real-secret access, fork-bomb, path-race, malicious filename/key, allocation exhaustion, post-crash orphan-process or all-consumer reachability qualification. The process count is a real-UID-wide limit. Read-only input binds and mount namespace protect only the tested effects; source hashes bind specified sources, not complete runtime asset closure. Launcher failure is setup evidence. Retained synthetic scratch is explicit; cleanup after arbitrary crash was not tested or claimed. These explicit non-goals are not promoted into defects.

Recommended next task: owner repairs exit mapping and wording, retains failing-before proof, runs normal/optimized verifier, then requests changed-source review and exact hash reconciliation. Existing strict live replay remains valid for unchanged worker/launcher behavior; historical script hashes must retain their original meaning. No source files or requirements were changed by this reviewer.
