"""Source gates and one-property classifier controls. No real socket is opened."""

import argparse
import importlib.util
import json
from pathlib import Path
import tempfile
import traceback
from types import SimpleNamespace
from unittest.mock import patch


def require(condition, name):
    if not condition:
        raise AssertionError(name)


root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("--fixture", type=Path, default=root / "test_dspy_cache.py")
args = parser.parse_args()
spec = importlib.util.spec_from_file_location("cache_fixture", args.fixture)
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)
checks = []
fixture.verify_sources(root / "source-manifest.json")
checks.append("valid_exact_sources_accepted")
with tempfile.TemporaryDirectory(prefix="gate-controls-", dir=root) as directory:
    path = Path(directory)
    for label, field, bad_value in [("wrong_source_rejected", "source", "0" * 64),
                                    ("wrong_version_rejected", "version", "0.0.0")]:
        manifest = json.loads((root / "source-manifest.json").read_text())
        if field == "source":
            manifest["dspy"]["members"]["dspy/__init__.py"] = bad_value
        else:
            manifest["dspy"]["version"] = bad_value
        modified = path / "wrong-source.json"
        modified.write_text(json.dumps(manifest))
        try:
            fixture.verify_sources(modified)
        except RuntimeError:
            pass
        else:
            raise AssertionError(label)
        checks.append(label)

    probe_source = fixture.Observation(path).probe_source
    baseline = {"phase": "dspy_import", "event": "socket.bind", "address": ("::1", 0),
                "family": 10, "type": 1, "protocol": 0,
                "source": probe_source, "function": "_has_ipv6"}
    cases = [
        ("valid_probe_remains_denied_and_is_classified", {}, True),
        ("behavior_phase_bind_rejected", {"phase": "behavior"}, False),
        ("different_host_rejected", {"address": ("::2", 0)}, False),
        ("different_port_rejected", {"address": ("::1", 1)}, False),
        ("different_family_rejected", {"family": 2}, False),
        ("different_type_rejected", {"type": 2}, False),
        ("different_protocol_rejected", {"protocol": 1}, False),
        ("different_source_rejected", {"source": probe_source + ".other"}, False),
        ("different_function_rejected", {"function": "other_probe"}, False),
        ("connect_event_rejected", {"event": "socket.connect"}, False),
        ("process_creation_rejected", {"event": "subprocess.Popen"}, False),
    ]
    for label, changes, expected_probe in cases:
        require(len(changes) == (0 if expected_probe else 1), "Each negative must vary exactly one property")
        values = baseline | changes
        observed = fixture.Observation(path)
        observed.phase = values["phase"]
        sock = SimpleNamespace(family=values["family"], type=values["type"], proto=values["protocol"])
        frames = [traceback.FrameSummary(values["source"], 127, values["function"]),
                  traceback.FrameSummary(str(args.fixture), 1, "audit")]
        with patch.object(fixture.traceback, "extract_stack", return_value=frames):
            try:
                observed.audit(values["event"], (sock, values["address"]))
            except RuntimeError:
                pass
            else:
                raise AssertionError("Forbidden event was permitted: " + label)
        require(len(observed.denied_effects) == 1, "Event was not recorded: " + label)
        require(observed.denied_effects[0]["denied_import_ipv6_probe"] is expected_probe,
                "Denied-probe classification mismatch: " + label)
        require(observed.no_unexpected_external_effects() is expected_probe,
                "Denied-probe aggregate mismatch: " + label)
        checks.append(label)
require("dspy" not in fixture.sys.modules, "Source gate unexpectedly imported DSPy")
checks.append("source_gate_never_imported_dspy")
print(json.dumps({"checks": checks, "status": "passed", "scope": "fixture gate controls, not OS isolation"}, sort_keys=True))
