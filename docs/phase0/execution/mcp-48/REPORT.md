# MCP authentication with synthetic principals

RG-P0-MCP-48, December 20, 2026. Partial [task 3.4](../../../../openspec/changes/rg-p0-deps/tasks.md) for CORE-009, CORE-011, CORE-012 and HUB-024 after 1.1. The owner of this experiment maintains [the isolated fixture](../../../../evaluation/dependencies/mcp_qualification/) and this evidence directory. Base 6982355.

[Compatibility-04](../compatibility-04/reconciliation.json) retained nine SDK configuration cases using decoded synthetic claims. [MCP-46](../mcp-closure-46/REPORT.md) identified 28 pinned archives. This separate experiment selects in-process stateful Streamable HTTP, the SDK resource check and PyJWT with an ephemeral signing key. Bind a synthetic principal to issuer, client and subject. Resolve its tenant and resource grant locally at read time. No credential or session identifier goes into receipts.

Review one. Require a successful issued request, rejection of a different issuer and signing key before dispatch, and an exact audience, expiry and scope. Review two. Check two active principals, a grant withdrawal, token revocation, session closure and indistinguishable missing or hidden records. Keep production ingress, real provider access and durable auditing outside this experiment.

## Result

The [two tests](../../../../evaluation/dependencies/mcp_qualification/probe.py) passed with MCP 2.3.0, PyJWT 2.15.1, cryptography 51.0.1 and httpx2 2.18.0 on Ubuntu 24.04 Python 3.12.3. The real SDK handled MCP 2025-11-25 initialization, notifications, tool requests and session deletion in memory. It opened no listening socket. PyJWT verified EdDSA with an ephemeral public key, an exact issuer and one configured audience. The SDK also checked the resource and required scope. The fixture used the [shared interface rules](../../../contracts/interfaces.md) and [security policy](../../../../SECURITY.md).

| Signed request or scope change | Observation |
| --- | --- |
| Other issuer, separate test signer, expired, wrong audience, empty subject, unrecognized client, two invalid expiry types or invalid scope type | Nine HTTP 401 responses with no tool execution |
| Signed token without read permission | HTTP 403 with no tool execution |
| Authorized read on the same initialized session | HTTP 200 and exactly one execution |
| Revoke the current synthetic token ID | HTTP 401, execution count still one |
| Two distinct live sessions using two subjects and the same client | Each successful read had the expected first text item and dispatched under the matching principal |
| Withdraw each grant, then read the withdrawn, foreign and absent sources | Six HTTP 200 tool calls with identical unavailable content. Neither marker appeared anywhere in the responses. |
| Close both sessions | Both DELETE requests returned HTTP 200 |

Tool-level grants are fixture data. The SDK authenticates the caller before dispatch. A grant lookup at tool execution controls release. Each test subject represents one distinct tenant in a fixed mapping. These cases cannot qualify multi-tenant membership or a real identity service. The expiration fixtures use 1 and 4102444800 Unix seconds, outside the supported test window. No account, provider, paid model or external request participated.

## Evidence and limits

[Exact commands](REPRODUCE.md) verified the lock and receipt with seven MCP-46 regressions, checked every archive digest and rejected .pth files. The private child had only a loopback interface, no effective capabilities and a 45-second process deadline. A Python audit hook rejected socket.connect, socket.bind, socket.getaddrinfo, subprocess.Popen and os.system events. Those controls are for this trusted experiment only. They do not qualify worker containment. No key, token or session identifier was persisted.

The initial empty verifier rejected both positive initialization attempts with 401 instead of 200. Keeping each app lifespan inside its test fixed a separate cross-task cleanup error. With verification enabled both cases passed. The final LF source SHA-256 was `6643f828cd571aa4a9ec04a7fd4b63099329fe678a1bf2e443b1053325319165`. Coverage 7.18.0 measured 97 statements and 12 branches, zero misses. Ruff check and formatting passed. Mypy 1.18.2 passed on the fixture. A broader initial type check reported eight issues in third-party rpds stubs. They remain outside the fixture result. No upstream package was edited.

Keep 3.4 open. The selected local path does not establish production verifier selection, discovery or key rotation, token renewal, durable auditing, authenticated remote transport, streaming revocation, or other compatibility paths. No adoption decision or production gate changed.
