# OAuth diagnostics adversarial review

Reviewer: native Codex adversarial reviewer. This is a separate review pass, not independent-model coverage. No external model/provider, network, live OAuth, or existing credentials were used. No source or test files were changed.

Candidate: `/tmp/raggard-resume-05/oauth/evaluation/oauth/oauth_eval.py`, SHA256 `acb01a40361eaeb3c0fafd9c6e3a2a39b85c94df3304bb4e564a654cf6071585` (verified).
Baseline: `/home/mars/Desktop/projects/raggard/evaluation/oauth/oauth_eval.py`.

The complete source diff and affected callers were reviewed directly. Fixture/test review deliberately used summary mode: changed file names, test names, original-test structural equality and claimed coverage were available; security payload bytes were not reviewed or reproduced. This reduces confidence in payload-specific test completeness. The full candidate unittest suite was not executed by this reviewer.

## Finding AD-01 — FIXABLE: CLI preflight refusal omits diagnostic availability

Exact source: `/tmp/raggard-resume-05/oauth/evaluation/oauth/oauth_eval.py:1062`

> `print('{"outcome":"billing_confirmation_required","inference_requests":0}')`

The reachable trigger is invoking the actual CLI with `smoke` and neither approval flag. It emits this JSON and exits 1. The source guard at line 1061 correctly refuses inference without billing confirmation, then returns at line 1063 before `_supervise`, `run_smoke`, or `_audit_record` executes. Therefore `_audit_record`'s new `{"status": "not_started"}` fallback at line 841 cannot populate this receipt.

The receipt contract in `/tmp/raggard-resume-05/oauth/evaluation/oauth/README.md:29` says: “Receipts include `callback_diagnostics`. Its status is `not_started` before the listener exists.” This known pre-listener exit instead omits the field, preventing consumers from distinguishing an explicitly unstarted listener from a receipt whose diagnostic availability is unspecified. The lead confirmed that the availability distinction is intended for this path.

Actual reproduction (no socket or network operation):

```text
/tmp/raggard-resume-02/candidate-venv/bin/python -I -B /tmp/raggard-resume-05/oauth/evaluation/oauth/oauth_eval.py smoke
exit: 1
stdout: {"outcome":"billing_confirmation_required","inference_requests":0}
```

Fix the emitted object to include `callback_diagnostics: {status: not_started}` while preserving the current early billing refusal. This requires neither a worker nor listener startup. Add an offline actual-CLI assertion for this exit.

Guards/callers checked: `_main` flag validation and early return (1051–1064), `_supervise` normal and exceptional worker output (960–1048), `run_smoke` initial billing gates (861–876), `_audit_record` status default (829–842), and the listener assignment before handoff (879–882). No authorization bypass or credential leak was found in this path.

Severity: medium. Blocks: yes, the explicit diagnostic availability contract is incomplete.

## Security and chaos checks

- `_CallbackCategory` (87–106) owns all diagnostic labels. `_CallbackRejected` (109–112) exposes only fixed failure reasons. Parser checks select fixed members; request keys/values, lengths, URLs, headers, token strings and exception text do not enter the diagnostics map.
- `_Attempt.rejections` is created from the fixed enum (486). Only listener handling increments it, with `min(100, count + 1)` (591–601); direct parser probes do not count. No state from unrelated attempts is reused.
- The complete parser diff preserves framing, ASCII decoding, size bounds, target path, fragment/escape checks, header validation, exact Host, body framing prohibition, strict query parsing and field limit, duplicate/unknown rejection, scalar/provider-text bounds, constant-time state match, denial handling, and issued/returning-client binding. Successful and denial consumption behavior remains unchanged.
- Generic browser replies and response headers are unchanged (607–616). Diagnostics are available only to the local receipt consumer, not returned as detailed browser rejection text.
- `run_smoke` assigns the available map only after `_Attempt` construction (879–880), passes that same non-secret map through admission/outcome receipts (903–905, 946–948), and retains it after listener cleanup. Pre-listener `run_smoke` failures receive `not_started` from `_audit_record`. Worker-exception and supervisor-stop receipts use `unavailable` without inventing zero counts (978, 991–992).
- Registry private-directory/file/symlink/hardlink checks, exclusive registration lock, client/identity binding, bounded durable writes and cleanup were inspected (195–334). They are unchanged.
- Transport fixed endpoints, HTTPS validation, one attempt per operation, absolute deadlines, header/body/content-type limits, bearer constraints and accounting were inspected (337–474). They are unchanged.
- Token grants, RS256/JWKS restrictions, audience/issuer/nonce/time checks, identity digest binding, billing gates and durable admission-before-inference ordering were inspected (629–693, 861–919). They are unchanged.
- AST equality independently confirmed `_Transport`, `_Registry`, `_protect_process`, `_verify_identity`, `_validate_tokens`, `_model`, `_usage`, `_stream`, `_discovery`, `_absolute_deadline`, `_network_signal`, and `_main` are unchanged.
- An independent deterministic offline parser comparison used 5,003 synthetic inputs and compared acceptance, public failure outcome and consumption state. Result: zero differences. It allocated `_Attempt` without sockets and performed zero live network/socket calls. This is supplemental differential evidence, not proof of complete input coverage.

No other concrete defect, new diagnostic leak or trust-boundary bypass was found. The actual user's browser rejection cause remains unknown.

## Fixture/test summary

Changed files within `evaluation/oauth`: `oauth_eval.py`, `README.md`, `tests/test_oauth_eval.py`. `memory_guard.py` and `test_memory_guard.py` are unchanged. Tests increased from 41 to 47; original test ASTs are unchanged, and none were removed.

Six additions, as reported by AST name extraction:

- `test_callback_diagnostic_classification_preserves_parser_acceptance` — category/acceptance coverage.
- `test_callback_diagnostic_counts_saturate_across_listener_waits` — bounded counts.
- `test_callback_diagnostics_are_not_started_before_listener` — pre-listener availability.
- `test_callback_diagnostics_are_unavailable_on_hard_supervisor_kill` — hard-kill availability.
- `test_callback_diagnostics_count_listener_rejections_without_emitting_secrets` — listener counts and diagnostic redaction.
- `test_synthetic_cli_reports_callback_diagnostics_after_real_loopback` — synthetic CLI/listener receipt behavior.

These are names/coverage summaries only; payload-specific assertions were not independently inspected. No test result is inferred solely from its name. The implementation's task evidence reports 47 passing tests, but this reviewer claims only the offline parser comparison, AST equality checks and actual early-refusal CLI reproduction above.

Recommendation: fix AD-01 and verify the early-refusal CLI receipt before integration because one reachable machine-readable outcome still omits the required `not_started` diagnostic availability.
