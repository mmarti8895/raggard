## Context

Use the existing operator-managed catalog and Git object reader. An ordinary local checkout with trusted metadata and Git is required. Never search the computer for repositories. Opening the generated catalog remains an explicit operator action.

## Decisions

Run `node nexus/onboard.mjs --repo <checkout> --include <path>`. Require at least one literal repository-relative file or directory. A single dot explicitly selects the root. Repeat includes and exclusions. Exclusions win at path boundaries. Resolve HEAD once for a preview or use a full hexadecimal commit ID. Require the full commit for writing with `--output`. Use only Git tree metadata for discovery. Limit time, memory and output. Reuse the Git reader's environment and path checks.

Skip nonregular modes, hidden entries, common generated/dependency directories and unsupported extensions. Include .js, .mjs, .cjs, .py, .md and .txt. Show selected paths, stable path-derived IDs, the full pin and skip counts. Validate eligible blobs before generating a catalog. Never include blob contents in preview or diagnostics. Narrow oversized selections explicitly. Reject invalid scopes, unavailable objects, unusable text, collisions, empty selection and catalogs beyond existing limits. A query covering multiple entries remains subject to the shared query limits.

Use the existing principal and source shape. Never overwrite another file or activate a generated catalog automatically. Repeat previews at the same pin are deterministic. No hooks, checkout edits, fetches, agent-controlled discovery, background sync or publishing.

## Risks and tradeoffs

Filename rules cannot identify every sensitive file. Only grant reviewed non-sensitive scopes. The generated catalog is private operator configuration. Existing Git access, revocation and query restrictions still apply. The owner permits advancing production and pushing verified commits to this repository's working branch. All empirical production checks still apply.
