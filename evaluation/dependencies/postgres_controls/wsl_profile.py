"""Render one trusted profile entry offline, before any candidate activation."""

import json
from hashlib import sha256
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[3]
PROFILE_SHA = "14cbe6d86c610518fd2134a0a3f1f13c5b8cfc5d4e5cec4fa54ec0202b147c30"


def render(source: bytes, rule: dict) -> bytes:
    if sha256(source).hexdigest() != rule["input"]:
        raise ValueError("WSL profile input differs from the reviewed source")
    for old, new in rule["replace"].items():
        source = source.replace(old.encode(), new.encode())
    if sha256(source).hexdigest() != rule["output"]:
        raise ValueError("WSL profile output differs from the reviewed projection")
    return source


def stage(destination: Path, repository: Path = REPOSITORY) -> None:
    """Create a private copy only after validating all reviewed LF source bytes."""
    manifest = repository / "eval/manifests/postgresql-wsl.json"
    raw = manifest.read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != PROFILE_SHA:
        raise ValueError("Unreviewed WSL profile manifest")
    files = {}
    for name, rule in json.loads(raw)["files"].items():
        source = (repository / name).read_bytes().replace(b"\r\n", b"\n")
        files[name] = render(source, rule)
    destination.mkdir(mode=0o700)
    for name, data in files.items():
        path = destination / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as output:
            output.write(data)
