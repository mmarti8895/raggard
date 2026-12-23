# Task 3.2 prerequisite investigation

- [x] 1. Route through the **how** skill. For motivation questions, also route through the **why** skill.
- [x] 2. Throughput checkpoint stays one line: `throughput checkpoint: n/a, read-only investigation`.
- [x] 3. Produce the `how`-shaped output (Overview / Key Concepts / How It Works / Where Things Live / Gotchas), or a recommendation with a tradeoffs table if the request is a decision between alternatives.
- [x] 4. Apply the **unslop** skill to the reply.

## Scope and review

The exit condition is a checked baseline, cited runtime comparison, strictly validated proposed amendment, separate source roadmap and a bounded next request. No live T or 3.3. Lead owns all planning writes. Three read-only reviewers split architecture, isolation and dependency provenance. No gstack or external delegation.

First review. Preserve the seven approved planning files, current task markers and 51 working inputs. Test the proposed delta against a disposable copy. Keep source onboarding out of this change.

Second review. The installed model fails the context comparison. The WSL kernel cannot enforce port policy through Landlock TCP rules. Require a synthetic containment test before provisioning, separate consent for each stage and no host changes.

- skip: Live tests, grants and runtime installation are outside this investigation.
- skip: No code or public interface changes. No new coverage claim or repeat of the combined regression gate.
- skip: No PR, commit, archive or publication.
