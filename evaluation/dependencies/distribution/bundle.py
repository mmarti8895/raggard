"""Stage the local Compose qualification candidate without pulling or running images."""

import argparse
import json
import subprocess
import sys
import tempfile
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMPOSE = HERE / "compose.json"
REVIEWED_COMPOSE = "3a12702eedab01d7d7de9a5eab55826586ae0acf3f181a17f6d1d16da268b9fc"
REGISTRY = ROOT / "docs/phase0/execution/distribution/registry"
REVIEWED_INPUTS = "ab66a117a891d371cbf920befd2c4ac219791105ea981dc07c3d00fcae5ebe3f"
REVIEWED_LOCK = "834f00544320a226710f30707541f554c98ca1a69efe8b0ec6fc96752c9b578d"
IMAGES = {"nexus": "node", "postgres": "pg", "contracts": "py"}
ASSETS = (
    "app.css",
    "app.mjs",
    "engine.mjs",
    "studio.css",
    "studio.mjs",
    "budget.mjs",
    "index.html",
    "packing.mjs",
    "policy.mjs",
    "explore.css",
    "explore.mjs",
    "server.mjs",
)


def verified(name: str, expected: str) -> dict:
    raw = (REGISTRY / name).read_bytes()
    if "sha256:" + sha256(raw).hexdigest() != expected:
        raise ValueError(f"Digest mismatch for {name}")
    return json.loads(raw)


def check_schemas(files: dict[str, bytes], command: list[str]) -> None:
    receipt = (REGISTRY.parent / "inventory.json").read_bytes().replace(b"\r\n", b"\n")
    actual = {
        name: sha256(data.replace(b"\r\n", b"\n")).hexdigest()
        for name, data in files.items()
    }
    if (
        sha256(receipt).hexdigest() != REVIEWED_INPUTS
        or actual != json.loads(receipt)["files"]
    ):
        raise ValueError("Unreviewed schema inputs or workspace files")
    with tempfile.TemporaryDirectory() as private:
        root = Path(private)
        for name in list(files):
            if name.startswith("contracts/"):
                path = root / name.removeprefix("contracts/")
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(files.pop(name).replace(b"\r\n", b"\n"))
        subprocess.run(
            [sys.executable, *command[1:]],
            cwd=root,
            stdin=subprocess.DEVNULL,
            check=True,
            timeout=10,
        )


def stage(destination: Path, *, build_only_contracts: bool = False) -> None:
    files = {"compose.json": COMPOSE.read_bytes()}
    compose = json.loads(files["compose.json"])
    services = compose["services"]
    if services.keys() != IMAGES.keys() or any(
        service["platform"] != "linux/amd64" for service in services.values()
    ):
        raise ValueError("Compose service or platform outside reviewed profile")
    inventory = {}
    for service, name in IMAGES.items():
        image = services[service]["image"]
        _, _, pin = image.partition("@")
        if not pin:
            raise ValueError("Missing image pin")
        manifest = verified(name + ".json", pin)
        config = verified(name + ".config.json", manifest["config"]["digest"])
        if config["os"] != "linux" or config["architecture"] != "amd64":
            raise ValueError("Unsupported platform")
        inventory[service] = {
            "image": image,
            "config": manifest["config"]["digest"],
            "layers": [item["digest"] for item in manifest["layers"]],
        }

    if (
        sha256(files["compose.json"].replace(b"\r\n", b"\n")).hexdigest()
        != REVIEWED_COMPOSE
    ):
        raise ValueError("Compose configuration differs from reviewed profile")

    for asset in ASSETS:
        files[f"nexus/{asset}"] = (ROOT / "nexus" / asset).read_bytes()
    for module in ("evidence", "query", "export"):
        path = f"raggard/contracts/{module}.py"
        files["contracts/" + path] = (ROOT / "src" / path).read_bytes()
    for schema in ("evidence", "query"):
        path = f"docs/contracts/local-{schema}.schema.json"
        files["contracts/" + path] = (ROOT / path).read_bytes()

    lock = (HERE.parent / "postgres.lock").read_text(encoding="utf-8")
    if build_only_contracts:
        if sha256(lock.encode()).hexdigest() != REVIEWED_LOCK:
            raise ValueError("Unreviewed PostgreSQL lock")
        check_schemas(files, services.pop("contracts")["command"])
        del inventory["contracts"]
        files["compose.json"] = (json.dumps(compose, indent=2) + "\n").encode()

    hashes: dict[str, str] = {}
    destination.mkdir()
    for key, content in files.items():
        target = destination / key
        target.parent.mkdir(parents=True, exist_ok=True)
        normalized = content.replace(b"\r\n", b"\n")
        target.write_bytes(normalized)
        hashes[key] = sha256(normalized).hexdigest()
    receipt = {
        "files": hashes,
        "images": inventory,
        "wheel_candidates": [line for line in lock.splitlines() if "==" in line],
    }
    (destination / "inventory.json").write_bytes(
        (json.dumps(receipt, indent=2, sort_keys=True) + "\n").encode()
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument(
        "--build-only-contracts",
        action="store_true",
        help="verify pinned schemas locally and omit the held checker image",
    )
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    stage(args.destination, build_only_contracts=args.build_only_contracts)
