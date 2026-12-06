"""Offline task 2.1 evidence mapping. Read JSON data; never load candidate code."""
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path('/home/mars/Desktop/projects/raggard')
OUT = Path(__file__).resolve().parent
PATHS = {
    'recovery': 'docs/phase0/execution/openspec-apply-01/recovery.json',
    'tasks': 'openspec/changes/rg-p0-deps/tasks.md',
    'design': 'openspec/changes/rg-p0-deps/design.md',
    'spec': 'openspec/changes/rg-p0-deps/specs/dependency-qualification/spec.md',
    'native_archives': 'docs/phase0/execution/resume-02/native-artifacts.json',
    'wheels': 'docs/phase0/dependency-results/wheel-artifacts/python-artifact-inventory.json',
    'selection': 'docs/phase0/dependency-results/wheel-artifacts/selected-wheels.json',
    'native': 'docs/phase0/execution/resume-05/native/run-03/inventory.json',
    'advisory_scope': 'docs/phase0/execution/resume-05/native-advisories/inventory-scope.json',
    'advisories': 'docs/phase0/execution/resume-05/native-advisories/advisory-summary.json',
    'native_report': 'docs/phase0/execution/resume-05/native/REPORT.md',
    'advisory_report': 'docs/phase0/execution/resume-05/native-advisories/REPORT.md',
    'disposition': 'docs/phase0/execution/resume-05/native-disposition-06/REPORT.md',
    'sqlite_license': 'docs/phase0/dependency-results/sqlite-vec-license/REPORT.md',
    'sbom': 'docs/phase0/execution/resume-05/sbom/python-evaluation.cdx.json',
    'bindings': 'docs/phase0/execution/resume-05/sbom/artifact-bindings.json',
    'sbom_readme': 'docs/phase0/execution/resume-05/sbom/README.md',
    'sbom_validation': 'docs/phase0/execution/resume-05/sbom/validation.json',
    'handoff': 'docs/phase0/execution/resume-05/handoff-state.json',
    'dependencies': 'eval/manifests/dependencies.json',
    'architecture': 'ARCHITECTURE.md',
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(key):
    return json.loads((ROOT / PATHS[key]).read_text())


def ref(key, pointer=''):
    return {'path': PATHS[key], 'json_pointer': pointer} if pointer else {'path': PATHS[key]}


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def normalized(name):
    return re.sub(r'[-_.]+', '-', name).lower()


def write(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')


inputs = {k: {'path': p, 'sha256': digest(ROOT / p)} for k, p in PATHS.items()}
r, w, sel, n, scope, advisory, bom, bindings = [read(k) for k in
    ['recovery', 'wheels', 'selection', 'native', 'advisory_scope', 'advisories', 'sbom', 'bindings']]
recovery_by_name = {Path(x['path']).name: x for x in r['temporary_inputs']}
native_by_file = {x['filename']: (i, x) for i, x in enumerate(n['artifacts'])}
binding_by_name = {(normalized(x['name']), x['version']): x for x in bindings}
selection_by_name = {(normalized(x['name']), x['version']): x for x in sel['packages']}
rows = []
for i, p in enumerate(w['packages']):
    require(len(p['artifacts']) == 1, 'Expected one selected artifact per Python distribution')
    a = p['artifacts'][0]
    key = (normalized(p['name']), p['version'])
    b, s = binding_by_name[key], selection_by_name[key]
    ni, na = native_by_file[a['filename']]
    rr = recovery_by_name[a['filename']]
    require(a['downloaded_sha256'] == a['digests']['sha256'] == b['sha256'] == s['sha256'] == na['sha256'] == rr['expected'], 'Wheel hash agreement')
    require(a['filename'] == b['wheel'] == s['filename'], 'Wheel filename agreement')
    rows.append({
        'asset_id': p['purl'], 'kind': 'selected_evaluation_wheel', 'name': p['name'],
        'version': p['version'], 'filename': a['filename'], 'sha256': a['downloaded_sha256'],
        'temporary_path': rr['path'], 'payload_present_at_task_1_1': rr['exists'],
        'payload_present_at_task_2_1': Path(rr['path']).exists(),
        'historical_record_validation': a['record_validation'],
        'historical_license_evidence_status': a['license_evidence_status'],
        'notice_members': [{'member': name, 'sha256': v['sha256']} for name, v in a['license_files'].items()],
        'native_members': a['native_members'], 'vendored_paths': a['vendored_paths'],
        'native_vendored_closure': a['native_and_vendored_closure'],
        'qualification': 'not_granted', 'license_approval': 'unreviewed',
        'gap_ids': ['G-WHEEL', 'G-RESTORE'] + (['G-SQLITE'] if p['name'] == 'sqlite-vec' else []) + (['G-VENDOR'] if a['native_members'] or a['vendored_paths'] else []),
        'evidence': [ref('wheels', f'/packages/{i}/artifacts/0'), ref('native', f'/artifacts/{ni}')],
    })
for i, p in enumerate(read('native_archives')['records']):
    name = Path(p['archive']).name
    ni, na = native_by_file[name]
    rr = recovery_by_name[name]
    require(p['sha256'] == na['sha256'] == rr['expected'], 'Native hash agreement')
    rows.append({
        'asset_id': na['identity'], 'kind': 'selected_evaluation_native_archive',
        'name': p['package'], 'version': p['version'], 'filename': name, 'sha256': p['sha256'],
        'architecture': 'amd64', 'source_package': 'postgresql-16',
        'temporary_path': p['archive'], 'payload_present_at_task_1_1': rr['exists'],
        'payload_present_at_task_2_1': Path(p['archive']).exists(),
        'qualification': 'not_granted', 'license_approval': 'unreviewed',
        'gap_ids': ['G-NATIVE', 'G-VENDOR', 'G-RESTORE'] + (['G-PG', 'G-LLVM'] if p['package'] == 'postgresql-16' else []),
        'evidence': [ref('native_archives', f'/records/{i}'), ref('native', f'/artifacts/{ni}')],
    })

host_rows = []
for i, p in enumerate(scope['packages']):
    if p['scope'] == 'host_candidate':
        host_rows.append({**p, 'qualification': 'not_granted', 'runtime_linkage': 'not_observed',
            'identity_scope': 'historical_direct_loader_cache_candidates_only',
            'gap_ids': ['G-HOST', 'G-NATIVE'], 'evidence': [ref('advisory_scope', f'/packages/{i}')]})

def gap(gid, task_ids, owner, affected, missing, acceptance, sources):
    return {'id': gid, 'status': 'open', 'openspec_task_ids': task_ids,
        'proposed_owner_role': owner, 'affected_assets': affected,
        'required_next_evidence': missing, 'bounded_acceptance': acceptance,
        'evidence': [ref(s) for s in sources]}

gaps = [
    gap('G-RESTORE', ['2.2', '2.3', '2.4', '3.2', '3.3', '3.4'], 'Evaluation evidence custodian',
        'All 74 selected payloads and four disposable environment paths',
        'Recover the exact already-selected bytes and verify recorded hashes before dependent experiments. Reconstruct an environment only under its existing permitted task and guards.',
        'Exact input hashes and environment qualification recorded separately. No substitute versions or rerun of unchanged evidence.', ['recovery']),
    gap('G-PG', ['2.2'], 'PostgreSQL security evidence owner', 'Selected postgresql-16 server archive only',
        'Authoritative exact-version CVE-2026-6460 disposition or independently reviewed relevant fix plus source/build-to-binary provenance.',
        'Bind the conclusion to d60ae76fb862cd4cca7bfdcdcdcc271c5e1d75f6b7915305ce2d962735a4b666. Shared source does not establish libpq/client applicability. Remain unresolved absent evidence.', ['disposition', 'advisories']),
    gap('G-SQLITE', ['2.3'], 'Independent license reviewer', 'Selected sqlite-vec 0.1.9 wheel',
        'Artifact-specific notice and distribution obligation review using the recovered exact upstream source correspondence.',
        'Document an independently reviewed obligation disposition. Source correspondence alone cannot repair missing embedded wheel notices or grant acceptance.', ['sqlite_license', 'wheels']),
    gap('G-NATIVE', ['2.4'], 'Native dependency evidence owner with independent license/security review',
        'Three selected native archives and the historical direct host-library scope',
        'Exact artifact notice obligations and advisory dispositions, including source conflicts, derivative-build provenance, binary applicability and reachability limits.',
        'Address each selected binary and required notice with exact evidence. Preserve source discrepancies and unsupported systemd Pop build until resolved.', ['native', 'advisory_scope', 'advisories']),
    gap('G-HOST', ['2.4', '3.2'], 'Runtime linkage evidence owner',
        '43 historical candidates across 30 binary/architecture rows; seven uninspected /lib32 candidates',
        'Approved target execution context, required architecture and actual runtime linkage, recursive host dependencies and bounded permitted-path inventory.',
        'Separate required runtime assets from unused candidates without inferring loader precedence or current-host identity from historical records.', ['native', 'advisory_scope']),
    gap('G-LLVM', ['2.4'], 'PostgreSQL native evidence owner',
        'usr/lib/postgresql/16/lib/llvmjit.so requiring libLLVM-17.so.1',
        'Whether the selected execution path uses this optional module. If required, exact permitted LLVM artifact/version/hash and notice/advisory evidence.',
        'Record a supported applicability decision or exact identity. A missing loader candidate supplies no installed LLVM version.', ['native', 'advisories']),
    gap('G-VENDOR', ['2.4', '3.4'], 'Vendored-source evidence owner',
        'Static/vendored contents of all 74 archives, including 14 native-wheel packages and two DSPy declarations',
        'Artifact-linked component identities, source/build correspondence, notices and advisory coverage. Reconcile DSPy declared lm15 and model-metadata provenance against prior compatibility evidence.',
        'Retain unknown nested components explicitly. Two provenance files are declarations, not a complete vendored component inventory or reproducible build proof.', ['native', 'wheels']),
    gap('G-WHEEL', ['3.4', '4.1', '4.2', '6.1'], 'Python dependency governance owner',
        '71 selected wheel identities',
        'Independent selected-artifact obligation review and remaining advisory, compatibility, maintenance and replacement evidence using existing task scopes.',
        'Preserve exact artifact bindings and historical RECORD verification without equating them to publisher, license or security acceptance.', ['wheels', 'sbom_readme', 'dependencies']),
    gap('G-RUNTIME', ['2.5', '3.2', '5.1'], 'Runtime candidate evidence owner',
        'Deno, Pyodide and WASM candidate assets; target Python/OS execution baseline',
        'Explicit candidate scope, versions, platform builds, URLs/digests, full nested assets and licenses/notices/SBOM/advisories before selection freeze.',
        'Leave absent identities null. Historical collector interpreter identity does not select the product runtime. No runtime execution is authorized by this matrix.', ['native', 'dependencies', 'architecture']),
    gap('G-MODEL', ['2.5', '5.1'], 'Evaluation input owner',
        'Permitted model, tokenizer, embedding and model-associated files or hosted model revision',
        'Exact artifact or hosted revision identity, permitted use and data policy, license/notice/advisory evidence, embedding configuration and common-corpus identity. Actual billing confirmation before sign-in or prompts.',
        'Catalog string gpt-6.2-sol is an observation only. No model/embedding is frozen, paid evaluation stays at $0, and stopped/revoked OAuth remains reconciled separately.', ['handoff', 'dependencies']),
    gap('G-IMAGE', ['2.5', '5.1'], 'Deployment candidate evidence owner',
        'Container images, layers and service artifacts',
        'Explicit image/service candidate list, immutable digest and platform, base/layer manifests, package SBOM, notices and advisory review.',
        'No selected image digest is established by cited inventory. Create additional bounded work for uncovered assets before task 6.1 acceptance.', ['dependencies', 'sbom_readme']),
]

unknown_assets = [
    {'asset_family': family, 'selection_status': 'not_frozen_in_reviewed_evidence',
     'version': None, 'sha256_or_image_digest': None, 'license': None, 'qualification': 'not_granted',
     'gap_ids': [gid], 'evidence': [ref(source)]}
    for family, gid, source in [
        ('Deno/Pyodide/WASM runtime artifacts', 'G-RUNTIME', 'dependencies'),
        ('Target Python and OS runtime artifact set', 'G-RUNTIME', 'architecture'),
        ('Model and associated tokenizer/configuration artifacts or hosted revision', 'G-MODEL', 'handoff'),
        ('Embedding artifacts and configuration', 'G-MODEL', 'handoff'),
        ('Container images, layers and service artifacts', 'G-IMAGE', 'dependencies'),
    ]
]
resolutions = [d for m in n['native_members'] for d in m['resolution_candidates']]
counts = {
    'selected_wheels': len(w['packages']), 'selected_native_archives': len(read('native_archives')['records']),
    'selected_artifacts': len(rows), 'sbom_python_components': len(bom['components']),
    'sbom_dependency_edges': sum(len(x['dependsOn']) for x in bom['dependencies']),
    'native_elf_members': len(n['native_members']),
    'native_wheel_packages': sum(bool(p['artifacts'][0]['native_members']) for p in w['packages']),
    'wheel_elf_members': sum(x['artifact'].startswith('pkg:pypi/') for x in n['native_members']),
    'host_library_paths': len(n['host_libraries']), 'host_binary_architecture_rows': len(host_rows),
    'native_advisory_package_rows': len(scope['packages']), 'native_advisory_source_groups': advisory['source_groups'],
    'notice_records': len(n['notices']), 'wheel_notice_records': sum(len(p['artifacts'][0]['license_files']) for p in w['packages']),
    'vendored_declaration_records': len(n['vendored_components']), 'native_unresolved_records': len(n['unresolved']),
    'direct_dependency_observations': len(resolutions),
    'direct_candidate_counts': dict(Counter(str(len(d['candidates'])) if len(d['candidates']) < 2 else 'multiple' for d in resolutions)),
    'missing_selected_payload_paths': sum(not x['payload_present_at_task_2_1'] for x in rows),
    'missing_environment_paths': sum(not Path(p).exists() for p in r['environment_presence_only']),
    'unknown_or_unselected_asset_families': len(unknown_assets), 'bounded_gap_records': len(gaps),
}
require(counts['selected_wheels'] == counts['sbom_python_components'] == len(bindings) == 71, '71-component scope preserved')
require(len(rows) == 74 and len(host_rows) == 30, 'Selected and host scope preserved')
require({(normalized(c['name']), c['version']) for c in bom['components']} == set(binding_by_name), 'SBOM identity agreement')
require(set(native_by_file) == {x['filename'] for x in rows}, 'Native inventory artifact completeness')
require(counts['missing_selected_payload_paths'] == 74 and counts['missing_environment_paths'] == 4, 'Recheck missing input state')
task_ids = set(re.findall(r'- \[[ x]\] (\d+\.\d+) ', (ROOT / PATHS['tasks']).read_text()))
require(all(t in task_ids for g in gaps for t in g['openspec_task_ids']), 'OpenSpec task reference validity')
require(all(refrow['path'] in PATHS.values() for x in rows + host_rows + unknown_assets + gaps for refrow in x['evidence']), 'Evidence path validity')

matrix = {
    'schema_version': 1, 'task_id': 'RG-P0-DEPS-OPENSpec-2.1-ASSET-MATRIX',
    'openspec_task': 'rg-p0-deps:2.1', 'requirements': ['CORE-009', 'CORE-011', 'CORE-012', 'HUB-024'],
    'scope': 'Offline inventory and gap mapping only. All historical source evidence remains unchanged. No dependency acceptance.',
    'input_manifest': 'input-hashes.json', 'counts': counts,
    'selected_artifacts': rows, 'historical_host_package_rows': host_rows,
    'historical_host_path_inventory': ref('native', '/host_libraries'),
    'native_member_hashes_and_resolution_candidates': ref('native', '/native_members'),
    'historical_native_unresolved': n['unresolved'],
    'vendored_declarations': n['vendored_components'],
    'vendored_declarations_evidence': ref('native', '/vendored_components'),
    'unknown_or_unselected_assets': unknown_assets, 'gaps': gaps,
    'missing_environment_paths': [{'path': p, 'exists_at_task_1_1': v, 'exists_at_task_2_1': Path(p).exists()} for p, v in r['environment_presence_only'].items()],
    'sbom': {'evidence': ref('sbom'), 'bindings': ref('bindings'), 'components': 71,
             'scope': 'Python distributions only; original export unmodified; hashes and licenses absent in exported components; adjacent bindings carry exact wheel hashes'},
    'limits': ['Historical notices and advisory predicates are not legal or vulnerability clearance.',
        'Host identities and hashes are historical; this task performs no live host inventory or candidate execution.',
        'Direct loader-cache candidates do not prove runtime linkage, architecture applicability or recursive dependency closure.',
        'Unknown versions, licenses and digests remain null. Unselected assets are not qualified.',
        'Follow-up owner roles are bounded proposals for lead assignment, not evidence that work is assigned or accepted.'],
}
write('input-hashes.json', inputs)
write('coverage-matrix.json', matrix)
require(inputs == {k: {'path': p, 'sha256': digest(ROOT / p)} for k, p in PATHS.items()}, 'Source inputs unchanged during mapping')
write('verification.json', {
    'command': 'python3 -I -B /tmp/raggard-openspec-apply-01/asset-matrix/build_matrix.py',
    'status': 'PASS', 'counts': counts,
    'checks': ['21 source file hashes recorded and unchanged during mapping', '71 wheel identities and hashes agree across wheel inventory, selection, native inventory, SBOM bindings and task 1.1 recovery',
        '3 native archive hashes agree across original ledger, native inventory and recovery',
        '71 normalized SBOM name/version pairs match bindings', '74 selected filenames exactly cover native inventory artifacts',
        '74 selected payload paths and four environment paths remain absent', 'All follow-up task IDs exist in OpenSpec checklist', 'Evidence paths reference hashed inputs'],
    'not_run': ['candidate or product tests', 'schema-validation replay of historical SBOM', 'network requests', 'package installs', 'payload experiments', 'provider calls', 'legal acceptance', 'vulnerability clearance'],
    'inspection_note': 'An exploratory JSON summary assumed artifact-bindings.json was an object and exited 1 with AttributeError. It is a list; explicit shape handling corrected the read. The first matrix generation exited 1 when sort_keys compared mixed integer/string count keys. String keys corrected serialization. Neither failure changed source evidence or executed candidate code.',
})
print(json.dumps({'status': 'PASS', 'counts': counts}, indent=2))
