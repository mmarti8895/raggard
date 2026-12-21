"""Read public candidate layers in memory. Never unpack paths or start images."""

import gzip
import io
import json
import tarfile
from hashlib import sha256
from http.client import HTTPException
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[3]
REGISTRY = ROOT / "docs/phase0/execution/distribution/registry"
COMPOSE = ROOT / "evaluation/dependencies/distribution/compose.json"
MEDIA = "application/vnd.oci.image.layer.v1.tar+gzip"
MAX_BLOB = 128 * 1024 * 1024
MAX_RAW = 512 * 1024 * 1024


class Redirect(HTTPRedirectHandler):
    max_redirections = 2

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urlsplit(newurl)
        if (
            target.scheme != "https"
            or target.netloc != "production.cloudfront.docker.com"
        ):
            raise ValueError("Unexpected registry redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


CLIENT = build_opener(Redirect())


def get(request: Request, limit: int) -> bytes:
    try:
        with CLIENT.open(request, timeout=35) as response:
            return response.read(limit + 1)
    except (OSError, HTTPException, ValueError):
        # The redirect URL and bearer must stay out of all output.
        raise RuntimeError("Download failed") from None


def digest(data: bytes) -> str:
    return "sha256:" + sha256(data).hexdigest()


def verified_tar(desc: dict, diff: str, blob: bytes) -> bytes:
    if (
        desc["mediaType"] != MEDIA
        or desc["size"] != len(blob)
        or desc["digest"] != digest(blob)
    ):
        raise ValueError("Unexpected compressed layer")
    with gzip.GzipFile(fileobj=io.BytesIO(blob)) as stream:
        raw = stream.read(MAX_RAW + 1)
    if len(raw) > MAX_RAW or digest(raw) != diff:
        raise ValueError("Unexpected expanded layer")
    return raw


def inspect_layer(desc: dict, diff: str, blob: bytes) -> dict:
    raw = verified_tar(desc, diff, blob)
    row = {
        "digest": desc["digest"],
        "bytes": len(blob),
        "diff_id": diff,
        "expanded_bytes": len(raw),
    }
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        for item in archive:
            if item.name.removeprefix("./") == "var/lib/dpkg/status" and item.isfile():
                data = raw[item.offset_data : item.offset_data + item.size]
                packages = []
                for stanza in data.decode().split("\n\n"):
                    fields = dict(
                        line.split(": ", 1)
                        for line in stanza.splitlines()
                        if line.startswith(
                            ("Package: ", "Version: ", "Architecture: ", "Status: ")
                        )
                    )
                    if fields.get("Status") == "install ok installed":
                        packages.append(
                            "\t".join(
                                fields[k]
                                for k in ("Package", "Architecture", "Version")
                            )
                        )
                row.update(status_digest=digest(data), packages=sorted(packages))
    return row


def profile(name: str, image: str) -> dict:
    repo, pin = image.removeprefix("docker.io/").split("@")
    raw = (REGISTRY / f"{name}.json").read_bytes()
    if digest(raw) != pin:
        raise ValueError("Manifest changed")
    manifest = json.loads(raw)
    config = (REGISTRY / f"{name}.config.json").read_bytes()
    if digest(config) != manifest["config"]["digest"]:
        raise ValueError("Config changed")
    grant = Request(
        f"https://auth.docker.io/token?service=registry.docker.io&scope=repository:{repo}:pull"
    )
    token = json.loads(get(grant, 32768))["token"]
    layers = []
    for desc, diff in zip(
        manifest["layers"], json.loads(config)["rootfs"]["diff_ids"], strict=True
    ):
        if not 0 < desc["size"] <= MAX_BLOB:
            raise ValueError("Oversized layer")
        req = Request(f"https://registry-1.docker.io/v2/{repo}/blobs/{desc['digest']}")
        req.add_unredirected_header("Authorization", "Bearer " + token)
        layers.append(inspect_layer(desc, diff, get(req, desc["size"])))
    return {"image": image, "layers": layers}


def main() -> None:
    services = json.loads(COMPOSE.read_bytes())["services"]
    names = {"nexus": "node", "contracts": "py", "postgres": "pg"}
    report = {
        service: profile(name, services[service]["image"])
        for service, name in names.items()
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
