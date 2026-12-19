"""Emit only PostgreSQL evaluation pins matching the reviewed Native-33 inventory."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
INVENTORY = HERE.parents[1] / "docs/phase0/execution/native-33/python.cdx.json"
INVENTORY_SHA256 = "845748b266d23c977cd1b2bc0ae9e216d55fab26c19698fc6b689c41a218eb95"


def verified(roots: str, lock: str, inventory: bytes) -> list[str]:
    data = inventory.replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != INVENTORY_SHA256:
        raise ValueError("Unrecognized PostgreSQL inventory. Review Native-33.")

    bom = json.loads(data)
    components = {item["name"]: item for item in bom["components"]}
    edges = {item["ref"]: item["dependsOn"] for item in bom["dependencies"]}
    direct = [
        f"{name}=={components[name]['version']}"
        for name in edges["postgres-evaluation"]
    ]
    if sorted(roots.splitlines()) != sorted(direct):
        raise ValueError("PostgreSQL roots differ from the reviewed profile.")

    pins = [
        f"{name}=={item['version']} --hash=sha256:{item['hashes'][0]['content']}"
        for name, item in components.items()
    ]
    if [line for line in lock.splitlines() if not line.startswith("#")] != pins:
        raise ValueError("PostgreSQL lock differs from the reviewed profile.")
    return pins


if __name__ == "__main__":
    requirements = verified(
        (HERE / "postgres.in").read_text("utf-8"),
        (HERE / "postgres.lock").read_text("utf-8"),
        INVENTORY.read_bytes(),
    )
    print(*requirements, sep="\n")
