# RG-P0-DEPS platform artifact and host feasibility observations

Observation date: 2026-12-05 UTC (2026-12-04 America/New_York).
Scope: read-only RAGFlow 1.0 / TrustGraph published artifacts, deployment prerequisites and local preflight. Requirements: core PRD sections 5.1/5.2/11, FR-04, FR-08, FR-10, FR-11, FR-15, FR-16; architecture platform decision. Dependencies: approved 32 GiB / 100k-span evaluation protocol, exact artifact/license acceptance. Non-goals: installation, service startup, image pulls, exposed ports, real credentials, benchmark execution, candidate adoption, repository edits.
Acceptance: identify actual artifacts and constraints; retain primary evidence; distinguish unmet prerequisites from runtime failure.
Result: artifact discovery completed; deployment/license/security/benchmark gates remain OPEN. Neither candidate has failed a runtime test, because neither was run.

## Published source and images

RAGFlow v1.0.0:
- Source commit db1cd5929a7885a3074547791f5ecc4d2f891739; release published 2026-11-06T12:31:31Z.
- https://api.github.com/repos/infiniflow/ragflow/git/ref/tags/v1.0.0
- https://github.com/infiniflow/ragflow/releases/tag/v1.0.0
- Docker Hub tag infiniflow/ragflow:v1.0.0 exists. Index digest sha256:ed8dff41a7530ed8fb037fe7479a7c535429d42fa8d00aec28b54bcbc056934d.
- Linux amd64 manifest digest sha256:206e3cdf760d7482cc881964b500ddda1541550877117ef4d737221ddddb6eea; registry-reported compressed image size 360578948 bytes. Linux arm64 digest sha256:57cd1e6e12f135e21e40a5916fcb3929ceb238699b39260d59a2495a745a1d3a.
- https://hub.docker.com/v2/repositories/infiniflow/ragflow/tags/v1.0.0
- These are registry metadata observations, not local downloads/hash verification, signatures, SBOMs or proof of image/source equivalence. GitHub also publishes CLI binaries and hashes; those are clients, not the server runtime. The release assets include a Linux amd64 CLI digest sha256:e19a3991bf7c7abacf89367cdac72d91eb30d1a661b1ca47dcfc45db5805682f.

TrustGraph v2.8.17:
- Source commit 410c10794964537621761f7687865d62ea7d1521; release published 2026-09-08T20:38:27Z, no attached release binary assets.
- https://api.github.com/repos/trustgraph-ai/trustgraph/git/ref/tags/v2.8.17
- https://github.com/trustgraph-ai/trustgraph/releases/tag/v2.8.17
- Docker Hub 2.8.17 image tags verified for base, flow, hf, unstructured, docling, mcp. No GitHub release assets does NOT mean no deployable images.
- trustgraph/trustgraph-flow:2.8.17 index sha256:1da167a09a4cec5537d7e57484f16c99588e18a9e27a459cccd77af9ba408202; amd64 sha256:5f0078d0c492da48b7f515b300f0937596ce9d9546ea41a69e40a16c741db6a2; 311708877 compressed bytes.
- trustgraph/trustgraph-base:2.8.17 index sha256:ce89e0e3bf1576c8cbbf83313dce48822ffd8d6aaec6756b198808e254b4aa3f; amd64 sha256:c31d0f336e4dd7639026838bf07c4b74a34cc60af19b04295deffa26c8ebb4b1; 112371327 bytes.
- trustgraph/trustgraph-hf:2.8.17 amd64 6889883096 bytes; unstructured 3796617583; docling 765951641; mcp 120415248. All index/platform digests retained in trustgraph-image-*.json. Registry status "inactive" on some images is not a failed pull or absent artifact; no image pull was attempted.
- https://hub.docker.com/v2/repositories/trustgraph/trustgraph-flow/tags/2.8.17
- Release workflow and Makefile map tags to these image names; this is build-intent evidence, not independently verified provenance.

## Deployment closures and licenses

RAGFlow tagged docker/.env selects DOC_ENGINE=elasticsearch, DEVICE=cpu and metadata-mysql. The associated tagged Compose files identify six default services: ragflow-cpu, es01, mysql, minio (service name retained although image is Silo), kvrocks, nats. Optional profiles must not be counted as required default services.

| Default component | Tagged image declaration | Retrieved top-level licensing evidence |
|---|---|---|
| RAGFlow | infiniflow/ragflow:v1.0.0 | Apache-2.0 at tag |
| Elasticsearch | elasticsearch:8.11.3 | Tagged LICENSE.txt distinguishes SSPL/Elastic License 2.0, Apache-compatible portions and ELv2-only x-pack; do not call the whole image Apache |
| MySQL | mysql:8.0.40 | Tagged manual states GPLv2 plus additional permissions and third-party notices |
| Silo object storage | pgsty/silo:RELEASE.2026-08-06T00-00-00Z | Matching source-tag LICENSE is AGPLv3 |
| Kvrocks | apache/kvrocks:2.16.0 | Apache-2.0 at v2.16.0 |
| NATS | nats:2.14.2 | Apache-2.0 at v2.14.2 |

Sources: https://github.com/infiniflow/ragflow/blob/v1.0.0/docker/docker-compose-base.yml and https://github.com/infiniflow/ragflow/blob/v1.0.0/docker/.env; individual licenses retained in github-evidence.json / addendum. Default Elasticsearch mem_limit=8073741824 bytes is a LIMIT, not a measured allocation or minimum. Optional TEI CPU/GPU profiles are not default; .env comments estimate Qwen embedding load at25GB and bge-small at1.2GB, neither measured here. Optional sandbox executor mounts docker.sock and uses latest tags: do not enable it incidentally or infer it satisfies Raggard sandbox controls. Docker Compose default ports and public example passwords require a separate synthetic isolated lab overlay before startup.

RAGFlow's source Python metadata requires >=3.13,<3.14; this excludes direct import into proposed Python3.12 but does not prevent HTTP adapter use. The 1.0 release is Go based; top-level Python metadata is not a requirement to run its published container.

TrustGraph tagged README names Cassandra, Qdrant, Garage and Pulsar or RabbitMQ; local inference services and decoder images are optional choices. The current config mapping also automatically includes Grafana. These are architecture/config observations; no exact2.8.17 deployment bundle was generated. Tagged source license is Apache-2.0; Garage repository metadata identifies AGPLv3, but no selected Garage image/tag was established. Cassandra/Qdrant/message broker/Grafana images, exact licenses and full dependency closure remain unresolved, so this report does not claim license acceptance. Containerfile.flow uses Fedora42/Python3.13, multiple provider SDKs, LangChain family packages, scylla-driver and database clients; many pip installs are unpinned. The base and flow Containerfiles even select different pulsar-client patch lines. A rebuild from source today is not a reconstruction of the released image dependency closure.

Important reproduction gap: tagged README recommends npx @trustgraph/config. Registry latest returned @trustgraph/config1.0.4 with gitHead4e94449e65f09528032b9e0bd1c8527f9b033bc3, Apache-2.0 metadata, Node>=18, integrity recorded in trustgraph-config.json. Its cli.js fetches dialog-flow and config-prepare at runtime from https://config-svc.app.trustgraph.ai/api and uses a server generation endpoint. Pinning the npm CLI alone cannot pin the generated deployment. Read-only retrieval of current dialog-flow offered3.1,3.0,2.11,2.10,2.9, and did NOT offer2.8. This does not prove the backend cannot generate2.8, but the documented current interactive route cannot be assumed to reproduce2.8.17. A retained reviewed historical bundle or versioned template source is needed. No generation POST was sent.

All top-level licenses above are observations, not commercial distribution acceptance or closure of image layers, models, fonts, native parsers and other transitive licenses. No image vulnerability scan was performed.

## Host empirical preflight

Actual read-only commands: nproc; free -b; df -B1 /tmp; command -v docker; command -v podman; docker compose version; python3 --version; uname -m; cat /proc/sys/vm/max_map_count.
Observed:12 CPUs;16034983936 total bytes RAM (~14.93GiB);4307267584 available bytes at sampling (~4.01GiB, dynamic);603101663232 available bytes disk (~561.7GiB). Swap total20329254912 and7097057280 used. x86_64; Python3.12.3; Docker executable exists; Compose5.1.3; podman command absent; max_map_count2147483642. Docker daemon availability/version was not queried. Swap is not a substitute for reference RAM. No processes were stopped to reclaim RAM.

RAGFlow tagged README recommends4cores/16GB/50GB and Docker>=24,Compose>=2.26.1. This host meets CPU/disk and observed Compose prerequisites, but has far less available memory than the starting recommendation. max_map_count exceeds Elasticsearch's262144 documented requirement.
https://github.com/infiniflow/ragflow/blob/v1.0.0/README.md

TrustGraph current deployment guide requests12GB+ RAM and8CPUs available to it, and Python3.11+ CLI. Host available memory is below that documented profile. The guide is current documentation, not an immutable2.8.17 resource specification.
https://docs.trustgraph.ai/deployment/compose.html

The approved Raggard benchmark is8vCPU/32GiB/SSD,100k normalized spans,10 concurrent simple queries; current total RAM cannot match it. No candidate runtime was started, no ingestion or query was executed, no service latency/RSS/quality/ACL behavior measured. These are unmet resource prerequisites, NOT empirical candidate runtime failures and NOT a reason to award a zero benchmark score.

## Safe next experiments within existing semantics

1. Finish exact artifact manifest without services: select immutable source commits/image digests, obtain and freeze the TrustGraph version-matched bundle; enumerate all Compose services, profiles, layers, models and licenses; scan approved exact images in an appropriately isolated build environment.
2. Build fixture-only adapter/normalization tests with synthetic source/version/ACL/evidence records and fake broker/model endpoints. They can verify the driver enforces identical inputs and never treats unknown hard gates as pass. They cannot establish platform ACL behavior, quality, costs or performance.
3. Once resources and startup scope are supplied, run sequential deployment smoke on a disposable host with sufficient AVAILABLE RAM. Restrict every port to an isolated lab, use synthetic credentials, disable unsafe optional executors, freeze all config and model settings, and report only startup/API/contract observations. A smaller dataset can be a smoke, not the mandatory100k-span benchmark or80point adoption decision.
4. Run all candidates sequentially on the approved8vCPU/32GiB host using the exact same100k-span corpus,ACL matrix,model/embedding setup,concurrency,budgets and cold/warm rules. External permitted model/embedding services can avoid local model memory, but must be common and policy-approved for every candidate. No fixture substitution or reduced corpus silently satisfies the benchmark.
5. Keep full-platform and ingestion/retrieval-adapter modes separately scored; test authorization BEFORE scoring, immutable citation reconstruction, all broker dispatch paths, canonical export/reimport, context isolation and inherited budgets. Unknown remains unknown. Do not announce thin-core victory because this workstation is undersized.

## Verification evidence and limits

Retained: github-evidence.json (source text, refs, manifests, releases and primary URLs), github-evidence-addendum.json; ragflow-image.json; trustgraph-image-*.json; trustgraph-config.json; trustgraph-dialog-flow.yaml; trustgraph-config-prepare.txt; trustgraph-compose-guide.html.
Metadata fetches used GitHub connector and public HTTPS GETs. Initial shell network requests failed DNS in sandbox; approved escalation succeeded. python command absent; python3 used. No installs, services, image layers or model assets downloaded. No repository files changed. No behavioral test suite executed.

Blocked deliverables: full license/security closure; exact TrustGraph deployment bundle; runtime deployment/health; all mandatory security/evidence/export gates; measured weighted scores; adoption decision. Recommended next task: freeze and review both deployment manifests and provide the approved disposable benchmark host, while independent fixture-only driver work continues.

