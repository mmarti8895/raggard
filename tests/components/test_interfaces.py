import json
from pathlib import Path

import pytest

from raggard.v1.interfaces import (
    OPERATIONS,
    artifacts,
    describe,
    from_cli,
    from_http,
    from_mcp,
    prepare,
)
from raggard.v1.records import QueryRequest

REQUEST = {"query": "exact terms", "source_ids": ["repo-1"]}
RAW = json.dumps(REQUEST).encode()
KEY = "rq-1"


def test_four_routes_one_typed_request():
    expected = prepare("query", RAW, idempotency_key=KEY)
    assert isinstance(expected.body, QueryRequest)
    assert expected.body.query == "exact terms" and expected.key == KEY
    assert from_http("POST", "/v1/query", RAW, key=KEY) == expected
    assert (
        from_mcp(
            "context_query", json.dumps(REQUEST | {"idempotency_key": KEY}).encode()
        )
        == expected
    )
    assert from_cli(["query"], RAW, key=KEY) == expected
    assert prepare("query", RAW).key
    read = prepare("read", b"{}", resource="e1")
    assert (
        from_http("GET", "/v1/evidence/e1", b"")
        == read
        == from_mcp("context_read", b'{"id":"e1"}')
    )
    assert from_cli(["node", "describe"], b"{}", resource="abc") == from_mcp(
        "context_node_describe", b'{"id":"abc"}'
    )
    invoke = b'{"version":"1.0.0","input":{"ticket":"test"}}'
    assert from_http("POST", "/v1/nodes/abc/runs", invoke, key=KEY) == from_mcp(
        "context_node_run",
        b'{"node_id":"abc","version":"1.0.0","input":{"ticket":"test"},"idempotency_key":"rq-1"}',
    )


def test_controls_and_admin_boundary():
    for call in (
        lambda: from_http("POST", "/v1/query", RAW),
        lambda: from_http("GET", "/v1/evidence/e1", RAW),
        lambda: from_http("POST", "/v1/sources/x/pause", b"{}", key=KEY),
        lambda: from_http("GET", "/v1/history", b""),
        lambda: from_http("GET", "/v1/sources/../jobs", b""),
        lambda: from_http("GET", "/v1/evidence/abc", b"", key=KEY),
        lambda: from_mcp("context_query", RAW),
        lambda: from_mcp("context_history", b"{}"),
        lambda: from_mcp("context_approval_decide", b"{}"),
        lambda: from_mcp("context_query", b"[]"),
        lambda: from_cli(["sudo"], b"{}"),
        lambda: prepare("query", RAW, idempotency_key="a b"),
        lambda: prepare("query", RAW, resource="x"),
        lambda: prepare(
            "query", b'{"query":"first","query":"second","source_ids":["x"]}'
        ),
        lambda: prepare("query", b" " * 65537),
        lambda: prepare("query", b'{"tenant_id":"x"}'),
        lambda: prepare("query", b'{"x":NaN}'),
    ):
        with pytest.raises(ValueError):
            call()
    pause = from_http("POST", "/v1/sources/x/pause", b"{}", key=KEY, revision="r1")
    assert pause.resource == "x" and pause.revision == "r1"


def test_description_is_bounded_and_current():
    spec, tools = describe()
    assert spec["openapi"] == "3.1.0"
    assert len(OPERATIONS) == len({(op.method, op.path) for op in OPERATIONS.values()})
    assert set(spec["paths"]["/v1/sources"]) == {"post", "get"}
    assert "409" in spec["paths"]["/v1/query"]["post"]["responses"]
    assert "If-Match" in {
        p["name"] for p in spec["paths"]["/v1/sources/{id}"]["patch"]["parameters"]
    }
    assert "BoundEvidence" not in spec["components"]["schemas"]
    by_name = {tool["name"]: tool["inputSchema"] for tool in tools}
    assert set(by_name) == {
        "context_" + s
        for s in (
            "query",
            "search",
            "read",
            "sql",
            "symbols",
            "node_list",
            "node_describe",
            "node_run",
            "workflow_run",
            "run_status",
        )
    }
    assert "idempotency_key" in by_name["context_query"]["required"]
    assert "node_id" in by_name["context_node_run"]["required"]
    for name, content in artifacts().items():
        assert Path("docs/contracts", name).read_text(encoding="utf8") == content


def test_tool_inputs_agree_with_both_adapters():
    from importlib import import_module

    validator = import_module("jsonschema").Draft202012Validator
    inputs: dict[str, dict] = {
        "query": REQUEST,
        "search": REQUEST,
        "read": {"id": "e1"},
        "sql": {
            "source_id": "x",
            "view": "orders",
            "statement_id": "total",
            "parameters": {"year": 2025},
            "limit": 20,
        },
        "symbols": {"source_id": "x", "commit": "f" * 40, "identifier": "Builder"},
        "node_list": {"limit": 3},
        "node_describe": {"id": "node"},
        "node_run": {"node_id": "node", "version": "1.0.0", "input": {"issue": "a"}},
        "workflow_run": {"workflow_id": "wf", "version": "1.0.0", "input": {"id": 1}},
        "run_status": {"id": "run"},
    }
    spec, tools = describe()
    for shape in spec["components"]["schemas"].values():
        validator.check_schema(shape)
    for tool in tools:
        name = tool["name"].removeprefix("context_")
        op = OPERATIONS[name]
        data = inputs[name].copy()
        key = KEY if op.keyed else None
        wire = data | ({"idempotency_key": key} if key else {})
        validator.check_schema(tool["outputSchema"])
        validator.check_schema(tool["inputSchema"])
        validator(tool["inputSchema"]).validate(wire)
        if name == "query":
            assert not validator(tool["inputSchema"]).is_valid(
                wire | {"source_ids": ["repo\n"]}
            )
        call = from_mcp(tool["name"], json.dumps(wire).encode())
        resource = data.pop("node_id" if name == "node_run" else "id", None)
        path = op.path.replace("{id}", resource or "")
        raw = json.dumps(data).encode()
        http = from_http(
            op.method,
            path,
            raw if op.keyed else b"",
            key=key,
            params=None if op.keyed else data,
        )
        assert (
            call == http == prepare(name, raw, resource=resource, idempotency_key=key)
        )
        assert call == from_cli(name.split("_"), raw, resource=resource, key=key)
        with pytest.raises(ValueError):
            from_mcp(
                tool["name"], json.dumps(wire | {"principal_id": "someone"}).encode()
            )


def test_nesting_and_control_fields():
    for raw in (
        b"[" * 25000 + b"]" * 25000,
        b'{"id":"x","idempotency_key":null}',
        b'{"id":"x","principal_id":null}',
    ):
        with pytest.raises(ValueError):
            from_mcp("context_read", raw)


def test_companion_example_and_output():
    from importlib import import_module

    text = Path("docs/requirements/resource-integration/PRD.md").read_text(
        encoding="utf8"
    )
    example = json.loads(
        text.split("## 8. API and data model")[1]
        .split(chr(96) * 3 + "json")[1]
        .split(chr(96) * 3)[0]
    )
    node = example["node_id"]
    wire = example | {"idempotency_key": KEY}
    raw = json.dumps({k: v for k, v in example.items() if k != "node_id"}).encode()
    invocation = from_mcp("context_node_run", json.dumps(wire).encode())
    assert invocation == from_http("POST", f"/v1/nodes/{node}/runs", raw, key=KEY)
    assert invocation == from_cli(["node", "run"], raw, key=KEY, resource=node)
    assert invocation == prepare("node_run", raw, idempotency_key=KEY, resource=node)
    shape = next(
        t["inputSchema"] for t in describe()[1] if t["name"] == "context_node_run"
    )
    validator = import_module("jsonschema").Draft202012Validator(shape)
    validator.validate(wire)
    for bad in (
        {"node_id": "a..b"},
        {"input": {"bad key": 1}},
        {"input": {"x" * 65: 1}},
        {"input": {"a\n": 1}},
        {"node_id": "abc\n"},
        {"version": "1.0.0\n"},
        {"node_id": ".node"},
    ):
        assert not validator.is_valid(wire | bad)
        with pytest.raises(ValueError):
            from_mcp("context_node_run", json.dumps(wire | bad).encode())
    output = OPERATIONS["node_run"].response
    data = {
        "schema_version": "1.0.0",
        "run_id": "r",
        "trace_id": "t",
        "status": "complete",
        "reason": "review",
        "route": "node",
        "claims": [],
        "evidence": [],
        "warnings": [],
        "usage": {
            "tool_calls": 0,
            "model_calls": 0,
            "input_tokens": 0,
            "output_tokens": 0,
        },
        "node": {
            "node_id": node,
            "version": "1.2.0",
            "digest": "sha256:" + "f" * 64,
            "binding_revision": "r1",
        },
        "policy_revision": "p",
        "result": {"count": 2},
    }
    assert output.model_validate_json(json.dumps(data)).model_dump()["result"] == {
        "count": 2
    }
    for missing in ("node", "result", "policy_revision"):
        with pytest.raises(ValueError):
            output.model_validate_json(
                json.dumps({k: v for k, v in data.items() if k != missing})
            )
    with pytest.raises(ValueError):
        output.model_validate_json(json.dumps(data | {"status": "denied"}))


def test_sdk_reduces_budget_and_can_reuse_prepared_key():
    from raggard.v1.records import BudgetLimits

    call = prepare("query", RAW, idempotency_key="once")
    assert call.limits(BudgetLimits(max_tool_calls=4)).max_tool_calls == 4
    raised = prepare(
        "query",
        json.dumps(REQUEST | {"budget": {"max_tool_calls": 5}}).encode(),
        idempotency_key=call.key,
    )
    with pytest.raises(ValueError):
        raised.limits(BudgetLimits(max_tool_calls=4))
    assert prepare("read", b"{}", resource="x").limits(BudgetLimits()) == BudgetLimits()
    with pytest.raises(ValueError):
        prepare("query", json.dumps(REQUEST | {"query": "a\u0000b"}).encode())


def test_real_cli_validates_without_displaying_input(monkeypatch, capsys):
    import io
    import sys

    from raggard.v1.cli import main

    for data, expected in ((RAW, 0), (b'{"tenant":"secret"}', 2), (b" " * 65537, 2)):
        monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO(data)))
        monkeypatch.setattr(sys, "argv", ["raggard-contract", "query"])
        assert main() == expected
        out, err = capsys.readouterr()
        assert "secret" not in out + err and "exact terms" not in out + err
        if expected == 0:
            assert json.loads(out) == {
                "operation": "query",
                "path": "/v1/query",
                "method": "POST",
                "validated": True,
            }
        else:
            assert err.strip() == "Invalid request"


@pytest.mark.parametrize(
    "command,body",
    [
        (["query"], REQUEST),
        (
            ["node", "run", "--resource", "node"],
            {"version": "1.0.0", "input": {"id": 1}},
        ),
        (
            ["workflow", "run"],
            {"workflow_id": "wf", "version": "1.0.0", "input": {"id": 1}},
        ),
    ],
)
@pytest.mark.parametrize(
    "budget,expected",
    [({"max_tool_calls": 4}, 0), ({"max_tool_calls": 31}, 2), ({"max_depth": 1}, 2)],
)
def test_cli_enforces_local_budget(
    monkeypatch, capsys, command, body, budget, expected
):
    import io
    import sys

    from raggard.v1.cli import main

    raw = json.dumps(body | {"budget": budget}).encode()
    monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO(raw)))
    monkeypatch.setattr(sys, "argv", ["raggard-contract", *command])
    assert main() == expected
    out, err = capsys.readouterr()
    if expected == 0:
        assert json.loads(out)["validated"] is True and not err
    else:
        assert not out and err.strip() == "Invalid request"


def test_all_http_operations_match_client_commands_and_reject_missing_controls():
    digest = "sha256:" + "f" * 64
    artifact = {"artifact_id": "draft", "version": "1.0.0", "digest": digest}
    node = {"version": "1.0.0", "input": {"event_id": "e"}}
    examples: dict[str, dict] = {
        "Artifact": artifact,
        "Publication": artifact
        | {"review_receipt": "review1", "test_receipt": "test1"},
        "Bindings": {"aliases": {"orders": "src1"}},
        "Decision": {"decision": "deny", "reason": "Incomplete", "digest": digest},
        "Empty": {},
        "NodeInvocation": node,
        "Page": {"limit": 10, "cursor": "page2"},
        "QueryRequest": REQUEST,
        "ResourceUpdate": {"credential_ref": "ref1"},
        "ResourceConfig": {
            "connector": "git",
            "version": "1.0.0",
            "endpoint_ref": "repo",
            "operations": ["read"],
            "classification": "internal",
            "access": "read",
            "mapping_revision": "m1",
            "schedule": "manual",
            "retention_days": 7,
            "rate_limit": 10,
            "volume_limit": 500,
            "credential_ref": "local",
        },
        "Sample": {"mapping_revision": "m1", "limit": 10},
        "Search": REQUEST,
        "Sql": {
            "source_id": "src1",
            "view": "orders",
            "statement_id": "sum",
            "parameters": {},
            "limit": 20,
        },
        "Symbols": {"source_id": "src1", "commit": "0" * 40, "identifier": "Product"},
        "Sync": {"mode": "backfill", "limit": 20},
        "WorkflowInvocation": node | {"workflow_id": "report"},
    }
    updates = {
        "run_cancel",
        "workflow_cancel",
        "resource_update",
        "resource_publish",
        "resource_pause",
        "resource_resume",
        "resource_retire",
        "node_publish",
        "node_bind",
        "node_rollback",
        "approval_decide",
    }
    assert len(OPERATIONS) == 47
    for name, op in OPERATIONS.items():
        payload = examples[op.body.__name__]
        raw = json.dumps(payload).encode()
        target = "item" if "{id}" in op.path else None
        url = op.path.replace("{id}", target or "")
        key = KEY if op.method != "GET" else None
        revision = "current" if name in updates else None
        expected = prepare(
            name, raw, resource=target, idempotency_key=key, expected_revision=revision
        )
        assert (
            from_cli(name.split("_"), raw, resource=target, key=key, revision=revision)
            == expected
        )
        if op.method == "GET":
            params = {k: str(v) for k, v in payload.items()}
            assert from_http("GET", url, b"", params=params) == expected
        else:
            assert (
                from_http(op.method, url, raw, key=key, revision=revision) == expected
            )
            with pytest.raises(ValueError):
                from_http(op.method, url, raw, revision=revision)
            if revision:
                with pytest.raises(ValueError):
                    from_http(op.method, url, raw, key=key)
        with pytest.raises(ValueError):
            prepare(
                name,
                json.dumps(payload | {"tenant_id": "other"}).encode(),
                resource=target,
                idempotency_key=key,
                expected_revision=revision,
            )


@pytest.mark.parametrize("limit", ["+1", "1.0", "1000", " 1", "1\n", "01"])
def test_invalid_http_page_limit(limit):
    with pytest.raises(ValueError):
        from_http("GET", "/v1/nodes", b"", params={"limit": limit})


def test_named_cli_commands_outside_the_route_matrix():
    artifact = json.dumps(
        {"artifact_id": "dag", "version": "1.2.0", "digest": "sha256:" + "f" * 64}
    ).encode()
    assert from_cli(["workflow", "validate"], artifact).operation == "workflow_validate"
    assert from_cli(["eval"], b'{"split":"tune"}').operation == "eval"
    assert from_cli(["doctor"], b"{}").operation == "doctor_ready"
    assert (
        from_cli(
            ["ingest"], b'{"mode":"backfill","limit":20}', resource="docs"
        ).operation
        == "resource_sync"
    )
    ref = b'{"credential_ref":"ref1"}'
    call = from_cli(
        ["resource", "reauth"], ref, resource="docs", revision="rev", key=KEY
    )
    assert call == from_http("PATCH", "/v1/sources/docs", ref, key=KEY, revision="rev")
    with pytest.raises(ValueError):
        from_cli(
            ["resource", "reauth"],
            b'{"credential_ref":"ref1","cursor":"x"}',
            resource="docs",
            revision="rev",
        )
    with pytest.raises(ValueError):
        from_cli(["eval"], b'{"split":"held"}')
    with pytest.raises(ValueError):
        from_cli(["eval"], b'{"split":"tune"}', key=KEY)


def test_cli_local_validation_reports_no_http_submission(monkeypatch, capsys):
    import io
    import sys

    from raggard.v1.cli import main

    monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO(b'{"split":"tune"}')))
    monkeypatch.setattr(sys, "argv", ["raggard-contract", "eval"])
    assert main() == 0
    assert json.loads(capsys.readouterr().out) == {
        "validated": True,
        "operation": "eval",
        "method": None,
        "path": None,
    }


def test_reauth_cannot_swap_a_validated_revision():
    from raggard.v1.operations import CredentialRevision, ResourceUpdate

    request = from_cli(
        ["resource", "reauth"],
        b'{"credential_ref":"ref1"}',
        resource="docs",
        revision="rev",
    )
    assert isinstance(request.body, ResourceUpdate)
    with pytest.raises(ValueError, match="frozen"):
        request.body.root = CredentialRevision(credential_ref="ref2")
