"""Candidate boundary checks with copied tamper fixtures and isolated verified driver probes."""

from contextlib import contextmanager
import builtins
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).with_name("qualify.py").resolve()
REPOSITORY = SCRIPT.parents[3]
MANIFEST = REPOSITORY / "eval/manifests/postgresql-pgdg16-alias.json"
spec = importlib.util.spec_from_file_location("candidate_qualification", SCRIPT)
pg = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = pg
spec.loader.exec_module(pg)


class CandidateSelection(unittest.TestCase):
    def candidate_inputs(self):
        manifest = json.loads(MANIFEST.read_text())
        return pg.ProfileInputs("pgdg16-alias", REPOSITORY / manifest["native_root"], MANIFEST,
                                Path(manifest["python"]["wheel_directory"]),
                                Path(manifest["python"]["executable"]).parent.parent)

    def test_cli_requires_known_explicit_profile(self):
        for arguments in ([], ["--profile", "unknown"]):
            result = subprocess.run([sys.executable, "-I", "-B", "-S", str(SCRIPT), *arguments], capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn(b"profile", result.stderr)

    def test_registry_is_closed_and_frozen(self):
        self.assertEqual(set(pg.PROFILES), {"historical16.15", "pgdg16-alias"})
        self.assertEqual(pg.PROFILES["historical16.15"].manifest_sha256, pg.NATIVE_MANIFEST_SHA)
        with self.assertRaises(TypeError):
            pg.PROFILES["unknown"] = pg.PROFILES["pgdg16-alias"]
        with self.assertRaises(AttributeError):
            pg.PROFILES["pgdg16-alias"].server_version = 160015

    def test_direct_child_cannot_bypass_provenance(self):
        result = subprocess.run([sys.executable, "-I", "-B", "-S", str(SCRIPT), "--profile", "pgdg16-alias",
                                 "--stalled-child", "/tmp/raggard-resume-05/pg-lab/must-not-exist"], capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"native root", result.stderr)

    def test_candidate_requires_exact_environment_and_startup_flags(self):
        manifest = json.loads(MANIFEST.read_text())
        inputs = pg.ProfileInputs("pgdg16-alias", REPOSITORY / manifest["native_root"], MANIFEST,
                                  Path(manifest["python"]["wheel_directory"]), Path("/tmp/wrong-environment"))
        with self.assertRaisesRegex(ValueError, "environment|startup"):
            pg.verify_profile(inputs)

    def test_candidate_rejects_each_missing_startup_flag_and_wrong_interpreter(self):
        inputs = self.candidate_inputs()
        executable = "/usr/bin/python3.12"
        for absent in ("isolated", "no_site", "dont_write_bytecode"):
            flags = {"isolated": 1, "no_site": 1, "dont_write_bytecode": 1}
            flags[absent] = 0
            with self.subTest(absent=absent), patch.object(pg.sys, "flags", SimpleNamespace(**flags)), patch.object(pg.sys, "executable", executable):
                with self.assertRaisesRegex(ValueError, "startup"):
                    pg.verify_profile(inputs)
        flags = SimpleNamespace(isolated=1, no_site=1, dont_write_bytecode=1)
        for executable in (str(inputs.python_environment / "bin/python"), "/usr/bin/python3", "/wrong/python"):
            with self.subTest(executable=executable), patch.object(pg.sys, "flags", flags), patch.object(pg.sys, "executable", executable):
                with self.assertRaisesRegex(ValueError, "startup"):
                    pg.verify_profile(inputs)

    def test_wrong_loader_path_and_preloaded_site_hook_fail_before_import(self):
        inputs = self.candidate_inputs()
        flags = SimpleNamespace(isolated=1, no_site=1, dont_write_bytecode=1)
        with patch.object(pg.sys, "flags", flags), patch.object(pg.sys, "executable", "/usr/bin/python3.12"):
            modules = {name: module for name, module in sys.modules.items()
                       if name not in ("psycopg", "psycopg_pool", "typing_extensions", "_virtualenv", "sitecustomize", "usercustomize")}
            with patch.object(pg.sys, "modules", modules), patch.dict(pg.os.environ, {"LD_LIBRARY_PATH": "/wrong/library"}):
                with self.assertRaisesRegex(ValueError, "loader"):
                    pg.verify_profile(inputs)
            with patch.dict(pg.sys.modules, {"sitecustomize": object()}):
                with self.assertRaisesRegex(ValueError, "site hooks"):
                    pg.verify_profile(inputs)

    def test_direct_child_rejects_forged_manifest_before_dependency_import(self):
        inputs = self.candidate_inputs()
        with tempfile.TemporaryDirectory() as directory:
            forged = Path(directory) / "manifest.json"
            forged.write_text('{}')
            inputs = pg.ProfileInputs(inputs.profile, inputs.native_root, forged, inputs.wheel_directory, inputs.python_environment)
            with patch.object(pg, "activate_profile", side_effect=AssertionError("activation before verification")):
                with self.assertRaisesRegex(ValueError, "hash mismatch"):
                    pg.stalled_child(Path(directory) / "socket", False, inputs)
            self.assertFalse((Path(directory) / "socket").exists())

    def test_real_preflight_cli_succeeds_without_loading_packages(self):
        inputs = self.candidate_inputs()
        command = ["/usr/bin/python3.12", "-I", "-B", "-S", str(SCRIPT),
                   *inputs.arguments(), "--preflight-only"]
        env = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"}
        result = subprocess.run(command, env=env, capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["profile"], "pgdg16-alias")

    def test_preflight_cli_rejects_each_missing_startup_flag(self):
        inputs = self.candidate_inputs()
        env = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"}
        for absent in ("-I", "-B", "-S"):
            flags = [flag for flag in ("-I", "-B", "-S") if flag != absent]
            with self.subTest(absent=absent):
                result = subprocess.run(["/usr/bin/python3.12", *flags, str(SCRIPT),
                                         *inputs.arguments(), "--preflight-only"],
                                        env=env, capture_output=True, text=True, timeout=15)
                self.assertEqual(result.returncode, 2, result.stdout)
                self.assertIn("startup", result.stderr)

    def test_activation_and_native_environment_require_verified_state(self):
        inputs = self.candidate_inputs()
        with patch.object(pg.sys, "path", list(sys.path)), patch.dict(pg.os.environ):
            with self.assertRaisesRegex(TypeError, "VerifiedProfile"):
                pg.activate_profile(inputs)
            with self.assertRaisesRegex(TypeError, "VerifiedProfile"):
                pg.native_environment(inputs)

    def test_loader_controls_rejected_before_artifact_verification(self):
        inputs = self.candidate_inputs()
        for name in ("LD_LIBRARY_PATH", "LD_PRELOAD", "LD_AUDIT", "LD_DEBUG", "GLIBC_TUNABLES",
                     "GCONV_PATH", "LOCPATH", "DYLD_LIBRARY_PATH", "LIBPATH", "SHLIB_PATH"):
            value = str(inputs.native_root / "usr/lib/x86_64-linux-gnu") if name == "LD_LIBRARY_PATH" else "synthetic"
            with self.subTest(name=name), patch.dict(pg.os.environ, {name: value}), \
                    patch.object(pg, "verify_candidate_artifacts", side_effect=AssertionError("late boundary")):
                with self.assertRaisesRegex(ValueError, "loader"):
                    pg.verify_profile(inputs)

    def test_bad_candidate_inputs_create_no_evidence(self):
        inputs = self.candidate_inputs()
        with tempfile.TemporaryDirectory() as directory:
            forged = Path(directory) / "forged.json"
            forged.write_text('{}')
            args = SimpleNamespace(profile=inputs.profile, native_root=inputs.native_root,
                                   native_manifest=forged, wheel_directory=inputs.wheel_directory,
                                   python_environment=inputs.python_environment,
                                   evidence_dir=Path("/tmp/raggard-resume-05/pg-lab/forbidden-unverified"))
            with patch.object(Path, "mkdir", side_effect=AssertionError("evidence before verification")), \
                    patch.object(pg, "activate_profile", side_effect=AssertionError("unverified activation")):
                with self.assertRaisesRegex(ValueError, "hash mismatch"):
                    pg.qualify(args)

    def test_verified_driver_reuses_exact_libpq_and_restores_clean_environment(self):
        inputs = self.candidate_inputs()
        code = (
            "import ctypes, importlib.util, json, os, pathlib, sys\n"
            f"spec = importlib.util.spec_from_file_location('probe', {str(SCRIPT)!r})\n"
            "pg = importlib.util.module_from_spec(spec); sys.modules[spec.name] = pg; spec.loader.exec_module(pg)\n"
            f"inputs = pg.ProfileInputs('pgdg16-alias', pathlib.Path({str(inputs.native_root)!r}), "
            f"pathlib.Path({str(MANIFEST)!r}), pathlib.Path({str(inputs.wheel_directory)!r}), "
            f"pathlib.Path({str(inputs.python_environment)!r}))\n"
            "before = dict(os.environ)\n"
            "verified = pg.verify_profile(inputs)\n"
            "assert isinstance(verified, pg.VerifiedProfile)\n"
            "assert 'psycopg' not in sys.modules\n"
            "assert 'libpq.so' not in pathlib.Path('/proc/self/maps').read_text()\n"
            "assert dict(os.environ) == before\n"
            "handle = pg.activate_profile(verified)\n"
            "import psycopg\n"
            "from psycopg.pq.misc import find_libpq_full_path\n"
            "loaded = sorted({line.split()[-1] for line in pathlib.Path('/proc/self/maps').read_text().splitlines() if 'libpq.so' in line})\n"
            "assert ctypes.CDLL('libpq.so.5')._handle == handle._handle\n"
            "assert 'site' not in sys.modules and '_virtualenv' not in sys.modules\n"
            "assert dict(os.environ) == before | {'PSYCOPG_IMPL': 'python'}\n"
            "print(json.dumps({'version': psycopg.pq.version(), 'implementation': psycopg.pq.__impl__, "
            "'loaded': loaded, 'discovery': find_libpq_full_path(), 'reused': True}))\n")
        result = subprocess.run(["/usr/bin/python3.12", "-I", "-B", "-S", "-c", code],
                                env={"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"},
                                capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr)
        print(json.dumps({"event": "verified-driver", **json.loads(result.stdout)}, sort_keys=True))
        self.assertEqual(json.loads(result.stdout), {
            "version": 160016, "implementation": "python", "discovery": "libpq.so.5", "reused": True,
            "loaded": [str(inputs.native_root / "usr/lib/x86_64-linux-gnu/libpq.so.5.16")]})

    def test_native_and_python_process_environments_are_distinct(self):
        verified = pg.verify_profile(self.candidate_inputs())
        self.assertIsInstance(verified, pg.VerifiedProfile)
        with self.assertRaises(AttributeError):
            verified.inputs = self.candidate_inputs()
        self.assertEqual(pg.python_process_environment(verified), {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"})
        root = verified.inputs.native_root
        self.assertEqual(pg.native_environment(verified), {
            "PATH": f"{root / 'usr/lib/postgresql/16/bin'}:/usr/bin:/bin", "LANG": "C.UTF-8",
            "LD_LIBRARY_PATH": str(root / "usr/lib/x86_64-linux-gnu")})

    def test_import_failure_restores_clean_discovery_environment(self):
        verified = pg.verify_profile(self.candidate_inputs())
        original_import = builtins.__import__
        def failed_import(name, *args, **kwargs):
            if name == "psycopg":
                self.assertEqual(os.environ["LD_LIBRARY_PATH"], str(verified.inputs.native_root / "usr/lib/x86_64-linux-gnu"))
                raise ImportError("synthetic driver import failure")
            return original_import(name, *args, **kwargs)
        with patch.object(pg.sys, "path", list(sys.path)), patch.dict(pg.os.environ), \
                patch.object(pg.ctypes, "CDLL", return_value=object()), patch.object(builtins, "__import__", failed_import):
            before = dict(os.environ)
            with self.assertRaisesRegex(ImportError, "synthetic driver import failure"):
                pg.activate_profile(verified)
            self.assertEqual(dict(os.environ), before | {"PSYCOPG_IMPL": "python"})

    def test_child_and_interruption_use_the_trusted_host_entry(self):
        inputs = self.candidate_inputs()
        expected = ["/usr/bin/python3.12", "-I", "-B", "-S", str(SCRIPT), *inputs.arguments()]
        with patch.object(pg.sys, "flags", SimpleNamespace(isolated=1, no_site=1, dont_write_bytecode=1)):
            self.assertEqual(pg.profile_command(inputs), expected)
            self.assertEqual(pg.profile_command(inputs, Path("/usr/bin/python3.12")), expected)
            for executable in (inputs.python_environment / "bin/python", Path("/wrong/python")):
                with self.subTest(executable=executable), self.assertRaisesRegex(ValueError, "interpreter"):
                    pg.profile_command(inputs, executable)
        historical = pg.ProfileInputs("historical16.15", Path("/old/native"), Path("/old/manifest"))
        self.assertEqual(pg.profile_command(historical, Path("/old/python")),
                         ["/old/python", "-I", "-B", str(SCRIPT), *historical.arguments()])

    def test_interruption_rejects_wrong_entry_before_spawning_or_writing(self):
        spec = importlib.util.spec_from_file_location("candidate_interruption", SCRIPT.with_name("test_interruption.py"))
        interruption = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(interruption)
        inputs = self.candidate_inputs()
        args = SimpleNamespace(profile=inputs.profile, native_root=inputs.native_root,
                               native_manifest=inputs.native_manifest, wheel_directory=inputs.wheel_directory,
                               python_environment=inputs.python_environment,
                               python_executable=inputs.python_environment / "bin/python",
                               evidence_dir=Path("/tmp/raggard-resume-05/pg-lab/forbidden-entry"), signal="SIGTERM")
        with patch.object(interruption.subprocess, "Popen", side_effect=AssertionError("unexpected spawn")), \
                patch.object(Path, "mkdir", side_effect=AssertionError("unexpected evidence write")):
            with self.assertRaisesRegex(ValueError, "interpreter"):
                interruption.run(args)

    def test_interruption_checks_provenance_and_uses_shared_command_before_writing(self):
        spec = importlib.util.spec_from_file_location("candidate_interruption", SCRIPT.with_name("test_interruption.py"))
        interruption = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(interruption)
        inputs = self.candidate_inputs()
        args = SimpleNamespace(profile=inputs.profile, native_root=inputs.native_root,
                               native_manifest=inputs.native_manifest, wheel_directory=inputs.wheel_directory,
                               python_environment=inputs.python_environment,
                               python_executable=Path("/usr/bin/python3.12"),
                               evidence_dir=Path("/tmp/raggard-resume-05/pg-lab/entry-control"), signal="SIGTERM")
        with patch.object(interruption.pg, "profile_command", wraps=interruption.pg.profile_command) as command, \
                patch.object(interruption.pg, "verify_profile", return_value=interruption.pg.VerifiedProfile(inputs, {})) as verify, \
                patch.object(Path, "mkdir", side_effect=RuntimeError("stop before writes")), \
                patch.object(interruption.subprocess, "Popen", side_effect=AssertionError("unexpected spawn")):
            with self.assertRaisesRegex(RuntimeError, "stop before writes"):
                interruption.run(args)
            self.assertEqual(command.call_count, 1)
            self.assertEqual(command.call_args.args[1], Path("/usr/bin/python3.12"))
            self.assertEqual(verify.call_count, 1)
            self.assertEqual(verify.call_args.args[0].arguments(), inputs.arguments())

    def test_unrelated_child_socket_rejected_before_activation(self):
        with patch.object(pg, "verify_profile", return_value={}), patch.object(pg, "activate_profile", side_effect=AssertionError("unexpected activation")):
            with self.assertRaisesRegex(ValueError, "owned synthetic"):
                pg.stalled_child(Path("/tmp/unrelated-socket"), False, self.candidate_inputs())

    def test_runtime_identity_checks_both_version_and_loaded_path(self):
        profile = pg.PROFILES["pgdg16-alias"]
        library = Path("/synthetic/usr/lib/x86_64-linux-gnu/libpq.so.5.16")
        packages = {"psycopg": "3.3.9", "psycopg-pool": "3.3.3"}
        pg.check_client_identity(profile, packages, 160016, "python", [str(library)], library)
        for version, implementation, paths in ((160015, "python", [str(library)]),
                                                 (160016, "binary", [str(library)]),
                                                 (160016, "python", ["/other/libpq.so.5.16"])):
            with self.assertRaises(ValueError):
                pg.check_client_identity(profile, packages, version, implementation, paths, library)
        pg.check_server_identity(profile, ("160016", None, "raggard_eval"))
        for identity in (("160015", None, "raggard_eval"), ("160016", "127.0.0.1", "raggard_eval")):
            with self.assertRaises(ValueError):
                pg.check_server_identity(profile, identity)


class CleanLoaderFixture(unittest.TestCase):
    def test_copied_cli_rejects_runtime_soname_before_marker_executes(self):
        clean = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"}
        with tempfile.TemporaryDirectory(prefix="clean-loader-cli-") as temporary:
            directory = Path(temporary)
            repository = directory / "repository"
            script = repository / SCRIPT.relative_to(REPOSITORY)
            script.parent.mkdir(parents=True)
            shutil.copy2(SCRIPT, script)
            interruption = script.with_name("test_interruption.py")
            shutil.copy2(SCRIPT.with_name("test_interruption.py"), interruption)
            manifest = json.loads(MANIFEST.read_text())
            native = repository / manifest["native_root"]
            shutil.copytree(REPOSITORY / manifest["native_root"], native, symlinks=True)
            for relative in (manifest["base_preparation"]["path"], manifest["installed_base_files"]["path"],
                             manifest["python"]["candidate_lock"]["path"], manifest["python"]["environment_snapshot"]["path"]):
                target = repository / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(REPOSITORY / relative, target)
            marker = directory / "native-marker"
            source = directory / "marker.c"
            source.write_text('#include <fcntl.h>\n#include <unistd.h>\n'
                              '__attribute__((constructor)) static void mark(void) {\n'
                              f'  int fd = open({json.dumps(str(marker))}, O_WRONLY|O_CREAT|O_EXCL, 0600);\n'
                              '  if (fd >= 0) { write(fd, "loaded", 6); close(fd); }\n}\n')
            extra = native / "usr/lib/x86_64-linux-gnu/libz.so.1"
            subprocess.run(["/usr/bin/cc", "-shared", "-fPIC", "-Wl,-soname,libz.so.1", str(source), "-o", str(extra)],
                           env=clean, check=True, capture_output=True, timeout=15)
            control = subprocess.run(["/usr/bin/python3.12", "-I", "-B", "-S", "-c",
                                      f"import ctypes; ctypes.CDLL({str(extra)!r})"],
                                     env=clean, capture_output=True, text=True, timeout=5)
            self.assertEqual(control.returncode, 0, control.stderr)
            self.assertEqual(marker.read_text(), "loaded")
            marker.unlink()
            inputs = pg.ProfileInputs("pgdg16-alias", native, MANIFEST,
                                      Path(manifest["python"]["wheel_directory"]),
                                      Path(manifest["python"]["executable"]).parent.parent)
            entry = ["/usr/bin/python3.12", "-I", "-B", "-S", str(script), *inputs.arguments()]
            evidence = directory / "must-not-create-evidence"
            routes = [entry + ["--preflight-only"], entry + ["--evidence-dir", str(evidence)],
                      entry + ["--stalled-child", str(evidence)],
                      ["/usr/bin/python3.12", "-I", "-B", "-S", str(interruption), *inputs.arguments(),
                       "--signal", "SIGTERM", "--python-executable", "/usr/bin/python3.12",
                       "--evidence-dir", str(evidence)]]
            for command in routes:
                with self.subTest(command=command):
                    rejected = subprocess.run(command, env=clean, capture_output=True, text=True, timeout=15)
                    self.assertNotEqual(rejected.returncode, 0, rejected.stdout)
                    self.assertIn("Unbound native members", rejected.stderr)
                    self.assertFalse(marker.exists())
                    self.assertFalse(evidence.exists())
            extra.unlink()
            accepted = subprocess.run(entry + ["--preflight-only"], env=clean, capture_output=True, text=True, timeout=15)
            self.assertEqual(accepted.returncode, 0, accepted.stderr)
            self.assertEqual(json.loads(accepted.stdout)["native_member_count"], 1945)
            self.assertFalse(marker.exists())
            print(json.dumps({"event": "copied-cli-canary", "positive_control": "loaded", "negative_routes": 4,
                              "marker_after_rejection": False, "exact_tree_preflight": "passed"}, sort_keys=True))


class CandidateArtifacts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix="candidate-provenance-")
        cls.directory = Path(cls.temporary.name)
        manifest = json.loads(MANIFEST.read_text())
        cls.native = cls.directory / "native"
        cls.environment = cls.directory / "environment"
        cls.wheels = cls.directory / "wheels"
        shutil.copytree(REPOSITORY / manifest["native_root"], cls.native, symlinks=True)
        shutil.copytree(Path(manifest["python"]["executable"]).parent.parent, cls.environment, symlinks=True)
        shutil.copytree(manifest["python"]["wheel_directory"], cls.wheels, symlinks=True)
        cls.site = cls.environment / "lib/python3.12/site-packages"

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def verify(self, manifest=MANIFEST):
        with patch.object(pg, "process", side_effect=AssertionError("Candidate execution is forbidden")):
            return pg.verify_candidate_artifacts(self.native, self.wheels, self.environment, manifest)

    @contextmanager
    def changed(self, path, action):
        backup = tempfile.TemporaryDirectory(dir=self.directory)
        saved = Path(backup.name) / path.name
        path.rename(saved)
        try:
            action(path, saved)
            yield
        finally:
            if path.is_dir() and not path.is_symlink():
                shutil.rmtree(path)
            else:
                path.unlink(missing_ok=True)
            saved.rename(path)
            backup.cleanup()

    def test_exact_reviewed_artifacts_reach_preflight_without_import(self):
        before = set(sys.modules)
        result = self.verify()
        self.assertEqual(result["native_member_count"], 1945)
        self.assertEqual(result["python_file_count"], 127)
        self.assertEqual(result["native_manifest_sha256"], "6318454b6030614ac5b79cb2644df8ec3b134e5f601e7df3d9f3484159ac6337")
        self.assertFalse({"psycopg", "psycopg_pool", "typing_extensions"} & (set(sys.modules) - before))

    def test_forged_manifest_fails_even_when_self_consistent(self):
        path = self.directory / "forged.json"
        manifest = json.loads(MANIFEST.read_text())
        manifest["libpq_version_num"] = 160015
        path.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            self.verify(path)

    def test_alias_wrong_target_file_missing_and_extra_rejected(self):
        alias = self.native / "usr/lib/x86_64-linux-gnu/libpq.so"
        for action in (lambda p, old: p.symlink_to("libpq.so.5.16"),
                       lambda p, old: p.write_bytes(b"not a symlink"), lambda p, old: None,
                       lambda p, old: p.symlink_to("/usr/lib/x86_64-linux-gnu/libpq.so.5")):
            with self.subTest(action=action), self.changed(alias, action):
                with self.assertRaises((ValueError, FileNotFoundError)):
                    self.verify()
        extra = self.native / "usr/lib/x86_64-linux-gnu/unbound.so"
        extra.write_bytes(b"synthetic")
        try:
            with self.assertRaises(ValueError):
                self.verify()
        finally:
            extra.unlink()

    def test_native_changed_bytes_mode_setid_and_type_rejected(self):
        member = self.native / "usr/lib/postgresql/16/bin/postgres"
        for action in (lambda p, old: (shutil.copy2(old, p), p.write_bytes(b"tampered")),
                       lambda p, old: (shutil.copy2(old, p), p.chmod(0o700)),
                       lambda p, old: (shutil.copy2(old, p), p.chmod(0o4755)),
                       lambda p, old: p.symlink_to(old.name),
                       lambda p, old: os.mkfifo(p)):
            with self.subTest(action=action), self.changed(member, action):
                with self.assertRaises((ValueError, FileNotFoundError)):
                    self.verify()

    def test_native_symlink_ancestor_rejected(self):
        directory = self.native / "usr/share/postgresql/16"
        with self.changed(directory, lambda p, old: p.symlink_to(old.name)):
            with self.assertRaises(ValueError):
                self.verify()

    def test_successful_verification_does_not_trust_changed_ancestors_on_next_call(self):
        for directory in (self.native / "usr/share", self.environment / "lib", self.wheels):
            with self.subTest(directory=directory):
                self.assertEqual(self.verify()["native_member_count"], 1945)
                with self.changed(directory, lambda path, saved: path.symlink_to(saved)):
                    with self.assertRaises(ValueError):
                        self.verify()
                self.assertEqual(self.verify()["native_member_count"], 1945)

    def test_failed_verification_does_not_trust_changed_input_on_next_call(self):
        alias = self.native / "usr/lib/x86_64-linux-gnu/libpq.so"
        with self.changed(alias, lambda path, saved: path.write_bytes(b"wrong alias")):
            with self.assertRaises(ValueError):
                self.verify()
        member = self.site / "typing_extensions.py"
        with self.changed(member, lambda path, saved: path.write_bytes(b"changed after rejected invocation")):
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                self.verify()
        self.assertEqual(self.verify()["python_file_count"], 127)

    def test_symlink_above_artifact_root_rejected_after_valid_verification(self):
        self.assertEqual(self.verify()["native_member_count"], 1945)
        with tempfile.TemporaryDirectory(prefix="candidate-parent-link-") as directory:
            linked_parent = Path(directory) / "parent"
            linked_parent.symlink_to(self.directory)
            with self.assertRaisesRegex(ValueError, "Symlink ancestor"):
                pg.verify_candidate_artifacts(linked_parent / self.native.name, self.wheels, self.environment, MANIFEST)
        self.assertEqual(self.verify()["native_member_count"], 1945)

    def test_python_symlink_ancestor_and_interpreter_substitution_rejected(self):
        for member in (self.site / "psycopg", self.environment / "bin/python"):
            with self.subTest(member=member), self.changed(member, lambda p, old: p.symlink_to(old)):
                with self.assertRaises(ValueError):
                    self.verify()

    def test_wheel_installed_module_typing_extension_and_hook_tamper_rejected(self):
        paths = [self.wheels / "psycopg-3.3.9-py3-none-any.whl", self.site / "psycopg/__init__.py",
                 self.site / "typing_extensions.py", self.site / "_virtualenv.pth", self.environment / "pyvenv.cfg"]
        for member in paths:
            with self.subTest(member=member), self.changed(member, lambda p, old: (shutil.copy2(old, p), p.write_bytes(b"tampered"))):
                with self.assertRaises(ValueError):
                    self.verify()

    def test_supported_host_entry_ignores_and_rejects_environment_startup_overrides(self):
        marker = self.directory / "startup-executed"
        hook = self.environment / "bin/sitecustomize.py"
        hook.write_text(f"from pathlib import Path; Path({str(marker)!r}).touch()")
        override = self.environment / "bin/python._pth"
        override.write_text("/usr/lib/python3.12\n/usr/lib/python3.12/lib-dynload\n.\nimport site\n")
        probe = self.directory / "preflight.py"
        probe.write_text(
            "import importlib.util, pathlib, sys\n"
            f"spec = importlib.util.spec_from_file_location('probe', {str(SCRIPT)!r})\n"
            "pg = importlib.util.module_from_spec(spec); sys.modules[spec.name] = pg; spec.loader.exec_module(pg)\n"
            f"pg.verify_candidate_artifacts(pathlib.Path({str(self.native)!r}), pathlib.Path({str(self.wheels)!r}), "
            f"pathlib.Path({str(self.environment)!r}), pathlib.Path({str(MANIFEST)!r}))\n"
            "print('verified')\n")
        try:
            result = subprocess.run(["/usr/bin/python3.12", "-I", "-B", "-S", str(probe)],
                                    env={"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"},
                                    capture_output=True, text=True, timeout=15)
            self.assertFalse(marker.exists(), result.stderr)
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertIn("startup override", result.stderr)
        finally:
            override.unlink()
            hook.unlink()
        control = subprocess.run(["/usr/bin/python3.12", "-I", "-B", "-S", str(probe)],
                                 env={"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"},
                                 capture_output=True, text=True, timeout=15)
        self.assertEqual(control.returncode, 0, control.stderr)
        self.assertEqual(control.stdout, "verified\n")

    def test_each_environment_startup_override_is_rejected(self):
        for relative in ("python._pth", "bin/python._pth", "bin/python3.12._pth",
                         "bin/sitecustomize.py", "bin/usercustomize.pyc"):
            path = self.environment / relative
            path.write_text("synthetic startup override")
            try:
                with self.subTest(relative=relative), self.assertRaisesRegex(ValueError, "startup override"):
                    self.verify()
            finally:
                path.unlink()

    def test_extra_python_code_bytecode_and_mode_rejected(self):
        for name in ("surprise.py", "surprise.pyc", "surprise.pth"):
            extra = self.site / name
            extra.write_bytes(b"synthetic")
            try:
                with self.subTest(name=name), self.assertRaises(ValueError):
                    self.verify()
            finally:
                extra.unlink()
        member = self.site / "typing_extensions.py"
        mode = member.stat().st_mode & 0o7777
        try:
            member.chmod(0o644)
            with self.assertRaises(ValueError):
                self.verify()
        finally:
            member.chmod(mode)


class ArtifactPathBoundaries(unittest.TestCase):
    def test_reused_reader_checks_new_paths_and_rechecks_leaf_state(self):
        reader = pg._ArtifactReader()
        with tempfile.TemporaryDirectory(prefix="artifact-reader-") as directory:
            root = Path(directory)
            (root / "first/same").mkdir(parents=True)
            (root / "second").mkdir()
            path = root / "first/same/value"
            path.write_bytes(b"valid")
            path.chmod(0o600)
            expected = hashlib.sha256(b"valid").hexdigest()
            self.assertEqual(reader.read(path, expected, 5, 0o600), b"valid")
            (root / "second/same").symlink_to(root / "first/same")
            with self.assertRaisesRegex(ValueError, "Symlink ancestor"):
                reader.read(root / "second/same/value", expected, 5, 0o600)
            (root / "first/unseen").symlink_to(root / "first/same")
            with self.assertRaisesRegex(ValueError, "Symlink ancestor"):
                reader.read(root / "first/unseen/value", expected, 5, 0o600)
            for name in ("", ".", "..", "../same/value", "/absolute"):
                with self.subTest(name=name), self.assertRaisesRegex(ValueError, "Unsafe artifact member"):
                    reader.member(root / "first", name)
            path.write_bytes(b"wrong")
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                reader.read(path, expected, 5, 0o600)
            path.write_bytes(b"valid")
            with self.assertRaisesRegex(ValueError, "bounded regular file"):
                reader.read(path, expected, 4, 0o600)
            path.chmod(0o644)
            with self.assertRaisesRegex(ValueError, "mode mismatch"):
                reader.read(path, expected, 5, 0o600)
            path.unlink()
            os.mkfifo(path, 0o600)
            with self.assertRaisesRegex(ValueError, "safe regular file"):
                reader.read(path, expected, 5, 0o600)
            path.unlink()
            path.write_bytes(b"valid")
            path.chmod(0o600)
            self.assertEqual(reader.read(path, expected, 5, 0o600), b"valid")

    def test_distinct_roots_unseen_siblings_and_unsafe_names(self):
        with tempfile.TemporaryDirectory(prefix="artifact-paths-") as directory:
            root = Path(directory)
            first, second = root / "first", root / "second"
            (first / "same").mkdir(parents=True)
            second.mkdir()
            (first / "same/value").write_bytes(b"valid")
            expected = hashlib.sha256(b"valid").hexdigest()
            self.assertEqual(pg.strict_bytes(first / "same/value", expected, 5), b"valid")
            (second / "same").symlink_to(first / "same")
            with self.assertRaisesRegex(ValueError, "Symlink ancestor"):
                pg.strict_bytes(second / "same/value", expected, 5)
            (first / "unseen").symlink_to(first / "same")
            with self.assertRaisesRegex(ValueError, "Symlink ancestor"):
                pg.strict_bytes(first / "unseen/value", expected, 5)
            for name in ("", ".", "..", "../same/value", "/absolute"):
                with self.subTest(name=name), self.assertRaisesRegex(ValueError, "Unsafe artifact member"):
                    pg.checked_member(first, name)
            self.assertEqual(pg.strict_bytes(first / "same/value", expected, 5), b"valid")

    def test_leaf_mutations_and_restoration_after_success(self):
        with tempfile.TemporaryDirectory(prefix="artifact-leaves-") as directory:
            path = Path(directory) / "value"
            path.write_bytes(b"valid")
            path.chmod(0o600)
            expected = hashlib.sha256(b"valid").hexdigest()
            self.assertEqual(pg.strict_bytes(path, expected, 5, 0o600), b"valid")
            path.write_bytes(b"wrong")
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                pg.strict_bytes(path, expected, 5, 0o600)
            path.write_bytes(b"valid")
            path.chmod(0o644)
            with self.assertRaisesRegex(ValueError, "mode mismatch"):
                pg.strict_bytes(path, expected, 5, 0o600)
            path.unlink()
            os.mkfifo(path, 0o600)
            with self.assertRaisesRegex(ValueError, "safe regular file"):
                pg.strict_bytes(path, expected, 5, 0o600)
            path.unlink()
            path.write_bytes(b"valid")
            path.chmod(0o600)
            self.assertEqual(pg.strict_bytes(path, expected, 5, 0o600), b"valid")


if __name__ == "__main__":
    unittest.main(verbosity=2)
