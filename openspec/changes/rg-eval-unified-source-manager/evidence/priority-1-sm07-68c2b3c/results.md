# Priority 1 acceptance decision

The [supervised walkthrough](listening.md) was completed and accepted by the operator. On this revision, SM07 remains open due to reproducible loss of modal focus during loose-file indexing. The operator gave overall approval. No itemized account of the spoken phrases or omissions was available for this record, so speech accuracy is unverified. See [verification and recovery](checks.md) and [next steps](todo.md).

| Task | Result |
| --- | --- |
| 1.1 | The chooser and disabled controls passed their automated tests. SM07 requires containment while the dialog is open. The held indexing yield failed it. |
| 1.2 | Paste validation, recovery and dismissal passed. Depends on 1.1 and shared SM07. |
| 1.3 | The interrupted batch preserved the count, and the explicit retry added both files. Active focus left the dialog before Escape. |
| 1.4 | Nested selection and one explicit approval added one collection. Depends on 1.3 and shared SM07. |
| 1.5 | Blocked by the above, native Linux parity and independent verification of the two historical temporary directories' disposal. |

The OpenSpec tasks remain at 0/10. No group 2 or 3 work, changes to security controls, live data operations, external publication or archive. Strict validation passed for this change and 33/33 items overall. This verifies the OpenSpec structure only.

## Integrity and next action

Verify the independently supplied digest of inputs.sha256 first. Its membership is the previous 471 paths at current bytes, the prior picker manifest itself and every file in this directory except inputs.sha256. Reject links and duplicates. Sort repository-relative slash paths in UTF-8 byte order. Hash raw bytes with SHA-256 and use two spaces before each path and LF after each row.

Proposed next prompt under the same nine-file planning aggregate.

~~~text
$poteto-mode
$openspec-apply-change rg-eval-unified-source-manager
Read the current Raggard-OpenSpec-Poteto.md and evidence/priority-1-sm07-68c2b3c.
Verify the supplied candidate digest, original planning approval and recovery.
I approve only the Priority 1 SM07 focus correction in this checkpoint's todo.md,
the two named test files, test-owned local verification, new evidence and verified
task marks. Reproduce before fixing. Obtain independent review, repeat affected
checks and G, and verify speech with a present listener. Preserve the prior evidence,
all holds, Linux staging restrictions and PostgreSQL boundaries. No later groups,
downloads, historical cleanup, commit, archive, publication or deployment.
~~~
