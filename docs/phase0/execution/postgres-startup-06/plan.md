### Prototype

**You own the design decision, not the code. The prototype is a throwaway instrument. The real build follows Feature.**

The one playbook where the Laziness Protocol's "smallest change" and the verification bar invert. Speed over polish, code quality does not matter, no planning. The rigor is in picking the right design cheaply. Propose variations the user didn't ask for, throw an approach away and try another.

1. Scope the decision the prototype exists to make: which layout, which interaction, which density, or for an empirical fork which behavior, timing, or approach. No decision means no prototype. Route to Feature.
2. Gather references when the design space is open. Search for prior art, summarize a moodboard of themes, palettes, and layouts, let the user pick directions before building. Skip when the direction is set.
3. Build throwaway in an isolated scratch dir, separate from production source. For a visual decision, vanilla HTML/CSS/JS or the lightest stack that renders the idea, CDN deps, a dev server with hot reload. For a behavioral or timing decision, the smallest script that exercises the question. No production framework, no tests, no abstractions.
4. When comparing alternatives, build them behind one switcher (buttons or a keypress), each variant labeled. This is the **exhaust-the-design-space** principle skill made cheap.
5. Verify on the matching surface. For a visual decision, screenshot each variant via the verification skill and drive the interaction. For a behavioral or timing decision, observe the thing you are deciding by logging the timing, printing the output, or watching the render. The observation is the test here, not an assertion.
6. Present alternatives, tradeoffs, and a recommendation. The output is the decision plus the throwaway artifact, not shippable code. Hand the chosen direction to **Feature** (or `architect` for the shape) for the real build.

**Reply:** the variants explored, the evidence (screenshots for a visual decision, the observed output or timing for a behavioral one), tradeoffs, your recommendation, and the scratch path. Say plainly that the prototype is throwaway.

## Applied scope

- Step1. Determine which verified-startup stage consumes the unchanged child deadline.
- Step2. Skip visual prior-art gathering. Existing execution contract fixes the direction.
- Step3. A native worker owns a throwaway instrument under /tmp/raggard-pg-startup-06.
- Step4. Default sandbox measurement first; compare with permitted host execution only if necessary.
- Step5. Actual stage output with bounded process supervision.
- Step6. Independent review and smallest corrective recommendation. No guard or timeout changes.

## Throughput checkpoint

- Blocking first steps. Reconcile frozen source hashes and exact inputs.
- Independent workstreams. Temporary diagnostic and read-only hot-path analysis proceed in parallel.
- Shared mutable state. Lead alone writes repository evidence.
- Smallest safe decomposition. One instrument owner prevents overlapping runner edits.

## Completed bounded unit

The diagnostic led to a reviewed invocation-local ancestor-check optimization. Source edits stayed with one native worker. Added behavioral safety tests,37candidate tests and13oracles pass. Fresh independent review passed6new regressions and8synthetic checks. Post-review diagnostic, all13 live expected outcomes and both signal regressions pass with original limits. Historical regression inputs remain separate and unavailable. The next recorded historical source check encountered404 responses;apply pauses there. No OpenSpec task is marked complete by this bounded result.
