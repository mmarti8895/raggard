import ast
import hashlib
import json
from pathlib import Path

r = Path(__file__).resolve().parent
candidate = r / 'candidate-final'
testfile = 'evaluation/oauth/tests/test_oauth_eval.py'
items = [
('test_callback_diagnostic_classification_preserves_parser_acceptance', 'Fixed rejection categories, preserved acceptance and direct-parser non-accounting', 'Category mapping changes or invalid input is accepted', 'Prior callback tests rejected inputs but did not assert category precision', 'Parser boundary; no production-only seam', 'Does not prove network handling or live provider acceptance'),
('test_callback_diagnostics_count_listener_rejections_without_emitting_secrets', 'Real listener counts, persisted receipt, browser text and secret-canary exclusion', 'Counters, generic response text or allowlisted receipt shape changes', 'Prior redaction tests did not cover new diagnostic fields or raw unknown keys', 'Existing outbound fixture and real loopback listener', 'HTTPS, identity claims and process protection are synthetic or replaced'),
('test_callback_diagnostic_counts_saturate_across_listener_waits', 'Counter saturation at100 under actual loopback traffic', 'Increment loses its clamp', 'No previous test exercised diagnostic accumulation across listener waits', 'Real listener; no new production seam', 'Repeated wait is a defensive count-bound check, not a normal CLI lifecycle'),
('test_callback_diagnostics_are_not_started_before_listener', 'Truthful pre-listener status in run_smoke result', 'Status reports available before listener creation', 'Prior memory-preflight test checked refusal only', 'Existing memory-preflight replacement', 'Does not prove the actual host memory-protection mechanism'),
('test_callback_diagnostics_are_unavailable_on_hard_supervisor_kill', 'Killed worker cannot invent callback counts', 'Supervisor reports zero or not_started instead of unavailable', 'Previous supervisor tests checked timeout and cleanup, not diagnostics', 'Existing supervisor argument, actual fork/kill, replaced worker', 'Does not prove remote revocation after a real hard kill'),
('test_synthetic_cli_reports_callback_diagnostics_after_real_loopback', 'CLI parser, supervisor, listener and serialized diagnostic receipt integrate', 'Diagnostic field is dropped between run_smoke and CLI output', 'Direct run_smoke tests do not cross process stdout serialization', 'Existing synthetic outbound boundary; real CLI and listener', 'No real OAuth, provider eligibility, billing or live transport acceptance'),
('test_cli_billing_refusal_reports_listener_not_started', 'Actual CLI pre-listener billing refusal reports not_started and exits1', 'Early return omits diagnostics or proceeds to authorization', 'Discovered during review; run_smoke preflight tests bypassed _main', 'Real subprocess; no production seam or outbound replacement needed', 'Does not verify the later supervised authorization path'),
]
retained = [{'test':f'{testfile}::{name}', 'contract':protects, 'value':{'protects':protects,'fails_when':fails,'why_new':why,'seam':seam,'no_claim':no_claim}} for name,protects,fails,why,seam,no_claim in items]
audit = {'scope':[testfile], 'candidates':[], 'retained':retained, 'suppressed':[], 'loc_delta':{'production':0,'test':0},
         'discovery':'Complete scoped sweep: one evaluator test file and production owner; no unread candidates. Eight-minute discovery cap; stopwatch time not independently recorded.',
         'result':'retain all seven new tests; no retirement or rewrite recommended'}
report_dir = r/'gstack-state/projects/mmarti8895-raggard';report_dir.mkdir(parents=True,exist_ok=True)
audit_path = report_dir/'test-audit-oauth-diagnostics-final.md'
lines=['# Test-value audit: OAuth diagnostics','',audit['discovery'],'','Scope: the evaluator test file, its new seven tests and overlap with the original41. The memory guard and its tests are unchanged. Report-only native spawned session.','',
       'Mechanical pre-filter: no assertion-free test methods, exact duplicate test bodies, suppression markers, source-grep inventories or export-list tests. All original41 test method ASTs are unchanged. New expected category names are an independent receipt contract, not production-derived expectations.','',
       'Ready retirement candidates:0. Production LOC removed:0. Test LOC removed:0. No source/test edits.','']
for name,protects,fails,why,seam,no_claim in items:
    lines += [f'## Retain `{name}`',f'- Protects: {protects}.',f'- Fails when: {fails}.',f'- Why distinct: {why}.',f'- Seam: {seam}.',f'- Green does not prove: {no_claim}.','']
lines += ['## Verification evidence','',
          '- Original baseline control:41 tests passed in12.304s (`base-original.log`).',
          '- Initial candidate:47 tests passed in13.837s (`green-tests.log`).',
          '- Feature red control against prechange source:6 new tests ran;21 assertion failures, no collection/runtime errors (`feature-red-base.log`). These are new-feature tests, not a claim that the pre-feature baseline met the new contract.',
          '- Five copied mutations each produced an assertion failure: uncapped counts, wrong category, false not_started, false unavailable and raw diagnostic contamination (`mutation-results.json`).',
          '- Early CLI repair red:1 test failed in its missing-field assertion in0.287s (`earlyfix-red.log`).',
          '- Final frozen candidate:all7 affected diagnostic/CLI tests passed in1.319s (`final-targeted-green.log`).',
          '- Implementation owner separately ran all48 final tests; this review independently ran47 before the one-line fix, then all7 affected tests after it.',
          '- Original default-sandbox attempt failed due socket EPERM and sandbox /tmp ownership. Preserved as `sandbox-failure.log`; not counted as product red evidence.',
          '', 'Exact executable/selection commands are in `mutation-results.json`; final command: `/tmp/raggard-resume-02/candidate-venv/bin/python -I -B -m unittest discover -s /tmp/raggard-resume-05/oauth-review/candidate-final/tests -v -k diagnostic -k cli_billing`.','',
          'Follow-up: retain these tests. No additional test retirement or source seam work is justified. No suppressed tests.']
audit_path.write_text('\n'.join(lines)+'\n');audit_path.with_suffix('.json').write_text(json.dumps(audit,indent=2)+'\n')

base_tests=ast.parse((r/'base-original/tests/test_oauth_eval.py').read_text())
final_tests=ast.parse((candidate/'tests/test_oauth_eval.py').read_text())
def methods(tree): return {n.name:ast.dump(n,include_attributes=False) for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')}
b,c=methods(base_tests),methods(final_tests)
assert len(b)==41 and len(c)==48 and all(c[k]==v for k,v in b.items())
result={'initial_source_sha256':'acb01a40361eaeb3c0fafd9c6e3a2a39b85c94df3304bb4e564a654cf6071585',
        'final_source_sha256':hashlib.sha256((candidate/'oauth_eval.py').read_bytes()).hexdigest(),
        'initial_findings':[{'id':'OAUTH-DIAG-01','status':'resolved','severity':'CRITICAL','confidence':10,'blocking':True,'path':'evaluation/oauth/oauth_eval.py:1062','summary':'Early billing refusal omitted not_started diagnostics','verification':'initial real CLI + precision-initial.log + earlyfix-red.log; final-targeted-green.log'}],
        'final_open_findings':[], 'original_test_methods_preserved':41,'final_test_methods':48,
        'gate_edits':'none: report-only reviewer; seven additive tests, no weakened/removed existing tests or changed thresholds',
        'outside_review':{'status':'disabled','reason':'Owner scope forbids external models/providers'},
        'test_audit_report':str(audit_path), 'external_calls':0,'live_rejection_cause':'unknown'}
(r/'review-result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'test_audit':str(audit_path),'retirement_candidates':0,'production_loc_removed':0,'test_loc_removed':0,'final_source_sha256':result['final_source_sha256']}))
