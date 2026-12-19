"""Find syntactic name occurrences in pinned Python source."""

import ast
import json
import keyword
import re
import sys

# AST declaration positions start at the keyword. The name can be on another line.
_DECLARATION = re.compile(rb"(?:async[\s\\]+)?(?:def|class)[\s\\]+([^\s\\(:\[]+)")


def match_lines(text: str, symbol: str, role: str) -> list[int]:
    if not symbol.isidentifier() or keyword.iskeyword(symbol):
        raise ValueError("Expected a Python identifier.")
    text = text.removeprefix("\ufeff")
    tree = ast.parse(text)
    raw = text.encode("utf-8")
    name = symbol.encode("utf-8")
    hits: set[int] = set()
    if role == "definition":
        starts = [0, *(m.end() for m in re.finditer(b"\n", raw))]
        for node in ast.walk(tree):
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                start = starts[node.lineno - 1] + node.col_offset
                match = _DECLARATION.match(raw, start)
                assert match is not None
                if match[1] == name:
                    hits.add(node.lineno + raw.count(b"\n", start, match.start(1)))
    elif role in ("call", "reference"):
        rows = raw.split(b"\n")
        callees = {n.func for n in ast.walk(tree) if isinstance(n, ast.Call)}
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Name)
                and isinstance(node.ctx, ast.Load)
                and (node in callees) == (role == "call")
                and rows[node.lineno - 1][node.col_offset : node.end_col_offset] == name
            ):
                hits.add(node.lineno)
    else:
        raise ValueError("Unknown navigation role.")
    return sorted(hits)[:4]


def main() -> None:
    request = json.load(sys.stdin.buffer)
    results = [
        match_lines(file["text"], request["query"], request["navigation"])
        for file in request["files"]
    ]
    print(json.dumps(results))


if __name__ == "__main__":
    main()
