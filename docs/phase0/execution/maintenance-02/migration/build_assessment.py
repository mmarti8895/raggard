"""Derive a scoped architectural risk assessment without loading candidate code."""
import hashlib
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

root = Path('/home/mars/Desktop/projects/raggard')
out = Path(__file__).resolve().parent
mapping_path = root / 'docs/phase0/execution/maintenance-02/coverage/mapping.json'
sbom_path = root / 'docs/phase0/execution/resume-05/sbom/python-evaluation.cdx.json'
mapping = json.loads(mapping_path.read_text())
sbom = json.loads(sbom_path.read_text())
references = ['ARCHITECTURE.md', 'docs/adr/0007-adoption-and-runtime.md',
              'docs/adr/0008-postgresql-local-evaluation.md', 'docs/contracts/README.md',
              'docs/contracts/domain.md', 'docs/contracts/interfaces.md',
              'docs/contracts/context-nodes.md', 'docs/contracts/workflows.md',
              'docs/contracts/database.md', 'docs/contracts/connectors.md',
              'docs/phase0/dependency-results/dependencies/maintenance-review.md',
              str(mapping_path.relative_to(root)), str(sbom_path.relative_to(root))]
references += ['docs/phase0/execution/postgres-local-01/REPORT.md']
references += [entry['reference']['path'] for entry in mapping['vendored_scope']]
references += [entry['source_reference']['path'] for entry in mapping['native_candidates']]
inputs = {p: hashlib.sha256((root / p).read_bytes()).hexdigest() for p in references}

classes = {
 'database_driver': {
  'packages': 'aiosqlite psycopg psycopg-pool',
  'boundary': 'adapters database repository and pool implementation; transaction ownership stays in domain services',
  'replacement_cost': 'medium conditional estimate',
  'rationale': 'SQL parameter/type adaptation, transaction lifetime and cancellation/reset behavior differ even when public result records remain stable.',
  'api_schema_risk': 'Parameter adaptation, exception classification, async cancellation and pool callbacks are observable.',
  'durable_state_risk': 'A driver-only change need not rewrite stored rows, but failed reset/transaction semantics can leak tenant state or lose atomic publication.',
  'verification': 'Run parameter/type, transaction rollback, cancellation, prepared-statement, pool-reuse, tenant reset and denied-tenant cases on both real adapters.',
  'refs': ['docs/contracts/database.md', 'docs/contracts/domain.md']},
 'derived_vector_index': {
  'packages': 'sqlite-vec',
  'boundary': 'knowledge retrieval/index adapter; canonical evidence and source bytes remain outside the index',
  'replacement_cost': 'medium-to-high conditional estimate',
  'rationale': 'A different vector engine changes SQL operators, encoding, distance semantics and rebuild procedure; a derived index must be reconstructible.',
  'api_schema_risk': 'Vector dimensions, scores, ordering/ties and filtering semantics can change.',
  'durable_state_risk': 'Vector tables/index files require canonical export or rebuild; no native index-format portability is assumed.',
  'verification': 'Rebuild from tenant-scoped canonical vectors/IDs and compare exact filter/namespace behavior, deterministic ranking fixtures and export/reload results.',
  'refs': ['ARCHITECTURE.md', 'docs/contracts/database.md', 'docs/contracts/domain.md']},
 'workflow_runtime': {
  'packages': 'langgraph langgraph-prebuilt',
  'boundary': 'workflows engine adapter behind Raggard WorkflowVersion, run state and scoped broker',
  'replacement_cost': 'high conditional estimate for in-flight runs; medium for completed canonical results',
  'rationale': 'Scheduling, interrupt/resume, retries, tool dispatch and state serialization must preserve the owned workflow contract.',
  'api_schema_risk': 'Graph state and prebuilt agent APIs must not become public Raggard inputs or grant implicit tool authority.',
  'durable_state_risk': 'Live checkpoints, pending approvals, consumed budgets and lease fences need a tested migration/replay strategy.',
  'verification': 'Compare narrow DAG and candidate on crash/replay, cancellation, approval expiry/revocation, consumed-budget retention, exactly scoped mappings and no implicit context handoff.',
  'refs': ['docs/contracts/workflows.md', 'docs/contracts/domain.md', 'docs/adr/0007-adoption-and-runtime.md']},
 'checkpoint_storage': {
  'packages': 'langgraph-checkpoint langgraph-checkpoint-postgres langgraph-checkpoint-sqlite',
  'boundary': 'workflow checkpoint adapter; Raggard owns tenant/run/version identity and accepted durable semantics',
  'replacement_cost': 'high conditional estimate for live state',
  'rationale': 'Core serializer/checkpoint semantics and database adapter versions form one composition; changing only an adapter may not change shared validation.',
  'api_schema_risk': 'Checkpoint IDs, namespace syntax, serializers and version fields may be package-visible.',
  'durable_state_risk': 'Opaque checkpoint bytes are not a stable portability format; in-flight workflow and approval state cannot be silently discarded.',
  'verification': 'Use pinned core-plus-adapter combinations; export/reload canonical state and test malformed namespaces, tenant isolation, crash recovery, interrupt/replay and consumed-budget preservation.',
  'refs': ['docs/contracts/workflows.md', 'docs/contracts/database.md', 'docs/adr/0007-adoption-and-runtime.md']},
 'workflow_protocol_client': {
  'packages': 'langgraph-sdk langchain-protocol',
  'boundary': 'optional remote workflow/protocol adapter; no automatic remote service adoption',
  'replacement_cost': 'medium conditional estimate; high if remote state becomes authoritative',
  'rationale': 'Wire events, streaming resumption and remote-run lifecycle must translate to owned workflow operations.',
  'api_schema_risk': 'Protocol events and SDK types cannot escape into public domain signatures.',
  'durable_state_risk': 'Remote run handles/checkpoint ownership can create an additional migration boundary if enabled; currently no such adoption is accepted.',
  'verification': 'Use synthetic protocol fixtures and permitted endpoint doubles for event ordering, cancellation/reconnect, current authorization and no hidden network dispatch.',
  'refs': ['docs/contracts/workflows.md', 'docs/contracts/interfaces.md', 'docs/contracts/README.md']},
 'reasoning_adapter': {
  'packages': 'dspy gepa langchain-core',
  'boundary': 'Reasoner and policy-checked model gateway; broker and shared budget remain authoritative',
  'replacement_cost': 'medium conditional estimate; high if framework programs become durable/public formats',
  'rationale': 'Prompt/program representation, callbacks, retries and optimizer behavior differ; model independence requires owned request/results.',
  'api_schema_risk': 'Framework signatures, model/provider configuration and optimization traces must remain private.',
  'durable_state_risk': 'Saved framework programs or pickles create version-coupled state; canonical configuration/results need independent export.',
  'verification': 'Use synthetic model engines to compare nested/retry/stream accounting, cancellation, node-scoped context and absence of unauthorized provider/cache/serializer paths.',
  'refs': ['docs/contracts/domain.md', 'docs/contracts/context-nodes.md', 'docs/adr/0007-adoption-and-runtime.md']},
 'mcp_transport': {
  'packages': 'mcp mcp-types',
  'boundary': 'authenticated MCP gateway and connector translation into the same domain operations as REST/SDK',
  'replacement_cost': 'medium conditional estimate',
  'rationale': 'Protocol framing/types are replaceable, but issuer/audience/resource negotiation and parity carry substantial verification cost.',
  'api_schema_risk': 'Wire schema and status translation must preserve the contract while administrative mutation stays absent from default model tools.',
  'durable_state_risk': 'Transport implementation should not own durable workflow state; session/token semantics must expire or migrate safely.',
  'verification': 'Run equivalent synthetic HTTP/MCP/SDK operations plus wrong-audience/resource, stale authorization, schema, cancellation and hidden-resource denial controls.',
  'refs': ['docs/contracts/interfaces.md', 'docs/contracts/connectors.md', 'docs/contracts/README.md']},
 'http_server': {
  'packages': 'fastapi starlette uvicorn sse-starlette websockets python-multipart',
  'boundary': 'HTTP/ASGI, streaming and upload adapters; business operations remain framework-free',
  'replacement_cost': 'medium conditional estimate',
  'rationale': 'Middleware ordering, parsing, disconnect/cancellation and streaming behavior affect authentication and observable transport semantics.',
  'api_schema_risk': 'Status codes, OpenAPI, request validation, origin/CSRF behavior and stream events must remain compatible.',
  'durable_state_risk': 'Framework sessions/queues must not become canonical store; reconnect/idempotency must not duplicate durable work.',
  'verification': 'Compare transport parity, malformed/body-size boundaries, multipart limits, disconnect cancellation, SSE replay/minimization, CSRF/CORS and idempotent acceptance.',
  'refs': ['docs/contracts/interfaces.md', 'docs/contracts/README.md']},
 'http_client': {
  'packages': 'h11 httpcore httpcore2 httpx httpx2 requests requests-toolbelt urllib3',
  'boundary': 'outbound connector/model transport implementation inside the authorized adapter',
  'replacement_cost': 'medium conditional estimate',
  'rationale': 'TLS, redirects, proxy/environment trust, retries, connection pooling and streaming differ; changing a transitive transport often requires parent-library support.',
  'api_schema_risk': 'URL normalization, headers, encodings, timeout/error taxonomy and streaming cancellation may change.',
  'durable_state_risk': 'No durable application state should be transport-owned; retries must not duplicate accepted work or reset accounting.',
  'verification': 'Test explicit endpoint allowlists, redirect/rebinding denial, no credential forwarding, TLS failure, bounded bodies, cancellation and counted retry behavior with synthetic endpoints.',
  'refs': ['docs/contracts/connectors.md', 'docs/contracts/domain.md', 'docs/contracts/interfaces.md']},
 'async_runtime': {
  'packages': 'anyio sniffio',
  'boundary': 'adapter concurrency implementation; Raggard owns deadlines, cancellation and durable state',
  'replacement_cost': 'medium-to-high conditional estimate if runtime assumptions spread across adapters',
  'rationale': 'Cancellation scopes, task groups and sync/async bridging have behavior beyond a function signature.',
  'api_schema_risk': 'Backend detection and task/cancellation semantics can affect every async parent.',
  'durable_state_risk': 'A cancelled worker must not publish late state or leave leases/resources active.',
  'verification': 'Run cancellation, timeout, child-task cleanup, no pending task/resource leakage and durable-fence rejection across every affected async parent.',
  'refs': ['docs/contracts/domain.md', 'docs/contracts/workflows.md']},
 'schema_validation': {
  'packages': 'pydantic pydantic-core annotated-types attrs jsonschema jsonschema-specifications referencing rpds-py typing-extensions typing-inspection annotated-doc',
  'boundary': 'schema/transport validation and internal typed adapter records; owned public contracts remain independent',
  'replacement_cost': 'medium conditional estimate; high where validation semantics are public or persisted',
  'rationale': 'Coercion, defaults, aliases, errors, JSON Schema dialects and runtime typing can change accepted data without a field-name change.',
  'api_schema_risk': 'Security-sensitive unknown fields, reference resolution, serialization and compatibility rules are contract-visible.',
  'durable_state_risk': 'Persisted manifests/results require schema-version and canonical serialization compatibility; library class instances are not the storage contract.',
  'verification': 'Replay canonical accepted/rejected fixtures including duplicate/unknown fields, bounded depth, no remote references, alias/coercion edges, schema generation and round-trip compatibility.',
  'refs': ['docs/contracts/README.md', 'docs/contracts/interfaces.md', 'docs/contracts/context-nodes.md']},
 'structured_transforms': {
  'packages': 'json-repair jsonpatch jsonpointer',
  'boundary': 'bounded structured-data transformation adapter before owned validation/publication',
  'replacement_cost': 'medium conditional estimate',
  'rationale': 'Repair and path/patch interpretation can silently alter a model result or mutation target.',
  'api_schema_risk': 'Pointer escaping, array operations, malformed input and repair outcomes must not bypass declared schemas or security field restrictions.',
  'durable_state_risk': 'Persist canonical validated values and provenance, not opaque repair artifacts; immutable revisions must not be edited in place.',
  'verification': 'Use fixed malformed JSON, RFC pointer/patch edge fixtures, budgeted repair retries and protected-field denial cases; compare literal canonical results.',
  'refs': ['docs/contracts/domain.md', 'docs/contracts/context-nodes.md', 'docs/contracts/interfaces.md']},
 'serialization': {
  'packages': 'orjson ormsgpack pyyaml cloudpickle',
  'boundary': 'explicit codec at package/configuration/checkpoint adapter boundary',
  'replacement_cost': 'medium for canonical structured formats; high for opaque Python-object state',
  'rationale': 'Codec replacement can change bytes, type interpretation and ability to safely load existing state.',
  'api_schema_risk': 'Numbers, timestamps, keys, duplicate fields, custom object hooks and YAML tags require bounded explicit semantics.',
  'durable_state_risk': 'Pickled Python objects and framework-specific binary payloads are version-coupled and cannot be assumed portable; untrusted object deserialization is not authorized.',
  'verification': 'Round-trip canonical fixtures and reject executable tags/object hooks, excessive expansion/depth and unknown types; test export/reload independently of old codec.',
  'refs': ['docs/contracts/context-nodes.md', 'docs/contracts/database.md', 'docs/contracts/README.md']},
 'crypto_identity': {
  'packages': 'cryptography pyjwt certifi truststore',
  'boundary': 'credential/TLS/identity adapter; policy derives authority and owns secret-reference semantics',
  'replacement_cost': 'high verification burden; implementation effort remains unmeasured',
  'rationale': 'Cryptographic and trust-store semantics can change accepted identities or decryptability even when public APIs look equivalent.',
  'api_schema_risk': 'Allowed algorithms, issuer/audience/resource, expiry, trust roots and certificate verification must remain fail-closed.',
  'durable_state_risk': 'Key/ciphertext formats and rotation/recovery can require a separately approved migration; never replace maintained cryptography with custom primitives.',
  'verification': 'Use synthetic keys/tokens/certificates for algorithm confusion, issuer/audience/resource/expiry denial, TLS trust and key rotation/recovery compatibility.',
  'refs': ['docs/contracts/database.md', 'docs/contracts/interfaces.md', 'docs/contracts/connectors.md']},
 'native_support': {
  'packages': 'cffi pycparser',
  'boundary': 'native interface/build support owned by the importing adapter dependency',
  'replacement_cost': 'medium-to-high conditional estimate through parent dependency changes',
  'rationale': 'Native ABI and build/runtime coupling usually prevent substituting an unrelated package at the lockfile alone.',
  'api_schema_risk': 'FFI layout, parser/compiler assumptions and platform builds may alter parent behavior.',
  'durable_state_risk': 'No independent application state is intended, but failed native behavior can corrupt parent codec/crypto/storage output.',
  'verification': 'Rebuild or select supported parent wheels for each target platform; verify ABI/load paths and run the parent cryptographic/codec/driver behavioral contracts.',
  'refs': ['ARCHITECTURE.md', 'docs/adr/0007-adoption-and-runtime.md']},
 'content_utilities': {
  'packages': 'charset-normalizer idna regex uuid-utils xxhash zstandard',
  'boundary': 'normalization, identifier and binary-format adapter utilities',
  'replacement_cost': 'medium conditional estimate; high if bytes/IDs have become persisted identity',
  'rationale': 'Encoding, Unicode matching, hostname normalization, UUID variants, hashes and compression formats can change stable outputs.',
  'api_schema_risk': 'Identifier/URL/text interpretation and resource limits must remain explicit; package names do not establish equivalent algorithms.',
  'durable_state_risk': 'Canonical IDs and content hashes cannot silently change. xxhash cannot replace the contract-required SHA-256 evidence hash. Compressed data needs versioned decode/rebuild paths.',
  'verification': 'Compare Unicode/URL/ID/hash literal fixtures, bounded decompression and regex limits, malformed input denial and stored-byte decode/re-encode behavior.',
  'refs': ['docs/contracts/domain.md', 'docs/contracts/connectors.md', 'docs/contracts/database.md']},
 'telemetry': {
  'packages': 'langsmith opentelemetry-api',
  'boundary': 'optional telemetry/evaluation adapter; required audit stays in Raggard durable services',
  'replacement_cost': 'medium conditional estimate',
  'rationale': 'Exporter/context instrumentation and evaluation trace formats can couple parent frameworks or leak data unless narrowly mediated.',
  'api_schema_risk': 'Context propagation, logging API compatibility and instrumentation hooks can affect requests; upstream telemetry types must not become result contracts.',
  'durable_state_risk': 'External traces must not be the only record of required audit/provenance; no telemetry endpoint is authorized by package presence.',
  'verification': 'Use local synthetic exporters to test redaction, tenant context separation, disabled-network mode, exporter failure and preservation of required audit admission.',
  'refs': ['docs/contracts/database.md', 'docs/contracts/domain.md', 'ARCHITECTURE.md']},
 'cache': {
  'packages': 'diskcache cachetools',
  'boundary': 'optional non-authoritative cache adapter; scope/revocation remains owned by policy and context services',
  'replacement_cost': 'medium if truly ephemeral; high if persisted Python objects become authoritative',
  'rationale': 'Eviction, key construction, concurrent access and disk codecs affect isolation even when caching is optional.',
  'api_schema_risk': 'No cache library may supply effective tenant scope or reuse stale grants.',
  'durable_state_risk': 'Non-authoritative cache data should be safely rebuildable; migration must not import untrusted pickle/object formats or retain cross-tenant entries.',
  'verification': 'Prove disabled-cache paths stay unused; if separately enabled, compare scoped keys, revocation, concurrent/rollback behavior, quotas and canonical codec/rebuild behavior without bypassing the recorded host restriction.',
  'refs': ['docs/contracts/context-nodes.md', 'docs/phase0/dependency-results/dependencies/maintenance-review.md']},
 'retry': {
  'packages': 'tenacity',
  'boundary': 'bounded retry helper behind execution admission and accounting',
  'replacement_cost': 'medium conditional estimate',
  'rationale': 'Retry predicates/backoff/async cancellation can create additional attempts that must share the root ledger.',
  'api_schema_risk': 'Error classification and stop conditions change externally observed behavior and cost.',
  'durable_state_risk': 'Retries must not duplicate accepted mutations, reset consumed budget or publish after cancellation.',
  'verification': 'Count synthetic dispatches on transient/permanent errors, timeout, nested retry and cancellation; require unchanged root budget and idempotency semantics.',
  'refs': ['docs/contracts/domain.md', 'docs/contracts/workflows.md']},
 'cli': {
  'packages': 'click tqdm',
  'boundary': 'CLI/evaluation presentation adapter',
  'replacement_cost': 'bounded-to-medium conditional estimate',
  'rationale': 'Argument parsing, exit codes and output channels can change automation even though domain operations remain stable.',
  'api_schema_risk': 'Command syntax, JSON output, errors and progress output must not expose secrets or contaminate machine-readable streams.',
  'durable_state_risk': 'CLI must preserve generated idempotency keys for a logical invocation; progress UI is not durable evidence.',
  'verification': 'Invoke actual CLI with accepted/denied/partial/error fixtures; compare exit codes and JSON, credential input boundaries and stdout/stderr separation.',
  'refs': ['docs/contracts/interfaces.md']},
 'environment_metadata': {
  'packages': 'packaging distro',
  'boundary': 'dependency/environment interpretation inside tooling or parent adapter',
  'replacement_cost': 'bounded-to-medium conditional estimate',
  'rationale': 'Version/specifier/platform parsing affects selected wheels or behavior branches despite a small API surface.',
  'api_schema_risk': 'Do not treat inferred OS/version as an authorization or compatibility guarantee.',
  'durable_state_risk': 'Record exact environment/artifact IDs rather than mutable heuristic labels; no runtime data migration is implied.',
  'verification': 'Compare version/marker/platform edge fixtures and locked-resolution identity on supported targets; rerun affected parent admission/compatibility cases.',
  'refs': ['docs/adr/0007-adoption-and-runtime.md', 'ARCHITECTURE.md']},
}

pin_by_name = {p['name']: p for p in mapping['packages']}
class_by_name = {}
for class_id, record in classes.items():
    record['packages'] = record['packages'].split()
    record['estimate_status'] = 'qualitative architecture estimate; not measured, implemented or approved'
    for name in record['packages']:
        assert name not in class_by_name, name
        class_by_name[name] = class_id
assert set(pin_by_name) == set(class_by_name), (set(pin_by_name) - set(class_by_name), set(class_by_name) - set(pin_by_name))
ref_to_name = {c['bom-ref']: re.sub(r'[-_.]+', '-', c['name']).lower() for c in sbom['components']}
parents = {name: [] for name in pin_by_name}
edges = 0
for dependency in sbom['dependencies']:
    if dependency['ref'] not in ref_to_name:
        continue
    parent = ref_to_name[dependency['ref']]
    for child_ref in dependency['dependsOn']:
        assert child_ref in ref_to_name
        child = ref_to_name[child_ref]
        parents[child].append(parent)
        edges += 1
assert edges == 132

notes = {
 'aiosqlite': 'Selected via the SQLite checkpoint path. Replacing the bridge requires that parent adapter to support the new connection/cancellation interface.',
 'psycopg': 'Selected direct driver. Preserve independently recorded prepared-statement and cancellation findings; maintainer activity does not retire them.',
 'psycopg-pool': 'Pool publishes independently of the driver. Pool reset/close/cancellation behavior needs its own exact-version tests.',
 'sqlite-vec': 'The SQLite checkpoint parent imports the native extension. Replacing its SQL/vector behavior may require replacing the parent storage path, not removing one wheel.',
 'langgraph-checkpoint-sqlite': 'Reconcile shared checkpoint version with SQLite adapter release notes; an adapter release label alone does not prove shared validation missing or present.',
 'langgraph-checkpoint-postgres': 'Backend and core checkpoint versions must be tested as a composition; namespace and pool proof are separate from replacement/export proof.',
 'langgraph-prebuilt': 'Prebuilt agent/tool execution must not acquire new permissions, bypass the broker or become an implicit workflow model.',
 'langgraph-sdk': 'A client SDK in the lock does not authorize a remote LangGraph service. Confirm disabled/unselected remote paths remain unused.',
 'langchain-protocol': 'A wire-type package is distinct from langchain-core and hosted API release streams.',
 'dspy': 'Keep vendored lm15, model metadata, DiskCache and cloudpickle update paths explicit. Export canonical results/configuration rather than opaque saved programs.',
 'gepa': 'Optimizer/model-reflection loops must count every dispatch and use synthetic engines under the current zero-paid-evaluation constraint.',
 'mcp-types': 'Wire types and the runtime SDK are separate package streams despite a shared repository; verify schema and negotiation together.',
 'fastapi': 'Keep request/dependency-injection objects in transport adapters. Selected telemetry compatibility and new release availability are separate observations.',
 'websockets': 'Package presence does not select an additional public WebSocket interface. Parent usage and cancellation/size controls still require qualification.',
 'python-multipart': 'Upload parser substitutions require bounded body/part/header cases before resource ingestion acceptance.',
 'httpx2': 'Keep this distinct from httpx; source identity and parent import paths differ even when descriptions look similar.',
 'httpcore2': 'Keep this distinct from httpcore; do not collapse both into one interchangeable HTTP implementation.',
 'cloudpickle': 'Opaque executable Python serialization is not an accepted public or durable interchange format; removing it requires proving the DSPy path stays unused or replacing that path.',
 'pyyaml': 'Node packages permit bounded declarative YAML only. Custom tags, object construction, alias expansion and duplicate keys must remain denied.',
 'cryptography': 'Native build/provider changes require parent PyJWT and any future secret-storage qualification; no custom cryptographic replacement is proposed.',
 'pyjwt': 'Decoded claims are not authority until exact algorithm/issuer/audience/resource/expiry checks and current policy pass.',
 'certifi': 'Bundled CA updates and truststore OS-root behavior are not identical policies; a swap needs explicit trust-boundary fixtures.',
 'truststore': 'Native system roots can vary by host; preserve the approved TLS policy rather than assuming certifi equivalence.',
 'xxhash': 'The contract explicitly uses SHA-256 for evidence content. This helper cannot silently replace that evidence digest.',
 'uuid-utils': 'Existing opaque canonical identifiers must not be rewritten merely to substitute a UUID implementation.',
 'zstandard': 'Changing compression implementation requires limits and existing-format decode/recovery proof; compressed data is not a trusted input boundary.',
 'langsmith': 'External telemetry/evaluation is not authorized by the lock. Use a disabled/local synthetic path until separate egress and account decisions pass.',
 'opentelemetry-api': 'API instrumentation is not the required durable audit store. Preserve independent FastAPI compatibility evidence and exporter-failure semantics.',
 'diskcache': 'Prior review records higher continuity risk and unresolved security/containment work. No stable-project exemption, cache fork or blocked experiment retry is approved.',
 'cachetools': 'In-memory memoization must not become a global cross-tenant context or stale-authorization cache.',
 'tenacity': 'A parent retry helper cannot mint fresh budget or hide provider attempts from accounting.',
}

rows = []
for pin in mapping['packages']:
    name = pin['name']; metadata = root / pin['metadata_path']; digest = hashlib.sha256(metadata.read_bytes()).hexdigest()
    assert digest == pin['metadata_sha256'], name
    inputs[pin['metadata_path']] = digest
    info = json.loads(metadata.read_text())['info']
    ancestry = set(); pending = list(parents[name])
    while pending:
        ancestor = pending.pop()
        if ancestor in ancestry: continue
        ancestry.add(ancestor); pending.extend(parents[ancestor])
    roots = sorted(n for n in ancestry | {name} if pin_by_name[n]['direct'])
    class_id = class_by_name[name]; category = classes[class_id]
    rows.append({
        'name': name, 'version': pin['version'], 'asset_id': pin['asset_id'],
        'wheel_sha256': pin['wheel_sha256'], 'direct': pin['direct'], 'upstream_id': pin['upstream_id'],
        'declared_package_summary': info.get('summary'),
        'classification_basis': 'Pinned publisher metadata describes the package; approved contract defines the proposed boundary. Classification does not establish actual production usage.',
        'boundary_class': class_id, 'replacement_boundary': category['boundary'],
        'replacement_cost_estimate': category['replacement_cost'], 'estimate_status': category['estimate_status'],
        'declared_selected_parents': sorted(parents[name]), 'direct_candidate_roots': roots,
        'parent_edge_source': str(sbom_path.relative_to(root)),
        'dependency_change_route': ('Review direct candidate change and every selected dependent parent, with fresh lock/artifact qualification.' if pin['direct'] else 'Change or replace the importing parent dependency/adapter as needed; do not remove or substitute this transitive pin solely by editing the lock.'),
        'api_schema_migration_risk': category['api_schema_risk'],
        'durable_state_migration_risk': category['durable_state_risk'],
        'pin_specific_note': notes.get(name, 'Apply the class-specific contract fixtures to the actual importing parent paths; no runtime reachability or replacement has been demonstrated here.'),
        'continuity_risk_rule': 'Combine the separately dated maintenance dossier with this boundary cost. Repository activity or popularity alone cannot clear abandonment, release-delivery or replacement risk.',
        'next_verification': {'task': '4.2', 'description': category['verification'], 'prerequisites': ['Qualified exact replacement or changed-parent artifacts', 'Reviewed contract/manifest change where needed', 'Preserved current scope, security and approval gates'], 'status': 'unexecuted'},
        'evidence': [{'path': pin['metadata_path'], 'pointer': '/info/summary'}, {'path': str(mapping_path.relative_to(root)), 'pointer': '/packages/' + str(len(rows))}] + [{'path': p} for p in category['refs']],
        'production_adoption': False,
    })
assert len(rows) == 71 and sum(r['direct'] for r in rows) == 8

native = []
for candidate in mapping['native_candidates']:
    historical = candidate['selection_status'] == 'historical_selected_candidate'
    role = 'server' if candidate['name'] == 'postgresql-16' else 'client_tools' if candidate['name'] == 'postgresql-client-16' else 'client_library'
    native.append({**candidate, 'role': role,
      'replacement_boundary': 'database and connector adapters; canonical metadata transactions/RLS and recovery contracts remain owned by Raggard',
      'cost_estimate': 'high for a database-engine or durable-schema transition; medium conditional estimate for a same-major candidate requalification',
      'estimate_status': 'qualitative; no migration performed or approved',
      'api_schema_risk': 'SQL/types, driver ABI, prepared statements, pool behavior, extensions and index semantics require version-specific proof.',
      'durable_state_risk': 'Stored source/ACL/budget/checkpoint/audit state cannot be dropped or silently reinterpreted; restore must reconcile current revocation.',
      'baseline_guard': ('Retained 16.15 disposition remains unresolved. Do not run it merely because newer PostgreSQL is maintained.' if historical else '16.16 local smoke and signed-package verification do not requalify the old pinned suite or approve a baseline replacement.'),
      'next_verification': {'task': '4.2', 'description': 'After reviewed 16.16 manifest/contract selection, compare synthetic export/reload, transaction/RLS/namespace, cancellation/reset, index and operational recovery behavior. Keep task3.3 and task2.2 evidence distinct.', 'status': 'unexecuted'},
      'evidence': ['docs/contracts/database.md','docs/adr/0008-postgresql-local-evaluation.md','docs/phase0/execution/postgres-local-01/REPORT.md']})

vendor = []
for declaration in mapping['vendored_scope']:
    lm = 'lm15-provenance' in declaration['member']
    vendor.append({**declaration,
      'component': 'lm15 2.2.0 declared vendored code snapshot' if lm else 'LiteLLM 1.108.3 declared model-metadata snapshot',
      'replacement_boundary': 'DSPy reasoning/model-client adapter and its vendored update process',
      'cost_estimate': 'medium-to-high conditional estimate for patched vendored code' if lm else 'medium conditional estimate for data snapshot/update contract',
      'estimate_status': 'qualitative; declared provenance is not verified complete source correspondence',
      'update_path_risk': ('Upstream fixes may require DSPy integration plus reconciliation of declared downstream patches; an upstream tag alone cannot establish delivery into this wheel.' if lm else 'Snapshot refresh can alter provider/model metadata and price/capability assumptions independently of executable code; review exact data diff and attribution before refresh.'),
      'api_schema_risk': 'Model/provider request, retry, streaming, output and accounting semantics must stay behind the owned gateway.' if lm else 'Metadata field meaning, identifiers and unknown-price/capability handling can alter gateway admission or cost estimates.',
      'durable_state_risk': 'Version pinned configurations/results need an explicit compatibility record; vendor paths are not public durable formats.',
      'next_verification': {'task': '4.2', 'description': ('Verify source/patch correspondence and run synthetic provider-dispatch, retry/stream, cache/serializer and budget interception contracts before any update.' if lm else 'Diff exact metadata records, test unknown/changed pricing and model capabilities with synthetic fixtures, preserve pinned historical configuration and deny unsupported paid execution.'), 'related_qualification_tasks': ['2.4','3.4','5.1'], 'status': 'unexecuted'},
      'current_maintainer_or_delivery_verified': False,
      'evidence': ['docs/contracts/domain.md','docs/adr/0007-adoption-and-runtime.md', declaration['reference']['path']]})

result = {
 'schema_version': 1, 'task': 'RG-OPSX-DEPS-MAINT-02 / OpenSpec4.1 architectural risk contribution',
 'created_at_utc': datetime.now(timezone.utc).isoformat(),
 'scope': '71 pinned Python packages, six separate native candidate identities and two declared vendored snapshots. No runtime usage, empirical migration cost or dependency adoption is asserted.',
 'method': 'Hash-verified pinned metadata for role; retained Python SBOM for actual selected dependency edges; approved architecture/contract direction for boundaries; qualitative assessment of behavior/state that a replacement must preserve.',
 'limits': ['Costs are conditional architectural estimates, not elapsed-time estimates or measured migration results.', 'Direct and transitive pins remain evaluation candidates, not approved production dependencies.', 'Public maintenance and maintainer-response findings belong to the independently collected maintenance dossier; this assessment performs no network research.', 'Historical host-library rows are loader candidates; the migration of a selected OS/runtime needs separate exact platform/ABI qualification.'],
 'alternatives_considered': [
  {'option':'Retain current candidate behind owned boundary','tradeoff':'Avoids unsupported churn but leaves documented maintenance/security/delivery gaps open; cannot waive acceptance.'},
  {'option':'Use a compatible maintained release or changed parent dependency','tradeoff':'Can reduce known upstream gaps, but requires fresh exact artifact/lock checks and affected behavioral regressions; a release number is not acceptance.'},
  {'option':'Replace mechanism or disable an optional feature','tradeoff':'Can reduce reliance on an unsuitable dependency, but must preserve mandatory contract behavior; durable state and parent imports make this more than a package-name swap.'}],
 'classes': classes, 'packages': rows, 'native_candidates': native, 'vendored': vendor,
 'counts': {'python_pins':len(rows),'direct_pins':sum(r['direct'] for r in rows),'transitive_pins':sum(not r['direct'] for r in rows),'boundary_classes':len(classes),'selected_dependency_edges':edges,'native_candidates':len(native),'vendored_declarations':len(vendor)},
 'acceptance': {'task4_2_executed':False,'new_architecture_approved':False,'dependency_adoption':False,'security_waiver':False}
}
(out / 'assessment.json').write_text(json.dumps(result,indent=2)+'\n')
(out / 'input-hashes.json').write_text(json.dumps(inputs,indent=2)+'\n')
checks = {'status':'PASS','package_coverage':len(rows),'unique_package_keys':len({(r['name'],r['version']) for r in rows}),'class_partition_complete':set(class_by_name)==set(pin_by_name),'verified_pinned_metadata_hashes':len(rows),'selected_sbom_edges':edges,'input_hashes_unchanged':all(hashlib.sha256((root/p).read_bytes()).hexdigest()==h for p,h in inputs.items()),'all_next_verification_task4_2':all(r['next_verification']['task']=='4.2' for r in rows+native+vendor),'candidate_execution':False,'network_requests':0}
assert checks['input_hashes_unchanged'] and checks['all_next_verification_task4_2']
(out / 'verification.json').write_text(json.dumps(checks,indent=2)+'\n')
print(json.dumps(result['counts']))
