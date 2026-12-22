"""Validate the compact, untrusted W1 inventory."""

import json

_STAGES = (
    "identity",
    "controls",
    "export",
    "file",
    "xml",
    "layers",
    "filters",
    "counts",
    "ok",
)
_FIELDS = frozenset(
    [
        "stage",
        "identity",
        "controls",
        "primary",
        "quota",
        "bytes",
        "layers",
        "filters",
        "hard",
        "redirects",
        "detail",
    ]
)


def validate(raw: bytes) -> dict[str, int | str]:
    """Keep partial observations separate from successful WFP inventory."""
    error = ValueError("Invalid W1 report")
    if len(raw) > 2048:
        raise error
    try:
        pairs = json.loads(raw.decode("ascii"), object_pairs_hook=tuple)
    except (ValueError, RecursionError):
        raise error from None
    if type(pairs) is not tuple or len(pairs) != len(_FIELDS):
        raise error
    values = dict(pairs)
    if values.keys() != _FIELDS:
        raise error
    stage = values["stage"]
    if stage not in _STAGES or any(
        type(v) is not int for k, v in pairs if k != "stage"
    ):
        raise error

    progress = _STAGES.index(stage)
    has_controls = progress > _STAGES.index("controls")
    privileges = (0, 1) if has_controls else (-1,)
    byte_range = range(1, 33554433) if progress >= _STAGES.index("xml") else (0,)
    layer_range = (
        range(9)
        if stage == "layers"
        else (8 if progress > _STAGES.index("layers") else 0,)
    )
    filter_range = (
        range(int(progress > _STAGES.index("filters")), 1000000)
        if progress >= _STAGES.index("filters")
        else (0,)
    )
    if not (
        values["identity"] == int(progress > 0)
        and values["controls"] == int(has_controls)
        and values["primary"] in privileges
        and values["quota"] in privileges
        and values["bytes"] in byte_range
        and values["layers"] in layer_range
        and values["filters"] in filter_range
        and 0 <= values["detail"] <= {"file": 4, "xml": 1}.get(stage, 0)
    ):
        raise error
    hard, redirects = values["hard"], values["redirects"]
    if stage == "ok":
        if min(hard, redirects) < 0 or hard + redirects > values["filters"]:
            raise error
    elif (hard, redirects) != (-1, -1):
        raise error
    return values
