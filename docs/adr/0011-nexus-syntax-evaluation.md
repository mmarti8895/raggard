# ADR 0011. Syntax parsers for the Nexus evaluation

December 19, 2026. The owner approved the local evaluation with JavaScript and Python. Production adoption remains proposed. This decision supports RG-EVAL-NEXUS-NAV and FR-07.

## Decision

Use [Acorn](https://github.com/acornjs/acorn/blob/master/acorn/README.md) 8.19.2 for JavaScript and [Python ast](https://docs.python.org/3/library/ast.html) for Python. Keep source parsing inside local subprocesses with controlled inputs, deadlines and bounded output. Exchange only matching line numbers. The parent retains the authoritative source, role, commit and evidence logic.

Lexical search remains useful for general questions. It also matches comments and strings, which makes it unsuitable for identifying direct calls. A full language server would add project setup and binding resolution beyond this experiment. Depending on a formatter's internal parser would couple navigation to development tooling.

## Dependency check

The npm registry reported an Acorn package update on December 11, 2026. The [private Nexus lock](../../nexus/package-lock.json) records the exact version, registry URL and integrity. The package has no runtime dependencies. Installation used disabled lifecycle scripts. The installed [MIT license](https://github.com/acornjs/acorn/blob/master/acorn/LICENSE) permits this local use. Retain the copyright and license notice with distributed copies. No distribution was authorized.

The initial runtime-only npm audit reported no known findings. A clean registry result does not guarantee safety. Language syntax can outpace either parser. A replacement must reproduce the line-number fixtures and rejection behavior before substitution. Full upstream risk and product qualification remain open under Phase 0.
