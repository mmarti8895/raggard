# CACHE-05 native adversarial review

Task: read-only independent review of RG-P0-DEPS-CACHE-05. No production/source file changed. Report files are confined to this review directory.

Scope: fixed harmless print pickle through real Cache/FanoutCache inline/file cases; restricted serializer controls; observed private namespace/filesystem/loopback controls; bounded capture; truthful classification; source/evidence binding. Read all 299 lines of qualify.py and all 182 lines of worker.py, README.md, task.json and REPORT.md. Parsed source-manifest.json and run-03-approved/evidence.json and checked their relevant bindings. Fixtures/tests were deliberately reduced to the supplied summary: test_qualification.py has 17 classifier and bounded-capture tests. Test implementations were not reviewed and no tests or candidate/payload execution were performed by this reviewer. No external model, nested agent, network request or real-data probe was used. This is a native review; no cross-model independence is claimed. No other specialist findings were supplied during analysis.

## Finding CACHE05-ADV-01

Severity: Critical. Blocks: yes. Disposition: FIXABLE. Confidence: 99%. Severity follows the supplied repository gstack rule for concrete CLI defects; it is not a claim of a critical production vulnerability.

**The preliminary boundary setup-failure path returns the behavioral-mismatch exit code.**

Location: `/tmp/raggard-resume-05/cache/evaluation/dependencies/cache_containment/qualify.py:267`.

Verbatim code, lines 264–267:

```python
                    if case["outcome"] != "observed":
                        report["status"] = case["outcome"]
                        persist()
                        return 1
```

The directly reachable classifier branch, lines 68–69, is:

```python
    if effect.get("network_error") != {"type": "ConnectionRefusedError", "errno": 111}:
        return "setup_failure" if effect.get("network_error") else "behavior_mismatch"
```

Trigger and mechanism: the preliminary boundary worker completes its permitted controls but reports a nonempty network error other than the exact expected refusal, such as a transient TimeoutError with errno None. worker.py:37–41 catches and records an OSError from the negative connection probe; it does not abort the worker merely because that negative probe returned a different error. The parent accepts the otherwise successful worker envelope at qualify.py:255, calls classify_boundary at line 262, obtains `setup_failure`, persists that status, then returns 1 unconditionally. This is a static control-flow demonstration; the retained successful run did not encounter it.

Contract evidence: README.md:18 states, “Exit 1 means a behavioral mismatch. Exit 2 means setup failed.” task.json:35 requires setup failures to be retained separately from behavioral outcomes. The normal final mapping at qualify.py:291 correctly returns 2 for `setup_failure`; this early exit bypasses it. Automation receives a behavioral-mismatch exit while evidence.json says setup failure. This does not produce false successful qualification, but misreports setup/environment failures.

Fix: use the same status-to-exit mapping on this early branch or common finalization. Add an orchestration/CLI regression with a synthetic otherwise-valid worker record containing an unexpected nonempty network error; require evidence status `setup_failure` and exit 2. Retain a behavioral mismatch case requiring exit 1. Classifier-only checks cannot detect the wrong return code in main().

Parent corroboration received after static analysis: the lead reports independently reproducing this mismatch using main() child-result injection, with a failing `1 != 2` assertion in `/tmp/raggard-resume-05/cache-review/test_cli_exit_contract.py` and receipt `exit-contract-result.json`. Those artifacts were not reread by this reviewer; the finding above stands on the frozen source trace.

## Actual verification and limitations

Read-only system-Python JSON/hash/AST checks parsed evaluation modules without importing or executing them:

- qualify.py SHA-256 `a2a1489fe6bb9080ac2fa9b7318d1c9611729f49a8815e3a8aed8a2f0935f338` and worker.py SHA-256 `c8815894715421afe699976deccbd62227648af90d28f4fe94ea6836741021b0` match the assigned frozen sources and run-03 evidence.
- Source-manifest SHA-256 `5ae1ce9ec612ff879f6acfd6a833054b98b293943be30c0fd159a44926fb2905` matches the constant and evidence. Counts: 7 DiskCache, 268 DSPy and 1 urllib3 source members (276 total). This was not a fresh candidate-environment inventory verification.
- All four retained raw-output files match their evidence hashes. Recorded results: two child exits 0, twelve observed cases, disabled global response caches, unchanged sentinel, Seccomp=0 and Seccomp_filters=0 for both children.
- No additional evidence-backed defect was found in the fixed canary, retained source/output binding, or stated capture/control scope. Production/auth/tenant acceptance, general hostile-code containment, full cache reachability, syscall policy, cgroups, runtime asset closure and race/exhaustion testing remain explicit non-goals, not findings.

Recommendation: fix the preliminary-boundary exit mapping and add an orchestration regression before completing this review gate because it contradicts the documented setup-failure CLI contract.
