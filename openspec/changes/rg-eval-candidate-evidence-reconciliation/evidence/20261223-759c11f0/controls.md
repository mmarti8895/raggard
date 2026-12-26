# Evidence admission controls

Manual paper comparison only. The reference is the merge and tree in [the matrix](../../matrix.md), the unchanged Windows inventory, check D, section-index/v1, the original D scope, a complete synthetic log and an independent inspection. Change just the specified field or observation. For the browser control use F-WINDOWS as the reference. Each observed classification below came from comparing the fields against the reviewed rules.

| Control | Expected | Observed decision and reason |
| --- | --- | --- |
| Complete synthetic D | Current | Current in the exercise. All reference fields match. |
| Closeout revision | Stale | Stale. All eight real pilot declarations name f28be323. |
| Second parent | Stale | Stale. 477af42b has the same tree but fails commit equality. |
| Linux agents for Windows | Wrong scope | Wrong scope. Linux and no paired browser cannot satisfy the Windows contract. |
| Windows without browser | Wrong scope | Wrong scope. Missing separate pairing despite host match. |
| D with changed scope version | Wrong scope | Wrong scope. The approved version is v1. |
| No E record | Missing | Missing. No observed outcome to evaluate. |
| Changed test bytes | Invalid | Invalid. Inventory digest no longer matches. |
| Unavailable log | Invalid | Invalid. The declared result cannot be independently inspected. |
| Revoked hit on exact D | Failure | Current behavioral failure. A later pass requires resolution of this conflict. |
| Interrupted disposal | Blocked | Blocked. Verify ownership, cleanup and fresh inputs before any retry. |

These classifications exercise the manual procedure. They carry zero credit toward any application behavior. No PatchProof executable ran.
