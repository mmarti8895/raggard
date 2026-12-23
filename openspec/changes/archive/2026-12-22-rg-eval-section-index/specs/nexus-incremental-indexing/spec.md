## ADDED Requirements

### Requirement: Bounded coverage for long indexed Git documents

The local operator SHALL be able to preview and create a complete indexed Git keyword catalog for eligible long documents using bounded, source-mapped sections. The implementation MUST preserve existing authorization, document, index, processing and response limits. It MUST NOT truncate selected content or expose draft data to readers.

#### Scenario: Preview coverage and publish the reviewed pin

- **WHEN** the operator previews otherwise eligible synthetic Markdown with 999, 1,000 or 1,001 parsed passages using indexed mode
- **THEN** the human preview reports complete section coverage and distinguishes selected, skipped and failed work without source excerpts or an implicit grant
- **AND** explicit confirmation of the same selection and full commit can publish a new complete pair without changing previous catalogs or existing JSON keys and semantics

#### Scenario: Reject an unsupported unit

- **WHEN** a selected unit cannot be represented within existing budgets or its original location cannot be verified
- **THEN** the operator receives a safe reason and a way to narrow or correct the selection, including an indication of incomplete work
- **AND** no partial grant or usable partial index is published

#### Scenario: Bound the complete index

- **WHEN** new and reused records total more than 128,000 passage offsets even though the serialized index fits its byte limit
- **THEN** preview and publication fail safely, and an oversized supplied index cannot trigger an unbounded query

#### Scenario: Retry after interrupted indexing

- **WHEN** a build is interrupted or expires between sections and the operator retries with a fresh destination and the same verified pin
- **THEN** readers never see a partial revision, withdrawn access stays withdrawn and the successful retry produces the same logical snapshot as a clean build

### Requirement: Verified evidence across section boundaries

Repository keyword search MUST rank across the authorized corpus using existing scoring and tie rules, validate the full selected scope and verify each cited passage against its original blob. Section identifiers MUST NOT replace public source identifiers or introduce new query scope.

#### Scenario: Search either side of a boundary

- **WHEN** authorized clients search for terms before and after a heading or size boundary, including a unique term in passage 1,001 after Unicode and CRLF
- **THEN** CLI, HTTP, Python and MCP agree on ranked evidence, pin, path, source hash, one-based line and half-open UTF-8 byte range
- **AND** an independently authorized workspace resolves the unique hit to the same original bytes without sharing credentials

#### Scenario: Valid scope has no matching evidence

- **WHEN** a verified repository query matches no eligible passage
- **THEN** the result is `insufficient_evidence` with no claims or citations

#### Scenario: Refuse an incomplete or revoked read

- **WHEN** repository scope is unauthorized, the required index is unavailable at open, the active grant changes during a read or any selected blob cannot be verified
- **THEN** the request is refused without cached hits, partial disclosures or a misleading no-match, including on a query with no hits
- **AND** explicit ID queries retain their existing independent authorization and limits

#### Scenario: Refresh without widening permission

- **WHEN** the operator approves a new pinned selection after changing, removing or excluding files and reuses a compatible prior index
- **THEN** only unchanged eligible records are reused, removed entries disappear and results equal a clean build for the new selection
- **AND** old compatible catalogs still work within their original scope and revoked grants never reactivate
