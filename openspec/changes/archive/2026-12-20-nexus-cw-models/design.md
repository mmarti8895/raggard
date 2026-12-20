## Context

The current semantic encoder ranks text and cannot generate replies. A user needs to verify local generation and disconnect without sending project content.

## Goals / Non-Goals

Test and disconnect a local chat model in an isolated single-operator evaluation. No hosted inference, remote download by the app, paid call, OAuth or secret entry. Use only a local endpoint authorized for credential-free loopback use. Fakes can prove failures but cannot satisfy live inference. No fallback to another provider.

## Decisions

Keep Search only available. Offer separately labelled local generation and embedding choices. Resolve operator-configured loopback destinations on the server, with explicit context and output limits, provider capabilities and a pinned model identity. Reject redirects and unapproved destinations. Test with a fixed synthetic prompt, a deadline and cancellation. Invalidate pending responses and budget estimates on switch or disconnect.

## Dependencies and approval

Require accepted evidence from [bridge](../2026-12-20-nexus-cw-bridge/tasks.md). Obtain owner approval for the specific local generative runtime, model, license, adapter contract and any download or dependency first. Keep live acceptance pending until available. On December 19 the owner approved portable llama.cpp CPU (MIT), Qwen2.5-0.5B-Instruct Q4_K_M (Apache-2.0), downloads and the loopback-only synthetic test adapter and controls. OpenSpec readiness reports artifact availability only.

## Risks and verification

Run a real approved generator offline. Compare the observed synthetic request with the UI, then exercise timeout, disconnect and a keyword search while the runtime is down. Record synthetic request to visible completion using the [shared review procedure](../../../../docs/requirements/context-workspace/ROADMAP.md#review). Preserve the failing test, independent review disposition and repeatable verification in verification.md beside this design.

## Rollback

Stop the evaluation and return to the last verified Nexus revision with fresh disposable fixtures. Do not reuse grants, cached results or session state across revisions. Preserve original inputs and existing production gates.
