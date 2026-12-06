# Remaining dependency qualification

This run extends RG-P0-DEPS evaluation only. Requirement references are CORE-009, CORE-011, CORE-012 and HUB-024. No production behavior or approved requirements change. The current exact candidate lock stays unchanged.

## Existing system

The repository has standalone stdlib/unittest evaluation commands under evaluation/dependencies. Prior wheel integrity, 128-case PostgreSQL namespace and seven-scenario DSPy response-cache experiments are complete within their stated scope. New evidence must not relabel those as full dependency or security acceptance.

## Independent units

1. Native/notice inventory. Read the three verified .deb archives in /tmp/raggard-resume-02/native-archives, their extracted files under native-root, retained wheel inventory/notices and exact wheels. Record artifact hashes, package identity, ELF DT_NEEDED, read-only host resolution and copyright hashes. Separate dynamic linkage, static/vendor uncertainty and missing license text. No loading binaries, resolving new package versions or legal acceptance.
2. PostgreSQL driver/pool qualification. Exact psycopg 3.3.9, psycopg-pool 3.3.3 and PostgreSQL/libpq 16.15 are retained. Exercise prepared statement growth for empty/error cases, async pool cancellation/close, and minimal synthetic tenant context reset. Reuse private Unix-socket server setup with finite process/resource limits. No namespace matrix rerun or production schema. Pin exact behavior and negative controls; timeouts are classified as setup failures unless independently demonstrated. No pgvector extension is retained.
3. Cache/containment qualification. Exact DSPy/DiskCache source hashes match the prior manifest. Only cache.py and disk_serialization.py import DiskCache outside its own package in the inspected installed Python files. Current unshare private user/net/mount smoke succeeds; bwrap network initialization is denied NETLINK_ROUTE under restricted execution. Static reachability remains incomplete. Interpreter and Python hook tests are not an OS boundary. Recursion/cache remain disabled.

## Required artifact contract

Each unit needs a rerunnable bounded CLI/test, literal behavioral oracles and positive controls, raw exit/output evidence, exact source/artifact hashes and explicit limits. Use synthetic data. Any new verifier logic must have meaningful failing-before tests and independent review. Existing code stays unchanged unless an actual defect requires correction. No external credentials, paid calls, service exposure, global config edits or installed dependency changes.

The lead is the only shared repository writer. Worker implementations run in separate Git worktrees and return their artifacts for integration. Native subagents only. No framework generation or production package scaffolding.
