"""Synthetic watchdog scheduling probe; no transport or credential code runs."""
import importlib.util
import inspect
import json
import os
import sys
import time
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("review_oauth", "/tmp/raggard-oauth-04/review/verified/oauth_eval.py")
oauth = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oauth)
parent_pid = os.getpid()
original_clock = time.monotonic
delayed = [False]

def fake_run_smoke(**kwargs):
    oauth._network_signal("discovery", True)
    time.sleep(0.02)
    oauth._network_signal("discovery", False)
    return {"outcome": "authorized_catalog", "cleanup": "not_needed"}

def parent_clock():
    caller = inspect.currentframe().f_back
    if (sys.argv[1:] == ["delay"] and os.getpid() == parent_pid
            and not delayed[0] and caller.f_code.co_name == "_supervise" and caller.f_lineno == 936
            and caller.f_locals.get("active") == "discovery"):
        # Model the parent being descheduled after reading S, while the worker
        # finishes within budget and writes F. The production clock stays real.
        delayed[0] = True
        time.sleep(0.15)
    return original_clock()

with patch.object(oauth, "run_smoke", fake_run_smoke), patch.object(oauth, "_NETWORK_SECONDS", 0.1), patch.object(oauth.time, "monotonic", parent_clock):
    status = oauth._supervise(True, False, limit=2)
print(json.dumps({"supervisor_exit": status, "parent_delay_injected": delayed[0]}))
assert status == 0
assert delayed[0] == (sys.argv[1:] == ["delay"])
