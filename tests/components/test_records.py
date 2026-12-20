import json
from pathlib import Path

import pytest

from raggard.v1.records import (
    BudgetLimits,
    Evidence,
    QueryRequest,
    ResultEnvelope,
    RunSnapshot,
)

PRD = Path(__file__).resolve().parents[2] / "PRD.md"
QUERY = (
    PRD.read_text(encoding="utf8")
    .split("## 8. Data contracts")[1]
    .split("```json")[1]
    .split("```")[0]
)
DIGEST = "sha256:" + "a" * 64
TIME = "2026-12-20T07:00:00Z"


def test_example_and_operator_ceiling():
    request = QueryRequest.model_validate_json(QUERY)
    assert request.source_ids == ("repo-123",)
    limits = BudgetLimits(timeout_ms=18000)
    reduced = limits.reduce(request.budget)
    assert reduced.max_tool_calls == 10 and reduced.timeout_ms == 15000
    assert limits.timeout_ms == 18000
    with pytest.raises(ValueError):
        reduced.reduce({"timeout_ms": 16000})
    assert reduced.reduce({}) == reduced


@pytest.mark.parametrize(
    "bad",
    [
        {"tenant_id": "x"},
        {"source_ids": []},
        {"source_ids": ["x", "x"]},
        {"source_ids": ["x\n"]},
        {"as_of": "2026-02-30T00:00:00Z"},
        {"as_of": "2026-12-20T01:00:00-05:00"},
        {"budget": {"timeout_ms": True}},
        {"budget": {"provider": "hosted"}},
        {"budget": {"max_cost_usd": 1}},
        {"query": "  "},
    ],
)
def test_invalid_requests(bad):
    with pytest.raises(ValueError):
        QueryRequest.model_validate_json(json.dumps(json.loads(QUERY) | bad))


def test_snapshot_requires_complete_node_pin():
    pin = {
        "tenant_id": "lab",
        "run_id": "R",
        "policy_revision": "p",
        "config_revision": "c",
        "input_hash": DIGEST,
        "started_at": TIME,
        "provider": "local",
        "model": "none",
        "snapshot_ids": ["r1"],
        "replay_limits": [],
    }
    assert RunSnapshot.model_validate_json(json.dumps(pin)).node is None
    with pytest.raises(ValueError):
        RunSnapshot.model_validate_json(json.dumps(pin | {"node": {"node_id": "n"}}))


def test_supported_claim_needs_existing_evidence():
    locator = {"path": "guide.md", "start_line": 3, "end_line": 3}
    e = {
        "id": "E1",
        "source_id": "repo-123",
        "version": "v1",
        "content_sha256": DIGEST,
        "locator": locator,
        "retrieved_at": TIME,
        "method": "exact_search",
    }
    claim = {"text": "Line three", "status": "supported", "evidence_ids": ["E1"]}
    data = {
        "schema_version": "1.0.0",
        "run_id": "r",
        "status": "complete",
        "route": "search",
        "reason": "exact",
        "answer": "Line three",
        "claims": [claim],
        "evidence": [e],
        "trace_id": "t",
        "warnings": [],
        "usage": {
            "tool_calls": 1,
            "model_calls": 0,
            "input_tokens": 0,
            "output_tokens": 0,
        },
    }
    result = ResultEnvelope.model_validate_json(json.dumps(data))
    assert result.evidence[0].id == "E1"
    invalid: tuple[dict[str, object], ...] = (
        {"evidence": []},
        {"evidence": [e, e]},
        {"evidence": [e | {"tenant_id": "hidden"}]},
        {"claims": [claim | {"evidence_ids": []}]},
        {"status": "denied"},
    )
    for change in invalid:
        with pytest.raises(ValueError):
            ResultEnvelope.model_validate_json(json.dumps(data | change))
    with pytest.raises(ValueError):
        Evidence.model_validate_json(
            json.dumps(e | {"locator": locator | {"end_line": 1}})
        )
