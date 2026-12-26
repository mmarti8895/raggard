# Verify this Priority 1 correction

Use the repository root at base bb3a7a8a9e8e8aff50cfdea0ba3fcc06ff218719 with the approved local edits present. Check the new sibling's inputs.sha256 against the independently shared digest first. Require exactly the listed files with no links or duplicates. Each line contains the lowercase SHA-256 of raw bytes, two spaces, a repository-relative slash path and LF. Sort by UTF-8 path bytes. The new manifest covers the prior 333 paths at their current bytes, that prior manifest and its next prompt, and this sibling except the manifest itself. Historical review.md still governs the nine planning files.

To recover the earlier two checkpoints after this correction, reverse only in a disposable copy. [recover-previous.patch](recover-previous.patch) already points from this candidate to the previous one. Never apply it in the checkout. It preserves the mixed line endings in the Nexus README. Run the following from the repository root with Python in isolated mode.

~~~python
from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
from subprocess import run

evidence = Path("openspec/changes/rg-eval-unified-source-manager/evidence")
patch = (evidence / "priority-1-picker/recover-previous.patch").resolve()
paths = ["nexus/app.mjs","nexus/source-manager.mjs","nexus/app.css","nexus/tests/dom.test.mjs","nexus/tests/collection-browser.mjs","nexus/tests/source-manager-browser.mjs","nexus/README.md","README.md"]
with TemporaryDirectory(prefix="rg-picker-reversal-") as tmp:
    root = Path(tmp)
    for name in paths:
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(Path(name).read_bytes())
    for flags in [["--check"], []]:
        run(["git", "-c", "core.autocrlf=false", "apply", *flags, str(patch)],
            check=True, timeout=15, cwd=root)
    for sub, count, expected in [
        ("priority-1-verification", 333, "a17ba5085d0553ef68f4ef57922cf3eaabc0da120b873bc2f5994e14e728ea48"),
        ("priority-1", 307, "13b4ce13c6bf1482b00312c121634b6ae76527a860217b40a799d08238440f82"),
    ]:
        raw = (evidence / sub / "inputs.sha256").read_bytes()
        assert sha256(raw).hexdigest() == expected
        rows = raw.decode("utf8").splitlines()
        assert len(rows) == count
        for row in rows:
            digest, name = row.split("  ", 1)
            path = root / name if name in paths else Path(name)
            assert sha256(path.read_bytes()).hexdigest() == digest, name
        print(sub, count, "verified")
assert not root.exists()
~~~

Use [review.md](../../review.md) separately for planning membership and aggregate. Preserve uncommitted work. No checkout reversal or task mark normalization is needed for this candidate.
