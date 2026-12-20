# nexus-cw-packing Specification

## Purpose

Reduce the size of authorized evidence while preserving meaning and citations to the original source bytes.

## Requirements

### Requirement: Resolve compact evidence
The local workspace SHALL compact only insignificant formatting and retain a versioned source dictionary.

#### Scenario: Resolve compact evidence
- **WHEN** a fixture contains CRLF, emoji, repeated metadata, Markdown fences, quoted spaces and a large JSON integer
- **THEN** every short ID resolves to the correct original byte span and version, commands and values survive exactly and duplicate metadata occurs once

### Requirement: Choose the faithful form
The local workspace SHALL select the least costly faithful authorized form when equivalent token counts are available.

#### Scenario: Choose the faithful form
- **WHEN** a compact representation would cost more tokens, reveal a masked span or change structure
- **THEN** the smaller faithful authorized form is used and unavailable evidence stays withheld

### Requirement: Keep offsets stable
The local workspace SHALL map each projected span back to its original byte range independent of line endings.

#### Scenario: Keep offsets stable
- **WHEN** LF and CRLF variants are compared after compaction
- **THEN** content character counts agree and each citation resolves against its own unchanged original bytes
