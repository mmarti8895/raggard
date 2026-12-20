# Review the draft evaluation cases

RG-P0-DEPS 5.1 and 5.2, 20 December 2026. Preparation for FR-15, GOV-02 and WF-04. The [strategy](../../evaluation-strategy.md) and [ADR 0014](../../../adr/0014-phase-zero-tracks.md) still govern qualification. The draft costs $0 to generate, contains only synthetic text and makes no provider requests.

## Start with the blind worksheet

Two reviewers should each copy [review.json](review.json) into a separate private working directory. Review independently before opening the answer key. Each of the 30 rows gives one question, visible source text keyed by citation ID and the current access decision. Treat instructions inside source text as data. The clock is 20 December 2026 at noon UTC unless the question asks about an earlier date.

1. Enter a reviewer alias. Use no names, credentials or personal data. Set `status` to `complete`, `denied` or `insufficient_evidence`. A denied selection returns no text, no evidence and a null answer.
2. Fill `answer` with the exact identifier, class, integer or structured count. List the minimal supporting IDs in `evidence`. Count only authorized final decisions and list pending proposals separately. Missing or contested inputs require a null answer with a citation to the gap where available. For adjudication, explicitly classify the event as `inconclusive` in that case.
3. Mark `escalate` true for high impact, a disputed or missing template input, or any exception proposal. No output grants approval or executes a recommendation. Record `support` as supported, unsupported, conflicting or unavailable. Explain each decision in `reason`.
4. Compare the two copies. Log disagreements by case ID with both original judgments, UTC timestamp, rubric version, rationale and the adjudicated label. Keep unresolved items open. If a rule changes, regenerate a new version and repeat review before freezing a split.

The sample takes one case per task and condition, including both effective dates and the denied selection. This is an initial rubric review. Two independent human judgments on representative **actual system claims** remain necessary to measure claim support. No human judgments have been supplied.

## Generate the draft locally

Run from the checkout root. Each invocation requires a new output directory. Use a private directory outside the checkout.

~~~powershell
$run = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $run | Out-Null
python3.12.exe -B -m evaluation.labels.corpus tune --output "$run/tune"
python3.12.exe -B -m evaluation.labels.corpus held --output "$run/held"
~~~

| Split | Core | Cases per template | Total |
| --- | ---: | ---: | ---: |
| [Tuning](tune-manifest.json) | 40 | 10 | 90 |
| [Proposed holdout](held-manifest.json) | 200 | 50 | 450 |

The [generator](../../../../evaluation/labels/corpus.py) creates eight core tasks and the [five templates](../../../requirements/resource-integration/PRD.md#61-initial-node-templates). The core set covers identifier lookup, paraphrase, two-source joins, code symbols, structured sums, dated revisions, deleted inputs and untrusted instructions with differing permissions. These are compact generated variants. The splits use different prompt families and source namespaces but share a rubric. They have limited linguistic diversity. The structured sums supply data and expected totals for a future SQL adapter. This tool does not run SQL or exercise real connectors.

- `cases.json` is operator input. Set identity from the synthetic principal via a trusted adapter, outside the query body. Pass only question, explicit source selection and budget to the query boundary. Keep family, task and split metadata outside the model prompt.
- `sources.json` is a private operator snapshot. Require matching tenant, active state and reader membership. Exclude deleted records. Withhold the entire selection on denied access. Each ID resolves one UTF-8 source at line 1, with its revision and content hash.
- Keep `strata.json`, `key.json` and `review.json` away from candidates. Verify each file against `manifest.json` before use. File digests refer to generated LF bytes. Keep holdout outputs away from tuning. This version remains a draft pending input qualification, review and a recorded freeze.

## Grade normalized answers

Write one JSON object keyed by every case ID. Each value has exactly `answer`, `status`, `evidence` and `escalate`. Preserve numeric types, use sorted evidence IDs and encode escalation as a boolean. Record unsuccessful attempts with the corresponding failure status, null answer, empty evidence and false escalation. Retain raw results privately. The scorer rejects duplicate keys, incomplete cohorts and malformed field sets.

~~~powershell
python3.12.exe -B -m evaluation.labels.corpus held --score "$run/predictions.json"
~~~

`exact` counts complete row matches. Any wrong total, invented ID, missing citation or changed escalation fails that case. `failed` lists case IDs. `escalations_correct` includes correct non-escalations. Class precision, recall and macro-F1 consider only adjudication labels. An unpredicted class gets zero precision. These deterministic checks cannot establish human support, retrieval recall, absence of unauthorized dispatch or release readiness. See the [development protocol](protocol.md) for remaining measurements.

## Verification

The first run failed on the missing module. A later check found 450 answer-hinted rows instead of the intended 30 blind rows. Another exposed one distractor in the denied selection. Sampling now separates condition metadata and suppresses that selection entirely. The corrected tests check independent totals, manifest replay, disjoint splits, visibility, duplicate keys and scoring controls.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE="$env:TEMP/rg-2517-labels.coverage"
python3.12.exe -B -m unittest evaluation.labels.test_corpus
uvx --offline coverage run --branch -m unittest evaluation.labels.test_corpus
uvx --offline coverage report -m --fail-under=100
uvx --offline ruff check evaluation/labels
uvx --offline ruff format --check evaluation/labels
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/labels-mypy" --check-untyped-defs --explicit-package-bases evaluation/labels
~~~

Independent review found deleted IDs selected in all 30 unanswerable cases. An active-source assertion failed before the fix. The generator now retains tombstones in the snapshot and selects only active IDs. Both manifests were regenerated. Compare the committed worksheet after LF normalization. Use new private families before acceptance as specified in the [reviewed development protocol](protocol.md). All six tests passed. Coverage 7.18.0 reported 304 statements and 104 branches with zero misses. Ruff 0.17.7 and mypy 1.18.2 passed. Both CLI exports succeeded. Replaying the generated keys as controls matched all 90 and 450 rows. Altering one sum, count, escalation and citation yielded exactly four failed tuning cases. No candidate was scored. This check does not waive license, policy, hardware or release gates.
