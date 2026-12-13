# Index implementation plan

Implement the independently reviewed [Index13 design](../postgres-index-13/design/ENTRY-DESIGN.md). The frozen data shape is VerifiedIndex composed with the authentic base proof and separate combined-prefix authority. Two scratch-only workers own disjoint files and synthetic TDD. Lead alone integrates repository files and final pins.

Critical path: artifact manifest and profile freeze; runtime/fixture freeze; upstream pin integration; independent code/security/comments review; data-only prefix preparation; preflight; four-case native classification; both signal checks; actual receipt audit and canonical persistence. Profile and runtime synthetic work proceed independently against the fixed API. No native or selected code runs in worker tests. No placeholder pin reaches integration.

Retain all original profiles and source pins. Unexpected behavior, missing identity evidence or cleanup failure prevents acceptance. Expected async-flat failure is dependency evidence, not functional acceptance. Native execution uses the normal approved private-socket context, never a TCP fallback.
