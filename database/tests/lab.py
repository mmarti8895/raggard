"""Stage the journey code only in the preflighted private mount."""

import subprocess
from pathlib import Path


def launch(context):
    lab = context["lab"]
    package = lab / "journey"
    package.mkdir(mode=0o700)
    for path in [
        Path("database/tests/session.py"),
        Path("database/tests/dispatch.py"),
        *(
            Path("src/raggard/contracts") / f"{name}.py"
            for name in ("query", "evidence", "handoff")
        ),
    ]:
        target = package / path.relative_to(
            path.parts[0] if path.parts[0] == "src" else "database/tests"
        )
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as output:
            output.write(context["lf"](path))
    child = (
        context["identity"]
        + "import sys\nsys.path.append('journey')\n"
        + context["lf"](Path("database/tests/projection.py")).decode()
    )
    subprocess.run(context["cmd"] + ["-c", child], cwd=lab, timeout=180, check=True)
