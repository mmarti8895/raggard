# Independent design review

Native read-only specialists reviewed historical launcher alternatives and extraction correction. This document summarizes their messages; it is not an execution receipt.

`historical_entry_design` accepted the extractor correction with explicit combined-inventory link resolution, cycle rejection, symlink-ancestor write rejection, exclusive staging and non-overwriting promotion. It required preserving literal targets, accepting internal dangling documentation links, and verifying the 1,579-member original inventory plus one approved alias. It cautioned that `filter="data"` can normalize metadata and is not sufficient as the entire extraction policy. The required negative and positive controls are captured in design.md. No further extraction was performed during review.

`historical_launcher_design` and `historical_entry_design` preferred a separate evaluation-only launcher over expanding the shared production/evaluation activation core. The design preserves the six existing tests and historical pins, separates negative preactivation checks from positive native-library execution, and requires sticky audit violations plus direct module/mapping checks. This is design agreement, not implementation approval or proof that guards work.

No reviewer modified repository files. Lead owns final integration. Pending implementation and fresh independent verification remain explicit.

Final evidence review found three documentation gaps: a stale current backlog blocker, missing explicit pre-import source hashes and disposable mutation inputs, and omitted SONAME reuse/guard negative controls. Lead corrected all three in the backlog and design. These corrections add explicit verification requirements to the proposal; they do not claim tests ran.

The same independent reviewer rechecked the corrections and reported all three resolved with no scoped evidence or design findings remaining. This recheck was read-only: no extraction, tests or native execution.
