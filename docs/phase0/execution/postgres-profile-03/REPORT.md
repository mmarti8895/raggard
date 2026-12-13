# PostgreSQL candidate input restoration and discovery pause

OpenSpec `rg-p0-deps` remains **4/17 complete** under the spec-driven schema. No checklist item completed. RG-P0-PG-PROFILE-03 restored the driver/pool inputs for task 3.3, then paused on an observed discovery prerequisite. No qualifier code changed.

[Independent review](independent-review.md) passed the restoration evidence within its partial scope and supported the proposed single-alias direction. No execution or adoption clearance was granted.

## Completed input work

Three exact wheels were downloaded from their retained public PyPI URLs. Each byte count and SHA-256 matched its saved metadata and the unchanged candidate lock. The files are psycopg 3.3.9, psycopg-pool 3.3.3 and typing-extensions 4.16.0, totaling 304,916 bytes. [Download receipts](download-attempt-01.json) record commands and outcomes.

An isolated CPython 3.12.3 environment was created at `/tmp/raggard-pg-profile-03/venv`. Installation was offline, hash-required and dependency-resolution disabled. The [subset lock](driver-inputs.lock) selects only those three already-locked versions. `uv pip check` passed for all three packages.

The [installed-member comparison](installed-wheel-verification.json) matched 113 substantive wheel members. Installer-rewritten RECORD files are separately hashed. UV's `_virtualenv.py` and `_virtualenv.pth` bootstrap files are also recorded. This is partial input verification, not complete pre-execution or interpreter qualification. The [environment snapshot](python-environment-snapshot.json) allows later reconciliation.

The first environment-creation attempt hit a read-only default UV cache. Repeating creation with the task's temporary cache succeeded. The consequent install attempt before the environment existed failed and is retained. The first installed-member comparison included rewritten RECORD and failed; the corrected comparison records that expected installer mutation explicitly. No failed attempt is counted as a pass.

## Observed design issue

The exact restored psycopg wheel's Linux loader calls `ctypes.util.find_library("pq")`. [Source evidence](loader-source.json) binds the inspected code to that wheel. It was read without importing the driver.

The same lookup returned null in the isolated interpreter, with `LD_LIBRARY_PATH` set to the installed 16.16 library directory. [Discovery evidence](library-discovery.json) records the interpreter, environment and result. The candidate has the versioned library and `libpq.so.5` symlink but lacks the linker-name `libpq.so` alias.

The reviewed [candidate contract](../../../../evaluation/dependencies/postgres_controls/PGDG16-CONTRACT.md) requires a reviewed amendment before creating that alias. The [concrete proposal](ALIAS-PROPOSAL.md) permits exactly one bound relative symlink in a new manifest revision, preserves the original inventory, and requires mapped-library and behavioral proof. The alternative is a separate extracted evaluation root with the same reviewed alias.

Implementation paused under the owner's OpenSpec instruction to pause when a design issue requires artifact updates. No alias was created. No candidate driver was imported and no PostgreSQL process started. The original preparation manifest and executable guards remain unchanged.

## Remaining work

The next step is the manifest/contract amendment and its independent review, followed by the discovery positive control. Candidate profile implementation still requires behavioral TDD, provenance and identity rejection cases, all 13 driver/pool observations, signal cleanup and independent regression review.

Namespace qualification requires 35 additional exact wheels beyond the restored three. The dependency specialist identified the full declared 38-wheel closure from retained selection metadata and the unchanged lock. Those additional wheels were not downloaded or installed here. Namespace socket-path adaptation and its separate acceptance remain pending.

The historical 16.15 disposition, native/LLVM licensing and advisory closure, other dependency acceptance, reference-host requirements and production gate remain unresolved. Paid spending stayed at $0. No provider call, new login, dependency upgrade, push, merge, deployment or publication occurred.

Pstack Prove It Works required observing discovery in the actual candidate environment. A correct package version and successful installation did not substitute for a usable library lookup.
