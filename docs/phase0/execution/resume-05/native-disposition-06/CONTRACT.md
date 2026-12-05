# RG-P0-DEPS-NATIVE-DISPOSITION-06

Requirements: CORE-009/011/012, HUB-024. Dependency: frozen native-advisories-05 evidence, retained native archive and independently reviewed native inventories.

Scope: one advisory, CVE-2026-6460, and the exact retained postgresql-16 16.15-0ubuntu0.24.04.1 amd64 archive SHA-256 d60ae76fb862cd4cca7bfdcdcdcc271c5e1d75f6b7915305ce2d962735a4b666. Inspect primary Ubuntu/upstream publication metadata, changelog and source patches as inert data. No host inventory upload. No change to frozen prior unit or main repository.

Non-goals: installation, upgrades, execution/import of candidates, payloads/exploits, services/providers, whole-host assessment, new baseline approval, legal/security clearance.

Acceptance: retain exact URLs, timestamps, hashes, commands and source/byte provenance; distinguish upstream version range from distribution backport applicability; conclude patched only with sufficient exact-artifact evidence. If unavailable/conflicting, state a concrete adoption blocker and missing evidence without speculative closure. Lead/owner owns integration and acceptance.

Bounds: at most 12 static public GETs, 32 MiB per response, 128 MiB aggregate raw-data budget; 30-second network operation timeout; at most 128 MiB per expanded source archive, 8 MiB per selected text member. No extraction to member-controlled paths; no execution of archive contents.
