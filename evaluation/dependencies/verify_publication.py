"""Replay signed publication claims without importing the evaluated wheels."""

import json
import os
import unittest
from pathlib import Path

import pypi_attestations as pa
from cryptography import x509
from sigstore.verify import policy

from evaluation.dependencies.native_inventory import OUT, checked, digest

BASE = Path(os.environ["RG_QUALIFICATION"])
CACHE = BASE / "native-33"
PUBLISH = "https://docs.pypi.org/attestations/publish/v1"


class Publication(unittest.TestCase):
    def test_native_distributions(self):
        raw = (
            (OUT.parent / "native-37/publication.json")
            .read_bytes()
            .replace(b"\r\n", b"\n")
        )
        records = json.load(
            checked(
                raw, "d9b3c68a63e7349da090f9f5bbf1dd9d278027809f13ad2eed8b68d4eef8afe7"
            )
        )
        sources = {
            s["name"]: s for s in json.loads((OUT / "sources.json").read_bytes())
        }
        wheels = {
            r["wheel"]: r for r in json.loads((OUT / "publication.json").read_bytes())
        }
        sbom = json.loads((OUT / "python.cdx.json").read_bytes())
        selected = {c["name"]: c for c in sbom["components"]}
        self.assertEqual(records.keys(), sources.keys())
        self.assertEqual({r["wheel"] for r in records.values()}, wheels.keys())
        missing = set()
        for name, record in records.items():
            with self.subTest(name=name):
                wheel = pa.Distribution.from_file(
                    CACHE / "rg-inventory32" / record["wheel"]
                )
                archive = CACHE / "rg-native33-sources" / f"{name}.tar.gz"
                sdist = pa.Distribution(
                    name=record["sdist"], digest=digest(archive.read_bytes())
                )
                self.assertEqual(wheel.digest, record["wheel_sha256"])
                component = selected[name]
                self.assertEqual(component["version"], sources[name]["version"])
                self.assertIn(
                    {"alg": "SHA-256", "content": wheel.digest}, component["hashes"]
                )
                self.assertIn(
                    {"name": "raggard:wheel", "value": wheel.name},
                    component["properties"],
                )
                self.assertEqual(sdist.digest, record["sdist_sha256"])
                self.assertEqual(sdist.digest, sources[name]["sha256"])
                self.assertEqual(sdist.name, sources[name]["url"].split("/")[-1])
                original = wheels[record["wheel"]]
                if "publisher" not in record:
                    missing.add(name)
                    self.assertEqual(original["http_status"], 404)
                    self.assertEqual(record["wheel_http_status"], 404)
                    self.assertEqual(record["sdist_http_status"], 404)
                    continue
                self.assertEqual(
                    original["response_sha256"],
                    record["wheel_verification"]["provenance_sha256"],
                )
                publisher = pa.GitHubPublisher(**record["publisher"])
                self.check_claim(
                    archive.with_name(f"{name}.provenance.json"),
                    wheel,
                    publisher,
                    record["wheel_verification"],
                )
                self.check_claim(
                    BASE / "native-37" / f"{name}.json",
                    sdist,
                    publisher,
                    record["sdist_verification"],
                )
                for key in ("revision", "ref", "workflow_uri"):
                    self.assertEqual(
                        record["wheel_verification"][key],
                        record["sdist_verification"][key],
                    )
        self.assertEqual(missing, {"cffi", "pydantic-core", "pyyaml", "zstandard"})

    def check_claim(self, path, artifact, publisher, claim):
        raw = path.read_bytes()
        self.assertEqual(digest(raw), claim["provenance_sha256"])
        (bundle,) = pa.Provenance.model_validate_json(raw).attestation_bundles
        (attestation,) = bundle.attestations
        predicate, details = attestation.verify(publisher, artifact, offline=True)
        self.assertEqual(predicate, PUBLISH)
        self.assertFalse(details)
        cert = x509.load_der_x509_certificate(
            attestation.verification_material.certificate
        )
        policy.OIDCSourceRepositoryURI(
            "https://github.com/" + publisher.repository
        ).verify(cert)
        policy.OIDCSourceRepositoryDigest(claim["revision"]).verify(cert)
        policy.OIDCSourceRepositoryRef(claim["ref"]).verify(cert)
        policy.OIDCBuildConfigURI(claim["workflow_uri"]).verify(cert)

        altered = pa.Distribution(name=artifact.name, digest="0" * 64)
        with self.assertRaisesRegex(
            pa.VerificationError, "does not match distribution digest"
        ):
            attestation.verify(publisher, altered, offline=True)
        other = pa.GitHubPublisher(
            repository=publisher.repository, workflow="wrong.yml"
        )
        with self.assertRaisesRegex(pa.VerificationError, "Build Config URI"):
            attestation.verify(other, artifact, offline=True)
