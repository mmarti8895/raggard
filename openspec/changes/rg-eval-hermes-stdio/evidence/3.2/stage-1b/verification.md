# Task 3.2 Stage 1B | Recovery and review

21 December 2026. **Design reviewed. No execution permission inferred.** The first unverified criterion is effective kernel denial for unauthorized roles at guest TCP `127.0.0.1:18181` on each host. No guest ran during this investigation. No network trial, host change, grant, dependency acquisition, model or conversation. [Stage 1](../stage-1/verification.md) remains the latest partial execution checkpoint. The [task list](../../../tasks.md) stays at 7/9. T and 3.3 remain unchecked.

## Reproducing recovery

Run from the repository root. Compare raw bytes before any Git newline conversion.

1. `git status -sb` and `git rev-parse HEAD` showed `initial-scaffolding` at `6c31cae17cb10382e8db34757a5b66f2cb904322`. Nine tracked modifications and existing untracked onboarding and evidence files were present. Changes in this pass are confined to this new directory.
2. Python 3 with `-I -B -X utf8` checked the live seven-file set against [candidate.sha256](../prerequisites/candidate.sha256). Include the hidden YAML and exclude evidence and review.sha256. Normalize only the seven completed task markers to unchecked in memory. Require 3.2 and 3.3 unchecked. The seven file hashes and aggregate matched `76a5681e67b1e0d0606697ad1f949c3c04aabd63c89ea0fe520e7b4ea29cb68a`.
3. Verified the [amendment](../prerequisites/proposed.patch) SHA-256 `efac1d9eda40556a9d6ec065322455698569f5ac239827a159884467fc794f96`. Ran `git -c core.autocrlf=false apply --reverse --check` with the patch against the checkout. Copied only the seven files with repository-relative names to a fresh temporary directory. There, used `git -c core.autocrlf=false apply --whitespace=error --no-index --reverse --check` with the absolute patch path, then the same command without `--check`. Recovered the exact [original review](../../../review.sha256) and aggregate `46b0ae31bb5b988f83be4323dda23183f4776f879bfa29a433f2944471c1ac1b`. Verified temporary deletion. No live patch application.
4. Checked each manifest's raw SHA-256, unique path count and every listed file against the recorded hash. [Task 3.2](../inputs.sha256) matched `c151def639c1c852664f18abceb7ae7c8b2ce2c01e7f6c5867df44b4cb0b8628` and 51/51. [Stage 1](../stage-1/inputs.sha256) matched `dd6f7d2e18e75b111e1a2ab089674d88991ff37285e3ab44a7fb0bb099a86f77` and 69/69. Both original Windows observation hashes reproduced using the documented CRLF terminators.
5. The older manifests describe earlier trees. Differences against today's files by checkpoint were 4/14 initial, 8/31 for 2.2, 6/34 for 2.3, 8/39 for initial P, 7/42 for the WSL recheck and 5/46 for final P. Every differing path is covered by the matching Stage 1 manifest. The five final P differences are the discovery helper and tests, results, status and backlog. See the [subsequent offline work](../verification.md). The initial evidence manifest, its todo and five UI captures outside Stage 1 matched HEAD byte for byte. Historical SDK and discovery results remain historical. No requalification of executable identity or live policy.
6. `wsl.exe --version` and `wsl.exe --list --verbose` returned WSL 2.6.3.0, kernel 6.6.87.2-1, Windows 10.0.26300.1025 and only Ubuntu-24.04, stopped, version 2. ABI 3 is the previous guest measurement. The [upstream comparison](proposal.md) uses published source and release notes only.

## Independent review and dispositions

| Reviewer | Finding | Applied decision |
|---|---|---|
| Native architecture | An unbound listen can allocate a wildcard port. An address can change during routing. Private root preparation needs namespace setup rights. | Require original-address and listen checks. Build the private root before dropping capabilities. Keep private wakeups and allow a separately verified ABI 3 equivalent. |
| Native Windows security | Same-image access, token duplication and owner loss matter. An image-wide block can affect unrelated processes. | Require exclusive token custody and job ownership. Apply broad blocks only to test SIDs. Protect 18181 from every other identity. Keep baseline blocks beyond permit-session loss. |
| Native dependencies | WSL release, kernel tag and measured runtime are different evidence. | Pin the documented package as a candidate. No update approval or assertion of active hooks. |

The architecture and security reviewers also checked the draft. The lead applied their clarifications. All reviewers worked read-only. No independent guest trial was requested. The [decision log](decisions.tsv) records the boundary.

## Checks

OpenSpec telemetry disabled. Used `npm.cmd exec --offline --yes=false --package=@fission-ai/openspec@2.4.1 -- openspec` as the prefix for version, help, list, status and apply instructions. The spec-driven schema returned ready, 7/9 complete and instructions to pause at blockers. Inspected all four context files, governance sources, related specs, archives and phase holds.

| Command | Result |
|---|---|
| `validate rg-eval-hermes-stdio --strict` with the prefix | Exit 0 |
| `validate --all --strict` with the prefix | Exit 0, 29/29 |
| `python -B -X utf8 -m unittest scripts.test_tracks scripts.test_sandbox` | Exit 0, 16 passed |
| `python -I -B scripts/sandbox.py` | Exit 0, 178 requirements, 67 tasks |
| `git diff --check` | Exit 0, existing LF conversion warnings |

No executable changes. Product tests, builds, changed-code coverage, browser, SDK and P/T runs were outside this planning pass. Schema checks cannot establish enforcement. No production holds changed.

## Review boundary

[review.sha256](review.sha256) covers only [proposal.md](proposal.md) relative to this directory. For each sorted path append its UTF-8 name, NUL, ASCII decimal byte length, NUL and the exact file bytes to one SHA-256 accumulator. Do not append a delimiter. The raw file hash is also recorded. No normalization for this supplement. The [next prompt](next-prompt.md) requests only G1, W1 and L1. A separate packet manifest covers the guidance and evidence as well. Verify that manifest by raw SHA-256 and then check every repository-relative entry. None of these digests authorizes an action.
