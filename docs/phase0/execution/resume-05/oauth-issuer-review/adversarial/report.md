# RG-P0-OAUTH-ISSUER-05 adversarial review

Recommendation: accept the scoped issuer patch because the only new accepted value is the decoded pinned issuer, the check precedes attempt consumption and token exchange, and the inspected security guards remain unchanged.

Findings: none. No FIXABLE or INVESTIGATE finding met the concrete reachable-failure threshold. Blocks: none from this review.

## Exact review inputs

- Baseline: `/home/mars/Desktop/projects/raggard/evaluation/oauth/oauth_eval.py`
- Baseline SHA-256: `fefdfec553fffdcc7431be29679d410de37a6a30dae2db4e93f20c7bc72c72d1`
- Candidate: `/tmp/raggard-resume-05/oauth/evaluation/oauth/oauth_eval.py`
- Candidate SHA-256: `191a40e1ae58a4e7596cfdc54e40ec048bf4b4ab45d77f22b6472d78945dbada`
- Contract: `/home/mars/Desktop/projects/raggard/docs/phase0/execution/resume-05/oauth-issuer-contract.md`
- Contract SHA-256: `ac2fd72eee4b890093a1c1a315103ca558baf06c1ee864503cbe02282ceab5b0`
- Read the complete production source diff. Only the scoped contract hash, enum member, known parameter set, and issuer equality check changed. AST comparison confirms `_Attempt.parse` is the only modified production method/function.

## Checked paths and callers

All line references below are in the candidate `evaluation/oauth/oauth_eval.py`.

- Acceptance/rejection: lines 533–544 retain `max_num_fields=8`, decoded-key duplicate rejection and unknown rejection, then enforce `if "iss" in params and params["iss"] != _ISSUER:`. `_ISSUER` is the fixed public string at line 37. Exact equality supplies a stricter scalar bound than the other parameter scalar checks. No trimming, case folding, URL normalization or second decoding occurs.
- State and attempt lifecycle: lines 506–507 reject consumed/expired attempts; lines 553–569 preserve state comparison, conflict detection, client binding and single consumption. The issuer check applies to matched denial before line 560 consumes the attempt. A mismatched issuer leaves the attempt available for a subsequent valid response.
- Dispatch ordering: `_Attempt.wait` invokes `self.parse(raw)` at line 595; a rejected response takes the failure branch at lines 596–603. `run_smoke` waits at line 887 before pending client registration and token dispatch at lines 888–892. Catalog and inference dispatch remain at lines 904 and 917. No issuer input reaches transport selection or its fixed `_ENDPOINTS` mapping at line 387.
- Diagnostics/new enum consumers: `_CallbackRejected` maps categories to fixed outcomes at lines 111–114. Constructor initializes every enum key at line 488. Listener uses `key = exc.category.value` and `min(100, self.rejections[key] + 1)` at lines 598–599. Only this enum-based count map is assigned to callback diagnostics at line 885 and passed to the existing record writer at lines 910 and 953. Replies remain fixed generic bytes at lines 613–621. No new callback value enters diagnostics.
- Preserved downstream guards: registry issuer/client/digest checks at lines 271–285; pinned discovery at lines 463–476; nonce, audience, pinned issuer and signed JWT checks at lines 634–687; memory preflight at lines 870–873; billing gates at lines 866–881 and 1066–1069; callback request bounds at lines 510–534; listener bounds at lines 574–610. These methods and existing checks are unchanged by the patch.

## Actual verification

Command: `python3 /tmp/raggard-resume-05/oauth-issuer-review/adversarial/probe.py`

Result: exit 0, 6,383 independent checks passed. These are focused probe checks, not a claim of running the repository's complete test suite.

- Baseline rejects the exact issuer as unknown; candidate accepts it for new and returning clients. Both retain absent-issuer compatibility and matched denial behavior.
- All 3,178 generated distinct incorrect issuer values are rejected for success and denial shapes: 6,356 `issuer_mismatch` outcomes. Mutations cover all ASCII prefixes/suffixes and all single-character ASCII substitutions.
- Exact decoded issuer/key percent encodings are accepted. Duplicate issuer, unknown parameter, wrong state, replay and expiry are rejected with fixed categories.
- The actual `wait()` method, using an in-memory accepted-connection interface, rejects a mismatched denial, increments only `issuer_mismatch`, and then accepts a valid callback. Its response bytes and resulting audit record exclude synthetic input values.
- All socket audit events were explicitly prohibited; none was requested. No real callback, browser state, credentials, provider endpoint or external model was accessed.
- Test AST summary: 48 baseline test methods, 54 candidate methods, no removals; six issuer additions and one changed synthetic real-loopback CLI diagnostic test. No test or fixture payload text was inspected or emitted.

## Coverage limits

Tests and fixtures were restricted to names and AST/coverage summaries. This reduces coverage: this review cannot attest to the exact raw fixture payloads or independently validate every test assertion's semantic strength. The independent probes exercised the parser and real listener wait method with in-memory connections; they did not rerun the actual socket-based CLI, token/JWT integration, memory suite, or full repository suite. The parent integration review owns those separate verification results. Native Codex review is not independent-model coverage.

Preserved evidence: `probe.py` and `results.json` in this directory. No candidate or baseline source/test edits were made.

Recommendation: accept the scoped issuer patch because exact decoded equality gates both success and denial before consumption/exchange, with no concrete guard bypass found in the reviewed paths.
