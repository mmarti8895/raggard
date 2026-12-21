import json
from operator import setitem

import pytest

from raggard.v1.interfaces import prepare
from raggard.v1.operations import Bindings, Rows, Sql, WorkflowInvocation
from raggard.v1.records import BudgetLimits, QueryRequest

DIGEST = "sha256:" + "a" * 64


def assert_read_only(mapping, key, value):
    with pytest.raises(TypeError):
        setitem(mapping, key, value)


@pytest.mark.parametrize("budget", [None, {"max_tool_calls": 1}])
def test_retry_cannot_change_validated_budget(budget):
    request = {"query": "q", "source_ids": ["s"]}
    if budget is not None:
        request["budget"] = budget
    call = prepare("query", json.dumps(request).encode(), idempotency_key="once")
    assert isinstance(call.body, QueryRequest)
    before = call.limits(BudgetLimits())
    assert_read_only(call.body.budget, "max_tool_calls", 20)
    assert len(call.body.budget) == len(budget or {})
    assert call.limits(BudgetLimits()) == before
    assert json.loads(call.body.model_dump_json())["budget"] == (budget or {})


@pytest.mark.parametrize(
    ("model", "body", "field"),
    [
        (Bindings, {"aliases": {"key": "orders"}}, "aliases"),
        (
            Sql,
            {
                "source_id": "s",
                "view": "v",
                "statement_id": "st",
                "parameters": {"key": "v"},
                "limit": 1,
            },
            "parameters",
        ),
        (
            WorkflowInvocation,
            {"version": "1.0.0", "workflow_id": "flow", "input": {"key": "v"}},
            "input",
        ),
        (
            WorkflowInvocation,
            {"version": "1.0.0", "workflow_id": "flow", "input": {}},
            "budget",
        ),
    ],
)
def test_frozen_maps_round_trip(model, body, field):
    record = model.model_validate(body)
    snapshot = record.model_dump_json()
    assert_read_only(getattr(record, field), "key", "substitute")
    record.model_dump()[field].clear()
    assert record.model_dump_json() == snapshot
    assert model.model_validate_json(snapshot) == record


def test_calculation_limit_applies_to_returned_rows():
    calculation = {
        "normalized_query": "orders",
        "parameter_hash": DIGEST,
        "snapshot_ids": ("s",),
        "engine": "local",
        "version": "1",
        "result_hash": DIGEST,
        "input_evidence_ids": (),
        "row_limit": 1,
    }
    row = {"total": 2}
    with pytest.raises(ValueError, match="row limit"):
        Rows.model_validate({"calculation": calculation, "rows": (row, row)})
    result = Rows.model_validate({"calculation": calculation, "rows": (row,)})
    assert_read_only(result.rows[0], "total", 0)
    assert json.loads(result.model_dump_json())["rows"] == [row]


def test_exclusions_still_apply_inside_validated_maps():
    record = Bindings(aliases={"id": "s", "other": "public"})
    assert record.model_dump(exclude={"aliases": {"id"}}) == {
        "aliases": {"other": "public"}
    }
    assert record.model_copy(deep=True) == record


def test_comparison_cannot_change_validated_budget():
    class Operand:
        def __eq__(self, other):
            if isinstance(other, dict):
                other.clear()
            return False

    request = QueryRequest(query="q", source_ids=("s",), budget={"max_tool_calls": 1})
    control = dict(request.budget)
    assert control != Operand()
    assert not control
    assert request.budget != Operand()
    assert BudgetLimits().reduce(request.budget).max_tool_calls == 1


def test_reuse_only_valid_budget_maps():
    original = QueryRequest(query="q", source_ids=("s",), budget={"max_tool_calls": 1})
    second = QueryRequest(query="retry", source_ids=("s",), budget=original.budget)
    assert second.budget == original.budget
    with pytest.raises(ValueError):
        QueryRequest.model_validate(
            {"query": "q", "source_ids": ("s",), "budget": [("max_tool_calls", 1)]}
        )
