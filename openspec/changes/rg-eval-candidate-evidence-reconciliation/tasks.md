# Candidate review tasks

These tasks require separate implementation approval. Each ID belongs to this change. Use the [commands and acceptance checks](verification.md), [source requirements](matrix.md) and [record format](design.md). The lead owns the checklist. Operators write only their assigned records inside a new `evidence/<run>/` and approved disposable locations. Keep any unsupported or failing item open. Independent reviewers cannot certify their own runs.

## 1. Establish admissibility

- [x] 1.1 After approval, the evidence lead verifies the planning seal, pilot sources, both Git comparisons and isolated input inventories. Record the candidate and raw hashes in inputs.md and before.sha256. An independent engineer checks candidate identity and platform prerequisites before execution.
- [x] 1.2 After 1.1, the evidence lead records every positive and negative comparison from the matching rule in controls.md. A regression reviewer confirms the expected classifications and zero synthetic credit.

## 2. Check denial, refresh and bounded retrieval

- [x] 2.1 After 1.2, the retrieval operator records D in checks/D.md. Security independently verifies the valid miss, invalid scope, corruption, revocation, deadlines and explicit-ID controls.
- [x] 2.2 After 1.2, the catalog operator records E in checks/E.md. Regression review compares interrupted and retried work to a clean refresh and verifies refusal after revocation.
- [x] 2.3 After 1.2, the ingestion operator records A in checks/A.md. Regression review checks every passage offset and heading boundary across the three sizes.
- [ ] 2.4 After 1.2, the CLI operator records B in checks/B.md. Security reviews human and machine output, exact cap boundaries on three launchers, cancellation and absence of partial publication.
- [x] 2.5 After 1.2, the retrieval operator records C in checks/C.md. An independent engineer verifies reference ranking, raw blob coordinates and all four aggregate limit cases.

## 3. Verify the interfaces and decide each group

- [ ] 3.1 After 1.2 and the D and E safety assessment, the Windows operator records F-WINDOWS in checks/F-WINDOWS.md with redacted captures. An independent UX reviewer reproduces separate pairing, launcher parity, withdrawal, restart and accessible recovery.
- [ ] 3.2 After 1.2 and the D and E safety assessment, the Linux operator records F-LINUX in checks/F-LINUX.md. An independent regression reviewer repeats the native agent journey. No browser claim.
- [x] 3.3 After 1.2 and the D and E safety assessment, the regression operator records G in checks/G.md. An independent engineer checks full coverage, lint, browser, governance, both validation contexts, recorded limits and the repeated walkthrough.
- [ ] 3.4 After all attempts, the lead records after.sha256, conflicts, cleanup, the eight dispositions and four group decisions in review.md and hashes retained artifacts in artifacts.sha256. A fresh reviewer checks each claim against the evidence. Publish no approval. Record a partial report even if blocked. Leave this item open until all eight checks satisfy the review rules.

Schedule D and E first. A denial or cleanup incident suspends affected work. A missing host blocks only dependent observations. Keep separate platform inventories and controls so a safe platform can proceed while the other remains open.
