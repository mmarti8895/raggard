## Context

The shared catalog is the authority for a single trusted operator. The engine already locates exact lexical symbols and retains passage offsets. Production code navigation depends on other unverified gates.

## Decisions

Preserve string-valued live file entries. A Git entry is an object with exactly `repository`, `commit` and `path`. Resolve the checkout relative to the catalog. Accept a full hexadecimal commit ID and a literal, normalized, slash-separated repository-relative file path. The client can select only catalog IDs.

Read locally with Git plumbing from the configured checkout's .git. Disable lazy fetch and replacement objects, isolate ambient Git settings and use bounded commands without a shell. Check exact commit identity, regular file mode, type and size before reading the raw blob. Never check out files or run filters, hooks, submodules or LFS downloads. Reject missing objects, redirects, invalid UTF-8, binary NULs and unsupported entries. Keep catalog revocation and existing resource limits.

Use the same engine and evidence builder across transports. Attach an optional `git` object with `commit` and `path` on Git evidence and `symbol` only when the engine performed an exact identifier match. Never include a checkout path or process output. Keep existing source hashes, line numbers and byte ranges tied to raw committed bytes.

## Risks and limits

Require a trusted local checkout, metadata, Git executable and operator. No branch, tag or arbitrary revision input, automatic repository discovery, remote cloning, worktree indexing, semantic reference classification or browser filesystem access. Missing objects fail closed. Pinning historical content is explicit. Revoke by changing the catalog and restart to apply a new approval.
