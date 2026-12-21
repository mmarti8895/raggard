# Local Python and CLI selection

Task 1.2, 20 December 2026. Base a6b6563. The [adapter](../../../../nexus/nexus_eval.py)
reuses the existing loopback client and its environment-only `NEXUS_EVAL_TOKEN`. With an
authorized server and the corresponding catalog IDs, pipe one UTF-8 JSON object and close stdin.

~~~powershell
'{"query":"redaction","source_ids":["repo","docs"],"retrieval":"hybrid"}' | python -B nexus/nexus_eval.py query --port 8767
~~~

The equivalent Python call from `nexus` is
`nexus_eval.query("redaction", ["repo", "docs"], retrieval="hybrid", port=8767)`.
Use lexical, vector or hybrid with explicit IDs. Vector and hybrid require the operator's
agent opt-in. Omit retrieval to use the old default, navigation or repository scope.

Only query, source_ids, mode, scope, navigation and retrieval are recognized. The reader
requests at most 16,385 bytes to detect input above 16 KiB, rejects duplicate keys, and
never accepts credentials or destination settings from JSON. Existing server limits still
apply. Commands write only the JSON result on success (0). Invalid requests (2), denied or
hidden resources (3) and unavailable queries (4) print fixed messages on stderr.

## Checks

First review kept the CLI over the Python request path. Second review covered selector conflicts,
oversized input, malformed responses and disclosure through errors. Initial tests failed on
the missing entry point, then on misclassifying a malformed server response as a caller error.
The corrected [suite](../../../../nexus/tests/test_nexus_eval.py) passed all 20 cases on Python
3.12 and the coverage runner. All 106 adapter statements and 48 branches and all 188 test
statements and 30 branches were covered. Ruff, formatting, mypy and strict OpenSpec passed.
Two real Python subprocesses returned 2 for a JSON port and 3 for missing authentication.
Neither emitted stdout or included the private question in stderr. Unit tests control HTTP
responses. Real mixed-file transport parity belongs to task 1.3.

~~~powershell
openspec.cmd validate rg-p0-mixed-retrieval --strict
Set-Location nexus
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE="$env:TEMP/rgmixed.coverage"
$files=@('nexus_eval.py','tests/test_nexus_eval.py')
python3.12.exe -B -m unittest discover -s tests -p test_nexus_eval.py
uvx --offline coverage run --branch -m unittest discover -s tests -p test_nexus_eval.py
uvx --offline coverage report --include='*nexus_eval.py' -m --fail-under=100
uvx --offline ruff check @files
uvx --offline ruff format --check @files
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rgmixed-mypy" --explicit-package-bases --check-untyped-defs @files
~~~
