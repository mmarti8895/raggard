# Local-first retrieval for long documents

## Why

A person can find the last line of a long file in the connected workspace, but creating an indexed agent catalog can fail on the same text. On Node 24.14.0 the whole-document parser rejected passage 1,001 while the existing section index accepted the input in four sections. The [local delivery plan](roadmap.md) puts this shared application gap first. No Hermes session, model, VM or external service is required to reproduce it.

## What Changes

- Make the existing indexed Git catalog preview, publication and repository keyword search work with long eligible files. Keep the original pin, rank, line and UTF-8 byte range verifiable from every supported client.
- Explain incomplete coverage to the operator before saving. Never publish a truncated index. Preserve refresh, scope, cancellation and withdrawal behavior.
- Apply three levels of verification to existing work under [ADR 0014](../../../docs/adr/0014-phase-zero-tracks.md). Run ordinary application checks on the developer machine with synthetic inputs. Require separate approval for model integration and security qualification.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `nexus-incremental-indexing` gains bounded section coverage and recovery requirements for indexed Git catalogs.

## Impact

The first slice concerns Nexus onboarding, keyword snapshots, repository search, CLI guidance and parity tests. No new public method, model, connector, dependency, background service, data transfer or production approval. Keep browser and agent grants separate. The existing [Hermes change](../rg-eval-hermes-stdio/tasks.md) retains its unverified tasks. This is the [archived roadmap's](../archive/2026-12-21-rg-eval-evidence-journey/roadmap.md) card 02, independent of card 04.
