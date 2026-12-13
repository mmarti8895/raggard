# Verification optimization decision

The measured host activation diagnostic completed in2.941 seconds. Full verification ended at2.563633 seconds. The actual driver activation, pool import and client identity checks completed at2.893009 seconds. This leaves little margin in the unchanged3-second child deadline. Measurements include instrumentation overhead and host variability. They are not a reference benchmark or proof of the earlier exact cause.

## Alternatives

The lead compared scalar stat reuse, fused tree scans and invocation-local ancestor deduplication using the native explorer's static analysis. Native security review and the implementation worker independently recommended the latter. Repeated checked_member work occupied0.587 inclusive seconds across4581 calls in the activation probe. This is an optimization target, not a predicted saving.

Select one private reader created inside verify_candidate_artifacts. It owns only successfully checked lexical ancestor paths and is discarded when the invocation ends. Every distinct ancestor through the filesystem root is checked. Invalid names, symlink ancestors, leaf kind/mode/set-id, bounds/hashes, archive membership, directory inventories, aliases, wheels and snapshot comparisons remain enforced. No caller seeds state; no global, persisted or cross-invocation trust cache is introduced. VerifiedProfile does not carry this reader.

Keep standalone helper entry points independently safe with fresh ancestor state. Prefer shared guard logic over duplicated checks. Historical verify_inputs and its pins remain untouched. Do not combine tree-scan fusion or broader metadata reuse with this change.

This deduplicates temporal checks within one static snapshot. The approved contract already excludes concurrent same-user mutation. It does not promise equivalent mutation-race detection or expand this exclusion. Every subsequent invocation must detect prior mutation, including after a failed call.

## Verification

Preserve the recorded failing live baseline and original diagnostic sources. Add behavioral regressions for repeated invocation after ancestor/leaf mutation, above-root and unseen-sibling symlinks, distinct roots with the same relative names, unsafe member names and positive restoration. Retain existing31 candidate tests,13 oracles, full historical missing-input result and four-route native canary.

One native worker owns qualify.py and test_candidate.py. Lead integration is read-only during these edits. Freeze source and obtain independent review before repeating the same bounded diagnostic or live qualification. Do not raise3seconds, reset the deadline after startup, omit checks or relabel outcomes. If the new code still cannot meet the contract, preserve failure and pause.

The failed second static-design agent turn returned only a host usage-limit error. It supplies no approval. The independent security review and worker assessment remained operational; their concrete constraints support this bounded design.
