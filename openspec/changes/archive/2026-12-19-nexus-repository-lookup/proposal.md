## Why

Local Nexus file queries currently follow the working tree. An agent investigating an earlier commit needs stable evidence even after the branch advances and local edits change the same lines.

## What Changes

- Allow an operator to pin individually approved files in a trusted local Git checkout to a full commit.
- Return repository-relative path, full commit and, for whole-symbol matches, the exact identifier with each Git citation.
- Verify the existing MCP, HTTP and Python query against a real branch change. Keep ordinary file entries and requests compatible.

## Capabilities

### New Capabilities

- `nexus-repository-lookup` provides commit-pinned text and symbol evidence for the local evaluation.

## Impact

RG-EVAL-NEXUS-GIT follows nexus-exact-lookup. The owner approved the local catalog extension and optional evidence fields. This contributes partial evidence for FR-01, FR-07, FR-08, FR-09 and CORE-101. No production connector, API, platform or gate changes.
