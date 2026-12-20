# nexus-repository-onboarding Specification

## Purpose

Let operators review a selection of committed Git files and create a catalog pinned to the reviewed commit.

## Requirements

### Requirement: Local Git onboarding
The operator SHALL be able to preview an explicit Git scope and create a commit-pinned source catalog without enumerating each file manually.

#### Scenario: Scoped discovery
- **WHEN** the operator selects a directory and excludes a nested path
- **THEN** discovery uses only committed eligible regular files beneath that exact scope, excludes the named path, preserves Unicode filenames and assigns stable distinct IDs

#### Scenario: Pin remains valid
- **WHEN** the branch advances and the operator writes the catalog using the previewed commit
- **THEN** the existing query interface returns the reviewed file, commit, original bytes and line while excluded sources remain unavailable

#### Scenario: Safe operation
- **WHEN** scope or input is invalid, a resource limit is exceeded or the output already exists
- **THEN** the command fails without overwriting files, creating a partial grant or silently relaxing restrictions
