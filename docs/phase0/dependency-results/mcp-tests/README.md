Historical specialist execution record. For durable commands using repository test paths and hash locks, use [the reproduction guide](../../../../evaluation/dependencies/README.md). Temporary harness paths below describe the original run.

# RG-P0-DEPS-MCP-AUDIENCE qualification

Requirements: CORE-011, CORE-012; SECURITY.md intended-resource rule. Dependency: exact MCP 2.3.0 wheel and the lead's isolated 28-package Python environment. Scope: SDK HTTP audience configuration before synthetic tool dispatch. Non-goals: production verifier, signature/issuer validation, tenant/resource authorization, session isolation, real credentials, providers, network or listeners.

Used installed pstack TDD skill after inspecting the actual MCP wheel's AccessToken, AuthSettings, MCPServer and authentication middleware APIs. The same fixed test assertions were run first with `validate_token_resource=False`, then True. No SDK or Raggard production code was changed. The configuration flag is the only intentional behavioral difference.

## Actual results

- `python3 /tmp/raggard-execution/mcp-tests/run_case.py off`: exit 1, three expected failed subcases. Wrong resource, absent resource and wrong path all returned 200 and each executed the registered synthetic tool once. Both valid controls passed.
- `python3 /tmp/raggard-execution/mcp-tests/run_case.py on`: exit 0, one unittest with all nine subcases passing. Wrong/missing/path audience, unknown token, absent bearer header and expired token returned 401; missing scope returned 403. Every denied request had zero tool dispatches. Correct resource controls before and after denial each returned 200 and executed once, with the expected result body.
- The initial attempt used `httpx`, which was absent; it was a setup failure, not behavioral red. Retained as `setup-missing-httpx.log/json`. Inspection found the installed public `httpx2.ASGITransport` and AsyncClient API; the harness uses it without installing anything.

`red.json`, `green.json` retain exact commands, sanitized environment, timestamps, test source digest, log digest and exit code. `evidence.json` includes the wheel hash, installed package versions and comparison of installed MCP Python sources to the exact wheel. Raw SDK/test output is in `red.log` and `green.log`.

The child receives only PATH, LANG and a test-owned TMPDIR, runs Python with `-I -B`, and uses an explicit in-process ASGI transport with `trust_env=False`. A Python audit hook denies connect, bind, DNS lookup, subprocess creation and os.system during the test. The loopback URL is an ASGI request identity only; no socket listener was started. Tokens and identities are synthetic constants. The verifier deliberately returns fixture claims without validating audience, so the SDK configuration is the tested boundary.

Acceptance achieved for this narrow library configuration: correct resource succeeds, wrong/missing resource fails before actual tool dispatch, and disabling validation demonstrably violates those same expectations. This does not certify JWT signatures, issuer validation, actual OAuth integration, production policy, tenant isolation, full protocol/session lifecycle, audit durability or sandbox containment. Those remain separate gates. Artifact/source identity alone is not full supply-chain approval.
