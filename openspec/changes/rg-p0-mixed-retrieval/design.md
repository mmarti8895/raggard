## Context

RG-DEV-LOCAL 1.4, FR-04, FR-08 and FR-09. Use the existing principal catalog and separate operator control under ADR 0014.

## Goals / Non-Goals

Allow bounded ephemeral ranking for approved Git and folder file IDs. No new roots, session sharing, persistent vectors, chat grants, administrative operations or production access.

## Decisions

Use optional retrieval (lexical, vector, hybrid) only alongside source_ids. Omit it to preserve exact matching and navigation. Reject combinations with navigation, scope or mode. Leave repository-only mode unchanged. Operator environment RAGGARD_AGENT_SEMANTIC=1 on the agent server enables offline vector and hybrid requests. MCP advertises only enabled retrieval options. Keep existing ceilings and source checks. Use the workspace ranking engine and recheck files, grant and time before returning evidence. Return 422 for unsupported requests, 404 for unavailable sources, 503 for unavailable embedding model. Never silently switch vector-only to keyword.

Run python -B nexus/nexus_eval.py query --port PORT with one bounded UTF-8 JSON request on stdin. Use existing loopback token environment only and preserve the JSON response. Exit 0 for a valid result, 2 for invalid input, 3 for denied or hidden, 4 for unavailable. Keep all paths and secrets out of errors.

## Risks / Trade-offs

Building temporary sections per request costs CPU. Preserve index and time limits and require explicit operator opt-in. Roll back by omitting retrieval and removing the agent opt-in.
