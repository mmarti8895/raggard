# nexus-exact-lookup Specification

## Purpose

Find literal identifiers and quoted phrases in selected sources while preserving keyword ranking for ordinary questions.

## Requirements

### Requirement: Exact lexical lookup
The local engine SHALL select an exact strategy before ordinary keyword ranking for standalone underscore identifiers, backtick-wrapped identifiers and double-quoted phrases. It SHALL preserve the existing lexical envelope, selection and graph limits.

#### Scenario: Names with common parts
- **WHEN** a selected passage contains a case-sensitive whole identifier and other passages contain only related words, case variants or longer symbols
- **THEN** only exact hits may appear as evidence, in source order with an explanation

#### Scenario: Literal phrase
- **WHEN** a question consists of one double-quoted phrase
- **THEN** the engine requires the literal substring in one passage, including case, punctuation and stop words

#### Scenario: Missing exact evidence
- **WHEN** an exact term is absent from the selected sources
- **THEN** no keyword fallback occurs and the clients receive insufficient evidence with no answer or claims

#### Scenario: Existing clients
- **WHEN** equivalent queries run through MCP, Python and HTTP
- **THEN** the results agree, evidence locators resolve to the original bytes and ordinary prose retains BM25 behavior
