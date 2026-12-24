## ADDED Requirements

### Requirement: GH01 Identify an authorized local GitHub checkout
The operator preview SHALL distinguish a local Git snapshot from remote GitHub state. It MUST require a separately authorized checkout and explicit path scope and MUST NOT fetch, clone or derive authority from a repository name.

#### Scenario: Raggard test project
- **WHEN** the operator selects the authorized local Raggard checkout at an available full commit with docs/requirements scope
- **THEN** the preview shows the approved project label, local provenance, full commit and only safely reviewed descendants
- **AND** local uncommitted edits and other roots do not affect the pinned preview

#### Scenario: Missing checkout or pin
- **WHEN** only a URL is supplied or the approved pin cannot be read
- **THEN** the preview explains the missing local prerequisite without a network request, fallback or disclosure of local paths

### Requirement: GH02 Review an exact repository selection without side effects
The preview SHALL identify each eligible file by its scoped path and pinned blob identity. Selection MUST only narrow existing access. Preview, selection, cancellation and stale review MUST NOT change any catalog, grant or searchable source.

#### Scenario: Two requirement files
- **WHEN** the operator selects the two PRD.md files in the Raggard sample
- **THEN** both full relative paths and the pinned revision are distinct from the display basename, and the selected byte total is 53,040 at the documented pin
- **AND** no linked source, paired preview, persisted permission or indexing occurs

#### Scenario: Authorization changes
- **WHEN** a scope or checkout is replaced, withdrawn or expires while a read is pending
- **THEN** the old result cannot populate the tree or the selection summary and a new authorized review is required
