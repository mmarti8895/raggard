## Why

The local Git reader currently requires one hand-written entry per file. An operator needs to review a selected part of a repository, omit unwanted files and produce a reproducible catalog for both agent servers.

## What Changes

- Add an operator command that previews supported files in an explicit scope of a local checkout at one Git commit.
- Support repeatable literal file and directory inclusions and exclusions. Generate stable source IDs and write the existing catalog format only on explicit request.
- Verify that a generated catalog produces scoped evidence after branch movement and local edits.

## Capabilities

### New Capabilities

- `nexus-repository-onboarding` covers local Git discovery, selection and catalog creation.

## Impact

RG-EVAL-NEXUS-ONBOARD depends on the verified Git and code navigation evaluations. It contributes partial evidence for FR-01, FR-07, FR-08 and RIH-01. No new agent capability, network access, dependency, public API or registry migration. Production permission does not certify outstanding release checks.
