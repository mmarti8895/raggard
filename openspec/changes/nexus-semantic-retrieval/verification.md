# Local semantic retrieval verification

Scope and acceptance are defined by the proposal and scenarios. Base 1e42587. Plan review 1 confirmed permission checks and fusion must precede truncation in the shared repository path. Review 2 checked storage and failure isolation. Include vector data in the existing digest-bound snapshot and keep optional inference separate from authority checks. Run Node unit coverage, Python coverage, parity, browser, formatting, sandbox and strict OpenSpec checks.

## Task 1.1

Node 24.14.0 ran `node --experimental-test-coverage --test tests/potion.test.mjs tests/engine.test.mjs tests/hybrid.test.mjs` in nexus. 19 passed with 100% lines, branches and functions. Setup downloaded into an empty cache and verified a warm cache. The pinned model scored automobile repair against Vehicle repairs at 0.824 and against Lunar eclipse at 0.108. The 0.50 floor is an evaluation choice. Prettier passed and `npm audit --omit=dev` reported zero advisories. See ADR 0012.

## Task 1.2

Three new Git regressions failed before implementation and now pass, covering opt-in, semantic-only citation bytes, reuse across refresh and mode changes, revocation, missing assets, malformed vectors and invalid base digest. `npm --prefix nexus test` passed 93/93 with 100% lines, branches and functions. Lint, strict change validation and diff checks passed.

## Task 1.3

`npm --prefix nexus run parity -- --semantic` passed 48 comparisons (25 + 4 + 14 + 5), including the real paraphrase, unrelated miss and keyword fallback. HTTP, stdio MCP and Python agreed on answer, citation text, pinned Git path, hash, byte range, route and warnings. Python unittest passed 18 tests with 100% statement and branch coverage. Ruff, mypy, Prettier and OpenAPI formatting passed. The README example indexed and reused 13 agent files. An ephemeral loopback server returned hybrid to PowerShell and Python. Node passed 94/94 at 100% lines, branches and functions.

## Task 1.4

Independent engineering and regression reviews identified zero-vector queries and catalogs that could be mislabeled hybrid. Both now fall back explicitly. Mixed catalogs show a dash for missing similarity. Added exact citation text checks and clarified catalog limits. Final runs passed `npm --prefix nexus test` (94 tests, 100% lines, branches and functions), `npm --prefix nexus run lint`, OpenAPI Prettier, 18 Python tests with 100% coverage, Ruff lint and format, mypy, browser desktop/tablet/mobile, `python -I -B scripts/sandbox.py` (8 self-checks, 170 requirements and 42 tasks), and `openspec validate --all --strict` (10 changes). A clean archive of b3bb8da with `npm ci --ignore-scripts --no-audit --no-fund` verified the model and repeated 48 parity checks. No separate JS build step exists. The local evaluation establishes behavior on fixtures, not production readiness or a quality benchmark.
