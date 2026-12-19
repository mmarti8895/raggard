"""Build the Linux CPython 3.12 evaluation SBOM without installing candidate wheels."""

import hashlib
import io
import json
import re
from email.parser import BytesParser
from pathlib import Path
from zipfile import ZipFile

from packaging.requirements import Requirement
from packaging.specifiers import SpecifierSet
from packaging.utils import canonicalize_name

HERE = Path(__file__).resolve().parent
LOCK = HERE / "postgres.lock"
HISTORY = HERE.parents[1] / "docs/phase0/execution/resume-05/sbom"
TARGET = {
    "python_version": "3.12",
    "python_full_version": "3.12.3",
    "sys_platform": "linux",
    "os_name": "posix",
    "platform_system": "Linux",
    "platform_machine": "x86_64",
    "implementation_name": "cpython",
    "platform_python_implementation": "CPython",
    "implementation_version": "3.12.3",
    "platform_release": "",
    "platform_version": "",
}
ROOT = "postgres-evaluation"


def inspect(directory, name, version, digest, filename):
    data = (directory / filename).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"wheel digest mismatch: {name}")
    properties = {"wheel": filename}
    with ZipFile(io.BytesIO(data)) as wheel:
        [metadata] = [p for p in wheel.namelist() if p.endswith(".dist-info/METADATA")]
        meta = BytesParser().parsebytes(wheel.read(metadata))
        check_metadata(meta, name, version)
        properties["requires-python"] = meta["Requires-Python"]
        for entry in wheel.infolist():
            if entry.is_dir():
                continue
            path = entry.filename
            with wheel.open(entry) as stream:
                head = stream.read(4)
                if head == b"\x7fELF":
                    kind = "elf"
                elif ".dist-info/sboms/" in path and path.endswith(".json"):
                    kind = "sbom"
                elif re.search(
                    r"license|copying|notice|authors", Path(path).name, re.IGNORECASE
                ):
                    kind = "notice"
                else:
                    continue
                properties[kind + ":" + path] = hashlib.sha256(
                    head + stream.read()
                ).hexdigest()
    license_record = (
        {"expression": meta["License-Expression"]}
        if meta["License-Expression"]
        else {"license": {"name": meta["License"]}}
    )
    component = {
        "type": "library",
        "bom-ref": name,
        "name": name,
        "version": version,
        "purl": f"pkg:pypi/{name}@{version}",
        "hashes": [{"alg": "SHA-256", "content": digest}],
        "licenses": [license_record],
        "properties": [
            {"name": "raggard:" + key, "value": value}
            for key, value in sorted(properties.items())
        ],
    }
    return component, meta.get_all("Requires-Dist", [])


def check_metadata(meta, name, version):
    if (
        canonicalize_name(meta["Name"]) != name
        or meta["Version"] != version
        or TARGET["python_full_version"] not in SpecifierSet(meta["Requires-Python"])
    ):
        raise ValueError(f"metadata mismatch: {name}")


def resolve(roots, packages):
    edges = {ROOT: set()}
    todo = [(ROOT, Requirement(pin)) for pin in roots]
    seen = set()
    while todo:
        parent, req = todo.pop()
        name = canonicalize_name(req.name)
        if name not in packages or packages[name][0] not in req.specifier:
            raise ValueError(f"unsatisfied dependency: {req}")
        edges[parent].add(name)
        edges.setdefault(name, set())
        for extra in sorted({"", *req.extras}):
            if (name, extra) in seen:
                continue
            seen.add((name, extra))
            for child in map(Requirement, packages[name][1]):
                if not child.marker or child.marker.evaluate(
                    {**TARGET, "extra": extra}
                ):
                    todo.append((name, child))
    if set(edges) != {ROOT, *packages}:
        raise ValueError("unreachable wheel in lock")
    return [
        {"ref": key, "dependsOn": sorted(value)} for key, value in sorted(edges.items())
    ]


def build(directory):
    bindings = {
        (canonicalize_name(b["name"]), b["version"], b["sha256"]): b["wheel"]
        for b in json.loads((HISTORY / "artifact-bindings.json").read_bytes())
    }
    components = []
    packages = {}
    for line in LOCK.read_text("utf8").splitlines():
        if line.startswith("#"):
            continue
        pin, digest = line.split(" --hash=sha256:")
        name, version = pin.split("==")
        filename = bindings.get((name, version, digest))
        if name in packages or not filename:
            raise ValueError(f"invalid or duplicate binding: {name}")
        component, requires = inspect(directory, name, version, digest, filename)
        components.append(component)
        packages[name] = (version, requires)
    roots = (HERE / "postgres.in").read_text("utf8").splitlines()
    return {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "version": 1,
        "metadata": {
            "component": {"type": "library", "bom-ref": ROOT, "name": ROOT},
            "properties": [
                {"name": "raggard:target", "value": "CPython 3.12.3 Linux x86_64"}
            ],
        },
        "components": components,
        "dependencies": resolve(roots, packages),
    }
