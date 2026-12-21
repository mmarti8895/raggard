## Why

A user who wants to search a folder must currently write a PowerShell script to create a grant. The README also asks users to pipe JSON into a validator, which can report success without running a search. Give people a guided way to launch the local workspace, get a cited result, or check a request.

## What Changes

- Offer one checkout command with a guided menu, plain help, local setup and prerequisite checks on Windows and Linux.
- Let users choose a folder, Git snapshot or both. Keep the browser's separate review, indexing, pairing and model controls.
- Preview and save a Git catalog for agent use. Search an explicit catalog from the terminal without starting a separate HTTP service.
- Replace both [validation examples](../../../../README.md#check-a-v1-request-without-sending-it) with named arguments and prompts. Say when nothing was sent.
- Document the short path first. Keep existing scripts, interfaces and advanced recipes working.

## Capabilities

### New Capabilities

- `local-cli` provides guided and scriptable access to existing local operations.

### Modified Capabilities

None. Existing workspace, catalog and contract semantics stay unchanged.

## Impact

Proposed changes affect checkout launchers, Nexus adapters, tests and documentation. Reuse the locked Node packages and optional Python qualification environment. No new runtime dependency, public service, login flow, stored schema, automatic model download or release is proposed.

This is a proposal for review. Implementation requires owner approval for the new CLI and the local work item. It does not complete [RG-P0-INTERFACES](../../../../tasks/backlog.yaml), grant production authority or replace the [console-free workspace goal](../../../../docs/requirements/context-workspace/PRD.md).
