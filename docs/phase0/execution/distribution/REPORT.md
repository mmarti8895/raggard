# Compose candidate for local qualification

For new offline inspection use [build-only contract checks](../image-inventory/runtime.md). Both the historical checker below and the pip-free derivative remain on hold. Preserve this three-service profile for historical receipts only.

RG-P0-DEPS 2.4 and 2.5, 20 December 2026, base 2517eb2. CORE-009, CORE-011, CORE-012 and HUB-024. The owner chose a Docker Compose bundle. [Worker planning](worker.md) covers the separate 3.2 prerequisite.

## What the operator gets

December 21 update. The [new receipt](inventory.json) has LF SHA-256 `ab66a117a891d371cbf920befd2c4ac219791105ea981dc07c3d00fcae5ebe3f`. Only the Compose file changed. The stager now rejects any change to the reviewed configuration. The schema check ignores Python environment overrides and skips site initialization. The previous results below describe the December 20 receipt at `7b3c445`. Keep the [original Python image on hold](../image-inventory/python.md). Staging does not load a replacement.

The [stager](../../../../evaluation/dependencies/distribution/bundle.py) writes a fresh directory containing [Compose configuration](../../../../evaluation/dependencies/distribution/compose.json), the 12 files needed by the Nexus browser server, five private schema-check inputs and a [receipt](inventory.json). It normalizes text to LF. Choose a new private directory per run. Do not put private files or credentials into it. Discard incomplete staging directories. Compare the inventory to the reviewed snapshot before using a new build.

~~~powershell
$d = "evaluation/dependencies/distribution"
$stage = Join-Path $env:TEMP ("rg-check-" + [Guid]::NewGuid().ToString("N"))
python3.12.exe -B "$d/bundle.py" $stage
Get-FileHash "$stage/inventory.json"
~~~

- Default service **nexus** serves the static browser workspace on host loopback port 8766. The Node server listens on the container interface and requires the existing exact loopback Host. Use a private network without other containers. It has no connection to PostgreSQL or an agent catalog.
- Profile **contracts** checks the staged schemas against the Python exporter without networking. No third-party Python imports are needed.
- Profile **database** prepares an independent, ephemeral PostgreSQL instance with no TCP listener or container network. The server runs under UID 999 with peer authentication on the private socket and memory-backed storage. Future isolated tests require a temporary synthetic password file named `pg-password` readable by that UID. Never distribute it. Neither database startup nor pgvector loading has been tested in this image.

All services use pinned linux/amd64 references, no automatic pulls, a read-only root, non-root users, dropped capabilities and finite resource limits. No images were run. This is an input to qualification, not an approved installer.

## Provenance and open items

The saved [registry responses](registry/) came from Docker Hub tag lookup and Registry v2 manifests and config blobs for the selected Linux amd64 child digest. GET the tag metadata linked below, then the manifest by digest at `https://registry-1.docker.io/v2/<repository>/manifests/<digest>` with OCI manifest media type, followed by `blobs/<config digest>` in the same repository. The raw manifest and config SHA-256 values matched the tag metadata and manifest descriptor respectively. Each staging run rechecks both. This step collected registry descriptors only. The [subsequent static verification](../layers/REPORT.md) checked layer bytes. Publisher signatures remain open.

| Lookup | Observed config | Layer descriptors |
| --- | --- | ---: |
| [library/node](https://hub.docker.com/v2/repositories/library/node/tags/24.14.0-bookworm-slim) | NODE_VERSION 24.14.0 | 5 |
| [library/python](https://hub.docker.com/v2/repositories/library/python/tags/3.12.10-slim-bookworm) | PYTHON_VERSION 3.12.10 | 4 |
| [pgvector/pgvector](https://hub.docker.com/v2/repositories/pgvector/pgvector/tags/0.8.7-pg16-bookworm) | PG_VERSION 16.16-1.pgdg12+1, build history references v0.8.7 | 16 |

The 60 [evaluation lock](../../../../evaluation/dependencies/postgres.lock) entries are possible wheel inputs. No wheel files or image archives are in this directory. Do not infer that a tag, WSL package or Windows binary proves content equivalence. Before any install, review each exact native, vendored, model and OS payload, obtain complete layer and package SBOMs, verify corresponding sources, notices, licensing and advisory decisions, and reconcile the final installer list against [Native-37](../native-37/REPORT.md) and [Assets-49B](../assets-49b/REPORT.md). Require approved runtime inputs and a separate isolated engine run to check mounts, connectivity, readiness, teardown and database behavior. No administrative access, host installation, public distribution or deployment is authorized by this report.

## Verification

First review limited staging to an explicit file list. Second review separated candidate layer metadata from installed-package claims. The initial [tests](../../../../evaluation/dependencies/distribution/test_bundle.py) failed on the missing module. Independent lead review added a footprint test that reproduced staging an unexpected service. The stager now rejects extra services and platform changes before writing. Five tests passed on Python 3.12.10 and under coverage on 3.13.2. Coverage 7.18.0 measured 126 statements and 30 branches with zero misses. Ruff 0.17.7 and mypy passed.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE="$env:TEMP/dist-test-2517.coverage"
python3.12.exe -B -m unittest discover -s $d
uvx --offline coverage run --branch -m unittest discover -s $d
uvx --offline coverage report -m --fail-under=100
uvx --offline ruff check $d
uvx --offline ruff format --check $d
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/dist-mypy-2517" --check-untyped-defs $d
Push-Location "$stage/contracts"
python3.12.exe -E -S -B -m raggard.contracts.export --check
Pop-Location
~~~

Two staging runs produced inventory SHA-256 `c49964560f335335c824155aaf73e2fbd23ea109842927c11ceef8c5b027223d`. The staged exporter exited 0. A local Node process using the staged server listened on ephemeral loopback. All 11 GETs, including / for index.html, returned 200 with byte-matching text. Draft 2020-12 validation with jsonschema 4.26.0 passed the [compose-go v2.17.0 schema](https://raw.githubusercontent.com/compose-spec/compose-go/v2.17.0/schema/compose-spec.json) with SHA-256 `49eb9a1e1de41315949f302f8e6221bb42acd6038977f7c0974e38596ec4cdf6`.

Docker was absent from Windows and WSL. A temporary [Compose v5.8.1](https://github.com/docker/compose/releases/tag/v5.8.1) standalone CLI passed [configuration validation](https://docs.docker.com/reference/cli/docker/compose/config/) with the daemon endpoint set to a nonexistent pipe. Its Windows x86_64 executable was Authenticode-unsigned. SHA-256 `7a0e8c884521adfb5dbf7c6250f89172cd7f5cb68ce284c401cc3fe1a116f988` matched the published checksum and Sigstore statement. Offline Sigstore used cached trust roots without TUF refresh. The signed config source matched Docker's tag commit `d31fa8b4735c9ca2de339d1c4ce2f4091674837a` and the builder matched [ci.yml](https://github.com/docker/compose/blob/v5.8.1/.github/workflows/ci.yml). For replay, use the release executable and matching bundle in a separate temporary tools directory. Set `$cli` and `$bundle` to their absolute paths. Verify the hash and signed source above before running the CLI.

~~~powershell
uvx --offline sigstore verify identity --offline --bundle $bundle --cert-identity 'https://github.com/docker/github-builder/.github/workflows/bake.yml@a31d2311da4d55e21b978c1c52bab82ba97d51ee' --cert-oidc-issuer 'https://token.actions.githubusercontent.com' $cli
if ($LASTEXITCODE) { throw 'Signature check failed' }
$env:DOCKER_CONFIG = Join-Path $stage '.docker'
New-Item -ItemType Directory $env:DOCKER_CONFIG
$env:DOCKER_HOST='npipe:////./pipe/rg-absent-no-daemon'
$env:COMPOSE_DISABLE_ENV_FILE='1'
Push-Location $stage
& $cli -f compose.json --profile "*" config --quiet
& $cli -f compose.json --profile "*" config --services
Pop-Location
~~~

Configuration validation exited 0 and listed contracts, nexus and postgres. No daemon, host profile or image cache was needed.

## Staged interface verification

The lead replayed [the browser suite](../../../../nexus/tests/browser.mjs) against the staged server under local Node with a random loopback port. All three layouts passed on December 20. The eight views per layout passed the configured axe and horizontal overflow checks. The closed and expanded turn budget are preserved below. This tests the files in the bundle. It omits container startup and the separately verified database journey.

| Layout | Initial view | Turn budget |
|---|---|---|
| Desktop | [Ask](browser/desktop-ask.png) | [Expanded](browser/desktop-budget.png) |
| Tablet | [Ask](browser/tablet-ask.png) | [Expanded](browser/tablet-budget.png) |
| Phone | [Ask](browser/mobile-ask.png) | [Expanded](browser/mobile-budget.png) |

After staging, run from the repository root with the locked Nexus development dependencies and Chromium installed.

~~~powershell
$env:STAGE=$stage
Set-Location nexus
$driver=(Get-Content tests/browser.mjs -Raw -Encoding utf8).Replace('import { createServer } from "../server.mjs";','import { pathToFileURL } from "node:url";const {createServer}=await import(pathToFileURL(process.env.STAGE+"/nexus/server.mjs"));').Replace('"screenshots/"','"screenshots/composed-2517/"')
$OutputEncoding=[System.Text.UTF8Encoding]::new($false)
$driver | node --input-type=module -
~~~
