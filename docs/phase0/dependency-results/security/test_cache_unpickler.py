"""Deferred exact-wheel serializer test; requires a qualified DSPy environment.

Not a full DiskCache, startup, filesystem or tenant-isolation acceptance test.
All canary side effects are additions to an in-memory list in this process.
"""

import hashlib
import importlib.metadata
import io
from pathlib import Path
import pickle
import sys
import unittest


def deny_external_effects(event, args):
    if event in {"socket.connect", "socket.bind", "socket.getaddrinfo", "subprocess.Popen", "os.system"}:
        raise RuntimeError(f"Forbidden external effect: {event}")


sys.addaudithook(deny_external_effects)

if importlib.metadata.version("dspy") != "3.5.0":
    raise RuntimeError("Requires reviewed dspy==3.5.0")

from dspy.clients import disk_serialization

expected_source = "9ba551038b302e677aec2ac84c0aef8baf15261fe74d3b18a91645d445ef579d"
if hashlib.sha256(Path(disk_serialization.__file__).read_bytes()).hexdigest() != expected_source:
    raise RuntimeError("Installed serializer differs from reviewed wheel")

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


class RestrictedDeserializerTests(unittest.TestCase):
    def setUp(self):
        SEEN.clear()

    def load(self, payload, allowed=frozenset()):
        return disk_serialization._restricted_load(io.BytesIO(payload), allowed)

    def test_primitive_positive_control(self):
        value = {"synthetic": [1, "two", None]}
        self.assertEqual(self.load(pickle.dumps(value)), value)
        self.assertEqual(SEEN, [])

    def test_untrusted_function_cannot_execute(self):
        payload = pickle.dumps(FunctionCanary())
        self.assertEqual(pickle.loads(payload), "synthetic result")
        self.assertEqual(SEEN, ["function-canary"])
        SEEN.clear()
        with self.assertRaises(disk_serialization.DeserializationError):
            self.load(payload)
        self.assertEqual(SEEN, [])

    def test_untrusted_class_state_cannot_execute(self):
        payload = pickle.dumps(StateCanary())
        with self.assertRaises(disk_serialization.DeserializationError):
            self.load(payload)
        self.assertEqual(SEEN, [])

    def test_allowlisted_class_can_execute_state_hook(self):
        allowed = frozenset({(StateCanary.__module__, StateCanary.__qualname__)})
        result = self.load(pickle.dumps(StateCanary()), allowed)
        self.assertEqual(result.value, "synthetic state")
        self.assertEqual(SEEN, ["class-state-canary"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
