# Clean-loader revision and live qualification

Status is partial and blocked. The owner-approved clean-loader correction is implemented and passes independent boundary review. Live qualification recorded13 case results but returned setup_failure because both stalled children timed out without events. OpenSpec rg-p0-deps remains4/17. No whole-task or dependency acceptance is claimed.

## Implemented behavior

The supported candidate launches the pinned host Python with -I -B -S in a clean environment. It verifies every candidate input before native loading, package activation or evidence-directory creation. Frozen VerifiedProfile records carry the checked inputs. They express internal state, not an unforgeable security capability or a sandbox.

The same process loads the exact libpq path with default RTLD_LOCAL, retains its handle and temporarily supplies the verified directory for unmodified psycopg discovery. The discovery environment is restored. Candidate Python children and the interruption runner launch clean and repeat verification. Native commands and cleanup receive separately constructed environments after verification. Historical pins, verify_inputs and all13 expected observations remain unchanged.

The [design](design.md) compares this approach with re-execution. The artifact manifest is unchanged. The execution contract is amended in PGDG16-ALIAS-CONTRACT.md. The lead owned contract/evidence integration. One native worker owned qualify.py, test_candidate.py, test_interruption.py and README.md. Native specialists supplied independent design, lifecycle and security review.

## Actual verification

[Boundary commands](boundary/commands.txt) used an explicitly empty environment with PATH=/usr/bin:/bin and LANG=C.UTF-8. The expanded failing-before run had19 tests and10 failures. The worker's final suite passed31 tests in70.382 seconds. Thirteen observation oracles passed. Independent security review reran31 candidate tests in74.734 seconds and13 oracles in0.039 seconds, all passing. These are separate observed runs.

The exact-library probe observed libpq160016, Python psycopg, the expected absolute mapping, SONAME handle reuse and restored loader environment. The synthetic native marker executed under its explicit positive control. Four entry routes through an unchanged runner copy in a copied repository rejected the added soname without executing the marker or creating evidence. Removing the extra library restored successful preflight. Retained candidate artifacts were not mutated. This is a corrected-boundary test, not an executed exploit of the previous ELF startup weakness.

The full historical test suite ran19 cases with13 passes and6 prerequisite errors. Exact RESUME-02 native inputs and historical psycopg metadata are absent. Candidate tests do not replace those regressions. [Historical output](boundary/historical-full.log) preserves the errors.

## Live observations

[Run01](candidate-profile05-live-01/evidence.json) passed artifact and client identity checks and initialized the synthetic cluster. The workspace sandbox denied Unix socket binding with Operation not permitted. No behavioral cases ran. The command exited2. No owned process, pidfile or socket remained.

The same reviewed command used the normal require_escalated mechanism and a fresh evidence directory for [run02](candidate-profile05-live-02/evidence.json). Approval was granted. The server reported160016 over a private Unix socket, with TCP disabled. Eleven cases matched their expected outcomes. Eight were pass outcomes. Three deliberately reproduced dependency defects and were correctly classified behavior_failure.

Both stalled-unclosed and stalled-managed reached the unchanged3-second deadline with empty stdout/stderr and no recorded handshake or cancellation events. Their supervisors terminated them with SIGTERM after3.023 and3.022 seconds. Both are setup_failure, not observed dependency behavior. The suite exited2. Owned PostgreSQL shutdown succeeded and all three cleanup predicates passed.

Verification or import overhead is a plausible cause, not an observed phase attribution. Empty child logs do not establish where each child stopped. No limit, oracle or expected result was changed. No retry was used to obtain a green result. The [live receipt](live-verification.json) retains exact commands and contexts. Raw output files are copied alongside evidence; synthetic database data remains only in the original temporary directories.

SIGTERM and SIGINT regression commands were not started after this failure. The current user instruction requires pausing on errors or design issues. Their previous cleanup requirements remain pending.

## Remaining work and limits

Next, measure the stalled child's verified startup and activation stages under the existing limits. Determine whether checks can be optimized without omitting provenance or widening the3-second deadline. Any proposal to separate a bounded startup phase from the behavioral watchdog requires a concrete contract review. No such change is approved by this report.

Then rerun the failed cases and full affected suite, followed by both signal regressions. Restore exact historical inputs before crediting their six cases. Namespace, index, RLS, authorization, encryption, recovery, advisory/license closure and replacement acceptance remain separate RG-P0-DEPS work. Paid evaluation remains$0. These are local development measurements, not reference benchmarks.

The trusted host interpreter, standard library, launcher, native loader, tools and host library closure remain assumptions. Same-user concurrent mutation is excluded. No production baseline, security waiver or implementation gate was promoted. No push, merge, deployment or publication occurred.
