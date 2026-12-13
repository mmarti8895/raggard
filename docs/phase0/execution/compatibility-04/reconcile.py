"""Offline receipt reconciliation only. Does not import or execute candidate code."""
from pathlib import Path
import ast
from datetime import datetime, timezone
import hashlib
import json
import re

root = Path('/home/mars/Desktop/projects/raggard')
out = Path('/tmp/raggard-compatibility-04')
inputs = {}
def read(name):
    raw = (root / name).read_bytes()
    inputs[name] = {'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}
    return raw.decode()
def obj(name):
    return json.loads(read(name))
def check(condition, detail):
    if not condition:
        raise ValueError(detail)
checks = []
for name in ['AGENTS.md', 'ARCHITECTURE.md', 'SECURITY.md', 'docs/adr/0007-adoption-and-runtime.md',
             'docs/adr/0008-postgresql-local-evaluation.md', 'docs/contracts/README.md', 'docs/contracts/domain.md',
             'docs/contracts/database.md', 'docs/contracts/workflows.md', 'openspec/changes/rg-p0-deps/design.md',
             'docs/phase0/execution/architecture-approval.json', 'docs/phase0/execution/resume-05/cache-keys-host-block.json',
             'docs/phase0/execution/resume-05/handoff-state.json', 'docs/phase0/execution/resume-05/billing-status.json',
             'docs/phase0/dependency-results/REPORT.md', 'docs/phase0/dependency-results/security/review.md',
             'evaluation/dependencies/README.md', 'evaluation/dependencies/RESUME-05.md']:
    read(name)
inv = obj('docs/phase0/dependency-results/resolution/resolved-inventory.json')
pins = {p['name']: p['version'] for p in inv['packages']}
check(len(pins) == 71, '71 selected Python pins expected')
check('singer-python' not in pins and 'graphiti-core' not in pins, 'optional candidates entered selected lock')
checks.append('71 selected Python pins; Singer and Graphiti absent from selected inventory')
read('docs/phase0/dependency-results/resolution/candidate.lock')
read('docs/phase0/dependency-results/resolution/mcp.lock')
read('docs/phase0/dependency-results/resolution/store-fixed.lock')
read('docs/phase0/dependency-results/resolution/store-vulnerable.lock')
read('docs/phase0/dependency-results/resolution/store-shared-constraints.txt')

mcpbase = 'docs/phase0/dependency-results/mcp-tests/'
mcp = obj(mcpbase+'evidence.json')
read(mcpbase+'README.md')
for color in ['red', 'green']:
    text = read(mcpbase+mcp[color]['log'])
    check(inputs[mcpbase+mcp[color]['log']]['sha256'] == mcp[color]['log_sha256'], 'MCP log digest '+color)
source = 'evaluation/dependencies/test_mcp_audience.py'
text = read(source); ast.parse(text)
check(inputs[source]['sha256'] == mcp['green']['test_sha256'] == mcp['red']['test_sha256'], 'MCP fixture hash')
check(mcp['red']['exit_code'] == 1 and mcp['green']['exit_code'] == 0, 'MCP historical exit statuses')
checks.append('MCP fixture and two log hashes match historical receipt; no new run')
obj('docs/phase0/dependency-results/dependencies/mcp-audience-advisory.json')

sqlbase = 'docs/phase0/dependency-results/store-tests/'
sql = obj(sqlbase+'evidence.json')
source = 'evaluation/dependencies/test_sqlite_namespace.py';text=read(source);ast.parse(text)
check(inputs[source]['sha256'] == sql['test_sha256'], 'SQLite fixture hash')
for log, expected in sql['log_hashes'].items():
    text=read(sqlbase+log);check(inputs[sqlbase+log]['sha256']==expected, 'SQLite log '+log)
check(sql['negative_control']['tests']==128 and sql['negative_control']['failures']==62 and sql['patched']['tests']==128 and sql['patched']['failures']==0, 'SQLite historical counts')
pgbase='docs/phase0/dependency-results/postgres-tests/'
pg=obj(pgbase+'evidence.json')
source='evaluation/dependencies/test_postgres_namespace.py';text=read(source);ast.parse(text)
check(inputs[source]['sha256']==pg['fixture_sha256'], 'Postgres fixture hash')
for log in ['red-full.log','green-full.log']:
    read(pgbase+log); expected=next(x['sha256'] for x in pg['artifacts'] if x['path']==log)
    check(inputs[pgbase+log]['sha256']==expected,'Postgres log '+log)
check(pg['red']['tests_run']==128 and pg['red']['failures']==62 and pg['green']['tests_run']==128 and pg['green']['failures']==0,'Postgres historical counts')
nul_counts={}
for label, path in [('sqlite',sqlbase+'green-full.log'),('postgres',pgbase+'green-full.log')]:
    lines=read(path).splitlines(); names=[line.split(' ')[0] for line in lines if 'nul_label' in line and line.rstrip().endswith('ok')]
    check(len(names)==24, label+' NUL case count');nul_counts[label]=len(names)
checks.append('SQLite/Postgres fixtures and four log hashes match historical receipts; each green log has24 named passing NUL-label cases')
namespace_advisory=obj('docs/phase0/dependency-results/resolution/GHSA-6hmw-9432-67qq.json')
for candidate in namespace_advisory['affected']:
    fixed=next(e['fixed'] for r in candidate['ranges'] for e in r['events'] if 'fixed' in e)
    check(pins[candidate['package']['name']]==fixed, 'selected adapter does not match exact advisory fix')
check(pins['langgraph-checkpoint']=='4.3.2','checkpoint pin')
read('docs/phase0/execution/maintenance-02/frameworks/REPORT.md')
read('docs/phase0/execution/maintenance-02/frameworks/findings.json')

prov=obj('docs/phase0/dependency-results/dependencies/dspy-provenance-comparison.json')
tag=obj('docs/phase0/dependency-results/dependencies/dspy-tag-object.json')
check(tag['object']['sha']==prov['source_commit'], 'DSPy source commit binding')
metadata=obj('docs/phase0/dependency-results/resolution/metadata/dspy.json')
check(any(x['digests']['sha256']==prov['wheel_sha256'] and x['filename'].endswith('.whl') for x in metadata['urls']), 'DSPy wheel metadata hash')
check(prov['same_count']==275 and list(prov['changed'])==['dspy/__metadata__.py'] and prov['wheel_only']==[], 'DSPy recorded source comparison')
for path in ['dspy-build-release.yml','dspy-tag-pyproject.toml','dspy-tag-sdist.diff','dspy-embedded-licenses.json']:
    read('docs/phase0/dependency-results/dependencies/'+path)
coverage=obj('docs/phase0/execution/maintenance-02/coverage/mapping.json')
check(len(coverage['vendored_scope'])==2,'two vendor declarations expected')
checks.append('DSPy tag commit and published wheel metadata bind historical275-file comparison; source/build replay not performed')

legacy=obj('docs/phase0/dependency-evidence.json')
singer=legacy['repositories']['singer-io/singer-python']
check('jsonschema>=2.6.0,==2.*' in singer['files']['setup.py']['content_excerpt'],'Singer captured declaration')
check('jsonschema>=4.0.0' in metadata['info']['requires_dist'],'DSPy captured declaration')
read('docs/phase0/dependency-results/resolution/singer-dspy.in')
check(pins['jsonschema']=='4.26.0','selected jsonschema')
checks.append('Retained Singer2.x and DSPy>=4 declarations are disjoint; no current resolver execution')
graphiti=legacy['repositories']['getzep/graphiti']
check('no authentication and no authorization' in graphiti['files']['SECURITY.md']['content_excerpt'],'Graphiti captured policy excerpt')
checks.append('Retained Graphiti v0.32.1 security-policy excerpt explicitly lacks reference-server auth/isolation; not a live or complete-policy refresh')

rows=[
 {'topic':'MCP audience','status':'PARTIAL: historical SDK configuration evidence passes; production verification unqualified','selected':True,'pins':{'mcp':pins['mcp'],'mcp-types':pins['mcp-types']},
  'historical_result':{'receipt':mcpbase+'evidence.json','red_exit':1,'green_exit':0,'subcases':9,'expected_red_failures':3,'fixture_sources_match':True},
  'reconciliation':'SDK2.3.0 is newer than the captured2.2.0 patch boundary, but protection also requires expected resource URL, populated AccessToken.resource and validate_token_resource=True. Retained synthetic wrong/missing/wrong-path tokens fail before dispatch only with that configuration; positive controls pass.',
  'not_proven':['JWT signature and wrong-issuer verification','Raggard principal/resource ACL and cross-tenant isolation','full protocol/session lifecycle, streaming and revocation','audit durability and production ingress'],
  'missing_case_prerequisites':['Restore exact mcp.lock artifact environment before any candidate rerun','Define the actual selected ingress/verifier configuration and bounded synthetic signing/issuer/tenant fixtures','Preserve no-network/provider fixture boundary; actual OAuth success does not substitute for MCP verifier qualification'],
  'next_action':'Retain unchanged nine-subcase evidence. Design only missing verifier/authorization cases under Phase0 scope; no reason to rerun unchanged audience configuration.'},
 {'topic':'DSPy provenance','status':'PARTIAL: source/version discrepancy explained; full vendored/runtime provenance and containment remain open','selected':True,'pins':{'dspy':pins['dspy']},
  'historical_result':{'receipt':'docs/phase0/dependency-results/dependencies/dspy-provenance-comparison.json','same_files':275,'changed':['dspy/__metadata__.py'],'source_only':prov['source_only'],'source_commit':prov['source_commit'],'wheel_sha256':prov['wheel_sha256'],'source_archive_sha256':prov['source_archive_sha256']},
  'reconciliation':'Tag source declares3.4.1; published3.5.0 wheel and sdist metadata are consistent with retained workflow version substitution. This explains the discrepancy without claiming a reproducible build or publisher attestation. Tag object is unsigned. Two retained vendor declarations cover lm15 code and LiteLLM-derived model metadata, not a complete nested inventory.',
  'not_proven':['Nested vendor source/patch-to-wheel correspondence','Deno/Pyodide/JS/WASM/stdlib/bundle asset closure','Credential isolation, OS containment, broker mediation, root budgets and cancellation','Full source/build reproducibility or signed publisher attestation'],
  'missing_case_prerequisites':['Restore exact DSPy wheel/source bytes before fresh provenance comparison','Freeze exact runtime and nested assets with license/advisory review before recursive execution','Use permitted containment scope; do not repeat serialized-key work rejected by host filter','Keep caching and recursion disabled while their gates are unresolved'],
  'next_action':'Complete static vendor source/patch and metadata snapshot correspondence, independently reviewed, before any runtime test.'},
 {'topic':'Singer/jsonschema','status':'BLOCKED for shared DSPy environment; not selected in current71-pin inventory','selected':False,
  'historical_result':{'captured_singer':'6.9.0','singer_constraint':'jsonschema>=2.6.0,==2.*','dspy_constraint':'jsonschema>=4.0.0','current_selected_jsonschema':pins['jsonschema'],'source':'docs/phase0/dependency-evidence.json#/repositories/singer-io~1singer-python/files/setup.py'},
  'reconciliation':'Captured allowed version sets are disjoint. Existing consolidated report separately records a wheel-only resolver failure because no usable Singer wheel was available. This task located its input file and historical report, but no standalone retained resolver output in the inspected evidence directories; do not promote that report to a newly reproduced solver proof.',
  'not_proven':['Supported Python3.12 Singer execution','Actual selected tap/component license, replay/delete/ACL behavior','A separately locked connector worker or compatible replacement implementation'],
  'missing_case_prerequisites':['Choose and review a concrete connector strategy: separately isolated exact Singer/tap environment, or a distinct compatible implementation','Lock and qualify actual tap/build dependencies and bridge contracts','No forced jsonschema override in the core and no implicit source-build execution'],
  'next_action':'Keep the incompatible import excluded. A bounded connector alternatives/contract decision can be prepared without model calls; implementation needs exact selected artifacts.'},
 {'topic':'LangGraph checkpoint composition','status':'PARTIAL: selected adapter namespace regressions pass historically; full state/index/recovery qualification open','selected':True,
  'pins':{k:pins[k] for k in ['langgraph','langgraph-checkpoint','langgraph-checkpoint-postgres','langgraph-checkpoint-sqlite','langgraph-prebuilt','langgraph-sdk']},
  'historical_result':{'sqlite':{'receipt':sqlbase+'evidence.json','red':'128 tests,62 failures on3.1.1','green':'128 tests,0 failures on3.1.2','nul_named_green_cases':24},'postgres':{'receipt':pgbase+'evidence.json','red':'128 tests,62 failures on3.1.1','green':'128 tests,0 failures on3.1.3','nul_named_green_cases':24,'server':'16.15 Ubuntu','libpq':160015}},
  'reconciliation':'The retained exact advisory fixes are SQLite3.1.2 and Postgres3.1.3, both composed with shared checkpoint4.3.2. Later SQLite3.1.3 notes mention shared NUL rejection; they do not prove this selected composition lacks it. Both historical selected-adapter green logs already pass24 named NUL cases. Do not equate stores with checkpoint savers or separate langgraph-api fixes.',
  'not_proven':['Checkpoint saver interrupt/replay, crash recovery and consumed-budget preservation','Raggard authorization/RLS and current revocation','Vector/flat index setup, embeddings, TTL and workload compatibility','PostgreSQL16.16 qualification or historical16.15 advisory clearance'],
  'missing_case_prerequisites':['Restore exact candidate artifacts for new adapter tests','Review new16.16 manifest/contract change before using old pinned qualifier against installed16.16','Freeze exact index/embedding assets if testing those paths','Use bounded real-backend fixtures with explicit fail/positive controls, not metadata-only approval'],
  'next_action':'Preserve unchanged namespace passes. Define missing checkpoint/recovery/index cases as separate bounded units; keep old/new native identities distinct.'},
 {'topic':'Graphiti isolation','status':'BLOCKED before selected graph ingress; optional and absent from current71-pin inventory','selected':False,
  'historical_result':{'research_version':'0.32.1','source':'docs/phase0/dependency-evidence.json#/repositories/getzep~1graphiti/files/SECURITY.md','evidence_kind':'retained source excerpt and independent security review, not full current policy or runtime proof'},
  'reconciliation':'Captured reference MCP/REST servers explicitly lack authentication, authorization and caller isolation; supplied group_id is not a grant. Captured0.28.2 injection fix and0.32.x group checks do not make those reference servers safe multi-tenant ingress. Architecture keeps Graphiti optional; P0 scoped memory does not require a graph service.',
  'not_proven':['Exact selected backend/image/model artifact set','Authenticated group binding and cross-group UUID/episode/predecessor/default-group behavior','Hostile label/fulltext arguments and cross-scope persistence effects','Least-privilege graph credentials and deployment isolation'],
  'missing_case_prerequisites':['Select a graph path only if justified by approved evaluation scope; no bare reference-server deployment','Qualify exact graph backend, library, model/runtime assets and no-cost fixture policy','Define broker-derived authorization and inspect real persistence effects under synthetic positive/denied cases'],
  'next_action':'Retain optional-disabled status; do not invent a required graph deployment solely to close task3.4.'}
]
envpaths=['/tmp/raggard-execution','/tmp/raggard-store-fixed','/tmp/raggard-store-control','/tmp/raggard-mcp','docs/phase0/dependency-results/artifacts','.local/postgresql-16.16']
envs=[{'path':x,'exists':(Path(x) if x.startswith('/') else root/x).exists()} for x in envpaths]
record={'schema_version':1,'id':'RG-P0-DEPS-COMPAT-04','openspec_task':'3.4','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'scope':'Offline reconciliation of retained receipts only; no candidate execution or current upstream refresh','requirements':['CORE-009','CORE-011','CORE-012','HUB-024'],'status':'partial_reconciliation_complete_missing_cases_unexecuted','task3_4_complete':False,'dependency_acceptance':False,'topics':rows,'environment_presence_observations':envs,'source_hashes_file':'input-hashes.json','new_execution_counts':{'candidate_runs':0,'model_calls':0,'network_requests':0,'installs':0},'owner_or_architecture_gates':[{'gate':'Production adoption and implementation','source':'docs/phase0/execution/architecture-approval.json','effect':'Architecture direction is approved; empirical acceptance and RG-GATE-IMPLEMENT remain mandatory. No blanket new architecture approval is needed for independent Phase0 evidence work.'},{'gate':'PostgreSQL full-suite baseline transition','source':'docs/adr/0008-postgresql-local-evaluation.md','effect':'Local install authorized; full16.16 qualifier manifest/contract change still needs review. Historical16.15 finding stays open.'},{'gate':'Billing/model configuration','source':'docs/phase0/execution/resume-05/billing-status.json','effect':'Before new sign-in or inference, actual billing confirmation and exact permitted configuration are required. Offline reconciliation and synthetic no-model fixtures do not require paid spend.'},{'gate':'DiskCache host rejection and containment','source':'docs/phase0/execution/resume-05/cache-keys-host-block.json','effect':'Rejected serialized-key work must not be retried through other tools; no new payload/candidate experiment is proposed here.'}], 'independent_parent_review':'pending'}
(out/'reconciliation.json').write_text(json.dumps(record,indent=2)+'\n')
(out/'input-hashes.json').write_text(json.dumps(inputs,indent=2)+'\n')
verification={'status':'PASS for offline receipt reconciliation only','checks':checks,'input_files':len(inputs),'source_fixtures_sha_match':3,'historical_logs_sha_match':6,'named_nul_green_counts':nul_counts,'historical_tests_rerun':False,'all_inputs_unchanged':all(hashlib.sha256((root/p).read_bytes()).hexdigest()==d['sha256'] for p,d in inputs.items()),'task3_4_complete':False}
check(verification['all_inputs_unchanged'],'inputs changed during reconciliation')
(out/'verification.json').write_text(json.dumps(verification,indent=2)+'\n')
print(json.dumps(verification))
