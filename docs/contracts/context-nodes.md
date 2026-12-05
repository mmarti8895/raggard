# Context node and compilation contract

Status: proposed. Covers SCN-01 through SCN-08 and companion section 5. A node is a governed capability definition, not a graph vertex or model.

## Package and registry

The canonical namespace is `raggard/v1alpha1`. `kind` is `ContextNode`. Metadata includes immutable ID, exact semantic version, owner, description and tags. Specification includes core compatibility, input/output schema files, reviewed instructions, evidence/reference selectors, resource aliases with required flags/operations/freshness, tool allowlist, deterministic rules, optional model profile, reducing budgets, memory policy, workflow ports, fixture references and `sideEffects: none`.

Registry metadata adds package digest, signer/reviewer, review/test receipts, lifecycle and publication revision. Resolve aliases through tenant-administered bindings. A package cannot grant itself a resource. Import accepts only bounded declarative YAML and referenced local package files. Reject YAML object tags, aliases that exceed limits, duplicate keys, path escape, symbolic-link escape, remote schema resolution and executable directives. Do not execute rules as Python or JavaScript.

Lifecycle is draft, validated, review, published, deprecated, retired. Validation and fixture tests bind to the exact package digest and binding/policy revision used. Editing a draft invalidates its receipts. Publication checks reviewer authority and separation-of-duty policy. Published payloads never change. Active aliases use optimistic revision updates. Rollback changes the active pointer, not historical runs. Retired/disabled versions deny new invocation and subsequent in-flight operations.

`NodeInvocation` contains node ID, exact version or active alias, typed input and budget reductions. It accepts no principal, tenant, scope, grant, provider credential or privileged instruction override. Resolve node version, binding revision and configuration atomically at acceptance. Record source snapshots when available and live read timestamps/revisions otherwise. Pinning never freezes permission.

## Compiler output

`ContextEnvelope` is a new immutable value per attempt. It contains mandatory platform policy, approved tenant policy, selected reviewed node instructions, task input, authorized evidence, mapped predecessor fields and authorized scoped memory. The last four are data sections with explicit trust labels. It also contains section token allocations, provenance links and configuration hash. Private provider state and mutable scratch are not stored in the engine singleton.

Instruction precedence is platform security, tenant policy, reviewed node instructions, task instructions. More restrictive rules win mechanically. Contradictory rules at the same level fail validation or require review. Prompt ordering does not enforce permissions. The broker remains authoritative even when a model ignores the prompt.

Mandatory security/policy sections cannot be shortened to fit the context window. If they do not fit, compilation fails before provider dispatch. Evidence may be shortened only with original locator/hash, excerpt offsets and a warning. Missing required evidence produces insufficient evidence, not a fabricated result. A generic query has no selected node, performs no node instruction loading and has the same deterministic route, evidence and envelope hashes before and after unrelated publication.

Recursive reasoning inherits the selected node, source allowlist, restrictions and shared budget. It cannot select other nodes or create new provider sessions outside its isolation domain. Provider conversation IDs are scoped to tenant/run/node attempt. Pooling transport connections is permitted; sharing conversation state is not.

## Memory, cache and derived output

Durable node memory is disabled by default. An opt-in write requires typed validation, source evidence, current write permission and retention. The key includes tenant, node, authorized principal or explicit sharing-policy identity, namespace, version-compatibility policy and retention class. No `global_memory_write` or policy-edit tool exists. A tenant-policy change uses its separate human approval path. Workflow scratch is keyed by tenant/run/node attempt and expires.

Temporal source facts are separate from retained node memory. Temporal history and graph integration remain P1. P0 enforces namespaces and disabled-write behavior even when temporal history is unavailable. Required missing historical data yields an explicit insufficient result.

Cache keys include tenant, principal/sharing policy, current policy/grant revisions, source versions, node version/hash, binding revision, output schema hash, model configuration, route, query and relevant workflow input hash. Reauthorize on every hit. Cache is optional P1; safe cache behavior is mandatory wherever caching exists, including upstream adapters.

Derived fields carry source dependencies. If field-level lineage is incomplete, label the whole result with the union of contributing sources. Revoking any contributing source withholds the whole result unless a separately validated redaction can remove every dependent claim. Removing citation IDs while retaining derived text is not safe redaction.

## Discovery and authoring

P0 catalog filtering supports domain, types, owner, lifecycle, resource health and required permissions without exposing inaccessible nodes or resources. Return minimal metadata and schema, then fetch full definition only for the selected authorized node. Explicit invocation is the default. P1 automatic selection uses deterministic tags/types before a typed model suggestion; confidence and required inputs must pass. Ambiguity returns authorized candidates. No silent cross-domain fallback.

The authoring UI supports guided form and YAML editing, fixtures, version diff, dependency health, test receipts, publish approval, audit and rollback through control-plane APIs. Publishing does not require core source changes, fine-tuning, global reindex or restart. Publication/rollback visibility must meet the five-second target.
