# Planning record

1. When the change is one or two files with an obvious approach, skip the plan. Say so and stop.
   skip: Two cross-cutting amendments require a plan.

2. Settle open questions by prototype before you write. Run `playbooks/prototype.md` for each. Keep the branch, the SHA, and the screenshots for Appendix A. Ask the operator only about a product or preference call that no run can settle. Give options (the **never-block-on-the-human** principle skill).
   skip: Prompt C excludes implementation and operational prototypes. Use contract scenarios and reversible patch validation.

3. Explore in subagents with `subagent_type: "pstack:poteto-agent"` and an explicit model per the Subagents section (the **guard-the-context-window** principle skill). Each returns file pointers, conventions, test commands, and entry points. No inlined dumps.
   Independent native architecture, database and UX exploration. Lead owns planning and integration.

4. Copy the skeleton below into the plan file and fill every placeholder. Unless the operator names a path, write the file under the agent store (`~/.claude/orchestrate/<slug>/docs/`). Keep every heading and every sub-block in the order shown. One section per PR. One PR is one change with its own evidence (the **sequence-verifiable-units** principle skill). Name the execution playbook in **How to read this**. Pick between `playbooks/autopilot-full.md` and `playbooks/autopilot-stack.md` per the rule at the end of `playbooks/autopilot-stack.md`. A standing program takes `playbooks/orchestrate.md`. The execution playbook owns base selection, topology changes, and merge authority. Do not copy its rebase steps into the plan.
   Use the repository-required OpenSpec structure and Prompt D approval boundaries. Skip PR creation and shipping.

5. Write under `/technical-writing` in full, then `/unslop`. The body is one Diátaxis mode, how-to. Appendices hold explanation and reference. Each heading states the task or the finding. No long dashes. No mid-sentence colons.
   Use concise review notes and separate contract examples.

6. Run `node skills/poteto-mode/scripts/check-plan.mjs <plan.md>` from the installed plugin and fix every line it prints (the **encode-lessons-in-structure** principle skill).
   skip: AGENTS.md excludes skill scripts. Use the installed OpenSpec CLI on both proposed changes and the entire disposable tree.

7. Hand back. Post the plan path and the script's output, then stop. Execution starts on the operator's explicit go, under the execution playbook the plan names.
   See README.md for results and next.md for the conditional handoff.

## Decisions and review evidence

First pass traced the protected supervisor, existing paired terminal and browser paths. The limiting factor is an independently protected host. Second pass checked contracts and rollback. The shared workspace files require one editor at a time. No implementation starts during review.

| Native reviewer | Finding and resolution |
|---|---|
| Architecture | Retain an independent initiator as final witness. Remove only the cross-platform relay and Windows dependency. |
| Database | Reserve four role-specific sessions and account separately for the cancel-only transport. |
| Security | Bind cancel to the operation and generation, drain before reuse, preserve high-water charges after exit and trace PA07 through fixture qualification. |
| Engineering | A stale tab could submit a new code after port reuse. Propose an explicit live-only request binding. Restrict 3.1 and 3.2 to the approved harness. |
| UX | Wrap the existing inline form, keep controls in the modal, handle focus and late results, test multiple views and prevent approval of abandoned drafts. |
| Regression | Rechecked both drafts for role and counter counts, PA07, pairing, cancellation, legacy behavior and accessible controls. No further material inconsistency identified. |

No independent review grants owner approval. Execution, runtime verification, accessibility measurements and production qualification remain open.
