"""Normalize candidate requests without executing them or accepting caller identity."""

import json
import re
from dataclasses import dataclass
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, TypeAdapter
from pydantic.json_schema import models_json_schema

from .operations import (
    OPERATIONS,
    Artifact,
    CredentialRevision,
    Evaluation,
    NodeInvocation,
    Page,
)
from .records import (
    AccessScope,
    BoundEvidence,
    BudgetLimits,
    BudgetReservation,
    Error,
    Identifier,
    NodeId,
    QueryRequest,
    RunSnapshot,
)


@dataclass(frozen=True)
class Request:
    operation: str
    body: BaseModel
    resource: str | None
    key: str | None
    revision: str | None

    def limits(self, current: BudgetLimits) -> BudgetLimits:
        if isinstance(self.body, (QueryRequest, NodeInvocation)):
            return current.reduce(self.body.budget)
        return current


_ID: TypeAdapter[str] = TypeAdapter(Identifier)
_NODE: TypeAdapter[str] = TypeAdapter(NodeId)


def _resource(name: str) -> TypeAdapter[str]:
    return _NODE if name.startswith("node_") else _ID


_TOOLS = {"context_" + name: name for name, op in OPERATIONS.items() if op.tool}


def _unique(items: list[tuple[str, Any]]) -> dict[str, Any]:
    result = dict(items)
    if len(result) != len(items):
        raise ValueError("Duplicate field")
    return result


def _parse(raw: bytes) -> dict[str, Any]:
    if len(raw) > 65536:
        raise ValueError("Request too large")
    try:
        value = json.loads(raw.decode("utf8"), object_pairs_hook=_unique)
    except RecursionError:
        raise ValueError("Excessive nesting") from None
    if not isinstance(value, dict):
        raise json.JSONDecodeError("Expected an object", "", 0)
    return value


def _request(
    name: str,
    values: dict[str, Any],
    resource: str | None,
    key: str | None,
    revision: str | None,
) -> Request:
    op = OPERATIONS[name]
    for required, value, adapter in (
        ("{id}" in op.path, resource, _resource(name)),
        (op.keyed, key, _ID),
        (op.update, revision, _ID),
    ):
        if required != (value is not None):
            raise ValueError("Incorrect transport controls")
        if required:
            adapter.validate_python(value, strict=True)
    body = op.body.model_validate_json(json.dumps(values, allow_nan=False))
    return Request(name, body, resource, key, revision)


def prepare(
    name: str,
    raw: bytes,
    *,
    resource: str | None = None,
    idempotency_key: str | None = None,
    expected_revision: str | None = None,
) -> Request:
    """Create once per SDK or CLI call and reuse the request across retries."""
    if name not in OPERATIONS:
        raise ValueError("Unsupported operation")
    if idempotency_key is None and OPERATIONS[name].keyed:
        idempotency_key = uuid4().hex
    return _request(name, _parse(raw), resource, idempotency_key, expected_revision)


def from_cli(
    words: list[str],
    raw: bytes,
    *,
    resource: str | None = None,
    key: str | None = None,
    revision: str | None = None,
) -> Request:
    name = "_".join(words)
    local: dict[str, type[BaseModel]] = {
        "workflow_validate": Artifact,
        "eval": Evaluation,
    }
    if name in local:
        if any(value is not None for value in (resource, key, revision)):
            raise ValueError("Local validation takes no transport controls")
        body = local[name].model_validate_json(json.dumps(_parse(raw), allow_nan=False))
        return Request(name, body, None, None, None)
    if name == "resource_reauth":
        CredentialRevision.model_validate(_parse(raw))
        name = "resource_update"
    aliases = {"doctor": "doctor_ready", "ingest": "resource_sync"}
    return prepare(
        aliases.get(name, name),
        raw,
        resource=resource,
        idempotency_key=key,
        expected_revision=revision,
    )


def from_http(
    method: str,
    path: str,
    raw: bytes,
    *,
    key: str | None = None,
    revision: str | None = None,
    params: dict[str, Any] | None = None,
) -> Request:
    for name, op in OPERATIONS.items():
        match = re.fullmatch(
            op.path.replace("{id}", r"(?P<id>[A-Za-z0-9_.-]{1,128})"), path
        )
        if op.method == method and match:
            if (method == "GET" and raw) or (params and op.body is not Page):
                raise ValueError("Unexpected arguments")
            values = (params or {}) if method == "GET" else _parse(raw)
            limit = values.get("limit")
            if (
                method == "GET"
                and isinstance(limit, str)
                and re.fullmatch(r"[1-9][0-9]{0,2}", limit)
            ):
                values = values | {"limit": int(limit)}
            return _request(name, values, match.groupdict().get("id"), key, revision)
    raise ValueError("Unknown route")


def from_mcp(tool: str, raw: bytes) -> Request:
    if tool not in _TOOLS:
        raise ValueError("Unsupported tool")
    name = _TOOLS[tool]
    args = _parse(raw)
    resource = (
        args.pop("node_id" if name == "node_run" else "id", None)
        if "{id}" in OPERATIONS[name].path
        else None
    )
    key = args.pop("idempotency_key", None) if OPERATIONS[name].keyed else None
    return _request(name, args, resource, key, None)


def describe() -> tuple[dict[str, Any], list[dict[str, Any]]]:
    public = {t for op in OPERATIONS.values() for t in (op.body, op.response)} | {Error}
    _, schema = models_json_schema(
        [(t, "validation") for t in sorted(public, key=lambda t: t.__name__)],
        ref_template="#/components/schemas/{model}",
    )
    paths: dict[str, Any] = {}
    tools = []

    def content(model: type[BaseModel], media: str = "application/json") -> dict:
        return {media: {"schema": {"$ref": "#/components/schemas/" + model.__name__}}}

    for name, op in OPERATIONS.items():
        parameters = []
        fields = {}
        for present, location, label, argument in (
            (
                "{id}" in op.path,
                "path",
                "id",
                "node_id" if name == "node_run" else "id",
            ),
            (op.keyed, "header", "Idempotency-Key", "idempotency_key"),
            (op.update, "header", "If-Match", "expected_revision"),
        ):
            if present:
                field = (_resource(name) if location == "path" else _ID).json_schema()
                parameters.append(
                    {"in": location, "name": label, "schema": field, "required": True}
                )
                fields[argument] = field
        if op.body is Page:
            parameters.extend(
                {"in": "query", "name": k, "schema": v}
                for k, v in Page.model_json_schema()["properties"].items()
            )
        media = "text/event-stream" if name == "job_events" else "application/json"
        responses = {
            "200": {"description": "Success", "content": content(op.response, media)}
        }
        if op.keyed:
            responses["202"] = {
                "description": "Accepted",
                "content": content(OPERATIONS["run_status"].response),
            }
        for code in ("400", "401", "403", "404", "409", "412", "422", "429", "503"):
            responses[code] = {"$ref": "#/components/responses/Error"}
        operation: dict[str, Any] = {
            "operationId": name,
            "parameters": parameters,
            "responses": responses,
        }
        if op.method != "GET":
            operation["requestBody"] = {"required": True, "content": content(op.body)}
        paths.setdefault(op.path, {})[op.method.lower()] = operation
        if op.tool:
            shape = op.body.model_json_schema()
            shape["properties"].update(fields)
            shape.setdefault("required", []).extend(fields)
            tools.append(
                {
                    "name": "context_" + name,
                    "inputSchema": shape,
                    "outputSchema": op.response.model_json_schema(),
                }
            )
    return {
        "openapi": "3.1.0",
        "info": {"title": "Raggard local qualification", "version": "1.0.0"},
        "security": [{"accessToken": []}],
        "paths": paths,
        "components": {
            "securitySchemes": {
                "accessToken": {
                    "type": "http",
                    "scheme": "bearer",
                    "bearerFormat": "JWT",
                }
            },
            "schemas": schema["$defs"],
            "responses": {
                "Error": {"description": "Safe error", "content": content(Error)}
            },
        },
    }, tools


def artifacts() -> dict[str, str]:
    spec, tools = describe()
    internal = {
        t.__name__: t.model_json_schema()
        for t in (
            AccessScope,
            BoundEvidence,
            BudgetLimits,
            BudgetReservation,
            RunSnapshot,
        )
    }
    return {
        name: json.dumps(data, sort_keys=True, indent=2) + "\n"
        for name, data in (
            ("v1.openapi.json", spec),
            ("v1.mcp.json", tools),
            ("v1.internal.json", internal),
        )
    }
