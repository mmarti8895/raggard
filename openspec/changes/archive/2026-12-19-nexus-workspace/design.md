## Context

The tracked UI in docs/phase0/execution/review-ui-01/preview is a static page. Its resource table and cards, connector wizard, details, status filters, nodes, approval dialogs and reset operate on synthetic state. Refresh loses work. No live application routes or implemented gateway support these controls. The preview remains runnable separately. The interface, workflow and context node contracts describe future authenticated operations. Architecture requires RG-GATE-IMPLEMENT before production.

## Goals / Non-Goals

Make a question answerable with local evidence in one session. Preserve source attribution, keyboard access and reproducibility. Do not simulate approvals, identities, model inference, tokens or remote resources.

## Decisions

Use browser modules, native controls and SVG with no production install. React Flow would introduce an unapproved dependency and React runtime. Separate a typed graph and lexical evidence engine from rendering. Keep document contents and traces in memory. Persist layout preferences only. Serve static allowlisted assets on loopback. Verify via Node tests and Playwright. Keep rg-p0-deps task IDs and gates intact.

## Risks / Trade-offs

Extractive search cannot synthesize new facts. Reload clears sensitive content. A local evaluation cannot prove enterprise isolation. Require separate model and backend qualification before integration.
