# Exact historical PostgreSQL recovery

RG-P0-PG-RECOVERY-08 is paused after an extraction error. OpenSpec `rg-p0-deps` remains **4/17 complete**; no checkbox completed in this unit.

## Observed results

- **PASS — archive recovery:** all three PostgreSQL 16.15 Ubuntu archives were downloaded from the official Ubuntu snapshot dated December 5, 2026. HTTP 200 responses, byte lengths and SHA-256 hashes match the unchanged historical manifest exactly. [Download receipt](download.json) records each URL, hash, size and retained temporary path. This resolves archive availability for this run; it does not clear the historical vulnerability finding.
- **FAIL — temporary extraction guard:** a one-off data-only restoration command exited 1 with an AssertionError because it rejected every `..` segment in a symlink target. The server archive contains documentation links to sibling documentation directories. Their relative targets remain inside the extraction root. This was an overstrict extractor check, not evidence of an escaping archive.
- **BLOCKED — complete restoration and historical tests:** the libpq payload was extracted before server archive prevalidation failed. Two archives were copied to the historical archive directory. No historical dependency library, server executable or maintainer script ran. The third verified download remains retained separately. [Read-only diagnosis](extraction-pause.json) lists the observed partial tree and literal links. No completion receipt was produced; the partial tree remains intact.
- **PASS — correction design review only:** a native read-only specialist reviewed [the correction and clean test-entry design](design.md). No extractor correction or test launcher was implemented. Review conclusions are retained in [review.md](review.md).

The local filename search covered `/tmp`, `/var/cache/apt/archives` and repository `.local`; it was not an exhaustive search of the user's disk. [Search output](local-search.txt).

## Integration checks

[Final checks](final-checks.json) and [post-review checks](post-review-checks.json) record passing planning validation (170 requirements, 42 tasks and eight negative controls), strict OpenSpec validation and whitespace checks. Apply instructions still report spec-driven, ready, 4/17 complete and 13 pending. These are documentation/planning checks, not historical behavioral test results.

## Resume

Reverify retained downloads, implement and test the reviewed extractor correction, then restore into a fresh staging directory. Preserve the partial `/tmp/raggard-resume-02` tree before promotion. Implement and independently review the separate clean historical test launcher before any driver import or libpq loading. Run the six unchanged historical provenance cases only through that reviewed entry.

The pause follows the user's OpenSpec instruction to pause on an error. It does not assert that all independent Phase 0 work is exhausted. No approved requirement, pin, security control, deadline, CVE disposition or phase gate changed. Paid evaluation remains $0; no push, merge, deployment or publication occurred.
