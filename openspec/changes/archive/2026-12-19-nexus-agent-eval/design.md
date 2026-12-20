## Context

RG-EVAL-NEXUS-AGENTS follows the local Nexus workspace and evaluates FR-09 and SCN-07. The lead integrates isolated HTTP, MCP and Python work. The existing browser server remains static.

## Goals / Non-Goals

Provide a verifiable read over explicitly selected local UTF-8 files for one configured local principal. Preserve Phase 0 requirements including the RAGFlow comparison. No model, multi-user authorization, ledger, mutation, durable query acceptance or recursive computation.

## Decisions

Use the existing default workflow and ranker once per request. A trusted operator grants file paths outside the request. Require explicit source IDs and bind the service to the starting configuration. Reject configuration drift and missing sources. Preserve offsets before ranking so duplicate sentences remain distinguishable.

Use an evaluation-only endpoint and tool. Use a separate loopback port with a bearer token for HTTP and inherit the operator's scope in a subprocess for MCP. Python is an HTTP client. Pure reads have no side effects, billable attempt or retry ledger. The production keyed acceptance and authentication contracts remain pending.

## Risks / Trade-offs

Use trusted local files and non-sensitive test data. Concurrent filesystem mutation and adversarial local accounts are outside this profile. Keyword overlap cannot verify truth. Only original excerpts count as evidence.
