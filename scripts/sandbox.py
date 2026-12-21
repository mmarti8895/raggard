"""Run Raggard's planning checks under the Windows Codex sandbox."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUTS = (
    "scripts/verify_planning.py",
    "PRD.md",
    "ARCHITECTURE.md",
    "DEVELOPMENT_PLAN.md",
    "DEFINITION_OF_DONE.md",
    "SECURITY.md",
    "docs/adr/README.md",
    "docs/contracts/README.md",
    "docs/threat-model/README.md",
    "docs/traceability/RTM.md",
    "docs/traceability/requirements.json",
    "docs/requirements/resource-integration/PRD.md",
    "docs/requirements/context-workspace/PRD.md",
    "docs/phase0/source-manifest.json",
    "docs/phase0/source-original/core.md",
    "docs/phase0/source-original/resource-integration.md",
    "docs/phase0/dependency-research.md",
    "docs/phase0/platform-evaluation.md",
    "docs/phase0/evaluation-strategy.md",
    "docs/phase0/review.md",
    "docs/phase0/decisions.tsv",
    "tasks/backlog.yaml",
    "tasks/dependencies.yaml",
    "tasks/STATUS.md",
)


def sandbox_command() -> list[str]:
    for directory in map(Path, os.get_exec_path()):
        if not directory.is_absolute() or directory.resolve().is_relative_to(ROOT):
            continue
        for name, args in (
            ("codex.exe", ["sandbox"]),
            ("codex.cmd", ["sandbox", "windows"]),
        ):
            launcher = directory / name
            if launcher.is_file() and not launcher.resolve().is_relative_to(ROOT):
                return [str(launcher), *args]
    raise FileNotFoundError("Install Codex on PATH outside the repository")


def main():
    with tempfile.TemporaryDirectory(prefix="raggard-", dir=ROOT) as directory:
        snapshot = Path(directory)
        for name in INPUTS:
            target = snapshot / name
            target.parent.mkdir(parents=True, exist_ok=True)
            # The manifest hashes the repository's LF bytes, including on Windows.
            target.write_bytes((ROOT / name).read_bytes().replace(b"\r\n", b"\n"))

        command = [
            *sandbox_command(),
            "-c",
            "sandbox_mode=read-only",
            "--",
            sys.executable,
            "-I",
            "-B",
            "-X",
            "utf8",
            "scripts/verify_planning.py",
            "--self-test",
        ]
        return subprocess.run(command, check=False, cwd=snapshot, timeout=60).returncode


if __name__ == "__main__":
    sys.exit(main())
