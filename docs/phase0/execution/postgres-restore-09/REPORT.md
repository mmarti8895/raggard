# Historical fixture restoration

RG-P0-PG-RESTORE-09 completes its bounded data-only scope. OpenSpec task 3.3 remains incomplete and overall progress remains 4/17.

The original internal documentation-link test failed against a reproduction of the old blanket parent-segment guard. The corrected combined inventory allows contained relative symlink targets and rejects escaping paths, cycles, unsupported types, unsafe modes, symlink ancestors and conflicting members. It verifies archive hashes before decoding and all member bindings before promotion.

Twenty synthetic behavioral tests pass in the worker and independent reviewer runs. The suite includes host dpkg-deb decoding of inert synthetic archives and preservation/promotion failure controls. [Worker evidence](worker/green-final.log) and [independent review](reviewer/review.md) retain exact outputs. One narrative test docstring was removed after those runs; executable test behavior is unchanged.

[Real restoration](restoration.json) exited 0. All three original archive hashes and sizes match. The extracted tree contains 1,579 original non-directory members plus the single approved alias. The partial tree was preserved at `/tmp/raggard-resume-02-partial08`; the restored fixture is `/tmp/raggard-resume-02`. [Independent actual verification](reviewer/actual-restoration.json) confirms both trees, archive bindings, wheel copies and unchanged baseline sources/manifests. [Wheel receipt](wheels.json) records exact original driver/pool copies, without installation.

No dependency library, PostgreSQL executable or maintainer script ran. Host tools and absence of concurrent same-user mutation remain assumptions. Archive metadata normalization is not complete original metadata identity. The historical vulnerability disposition is unchanged. Next work is the separately reviewed clean historical provenance launcher; this result is not dependency acceptance.
