# PostgreSQL startup diagnosis and correction

The bounded startup correction and candidate live checks passed. OpenSpec rg-p0-deps remains4/17. This unit does not complete task3.3 or accept a dependency.

## Observed diagnosis

The prior live run produced two stalled-child setup failures at the original3-second deadline. [The diagnostic measurements](measurements.json) separate observed stages from hypotheses. Verification alone completed in2.326 seconds in the sandbox and2.023 seconds in the permitted host context. The pre-change activation probe completed in2.941 seconds, with verification ending at2.563633 seconds and identity ending at2.893009 seconds. It stopped before sockets. Repeated ancestor checks occupied0.587 inclusive seconds across4581 calls in that run. Inclusive times overlap and instrumentation overhead is unmeasured. These observations identify repeated verification work and limited startup margin, not a proven exact cause of each previous timeout.

The post-change activation probe completed in2.468 seconds under the same3-second supervisor. This is one instrumented local observation. Host load and wrapper coverage differ, so no statistical speedup or reference benchmark claim follows.

## Implemented correction

qualify.py creates one private _ArtifactReader inside each candidate verification. It deduplicates only successful lexical ancestor-directory checks. It retains every leaf type, set-id, mode, size, hash, archive, alias, inventory, wheel and snapshot check. The reader is discarded after the call. Standalone helpers create fresh state. VerifiedProfile does not retain this state. The historical verifier and pins remain unchanged.

The [design](design.md) compares ancestor deduplication, scalar stat reuse and traversal fusion. Only ancestor deduplication was selected. Concurrent same-user mutation was already outside the approved snapshot guarantee. This change does not claim equivalent repeated race detection or a sandbox. No timeout, deadline start, security control, oracle or expected outcome was relaxed.

One native worker owned qualify.py and test_candidate.py. Lead owned integration and evidence. Native specialists independently reviewed the diagnostic, design and frozen implementation. One static-design follow-up hit a host usage limit and produced no design; operational reviewers completed the required independent work. No failed agent output is credited as approval.

## Tests and review

Five new safety-preservation tests passed before optimization. Two initial draft assertions demanded a particular error message despite correct rejection by another guard. The draft failures and corrected baseline are retained and are not claimed as source security bugs. The failing performance baseline is the prior actual live setup failure.

After implementation, six focused safety tests passed. The worker's full candidate suite passed37 tests, including original31 unchanged cases, cross-invocation mutation, failed-call recovery, above-root symlinks, distinct roots, unsafe names and warmed-reader leaf mutations.13 observation oracles passed. The full historical suite retains6 prerequisite errors among19 tests because its exact native inputs and installed metadata are absent. No historical integration pass is claimed.

Fresh independent security review found no issues. It independently ran all six added regressions and eight additional synthetic path/leaf rejection checks, with positive restoration. Source hashes matched before and after review. The reviewers used installed gstack checklist guidance without running a full gstack workflow or telemetry. [Commands and raw worker logs](optimization/commands.txt) are retained. Independent raw outputs exist in tool transcripts; they are not presented as filesystem log files.

## Live qualification

[The live receipt](live-verification.json) records exact clean launchers and normal granted execution permission. All13 cases matched expected classifications with the original resource limits. Nine are pass outcomes. Four are intended behavior_failure controls that reproduce dependency defects. This is successful qualification execution, not dependency acceptance.

The stalled-unclosed control accepted startup, recorded the synthetic main error and observed a live cancelled worker before its3-second supervisor terminated it. The managed control recorded explicit_close and error_propagated and exited normally in2.776 seconds. It no longer failed setup in this run. PostgreSQL and libpq both reported160016, libpq mapped only to the verified candidate path, and the database connection used the private Unix socket. TCP remained disabled.

SIGTERM and SIGINT were each sent after one completed prepared case. Their qualifiers returned143 and130, reported interrupted with the matching signal, and passed all owned-cleanup predicates. Both harnesses exited0. No forced kill or fallback cleanup was used. The owned PostgreSQL PID, pidfile and .s.PGSQL.55433 socket were absent. Two inert synthetic-peer .s.PGSQL.55434 filesystem entries remain in the live-run directories, with no matching live kernel sockets. Raw logs are retained under pg06-live-01, pg06-term-01 and pg06-int-01. Synthetic database directories remain only in their original temporary locations.

## Remaining acceptance

Task3.3 still includes historical provenance inputs, namespace/checkpoint closure, index and broader integration contracts. RLS, authorization, encryption, recovery, native advisories/licenses and replacement acceptance are not established here. Historical16.15 security disposition remains unresolved. Paid evaluation remains$0; no model prompts ran. These are local development results, not the approved reference benchmark.

The host loader, interpreter, standard library, native tools and host dependency closure remain trusted assumptions. No production gate, package version or artifact manifest changed. No push, merge, deployment or publication occurred.
