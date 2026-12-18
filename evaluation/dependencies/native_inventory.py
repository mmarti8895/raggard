"""Static replay for Native-33. Only read verified archives. Never load an ELF."""

import hashlib
import io
import json
import re
import tarfile
import tomllib
from email.parser import BytesParser
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

EXECUTION = Path(__file__).resolve().parents[2] / "docs/phase0/execution"
OUT = EXECUTION / "native-33"
NOTICE = re.compile(r"license|notice|copying|copyright|authors", re.IGNORECASE)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checked(data, expected):
    if digest(data) != expected:
        raise ValueError(f"digest mismatch for {expected}")
    return io.BytesIO(data)


def check_package(package, name, version):
    if (package["name"], package["version"]) != (name, version):
        raise ValueError(f"identity mismatch for {name} {version}")


def notices(archive):
    return {
        m.name: digest(archive.extractfile(m).read())
        for m in archive
        if m.isfile() and NOTICE.search(PurePosixPath(m.name).name)
    }


def crate_inventory(directory, owners):
    rows = []
    for (name, version, sha), parents in sorted(owners.items()):
        stem = f"{name}-{version}"
        data = checked((directory / (stem + ".crate")).read_bytes(), sha)
        with tarfile.open(fileobj=data) as archive:
            package = tomllib.loads(
                archive.extractfile(stem + "/Cargo.toml").read().decode()
            )["package"]
            check_package(package, name, version)
            rows.append(
                {
                    "name": name,
                    "version": version,
                    "sha256": sha,
                    "license": package["license"],
                    "owners": parents,
                    "notices": notices(archive),
                }
            )
    return rows


def build(wheels, sources, crates):
    previous = (
        (EXECUTION / "resume-05/native/run-03/inventory.json")
        .read_bytes()
        .replace(b"\r\n", b"\n")
    )
    historical = json.load(
        checked(
            previous, "a6c424ac86994f37b6cd9d3adbe50009b0d881f7d711d34fcf0bc59b47963205"
        )
    )
    by_member = {
        (m["artifact"], m["member"], m["sha256"]): m["needed"]
        for m in historical["native_members"]
    }
    bom = json.loads((OUT / "python.cdx.json").read_bytes())
    owners = {}
    wheel_notices = {}
    elf = []
    for c in bom["components"]:
        name = c["name"]
        props = {p["name"]: p["value"] for p in c["properties"]}
        wheel = checked(
            (wheels / props["raggard:wheel"]).read_bytes(), c["hashes"][0]["content"]
        )
        with ZipFile(wheel) as z:
            wheel_notices[name] = {
                m.filename: digest(z.read(m))
                for m in z.infolist()
                if not m.is_dir() and NOTICE.search(PurePosixPath(m.filename).name)
            }
            for key, sha in props.items():
                if key.startswith("raggard:elf:"):
                    member = key.removeprefix("raggard:elf:")
                    checked(z.read(member), sha)
                    elf.append(
                        {
                            "wheel": name,
                            "member": member,
                            "sha256": sha,
                            "needed": by_member[c["purl"], member, sha],
                        }
                    )
                if key.startswith("raggard:sbom:"):
                    data = checked(z.read(key.removeprefix("raggard:sbom:")), sha)
                    for row in json.load(data)["components"]:
                        if row.get("hashes") and row["purl"].startswith("pkg:cargo/"):
                            [crate_sha] = [
                                h["content"]
                                for h in row["hashes"]
                                if h["alg"] == "SHA-256"
                            ]
                            owners.setdefault(
                                (row["name"], row["version"], crate_sha), []
                            ).append(name)
    source_notices = {}
    versions = {c["name"]: c["version"] for c in bom["components"]}
    for source in json.loads((OUT / "sources.json").read_bytes()):
        name = source["name"]
        check_package(source, name, versions[name])
        data = checked((sources / (name + ".tar.gz")).read_bytes(), source["sha256"])
        with tarfile.open(fileobj=data) as archive:
            [info] = [
                m
                for m in archive
                if m.isfile()
                and m.name.count("/") == 1
                and m.name.endswith("/PKG-INFO")
            ]
            meta = BytesParser().parsebytes(archive.extractfile(info).read())
            normalized = re.sub(r"[-_.]+", "-", meta["Name"].lower())
            check_package(
                {"name": normalized, "version": meta["Version"]}, name, versions[name]
            )
            source_notices[name] = notices(archive)
    return {
        "wheel_notices": wheel_notices,
        "elf": elf,
        "source_notices": source_notices,
        "crates": crate_inventory(crates, owners),
    }
