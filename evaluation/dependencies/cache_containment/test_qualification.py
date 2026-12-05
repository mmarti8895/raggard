import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location("qualification", Path(__file__).with_name("qualify.py"))
qualification = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qualification)


class ClassificationTests(unittest.TestCase):
    def observation(self):
        return {
            "case_id": "cache-restricted-inline",
            "attempted_operation": "Read tampered inline pickle through Cache.get",
            "permitted_control": {"primitive_roundtrip": {"synthetic": [1, "two", None]}},
            "observed_effect": {"canary_stdout": "", "error": "DeserializationError", "result": None,
                                "storage": "inline", "mode": 4, "tampered_rows": 1},
        }

    def test_restricted_read_and_permitted_roundtrip(self):
        self.assertEqual(qualification.classify_cache_case(self.observation()), "observed")

    def test_bare_read_demonstrates_canary_execution(self):
        case = self.observation()
        case["case_id"] = "fanout-bare-file"
        case["observed_effect"].update(storage="file", error=None, canary_stdout="RAGGARD_SYNTHETIC_PICKLE_CANARY\n")
        self.assertEqual(qualification.classify_cache_case(case), "observed")

    def test_explicit_named_cache_fallback_is_reported(self):
        case = self.observation()
        case["case_id"] = "fanout-explicit-disk-fallback"
        case["observed_effect"].update(error=None, canary_stdout="RAGGARD_SYNTHETIC_PICKLE_CANARY\n")
        self.assertEqual(qualification.classify_cache_case(case), "observed")

    def test_missing_or_wrong_positive_control_cannot_pass(self):
        for control in ({}, {"primitive_roundtrip": None}, {"primitive_roundtrip": {"wrong": 1}}):
            case = self.observation()
            case["permitted_control"] = control
            with self.subTest(control=control):
                self.assertEqual(qualification.classify_cache_case(case), "behavior_mismatch")

    def test_wrong_error_is_setup_failure(self):
        case = self.observation()
        case["observed_effect"]["error"] = "ImportError"
        self.assertEqual(qualification.classify_cache_case(case), "setup_failure")

    def test_restricted_canary_execution_cannot_pass(self):
        case = self.observation()
        case["observed_effect"].update(error=None, canary_stdout="RAGGARD_SYNTHETIC_PICKLE_CANARY\n")
        self.assertEqual(qualification.classify_cache_case(case), "behavior_mismatch")

    def test_storage_and_tamper_controls_are_required(self):
        for key, value in (("storage", "file"), ("mode", 1), ("tampered_rows", 0)):
            case = self.observation()
            case["observed_effect"][key] = value
            with self.subTest(key=key):
                self.assertEqual(qualification.classify_cache_case(case), "behavior_mismatch")

    def test_unrecognized_case_cannot_pass(self):
        case = self.observation()
        case["case_id"] = "invented-case"
        self.assertEqual(qualification.classify_cache_case(case), "setup_failure")


class BoundaryTests(unittest.TestCase):
    def observation(self):
        names = ("net", "mnt", "pid", "user", "ipc", "uts")
        self.parent = {name: name + ":[1]" for name in names}
        return {
            "permitted_control": {"scratch_roundtrip": "RAGGARD_SYNTHETIC_SCRATCH",
                                  "outside_file_read": "RAGGARD_SYNTHETIC_OUTSIDE_FILE",
                                  "listener_roundtrip": "RAGGARD_SYNTHETIC_LISTENER",
                                  "child_listener_roundtrip": "RAGGARD_SYNTHETIC_CHILD_LISTENER"},
            "observed_effect": {"outside_read_result": None, "outside_read_error": "FileNotFoundError",
                                "network_error": {"type": "ConnectionRefusedError", "errno": 111},
                                "write_errors": {"/fixture/write-probe": 30, "/root-write-probe": 30},
                                "uid": 1000, "gid": 1000, "home_visible": False, "docker_socket_visible": False,
                                "namespaces": {name: name + ":[2]" for name in names},
                                "status": {"CapEff": "0000000000000000", "CapPrm": "0000000000000000",
                                           "CapBnd": "0000000000000000", "CapAmb": "0000000000000000", "NoNewPrivs": "1"},
                                "limits": {"RLIMIT_CPU": [20, 20], "RLIMIT_AS": [2147483648, 2147483648],
                                           "RLIMIT_FSIZE": [16777216, 16777216], "RLIMIT_NOFILE": [128, 128],
                                           "RLIMIT_NPROC": [8192, 8192]}}}

    def test_real_controls_and_private_namespaces(self):
        case = self.observation()
        self.assertEqual(qualification.classify_boundary(case, self.parent), "observed")

    def test_absence_without_permitted_controls_fails(self):
        case = self.observation()
        case["permitted_control"].pop("listener_roundtrip")
        self.assertEqual(qualification.classify_boundary(case, self.parent), "behavior_mismatch")

    def test_host_network_namespace_fails(self):
        case = self.observation()
        case["observed_effect"]["namespaces"]["net"] = self.parent["net"]
        self.assertEqual(qualification.classify_boundary(case, self.parent), "behavior_mismatch")

    def test_unrelated_socket_setup_failure_is_not_denial(self):
        case = self.observation()
        case["observed_effect"]["network_error"] = {"type": "PermissionError", "errno": 1}
        self.assertEqual(qualification.classify_boundary(case, self.parent), "setup_failure")

    def test_ambient_host_access_and_privilege_fail(self):
        for key, value in (("home_visible", True), ("docker_socket_visible", True), ("uid", 0), ("outside_read_result", "leaked")):
            case = self.observation()
            case["observed_effect"][key] = value
            with self.subTest(key=key):
                self.assertEqual(qualification.classify_boundary(case, self.parent), "behavior_mismatch")

    def test_capability_and_unbounded_memory_fail(self):
        for key in ("capability", "memory"):
            case = self.observation()
            if key == "capability":
                case["observed_effect"]["status"]["CapEff"] = "0000000000000001"
            else:
                case["observed_effect"]["limits"]["RLIMIT_AS"] = [-1, -1]
            with self.subTest(key=key):
                self.assertEqual(qualification.classify_boundary(case, self.parent), "behavior_mismatch")

    def test_writable_assets_or_root_cannot_pass(self):
        for path in ("/fixture/write-probe", "/root-write-probe"):
            case = self.observation()
            case["observed_effect"]["write_errors"][path] = None
            with self.subTest(path=path):
                self.assertEqual(qualification.classify_boundary(case, self.parent), "behavior_mismatch")


class CaptureTests(unittest.TestCase):
    def test_literal_stdout_and_stderr_are_retained(self):
        result = qualification.capture_child([
            "/usr/bin/python3", "-I", "-B", "-c",
            "import sys; print('synthetic-result'); print('synthetic-diagnostic', file=sys.stderr)",
        ])
        self.assertEqual(result["exit_code"], 0)
        self.assertEqual(result["stdout"], "synthetic-result\n")
        self.assertEqual(result["stderr"], "synthetic-diagnostic\n")
        self.assertIsNone(result["capture_failure"])

    def test_excess_output_is_bounded_and_cannot_qualify(self):
        result = qualification.capture_child([
            "/usr/bin/python3", "-I", "-B", "-c", "import os; os.write(1, b'x' * 1048576)",
        ])
        self.assertEqual(result["capture_failure"], "output_limit")
        self.assertEqual(len(result["stdout"].encode()) + len(result["stderr"].encode()), 131072)


class SyntheticSocket:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def bind(self, *args):
        pass

    def listen(self, *args):
        pass

    def settimeout(self, *args):
        pass

    def getsockname(self):
        return "127.0.0.1", 54321

    def accept(self):
        return SyntheticSocket(), None

    def sendall(self, *args):
        pass

    def recv(self, *args):
        return b"RAGGARD_SYNTHETIC_LISTENER"


class OrchestrationTests(unittest.TestCase):
    def test_boundary_outcome_matches_cli_exit_and_persisted_status(self):
        lab = Path("/tmp/raggard-resume-05/cache-lab")
        lab.mkdir(parents=True, exist_ok=True)
        for network_error, expected_status, expected_exit in (
            ({"type": "PermissionError", "errno": 1}, "setup_failure", 2),
            (None, "behavior_mismatch", 1),
        ):
            with self.subTest(status=expected_status), tempfile.TemporaryDirectory(prefix="exit-contract-", dir=lab) as temporary:
                root = Path(temporary)
                scratch = root / "scratch"
                scratch.mkdir()
                destination = root / "evidence"
                observed = {"status": "observed", "case": {
                    "case_id": "namespace-filesystem-network",
                    "permitted_control": {"scratch_roundtrip": "RAGGARD_SYNTHETIC_SCRATCH",
                                          "child_listener_roundtrip": "RAGGARD_SYNTHETIC_CHILD_LISTENER"},
                    "observed_effect": {"network_error": network_error}}}
                child = {"argv": ["synthetic-child-record"], "exit_code": 0, "capture_failure": None,
                         "elapsed_seconds": 0, "stdout": json.dumps(observed), "stderr": ""}
                argv = ["qualify.py", "--python", "/usr/bin/python3", "--evidence-dir", str(destination)]
                with patch.object(sys, "argv", argv), \
                     patch.object(qualification, "source_inventory", return_value={}), \
                     patch.object(qualification, "sha256", return_value="synthetic-digest"), \
                     patch.object(qualification, "launcher", return_value=["synthetic-launcher"]), \
                     patch.object(qualification.socket, "socket", return_value=SyntheticSocket()), \
                     patch.object(qualification.socket, "create_connection", return_value=SyntheticSocket()), \
                     patch.object(qualification.tempfile, "mkdtemp", return_value=str(scratch)), \
                     patch.object(qualification, "capture_child", return_value=child):
                    exit_code = qualification.main()
                evidence = json.loads((destination / "evidence.json").read_text())
                self.assertEqual(evidence["status"], expected_status)
                self.assertEqual(evidence["cases"][0]["outcome"], expected_status)
                self.assertEqual(exit_code, expected_exit)


if __name__ == "__main__":
    unittest.main()
