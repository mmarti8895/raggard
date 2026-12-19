# WSL2 PostgreSQL and pgvector qualification

RG-P0-PG-WSL-29 • December 18, 2026 • OpenSpec 3.3 • CORE-009, CORE-011, CORE-012, HUB-024, FR-04 and FR-08

The owner approved a dedicated profile after [the original preflight rejected WSL](../postgres-wsl-28/REPORT.md). The lead owns the new [manifest](../../../../eval/manifests/postgresql-wsl.json), [staging helper](../../../../evaluation/dependencies/postgres_controls/wsl_profile.py), tests, instructions and tracking records. Native and Python preparation used separate temporary directories. The original host profile and all historical artifacts remain unchanged.

## Outcome

The local WSL profile passed all three preflights and completed the [AsyncFlat21](../postgres-asyncflat-21/RESUME.md) five-case matrix. PostgreSQL 16.16 and pgvector 0.8.7 ran in isolated synthetic clusters with Unix sockets, no TCP listeners, JIT off and existing resource limits. No provider requests, paid evaluation or system database installation occurred.

| Live check | Observed result |
| --- | --- |
| [Driver and pool](driver.json) | All 13 classifications matched. Nine passed and four controls exposed the expected failures for empty or invalid prepared operations, missing marker reset and an unclosed stalled child. |
| [Namespace](namespace.json) | 128/128 passed, no errors or skips. Schema inventory matched. |
| [Index](index.json) | Sync flat, sync HNSW and async HNSW passed. Direct async flat raised `ValueError: Invalid index_type for pgvector: flat` during setup. Synchronous setup with a separate asynchronous runtime connection passed. Both connections closed. |
| Driver [TERM](driver-sigterm.json) and [INT](driver-sigint.json) | Observed after a completed prepared case. |
| Namespace [TERM](namespace-sigterm.json) and [INT](namespace-sigint.json) | Observed after server and matrix child startup. |
| Index [TERM](index-sigterm.json) and [INT](index-sigint.json) | Observed with extension loaded at the bounded rendezvous. |

All six observers passed with parent exits 143 and 130 and confirmed cleanup. The three normal runs also confirmed shutdown. Independent Codex review checked the actual bindings, cases, process and socket cleanup and signal receipts. No interruption during active SQL or the new handoff was established.

The successful fifth case does not establish upstream support for that lifecycle. Keep direct async flat unresolved. Task 3.3 remains open for the remaining isolation, authentication, transport and checkpoint recovery contracts. Broader dependency, performance and deployment acceptance remain withheld.

## Host and preparation

The [guide](../../../../evaluation/dependencies/postgres_controls/WSL.md) describes the private copy, local recovery archive and preflight commands. The base is Git `99176bae38cb8a4ccbb5bc054358e9a10bda71f7`. All 26 input and output hashes are fixed. Independent review replayed the profile against the Git blobs and checked the staged files. Source edits in the private copy are confined to path, interpreter and dependent digest constants. The 16.15 rejection, verified server hash, budget, ownership checks and test cases remain in effect. The profile assumes a trusted private directory without concurrent mutation by the same OS account.

The non-root WSL user has UID 999 and GID 989. The signed Ubuntu noble-updates index on this host was dated September 7, 2026. Git-independent checks used gpgv with the Ubuntu keyring, signing fingerprint `F6ECB3762474EDA9D21B7022871920D1991BC93C`, and sha256sum. The amd64 main index SHA-256 was `5056d00235b3f08ab58e6417f47515b4f99e64310fbb905c7024348e97c13a4b`. The ordinary archive returned 404. The [snapshot package](https://snapshot.ubuntu.com/ubuntu/20260908T000000Z/pool/main/p/python3.12/python3.12-minimal_3.12.3-1ubuntu0.16_amd64.deb) matched `3535ddab53a2f39f8cda32250bbf5bb066616f5902b642d15ef56047f83911d3`. Its executable and /usr/bin/python3.12 both matched `a92f0f95e883390c7256b2e441484aac06b1002dbe1d924141a77c8d82f96223`. This is an identity check only.

The three [PGDG archives](../../../../eval/manifests/postgresql-pgdg16-alias.json) and [extension](../../../../eval/manifests/postgresql-index-candidate.json) matched their existing digests. The base has 1,945 non-directory members including the reviewed alias. The combined prefix has 2,015. Recomputing the tree with the original ownership reproduced the original digest. With WSL ownership the digest is `9ebaad03cdea8b90ff12abbe12332a67ae7db0dbf975fb4c616711325f9843f5`. Preparation and index preflight both verified it. Required direct libraries resolved. Optional LLVM and XSLT support remains outside this run.

The three driver and 38 namespace wheel selections passed their exact hash checks. The temporary uv 0.11.8 executable matched `646adf5cf12ba17d1a41fa77c8dd6496f73651dcfeeed6b5f4ec019b36bc7153`. Inside each private 0700 input root, the installer used umask 0002 and a clean environment with PATH=/usr/bin:/bin and LANG=C.UTF-8. The local inputs.lock listed the selected name, version and SHA-256 of each wheel. Both consistency checks passed.

```sh
uv venv --no-project --no-config --cache-dir "$root/uv-cache" --python /usr/bin/python3 "$root/venv"
uv pip install --no-config --no-index --no-cache --require-hashes --no-deps --python "$root/venv/bin/python" --find-links "$root/wheels" -r "$root/inputs.lock"
uv pip check --no-config --no-cache --python "$root/venv/bin/python"
```

The installer produced new RECORD and uv_cache.json bytes for all 41 installation entries. The preparation review checked timestamp fields against wheel mtimes and validated RECORD paths, sizes and hashes. Only those 82 generated metadata files required different hashes. All 113 driver and 1,567 namespace payload members matched including the expected script shebang transformation. The namespace snapshot still covers 1,992 members. No package digest or expected payload count was relaxed.

## Verification record

[Commands, result hashes and case summaries](runs.json) retain the clean environment and the 16 invocations. The three staged offline suites passed 62 index, 23 profile and 21 namespace tests. The new staging tests first failed on missing implementations, then passed four cases on both Windows and WSL. Coverage.py measured 100% of statements and branches for both new files. Ruff lint and formatting passed. A fresh staging run matched the live 26-file copy. Restoring the local input archive into scratch reproduced the retained files and links.

```sh
uvx --offline coverage run --branch -m unittest evaluation.dependencies.postgres_controls.test_wsl_profile
uvx --offline coverage report --fail-under=100 --include='*wsl_profile*'
uvx --offline ruff check evaluation/dependencies/postgres_controls/{wsl_profile,test_wsl_profile}.py
uvx --offline ruff format --check evaluation/dependencies/postgres_controls/{wsl_profile,test_wsl_profile}.py
```
