"""Static regression checks for ADR 0009. Never import the inspected application."""

import ast
import json
import re
import tomllib
import unittest
from collections.abc import Iterator
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

BLOCKED = re.compile(
    r"dspy|disk[._-]*cache|rlm|response[._-]*cache|recursion(?!error)"
    r"|recursive[._-]*(?:language[._-]*model|worker|execution)",
    re.IGNORECASE,
)
PYTHON_LOADERS = re.compile(r"\b(?:__import__|importlib|runpy)\b")
JS_LOADERS = re.compile(
    r"\b(?:require|eval)\s*\("
    r"""|\bimport\s*\((?!\s*["']\./[\w/-]+\.mjs["']\s*\))"""
    r'|\bcreateRequire\s*\((?!import\.meta\.url\)\(\s*"@huggingface/tokenizers"\s*,?\s*\))'
)
JS_TYPES = {".mjs", ".js", ".cjs", ".html", ".ts"}
REQUIRED = {
    "pyproject.toml",
    "uv.lock",
    "evaluation/dependencies/postgres.in",
    "evaluation/dependencies/postgres.lock",
    "raggard",
    "raggard.cmd",
    "raggard.ps1",
    "nexus/package.json",
    "nexus/package-lock.json",
    "nexus/cli.mjs",
    "nexus/nexus_eval.py",
    "nexus/agents/python_symbols.py",
    "nexus/agents/generator.mjs",
    "nexus/agents/conversation.mjs",
    "nexus/cli-setup.mjs",
    "nexus/server.mjs",
    "nexus/connected.mjs",
    "nexus/http.mjs",
    "nexus/stdio.mjs",
    "src/raggard/v1/cli.py",
}


def check_source(path: Path, text: str) -> None:
    if path.name in {"pyproject.toml", "uv.lock"}:
        text = str(tomllib.loads(text))
    elif path.suffix == ".json":
        text = str(json.loads(text))
    elif path.suffix == ".py":
        tree = ast.parse(text, filename=str(path))
        if any(
            isinstance(node, ast.Name) and node.id in {"eval", "exec"}
            for node in ast.walk(tree)
        ):
            raise ValueError(f"{path}: review dynamic Python execution")
        text = ast.dump(tree)
    if BLOCKED.search(text):
        raise ValueError(f"{path}: excluded cache or recursive model reference")
    if path.suffix == ".py" and PYTHON_LOADERS.search(text):
        raise ValueError(f"{path}: review Python module loading")
    if path.suffix in JS_TYPES and JS_LOADERS.search(text):
        raise ValueError(f"{path}: review JavaScript module loading")


def sources(entry: Path, *, skip: frozenset[str] = frozenset()) -> Iterator[Path]:
    if entry.is_symlink() or entry.is_junction():
        raise ValueError(f"{entry}: unexpected link")
    if entry.is_dir():
        for path in sorted(entry.iterdir()):
            if path.name not in skip and path.name not in {
                "node_modules",
                "__pycache__",
            }:
                yield from sources(path)
    elif entry.suffix in JS_TYPES | {".py"}:
        yield entry


def application_inputs(root: Path) -> Iterator[Path]:
    paths = {root / name for name in REQUIRED}
    paths.update(sources(root / "src"))
    paths.update(sources(root / "nexus", skip=frozenset({"tests", "screenshots"})))
    for path in sorted(paths):
        if path.is_symlink():
            raise ValueError(f"{path}: unexpected link")
        yield path


class CacheExclusionTests(unittest.TestCase):
    def test_named_paths_require_review(self) -> None:
        for name, source in [
            ("pyproject.toml", 'dependencies = ["DsPy-AI[extra]==3"]'),
            ("uv.lock", '[[package]]\nname = "disk\\u0063ache"'),
            ("postgres.in", "RLM==0.1"),
            ("postgres.lock", "diskcache==0.1 --hash=sha256:abcd"),
            ("package.json", '{"dependencies":{"lib":"npm:dspy@1"}}'),
            ("package-lock.json", r'{"packages":{"node_modules/d\u0073py":{}}}'),
            ("raggard.cmd", "python -m dspy"),
            ("main.py", "from diskcache import Cache as Session"),
            ("agent.py", r'process("d\u0073py")'),
            ("cli.mjs", "enableRlm()"),
            ("agents.mjs", "const recursionEnabled = true"),
            ("api.py", "response_cache = True"),
            ("cli.mjs", 'await import("./rlm.mjs")'),
            ("workspace.html", '<script src="enableDspy.js"></script>'),
        ]:
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, name):
                check_source(Path(name), source)

    def test_unreviewed_module_loaders(self) -> None:
        for name, source in [
            ("main.py", "import importlib as loader"),
            ("cli.py", "load = __import__"),
            ("app.mjs", "await import(moduleName)"),
            ("app.mjs", 'await import("./" + moduleName)'),
            ("agent.py", "load = eval"),
            ("api.mjs", "createRequire(import.meta.url)(moduleName)"),
        ]:
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, name):
                check_source(Path(name), source)

    def test_ordinary_storage_and_filesystem_recursion(self) -> None:
        check_source(Path("agents.mjs"), "mkdirSync(dir, { recursive: true })")
        check_source(Path("api.mjs"), 'res.setHeader("Cache-Control", "no-store")')
        check_source(Path("cli.py"), "raise RecursionError")
        check_source(Path("api.py"), 'route = "/eval/v1/query"')
        check_source(Path("app.mjs"), 'await import("./app.mjs")')

    def test_nested_application_source_only(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in (
                "agents/new/module.py",
                "node_modules/x/index.js",
                "tests/t.py",
                "screenshots/demo.mjs",
                "agents/screenshots/module.mjs",
            ):
                path = root / name
                path.parent.mkdir(parents=True)
                path.touch()
            self.assertEqual(
                list(sources(root, skip=frozenset({"tests", "screenshots"}))),
                [root / "agents/new/module.py", root / "agents/screenshots/module.mjs"],
            )

    def test_links_fail_closed(self) -> None:
        with patch.object(Path, "is_symlink", return_value=True):
            with self.assertRaisesRegex(ValueError, "unexpected link"):
                list(sources(Path("src")))
            with (
                patch(__name__ + ".sources", return_value=[]),
                self.assertRaisesRegex(ValueError, "unexpected link"),
            ):
                list(application_inputs(Path(".")))

    def test_local_application(self) -> None:
        root = Path(__file__).resolve().parents[3]
        for path in application_inputs(root):
            with self.subTest(path=path.relative_to(root)):
                check_source(path, path.read_text("utf-8"))
