## Context

Follow ADR 0014, docs/contracts/domain.md and docs/contracts/interfaces.md. Maintain separate authorization and execution budgets.

## Goals / Non-Goals

Prove the bounded internal query and evidence boundaries with the existing PRD example and generated schemas. The owner subsequently approved v1 interface implementation and local OpenID Connect under ADR 0015. Use one typed operation registry for HTTP, Python, MCP and CLI. Verify boundaries with synthetic inputs before activating any adapter. Fail closed for unavailable operations. Keep receipts and grants separate from wire inputs. No production trust or release decision.

## Decisions

Use frozen Python records, strict UTF-8 JSON and a bounded local subset. Fail closed on unknown inputs, privilege fields, duplicate keys and overrides that increase a trusted ceiling. Keep identity out of requests. Check evidence against a currently authorized immutable source at disclosure. Distinguish citation integrity from entailment. Generate deterministic private schema artifacts for comparison and test drift. No framework or upstream types in the domain.

## Risks / Trade-offs

A subset cannot prove complete acceptance. Keep full contract and transport publication checks open. Disable use of local modules by removing the internal import, with no migration required.
