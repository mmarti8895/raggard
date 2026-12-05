"""Negative controls for source verification and denied-event classification."""

import importlib.util
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace


root = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("cache_fixture", root / "test_dspy_cache.py")
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)
checks = []
fixture.verify_sources(root / "source-manifest.json")
checks.append("valid_exact_sources_accepted")
with tempfile.TemporaryDirectory(prefix="gate-controls-", dir=root) as directory:
    path = Path(directory)
    manifest = json.loads((root / "source-manifest.json").read_text())
    manifest["dspy"]["members"]["dspy/__init__.py"] = "0" * 64
    modified = path / "wrong-source.json"
    modified.write_text(json.dumps(manifest))
    try:
        fixture.verify_sources(modified)
    except RuntimeError:
        pass
    else:
        raise AssertionError("Wrong source was accepted")
    checks.append("wrong_source_rejected")
    manifest = json.loads((root / "source-manifest.json").read_text())
    manifest["dspy"]["version"] = "0.0.0"
    modified.write_text(json.dumps(manifest))
    try:
        fixture.verify_sources(modified)
    except RuntimeError:
        pass
    else:
        raise AssertionError("Wrong version was accepted")
    checks.append("wrong_version_rejected")
    sock = SimpleNamespace(family=10, type=1, proto=0)
    for label, phase, event, args in [
        ("behavior_phase_bind_rejected", "behavior", "socket.bind", (sock, ("::1", 0))),
        ("different_address_rejected", "dspy_import", "socket.bind", (sock, ("::1", 1))),
        ("different_callsite_rejected", "dspy_import", "socket.bind", (sock, ("::1", 0))),
        ("process_creation_rejected", "behavior", "subprocess.Popen", ("synthetic",)),
    ]:
        observed = fixture.Observation(path)
        observed.phase = phase
        try:
            observed.audit(event, args)
        except RuntimeError:
            pass
        else:
            raise AssertionError("Forbidden event was permitted")
        assert not observed.no_unexpected_external_effects()
        assert not observed.denied_effects[-1]["denied_import_ipv6_probe"]
        checks.append(label)
assert "dspy" not in fixture.sys.modules
checks.append("source_gate_never_imported_dspy")
print(json.dumps({"checks": checks, "status": "passed", "scope": "fixture gate controls, not OS isolation"}, sort_keys=True))
