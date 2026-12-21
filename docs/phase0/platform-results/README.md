# Local retrieval baseline

20 December 2026. RG-EVAL-PLATFORM 1.1, FR-15, GOV-02 and CORE-010. The question is whether the local ranker can retrieve the labeled source lines, keep byte-accurate citations and leave denied material out under the same permission sets. These measurements establish no winner among platforms.

## Replay

Use Node 24.14.0 with the Nexus lockfile and the [verified offline model](../../../nexus/README.md#choose-how-the-workspace-searches) already staged. Run from the repository root.

~~~powershell
node --test --experimental-test-coverage --test-coverage-include='evaluation/platform_bakeoff/*.mjs' --test-coverage-lines=100 --test-coverage-functions=100 --test-coverage-branches=100 evaluation/platform_bakeoff/development.test.mjs
node evaluation/platform_bakeoff/run.mjs
nexus/node_modules/.bin/prettier.cmd --check "evaluation/platform_bakeoff/*.mjs"
~~~

The [input](../../../eval/manifests/development.json) is original synthetic development data. The runner verifies its LF SHA-256 before measurement. The [raw output](development.json) records the pin, machine profile, model, conditions, each ranked citation and per-query observations. The source versions here are synthetic content digests, including for the Git-shaped records. Real Git and folder behavior is tested [separately](../../../openspec/changes/archive/2026-12-20-rg-p0-local/ranking.md).

## Results

Each of six rounds rotates the first mode. There are eight answerable cases with one or two required lines, three authorized negative searches and one empty grant per mode per round. Only allowed files are built into each fresh index. An empty grant returns a denial before ranking. Revocation and deletion here are explicit grant snapshots. They do not exercise stateful policy propagation. The evidence oracle checks ID, kind, version, path, source digest, full original line and UTF-8 range. It fails the run on mismatch.

| Mode | Mean recall at three over answerable queries | Citations checked per round | Median of six round medians, ms | Range of medians, ms |
|---|---:|---:|---:|---:|
| Keyword | 87.5% | 9 | 0.050 | 0.024–0.080 |
| Vector | 100% | 9 | 38.35 | 35.03–42.70 |
| Hybrid | 100% | 10 | 35.61 | 34.75–42.23 |

All 168 returned citations resolved. The 54 authorized negative searches returned no hits. All 18 empty grants were denied. Rankings repeated across rounds. Keyword missed the automobile synonym. Five behavioral tests passed with 100% line, branch and function coverage of both driver modules. The synonym test failed before the ranking integration. Review led to separate denial and no-match results, per-case expected labels and strict numeric line verification. Prettier passed.

Each median uses the 11 authorized searches. The timer covers the synchronous search, including local query encoder loading when used. Indexing time is separate. CPU microseconds cover the measured search and RSS is a process snapshot. Development processes shared the host. No concurrency, warm cache control, quality gain or latency comparison is inferred.

## Decision boundary

Do not score this as recall at 20, generation, semantic entailment, multi-hop answer accuracy or end-to-end throughput. The two-source case measures retrieval only. Zero model generation calls, hosted calls or billing actions. No candidate image was installed. The [protocol](../platform-evaluation.md) still requires the reviewed candidate set, frozen common corpus, human labels, full access, portability, trust and operations checks, reference load and raw scores. RAGFlow and TrustGraph remain unmeasured. No reuse or build decision is justified yet.
