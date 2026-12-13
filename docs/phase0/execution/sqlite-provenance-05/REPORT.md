# SQLite wrapper source correspondence

OpenSpec task 2.3 has additional verified source evidence. The exact sqlite-vec 0.1.9 initializer is reproducible as a byte comparison against a retained generator template and tagged helper. This does not establish the historical build executable or complete licensing coverage. Task 2.3 remains pending.

## What changed

The exact sqlite-vec source configuration declares `license = "MIT OR Apache"`. Together with the same revision's MIT and Apache 2.0 texts, this establishes package-level alternative-license intent. The earlier notice proposal had inspected only the wheel metadata, README and license files. Its uncertainty about whether any source declaration expresses an alternative choice is superseded by this newly inspected configuration. No license election was made.

The pinned release setup action selects sqlite-dist `0.0.1-alpha.22`. The observed tag points to immutable commit `1eed44c38fadf03dd16d9c6e30ec3fafb149a5fc`. Its Python wrapper template, with three literal substitutions, matches all 501 prefix bytes in the exact wheel. Adding the retained 1404-byte helper reproduces the complete 1905-byte initializer. This closes the source-correspondence gap without importing or executing the generated Python or upstream generator.

The generator also hardcodes the wheel's MIT/Apache metadata. That string is not an independent grant covering the template. The inspected generator tree contains no license file, and its package metadata and inspected source do not establish a grant or generated-output exception. These are bounded lookup results. They do not prove that no relevant permission exists elsewhere.

## What remains unresolved

The setup action downloads a tag-named release asset without an expected checksum. The observed release is mutable, and the sqlite-vec release manifest records the generator version as `TODO`. A current asset digest and an exact template match do not establish the historical downloaded executable. No generator binary was downloaded or run.

Generator-source licensing, output licensing, package-level license intent and native-component obligations remain separate. The setup action's own MIT license does not settle sqlite-dist output coverage. The wheel still has no embedded notices. Native closure, recipient delivery and the owner's distribution decision remain open. The approved architecture and security gates are unchanged.

## Verification and evidence

Source responses were retrieved on December 6, 2026 UTC. Offline verification continued on December 13. [The detailed investigation](research/REPORT.md) binds 15 source responses to URLs, capture times and hashes. Nine source-file Git blob checks and 17 reconstructed tree checks passed. Normal and optimized Python comparison runs passed. A changed source in an isolated evidence copy failed under optimized Python as expected. These are evidence-comparison checks, not product runtime tests.

Lead inspection identified optimization-sensitive assertions in the first comparator. The investigator replaced them with explicit failures and added commit/tree/tag binding checks before the frozen handoff. [The execution records](research/verification-runs.json) retain the final commands, outputs and deliberate rejection. The 59-entry [specialist manifest](research/MANIFEST.sha256) matched after byte-identical repository integration.

The Pstack principle Prove It Works led to exact wheel/template comparison rather than visual similarity. Installed skill instructions were read from disk; this does not claim host registration of a slash-command invocation. [Fresh independent review](independent-review.md) passed with no material evidence or status findings.

## Related containment scope

The separate [containment scope review](../containment-scope-06/REPORT.md) preserves the host's rejected-work boundary and describes allowed static evidence work. It ran no behavioral experiment and closes neither task 3.1 nor task 3.2. Product caching and recursion remain disabled.
