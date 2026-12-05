# TrustGraph deployment-source recovery and current candidate

Task: RG-P0-DEPS read-only follow-up. Requirements: PRD5.1/5.2, FR04/08/15/16 and platform protocol.
Scope: recover exact historical templates; propose a maintained candidate without changing the recorded baseline. Non-goals: installs, generation, service execution, adoption.
Result: historical template provenance found. Lack of a versioned template is no longer a human/external blocker. A generated, validated, image-digest-pinned bundle still needs to be prepared.

## Historical 2.8.17 source recovered

Official repository: https://github.com/trustgraph-ai/trustgraph-templates

Immutable commit: d26b4447f1efc6f6bc9ade5eb7c294b5df7c29ed (2026-09-08T21:01:21Z), explicitly promoting2.8.17 and UI2.0.3. The index maps template2.8 to version2.8.17:
https://github.com/trustgraph-ai/trustgraph-templates/blob/d26b4447f1efc6f6bc9ade5eb7c294b5df7c29ed/trustgraph_configurator/templates/index.json

The complete recursive tree is not truncated and contains both templates/2.8 and resources/2.8. The actual platform repository tag lacked deployment templates, but the separate official template repository has them. No published pre-generated ZIP was found in the examined template/config-client release lists (both empty), which does not prevent local generation.

Source includes:
- Local CLI tg-build-deployment, run.py and packager.py.
- Compose renderer templates/2.8/renderers/config-to-docker-compose.jsonnet.
- Component definitions, bundled resource files and exact image-tag declarations.
- An upstream tests/configs/minimal.json input example. Its old model choice and omitted modules are NOT the complete Raggard benchmark configuration.
- Template pyproject declares Apache-2.0 and Python>=3.8; dependencies aiohttp/gojsonnet/pyyaml/tabulate are unpinned. No standalone LICENSE/COPYING appeared in the retrieved tree. Package metadata is not complete license closure.

Exact historical image tags include Cassandra5.0.8, Qdrant1.18.0, Garage2.3.0, Pulsar4.2.1 or RabbitMQ4.1-management, Grafana13.0.1, Prometheus3.11.3 and optional Loki3.7.2. TrustGraph component versions are injected by the packager. The image mapping also names optional enterprise1.1.8, UI2.0.3 and optional model/graph backends; declaration does not mean all are included. Some optional images still use mutable latest tags. Selected services must be resolved to digests.

Potential local generation command, NOT RUN:
tg-build-deployment --template 2.8 --version 2.8.17 --platform docker-compose --input config.json --output deploy.zip

This should run only after reviewing and locking the generator dependencies and exact source checkout. Do not use --latest or a hosted wizard. The historical packager's file resolver falls back to current-working-directory files, so use a clean isolated working directory containing only the frozen synthetic configuration; no credentials or ambient files. Save generated contents plus individual hashes rather than expecting ZIP byte identity (ZIP entry timestamps may vary). Generation is code execution and was outside this follow-up scope.

## Why 2.8 disappeared

Official commit e8d1ba3bae0a4374417a3543c98ff573f8cf4ee3 (2026-11-08) explicitly says EOL2.8 and removes its entry from the version index/dialog/advisories:
https://github.com/trustgraph-ai/trustgraph-templates/commit/e8d1ba3bae0a4374417a3543c98ff573f8cf4ee3

Do not infer2.8 is safe because current advisory metadata no longer lists it. Nor does this commit alone establish every later advisory affects2.8.17. That mapping requires source/advisory review. The historical version remains the recorded research snapshot, not a suitable default current adoption candidate.

## Concrete current evaluation candidate

Propose TrustGraph2.11.9 as the next artifact candidate. This is a proposal requiring a recorded evaluation-manifest update; the2.8.17 evidence is preserved.

Official current template commit8fea45b0b4cb5f3332c7d792b7705160892c1cf0 (2026-12-03) marks2.11.9 stable/recommended and3.1.0-rc9 alpha:
https://github.com/trustgraph-ai/trustgraph-templates/blob/8fea45b0b4cb5f3332c7d792b7705160892c1cf0/trustgraph_configurator/templates/index.json

Source v2.11.9 resolves to571b62c78ed8c1ce7c0e7b4756fc82a5609d9e76:
https://api.github.com/repos/trustgraph-ai/trustgraph/git/ref/tags/v2.11.9

SECURITY.md says updates are supplied only to the latest stable release line. Its broader >=2.0 table is less precise; combine the explicit latest-stable statement with the current recommended index rather than treating all2.x as maintained.

Docker Hub verified trustgraph/trustgraph-flow:2.11.9:
- Index sha256:bc4679dcc33a09483f11f23efe2dbf6b24a460af3261ba918ec2ec4e5fb16754.
- Linux amd64 sha256:7d95aafe7c946ce8fdf2386f0bc04d9f93b8e059132cdb70edb60347a05d0913,447529423 compressed bytes.
- Linux arm64 sha256:265c81b7a29f005a36a22db14489e40a362a9cee4a4af0cdb0ef9aef0a5ec4ad.
- Published image metadata only; source-image equivalence, signatures, scans and SBOM unverified.

Pinned2.11 template image map:
https://github.com/trustgraph-ai/trustgraph-templates/blob/8fea45b0b4cb5f3332c7d792b7705160892c1cf0/trustgraph_configurator/templates/2.11/values/images.jsonnet

It selects UI2.4.0 and optional enterprise1.2.4, and renames HF image family to trustgraph-torch. Core includes Docling decoder and a DuckDuckGo MCP definition; render actual configuration and inspect services/egress before enabling any stack. Selecting open-source core does not authorize enterprise dependencies or external search. For hybrid retrieval explicitly include keyword-index-fts5; the component source says it enables vector+BM25 RRF. Do not benchmark only default vector retrieval and call it the platform's full hybrid capability.

Potential generation command, NOT RUN:
tg-build-deployment --template 2.11 --version 2.11.9 --platform docker-compose --input config.json --output deploy.zip

Current generator dependencies declare gojsonnet/packaging/pyyaml/tabulate. Pin these independently. Use a clean isolated directory and keep local extension components disabled. Freeze the exact common model, embedding, limits and feature set in config.json; do not reuse upstream test model defaults.

## Security rationale and remaining gates

Current template advisories record:
- GHSA-3wgh-hf59-9g82 cross-workspace per-flow access fixed in2.11.2.
- GHSA-3jqf-98fm-x22c caller-supplied user context fixed in2.11.8.
- GHSA-g28m-2xv7-gp45 cross-workspace document stream fixed in2.11.9.

The2.11.9 source commit is the document-stream workspace authorization fix and describes regression tests. These are upstream claims/source changes, not locally executed tests or assurance of zero ACL bypasses. They justify testing the maintained patched line and carrying all three exploit-shaped regression fixtures into the bake-off. Every required platform gate remains unmeasured.

Both historical and current template sets contain memory-profile-low; it lowers Cassandra/Qdrant limits and several service reservations. This is a configurable candidate for a future explicitly labeled smoke, not proof it fits this host. Current fastembed component alone requests1850M reservation/limit. Limits/reservations are not observed resident memory, and overriding them does not satisfy the approved32GiB/100k-span benchmark.

## Next concrete work

1. Record two distinct artifact rows: historical2.8.17/recovered template commit and proposed2.11.9/current template commit. Keep RAGFlow1.0 per PRD.
2. Review/lock generator and selected image/model licenses, then locally generate from the immutable commit with synthetic settings. This is agent-executable prerequisite work, not inherently a human blocker.
3. Resolve every generated selected image to platform digests; include image/model SBOM and vulnerability checks. Review enterprise-only options and default external MCP endpoints.
4. Validate rendered topology/ports/secrets/egress and the identical corpus/model/budget inputs before startup.
5. Run runtime smoke and benchmark only under their separately authorized scopes and reference resources. No score awarded from these source observations.

## Evidence and verification

trustgraph-template-evidence.json retains34 public GitHub queries/results including failed/empty searches, complete tree listings, historical/current indices, source refs, CLI code, images, profiles, EOL commit and security metadata. trustgraph-flow-2.11.9.json retains Docker Hub metadata. No package installed, template executed, bundle generated, image pulled, service started or generation POST sent. No repository files changed. Initial malformed orchestration call failed before any tools ran and was corrected. Evidence saved only under /tmp/platform.

