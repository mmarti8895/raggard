# Spec Delta

## ADDED Requirements

### Requirement: Preview an optional stdio connection

Operators MUST be able to preview a read-only client connection from existing query help and Nexus help without an installed client. Both surfaces SHALL distinguish a configuration example from verified access and explain how to diagnose and undo setup.

#### Scenario: Inspect a local launch without granting access

- **WHEN** an operator requests query help with redirected input or opens Nexus Help & shortcuts by keyboard
- **THEN** the preview shows the executable and two separate absolute arguments, including a spaced path, and identifies the agent catalog, pinned keyword scope, tool, model disclosure boundary and removal procedure
- **AND** the preview uses illustrative paths only, requires no prompt and performs no discovery, catalog read, network request, profile write or launch
- **AND** the browser explains that imports do not authorize agents and restores focus on dismissal

#### Scenario: Diagnose a setup failure

- **WHEN** the operator encounters a missing client, incompatible handshake, unavailable catalog, missing repository selector or unverified destination
- **THEN** the guide identifies the failed stage and gives a safe next check or stop condition without installing software, exposing private values, broadening the selection or contacting a fallback model

### Requirement: Verify client interoperability with independent evidence

On Windows and Linux the evaluation SHALL demonstrate a local stdio connection using absolute paths containing spaces. It MUST report independent client, Hermes discovery and genuine Hermes turn results separately for each host. Only an explicitly authorized disposable environment may run Hermes.

#### Scenario: Negotiate and discover the approved tool

- **WHEN** a client starts the server from another working directory against a separately reviewed indexed agent catalog
- **THEN** initialization negotiates `2025-06-18`, the client signals readiness and the server lists only read-only `context_query` with repository scope available
- **AND** no listener, browser grant or provider credential is required for stdio, and stdout contains only protocol frames

#### Scenario: Compare a real client result with the original

- **WHEN** an independent client and a consented Hermes conversation each call the approved tool for `orchid`
- **THEN** the observed tool result in each case identifies the same approved revision, path, digest, line, UTF-8 range and verbatim passage as the original Git blob, with the correct claim link and warning
- **AND** a final answer, tool listing or direct SDK result alone cannot satisfy the conversation check

#### Scenario: Distinguish empty evidence from a refusal

- **WHEN** the tool receives an absent keyword or a keyword found only outside the selection
- **THEN** it returns successful `insufficient_evidence` with empty answer, claims and evidence and no hint about excluded files

#### Scenario: Reject a prohibited selection

- **WHEN** the caller requests an unavailable ID or mixes selectors
- **THEN** the tool reports an error with no structured result, source details or previous passage

#### Scenario: Stop before unauthorized disclosure

- **WHEN** the fixture grant, isolated profile permission, approved model destination, cost authorization or observable tool event needed for a stage is unavailable
- **THEN** the evaluator marks that stage blocked and identifies the missing prerequisite without attempting an unauthorized transfer or borrowing a different grant
- **AND** the independent Raggard interfaces remain usable without Hermes

#### Scenario: Isolate a separately provisioned inference process for a genuine turn

- **WHEN** the evaluator proposes a temporary inference listener for the conversation check
- **THEN** the listener MUST be confined to one approved guest-loopback destination with all external routes and unauthorized access denied, while the Raggard server retains only stdio
- **AND** the evaluator MUST block model requests until runtime, model identity, effective context, tool support, containment, exact destination and separate operator consent are verified
- **AND** failure or completion MUST end the owned listener and disposable state with verified cleanup, without changing the discovery-only policy

### Requirement: End and restore an optional client session

The evaluation MUST bound waits, prevent late results from being used after cancellation and preserve the operator's existing setup.

#### Scenario: Cancel or lose a connection

- **WHEN** the client cancels a pending read, its deadline elapses or the child disconnects
- **THEN** the caller identifies the interruption, discards late or cached data, closes the owned transport and confirms child exit
- **AND** a fresh handshake and authorization check allow an explicit retry to recover the same verified passage

#### Scenario: Withdraw access and remove setup

- **WHEN** the agent grant is withdrawn after a successful read
- **THEN** a fresh tool listing on the live server is empty and another call fails without evidence, even if the client cached the tool
- **AND** reconnecting cannot restore withdrawn authority. Removing the disposable connection leaves no owned server, tool registration or changes to the operator's ordinary profile
