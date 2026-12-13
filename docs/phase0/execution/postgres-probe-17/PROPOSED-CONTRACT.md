# Proposed expected-denied capability probe contract

Status: proposed, awaiting owner approval. No implementation or qualification exception is active. Task RG-P0-PG-PROBE-17 contributes to RG-P0-DEPS/OpenSpec3.3 and CORE-009/011/012/HUB-024.

## Problem and evidence

[Bind16](../postgres-bind-16/REPORT.md) observes the exact selected urllib32.8.0 import-time IPv6 capability probe attempting an AF_INET6 bind to ::1 with port0. The guard blocks the attempt. urllib3 catches that exception and continues with a negative capability result. Current qualification treats every bind attempt as sticky fatal, so all index outcomes remain unaccepted.

## Proposed change

Retain unconditional denial of every socket.bind event. Add one explicit, bounded initialization step for the verified selected urllib3 module before the public index fixture runs. This step may classify exactly one blocked IPv6 capability probe as an expected denial. It grants no socket permission and does not remove, clear or overwrite the raw violation record.

The exception is to qualification classification, not permission to execute the operation. Outside the initializer, the existing sticky-failure rule applies. The initializer cannot remain open across arbitrary fixture execution, cannot nest, cannot repeat, and must close on every exit. A run with this observation must report it explicitly rather than claim zero attempted binds.

Qualification of the expected denial requires all of the following:

- The unchanged pinned host, exact selected wheel/installed bytes and verified trusted runner pass their existing proof before activation. No version or artifact substitution occurs.
- The runner enters one sealed initialization scope and imports the exact target `urllib3.util.connection` and its verified transitive closure under the existing guard. Import completion and module origin must be validated. Metadata alone is insufficient authority.
- Exactly one actual blocked bind is observed with a real socket, AF_INET6 family, ::1 address and port0. The nearest probe frame corresponds to the verified _has_ipv6 source. The frame is diagnostic corroboration, not cryptographic caller authentication.
- The denial is raised before the OS bind. urllib3's resulting capability value is observed as false after its own exception handling. The runner never monkeypatches socket.has_ipv6, HAS_IPV6 or vendor functions to manufacture this result.
- Capture contains both required nearest frames, urllib3/util/connection.py line127 _has_ipv6 and line137 module execution, for the frozen source version. Neither event overflow nor capture failure is allowed. Truncation beyond those nearest frames remains explicitly reported and supplies no claim about the omitted outer import chain. Unexpected/missing required provenance rejects classification.
- Every missing, extra, malformed, different or late bind, other forbidden event, import failure, incomplete initialization, proof mismatch or diagnostic failure remains fatal. Failed audit persistence also fails the run.
- Raw attempts and classification are both persisted. Existing native-operation audit limitations, exact Unix DSN binding and resource/cleanup controls remain explicit and unchanged.

## Verification required before native execution

Behavioral failing-before tests must prove real bind denial and exercise expected-denied completion plus missing, second, mismatched-address/family/port, malformed/socket-subclass, late, nested/repeated initialization, failed import, changed source, failed/overflowed diagnostics, audit-write failure and other forbidden-action controls. The public index fixture remains unchanged. Independent security/test review and source-pin verification precede one fresh exact-input qualification run; both interruption observations follow only if its normal prerequisite passes. Classification alone does not fix the separate async-flat dependency finding or complete OpenSpec3.3.

## Trust and approval limits

The initializer executes exact reviewed package code under the existing trusted-host/trusted-runner/static-input assumptions. Python code can forge frame metadata or alter in-process state; this is not an isolation boundary for hostile code. No whole-process/no-egress or general sandbox guarantee is added.

This changes an existing fatal acceptance rule. AGENTS.md says not to automatically change approved security controls and forbids suppressing findings without documented justification and approval. Owner approval is required before implementing this classification change. Approval would cover this bounded contract and its tests, not enabling binds, vendor patches, dependency upgrades, production adoption or any push/merge/deploy/publish operation.

The alternative is to retain the current fatal rule and keep index qualification blocked while investigating a separate compatible dependency/import design. No alternative artifact or bypass is selected by this proposal.
