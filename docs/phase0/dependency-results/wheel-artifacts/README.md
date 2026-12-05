# Reproduce the wheel artifact evidence

Run these commands from the directory containing the collector scripts. Use the repository's unchanged candidate lock and retained metadata. The commands never install or import a candidate wheel.

Run the 13 focused tests. The positive fixture includes valid WHEEL metadata and a complete RECORD.

```sh
python3 -B test_inspect_python_artifacts.py
```

Select and retrieve the same exact public wheels. The retained compatible-tag input came from pip 24.0 on Python 3.12.3 and Linux x86_64. It is part of this evidence package. This command does not regenerate that target description from a different machine.

```sh
python3 -I -B select_and_fetch_wheels.py \
  --resolution /home/mars/Desktop/projects/raggard/docs/phase0/dependency-results/resolution \
  --tags logs/pip-compatible-tags.log \
  --destination /tmp/raggard-wheel-reproduction \
  --fetch
```

Inspect the selected artifacts.

```sh
python3 -I -B -O inspect_python_artifacts.py \
  --metadata-dir /home/mars/Desktop/projects/raggard/docs/phase0/dependency-results/resolution/metadata \
  --wheel-dir /tmp/raggard-wheel-reproduction/wheels \
  --selection /tmp/raggard-wheel-reproduction/selected-wheels.json \
  --output /tmp/raggard-wheel-reproduction/inventory.json
```

Expect exit 2 and incomplete_license_evidence because sqlite-vec lacks embedded license text. Exit 0 would mean collection succeeded with embedded text present. It would still not approve licenses or production adoption. Exit 1 means invalid or missing artifact evidence. Do not consume an old output file after a failed command.

The fetcher uses only the retained exact files.pythonhosted.org URLs, rejects alternate redirect hosts, and requires both recorded size and SHA-256. A network failure is an acquisition failure. It is not a behavioral negative control.

The legacy research control is reproducible with ARTIFACT_COLLECTOR set to legacy_inspect_artifacts.py and the six named test cases listed in verification-evidence.json. It is expected to exit 1 with five failures. Do not use that legacy script for evidence collection.

The pre-review-fix directory preserves the earlier collector and tests. Setting ARTIFACT_COLLECTOR to pre-review-fix/inspect_python_artifacts.py when running the current suite reproduces four failures for the missing or invalid wheel metadata checks.
