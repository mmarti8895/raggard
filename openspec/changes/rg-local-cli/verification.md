# Local CLI verification

## 1.1  Approve local evaluation only

The owner approved all 14 tasks including the CLI names, consent-based setup and temporary grants at e0547de. Added RG-DEV-CLI under RG-GATE-ARCH and RG-DEV-LOCAL, with no production changes. Regenerated RTM. python -I -B scripts/sandbox.py passed 178 requirements, 65 tasks and nine negative controls. The installed Codex 0.178.0-alpha.5 uses codex sandbox. A temporary command adapter omitted the obsolete windows subcommand and preserved sandbox_mode=read-only.

## 1.2  Record the baseline

At e0547de on Windows with Node 24.14.0 both README examples returned validated true for POST /v1/query and POST /v1/nodes/{id}/runs. RAGFlow in nexus/example.json returned requirements lines 286, 68 and 94. Git preview of nexus/agents excluding http.mjs selected 18 files. Port 8766 was occupied. Called the unchanged nexus/server.mjs createServer on an OS-assigned loopback port and verified the page over HTTP. The CLI will use an assigned port too.
