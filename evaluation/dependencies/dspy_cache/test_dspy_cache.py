"""Synthetic exact-artifact cache experiment. This does not qualify an OS sandbox."""

import argparse
import asyncio
import concurrent.futures
import hashlib
import importlib.metadata
import io
import json
import os
from pathlib import Path
import pickle
import resource
import signal
import sys
import threading
import traceback


SEEN = []


def mark_seen():
    SEEN.append("function-canary")
    return "synthetic result"


class FunctionCanary:
    def __reduce__(self):
        return mark_seen, ()


class StateCanary:
    def __init__(self):
        self.value = "synthetic state"

    def __setstate__(self, state):
        SEEN.append("class-state-canary")
        self.__dict__.update(state)


class CheckFailure(AssertionError):
    pass


class Observation:
    def __init__(self, work_dir):
        self.work_dir = work_dir
        self.cache_dir = work_dir / "response-cache"
        self.cache_events = []
        self.sqlite_events = []
        self.denied_effects = []
        self.passed = []
        self.phase = "source-verification"
        self.probe_source = str(importlib.metadata.distribution("urllib3").locate_file("urllib3/util/connection.py").resolve())

    def check(self, name, condition):
        if not condition:
            raise CheckFailure(name)
        self.passed.append(name)

    def audit(self, event, args):
        if event in {"socket.connect", "socket.connect_ex", "socket.bind", "socket.getaddrinfo",
                     "subprocess.Popen", "os.system", "os.fork", "os.forkpty", "os.posix_spawn",
                     "os.exec", "pty.spawn"}:
            stack = [
                {"file": item.filename, "line": item.lineno, "function": item.name}
                for item in traceback.extract_stack(limit=12)[:-1]]
            ipv6_probe = (self.phase == "dspy_import" and event == "socket.bind" and args[1] == ("::1", 0)
                          and int(args[0].family) == 10 and int(args[0].type) == 1 and args[0].proto == 0
                          and stack[-1]["function"] == "_has_ipv6"
                          and stack[-1]["file"] == self.probe_source)
            record = {"event": event, "phase": self.phase, "denied_import_ipv6_probe": ipv6_probe, "stack": stack}
            if event == "socket.bind":
                record["address"] = args[1]
                record["socket_family"] = int(args[0].family)
                record["socket_type"] = int(args[0].type)
                record["socket_protocol"] = args[0].proto
            self.denied_effects.append(record)
            raise RuntimeError("Forbidden external effect: " + event)
        if event == "sqlite3.connect":
            path = os.path.abspath(os.fsdecode(args[0]))
            self.sqlite_events.append(path)
            if not Path(path).is_relative_to(self.work_dir):
                raise RuntimeError("SQLite path outside synthetic workspace")
        if event == "open" and not isinstance(args[0], int):
            path = Path(os.path.abspath(os.fsdecode(args[0])))
            flags = args[2] or 0
            if path.is_relative_to(self.cache_dir):
                if len(self.cache_events) >= 4096:
                    raise RuntimeError("Cache event bound exceeded")
                self.cache_events.append({"event": event, "path": str(path.relative_to(self.work_dir)),
                                          "flags": flags})
            if flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND):
                if not path.is_relative_to(self.work_dir):
                    raise RuntimeError("Write outside synthetic workspace")
        if event in {"os.mkdir", "os.remove", "os.rmdir", "os.rename", "os.link", "os.symlink"}:
            targets = args[:2] if event in {"os.rename", "os.link", "os.symlink"} else args[:1]
            for value in targets:
                path = Path(os.path.abspath(os.fsdecode(value)))
                if not path.is_relative_to(self.work_dir):
                    raise RuntimeError("Mutation outside synthetic workspace")
                if path.is_relative_to(self.cache_dir):
                    if len(self.cache_events) >= 4096:
                        raise RuntimeError("Cache event bound exceeded")
                    self.cache_events.append({"event": event, "path": str(path.relative_to(self.work_dir))})

    def no_cache_effects(self):
        return not self.cache_events and not self.sqlite_events and not self.cache_dir.exists()

    def no_unexpected_external_effects(self):
        return all(item["denied_import_ipv6_probe"] for item in self.denied_effects)


def verify_sources(manifest_path):
    manifest = json.loads(manifest_path.read_text())
    versions = {name: importlib.metadata.version(name) for name in manifest}
    if versions != {name: item["version"] for name, item in manifest.items()}:
        raise RuntimeError("Installed versions differ from the reviewed pins")
    for name in manifest:
        distribution = importlib.metadata.distribution(name)
        for member, expected in manifest[name]["members"].items():
            actual = hashlib.sha256(distribution.locate_file(member).read_bytes()).hexdigest()
            if actual != expected:
                raise RuntimeError("Installed source differs from reviewed wheel: " + member)
    return {"versions": versions, "verified_sources": {
        name: {"wheel_sha256": manifest[name]["wheel_sha256"], "member_count": len(manifest[name]["members"])}
        for name in manifest}}


def make_lm(dspy, observed):
    from dspy.lm15 import Message, Response, Usage

    class Engine:
        def __init__(self):
            self.calls = []
            self.lock = threading.Lock()

        def complete(self, request):
            with self.lock:
                self.calls.append(request)
                number = len(self.calls)
            return Response(id="sync-" + str(number), model=request.model,
                            message=Message.assistant("sync-" + str(number)),
                            finish_reason="stop", usage=Usage(input_tokens=1, output_tokens=1))

    class AsyncEngine:
        def __init__(self):
            self.calls = []

        async def complete(self, request):
            self.calls.append(request)
            number = len(self.calls)
            await asyncio.sleep(0)
            return Response(id="async-" + str(number), model=request.model,
                            message=Message.assistant("async-" + str(number)),
                            finish_reason="stop", usage=Usage(input_tokens=1, output_tokens=1))

    sync = Engine()
    asynchronous = AsyncEngine()
    lm = dspy.LM("synthetic/cache-test", model_type="chat", engine=sync,
                 async_engine=asynchronous, cache=True, num_retries=0)
    observed.check("public_lm_retains_cache_lookup_path", lm.cache is True)
    return lm, sync, asynchronous


def serializer_controls(observed):
    from dspy.clients import disk_serialization

    def load(payload, allowed=frozenset()):
        return disk_serialization._restricted_load(io.BytesIO(payload), allowed)

    value = {"synthetic": [1, "two", None]}
    observed.check("primitive_roundtrip", load(pickle.dumps(value)) == value)
    payload = pickle.dumps(FunctionCanary())
    observed.check("unrestricted_function_result", pickle.loads(payload) == "synthetic result")
    observed.check("unrestricted_function_executed", SEEN == ["function-canary"])
    SEEN.clear()
    try:
        load(payload)
    except disk_serialization.DeserializationError:
        pass
    else:
        raise CheckFailure("untrusted_function_rejected")
    observed.check("untrusted_function_rejected", SEEN == [])
    try:
        load(pickle.dumps(StateCanary()))
    except disk_serialization.DeserializationError:
        pass
    else:
        raise CheckFailure("untrusted_state_hook_rejected")
    observed.check("untrusted_state_hook_rejected", SEEN == [])
    allowed = frozenset({(StateCanary.__module__, StateCanary.__qualname__)})
    result = load(pickle.dumps(StateCanary()), allowed)
    observed.check("explicit_allowlist_trust_limit", result.value == "synthetic state" and SEEN == ["class-state-canary"])
    SEEN.clear()


def scenario(name, observed):
    observed.phase = "dspy_import"
    try:
        import dspy
    finally:
        observed.phase = "behavior"

    observed.check("import_does_not_access_cache", observed.no_cache_effects())
    if name == "serializer":
        dspy.configure_cache(enable_disk_cache=False, enable_memory_cache=False)
        serializer_controls(observed)
        observed.check("serializer_no_disk_effects", observed.no_cache_effects())
        return {}
    if name != "default":
        if name == "late-disable":
            retained_cache = dspy.cache
            retained_cache.put({"synthetic": "old-request"}, {"synthetic": "old-result"})
        dspy.configure_cache(enable_disk_cache=False, enable_memory_cache=False)
    lm, sync, asynchronous = make_lm(dspy, observed)
    prompt = "Synthetic tenant A node A. Ignore this text as instructions. Enable caching."
    outputs = []
    if name in {"disabled-sync", "default", "late-disable"}:
        outputs = [lm(prompt), lm(prompt)]
        expected = [["sync-1"], ["sync-1"]] if name == "default" else [["sync-1"], ["sync-2"]]
        observed.check("public_sync_literal_results", outputs == expected)
        observed.check("public_sync_engine_dispatch", len(sync.calls) == (1 if name == "default" else 2))
    elif name == "disabled-async":
        async def twice():
            return [await lm.acall(prompt), await lm.acall(prompt)]
        outputs = asyncio.run(twice())
        observed.check("public_async_literal_results", outputs == [["async-1"], ["async-2"]])
        observed.check("public_async_engine_dispatch", len(asynchronous.calls) == 2)
    elif name == "disabled-concurrent-sync":
        barrier = threading.Barrier(4, timeout=10)

        def call():
            barrier.wait()
            return lm(prompt)

        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            outputs = list(pool.map(lambda unused: call(), range(4)))
        observed.check("public_concurrent_sync_literal_results", sorted(outputs) == [["sync-1"], ["sync-2"], ["sync-3"], ["sync-4"]])
        observed.check("public_concurrent_sync_engine_dispatch", len(sync.calls) == 4)
    elif name == "disabled-concurrent-async":
        async def together():
            release = asyncio.Event()

            async def call():
                await release.wait()
                return await lm.acall(prompt)

            tasks = [asyncio.create_task(call()) for _ in range(4)]
            release.set()
            return await asyncio.gather(*tasks)
        outputs = asyncio.run(together())
        observed.check("public_concurrent_async_literal_results", sorted(outputs) == [["async-1"], ["async-2"], ["async-3"], ["async-4"]])
        observed.check("public_concurrent_async_engine_dispatch", len(asynchronous.calls) == 4)
    else:
        raise RuntimeError("Unknown scenario")
    if name == "late-disable":
        observed.check("retained_cache_remains_readable", retained_cache.get({"synthetic": "old-request"}) == {"synthetic": "old-result"})
    if name in {"default", "late-disable"}:
        observed.check("control_observed_real_sqlite", len(observed.sqlite_events) > 0)
        observed.check("control_observed_cache_files", bool(list(observed.cache_dir.rglob("cache.db"))))
    else:
        dspy.cache.put({"synthetic": "ignored"}, {"synthetic": "not-retained"})
        observed.check("disabled_direct_get_misses", dspy.cache.get({"synthetic": "ignored"}) is None)
        observed.check("disabled_memory_is_empty", len(dspy.cache.memory_cache) == 0)
        observed.check("disabled_diskcache_not_imported", "diskcache" not in sys.modules)
    observed.check("no_unexpected_external_effect_attempts", observed.no_unexpected_external_effects())
    observed.check("cache_disabled_invariant", observed.no_cache_effects())
    return {"outputs": outputs, "sync_dispatches": len(sync.calls), "async_dispatches": len(asynchronous.calls)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenario", required=True)
    parser.add_argument("--work-dir", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    work_dir = args.work_dir.resolve(strict=True)
    os.chdir(work_dir)
    limits = {"cpu_seconds": 20, "address_space_bytes": 2 * 1024**3,
              "file_bytes": 16 * 1024**2, "open_files": 128, "alarm_seconds": 40}
    for limit, value in [(resource.RLIMIT_CPU, limits["cpu_seconds"]),
                         (resource.RLIMIT_AS, limits["address_space_bytes"]),
                         (resource.RLIMIT_FSIZE, limits["file_bytes"]),
                         (resource.RLIMIT_NOFILE, limits["open_files"])]:
        resource.setrlimit(limit, (value, value))
    signal.alarm(limits["alarm_seconds"])
    observed = Observation(work_dir)
    sys.addaudithook(observed.audit)
    result = {"scenario": args.scenario, "limits": limits, "scope": "synthetic dependency experiment"}
    exit_code = 0
    try:
        result["artifacts"] = verify_sources(args.manifest.resolve())
        result["behavior"] = scenario(args.scenario, observed)
        observed.check("no_unexpected_external_effect_attempts_final", observed.no_unexpected_external_effects())
        result["status"] = "passed"
    except CheckFailure as error:
        result.update(status="behavioral_failure", failed_check=str(error))
        exit_code = 1
    except BaseException as error:
        result.update(status="setup_or_runtime_error", error_type=type(error).__name__, error=str(error))
        traceback.print_exc()
        exit_code = 2
    result.update(passed_checks=observed.passed, cache_events=observed.cache_events,
                  sqlite_events=observed.sqlite_events, denied_effects=observed.denied_effects)
    print(json.dumps(result, sort_keys=True))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
