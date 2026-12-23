# Catalog lifecycle planning

- [ ] 1. When the change is one or two files with an obvious approach, skip the plan. Say so and stop.
  skip: The change spans operator and workspace behavior.
- [ ] 2. Settle open questions by prototype before you write. Run `playbooks/prototype.md` for each. Keep the branch, the SHA, and the screenshots for Appendix A. Ask the operator only about a product or preference call that no run can settle. Give options (the **never-block-on-the-human** principle skill).
  skip: Prompt C permits existing behavior checks only. The screen sketch is a design artifact.
- [ ] 3. Explore in subagents with `subagent_type: "pstack:poteto-agent"` and an explicit model per the Subagents section (the **guard-the-context-window** principle skill). Each returns file pointers, conventions, test commands, and entry points. No inlined dumps.
  skip: Native Codex reviewers replace unavailable wrapper types.
- [ ] 4. Copy the skeleton below into the plan file and fill every placeholder. Unless the operator names a path, write the file under the agent store (`~/.claude/orchestrate/<slug>/docs/`). Keep every heading and every sub-block in the order shown. One section per PR. One PR is one change with its own evidence (the **sequence-verifiable-units** principle skill). Name the execution playbook in **How to read this**. Pick between `playbooks/autopilot-full.md` and `playbooks/autopilot-stack.md` per the rule at the end of `playbooks/autopilot-stack.md`. A standing program takes `playbooks/orchestrate.md`. The execution playbook owns base selection, topology changes, and merge authority. Do not copy its rebase steps into the plan.
  skip: OpenSpec owns the location, schema and task state. Prompt D owns execution.
- [x] 5. Write under `/technical-writing` in full, then `/unslop`. The body is one Diátaxis mode, how-to. Appendices hold explanation and reference. Each heading states the task or the finding. No long dashes. No mid-sentence colons.
- [ ] 6. Run `node skills/poteto-mode/scripts/check-plan.mjs <plan.md>` from the installed plugin and fix every line it prints (the **encode-lessons-in-structure** principle skill).
  skip: Repository governance permits installed text only. Use strict CLI validation and digest checks.
- [x] 7. Hand back. Post the plan path and the script's output, then stop. Execution starts on the operator's explicit go, under the execution playbook the plan names.

## Throughput checkpoint

- [x] Verify scope, prior inputs and CLI baseline before authoring. No product code.
- [x] Split read-only architecture, security and workspace investigations. Use fresh review of the draft.
- [x] Lead owns all writes, task numbering, contracts, conflict resolution and final checks.
- [x] One change covers a single operator journey. Separate future connector work from this approval.

## Review the plan twice

1. Trace both authorized paths before choosing the interface. Ordinary publication preserves older grants. Limit durable changes to an explicit operator command.
2. Check withdrawal, interruption and closed schemas. A pending list cannot establish active coverage. Request a versioned, opt-in view with existing browser authority.

Use [tasks](tasks.md) for future implementation status. This checklist records planning only.
