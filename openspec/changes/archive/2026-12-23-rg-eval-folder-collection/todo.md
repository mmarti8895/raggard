# Proposal checklist

These entries record the local planning process only. They convey no approval. Skipped playbook instructions are retained for traceability.

- [ ] 1. When the change is one or two files with an obvious approach, skip the plan. Say so and stop.
  skip: Several boundaries require the requested OpenSpec plan.
- [ ] 2. Settle open questions by prototype before you write. Run `playbooks/prototype.md` for each. Keep the branch, the SHA, and the screenshots for Appendix A. Ask the operator only about a product or preference call that no run can settle. Give options (the **never-block-on-the-human** principle skill).
  skip: Prompt C permits observations of existing behavior only. No feature prototype or branch.
- [ ] 3. Explore in subagents with `subagent_type: "pstack:poteto-agent"` and an explicit model per the Subagents section (the **guard-the-context-window** principle skill). Each returns file pointers, conventions, test commands, and entry points. No inlined dumps.
  skip: Used five independent native Codex reviews under repository delegation rules.
- [ ] 4. Copy the skeleton below into the plan file and fill every placeholder. Unless the operator names a path, write the file under the agent store (`~/.claude/orchestrate/<slug>/docs/`). Keep every heading and every sub-block in the order shown. One section per PR. One PR is one change with its own evidence (the **sequence-verifiable-units** principle skill). Name the execution playbook in **How to read this**. Pick between `playbooks/autopilot-full.md` and `playbooks/autopilot-stack.md` per the rule at the end of `playbooks/autopilot-stack.md`. A standing program takes `playbooks/orchestrate.md`. The execution playbook owns base selection, topology changes, and merge authority. Do not copy its rebase steps into the plan.
  skip: The repository requires spec-driven files here. Map the review units into tasks and verification.
- [ ] 5. Write under `/technical-writing` in full, then `/unslop`. The body is one Diátaxis mode, how-to. Appendices hold explanation and reference. Each heading states the task or the finding. No long dashes. No mid-sentence colons.
  skip: Used local writing guidance for the OpenSpec artifact structure. No separate how-to plan.
- [ ] 6. Run `node skills/poteto-mode/scripts/check-plan.mjs <plan.md>` from the installed plugin and fix every line it prints (the **encode-lessons-in-structure** principle skill).
  skip: The repository permits installed text guidance only. Use OpenSpec CLI and independent checks.
- [ ] 7. Hand back. Post the plan path and the script's output, then stop. Execution starts on the operator's explicit go, under the execution playbook the plan names.
  skip: Hand off via OpenSpec strict results and review.sha256. No plugin script or external execution playbook.

## Throughput checkpoint

- [x] Freeze dependency evidence and inspect active changes before drafting.
- [x] Frame independent read-only architecture, security, engineering, UX and regression reviews.
- [x] Fan out by concern. Only the lead writes planning files and records decisions.
- [x] Aggregate findings into one change with one browser workflow and a single source of task status.
- [x] Report strict validation and the approval digest. No implementation or publication.

Use [tasks.md](tasks.md) alone to track implementation.
