# 0008: Patched PostgreSQL candidate for local evaluation

Status: Proposed qualification baseline. The owner authorized local installation; production adoption and replacement of the existing pinned evaluation baseline are not approved by this record.

Requirements: CORE-009, CORE-011, CORE-012, HUB-024. Existing ADR 0007 and RG-GATE-IMPLEMENT remain authoritative.

The retained Ubuntu PostgreSQL 16.15 artifact has unresolved exact fix provenance for CVE-2026-6460. Repeated metadata checks have not changed that finding. The owner subsequently said, “feel free to install postgresql locally.”

For the authorized local evaluation, select official PGDG Noble amd64 PostgreSQL server, client and libpq packages at `16.16-1.pgdg24.04+1`. Keeping major version 16 limits migration scope. The official key authenticates InRelease, which authenticates both package indexes and their exact archive hashes. Extract package data into a private project-local prefix without maintainer scripts, system package registration or service changes.

Alternatives considered were the cached Ubuntu 16.15 candidate, a newer major release, and a source build. The cached candidate preserves the unresolved fix question. A newer major adds migration scope. A source build adds toolchain and build-provenance work. The authenticated PGDG 16.16 packages provide a bounded local candidate; Pop!_OS compatibility still requires observed execution.

[Installation evidence](../phase0/execution/postgres-local-01/REPORT.md) records authentication, archive checks, retained notices, exact installed files, host-library observations and private-socket smoke results. This is a direct-binary user-prefix installation, not complete Debian package management integration. JIT remains off. The present libllvm19 package, host libraries and optional extensions have not received complete dependency/advisory qualification.

The previous 16.15 evidence is immutable historical evidence. Its unresolved finding is neither waived nor cleared. Existing driver/pool qualification tools remain pinned to that baseline and must not have their guards bypassed. Adopting 16.16 for the complete qualification suite requires a reviewed manifest/contract change and affected behavioral regressions. No production requirement, security exception, reference benchmark or downstream gate is accepted here.
