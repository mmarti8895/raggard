## Context

Use the existing operator catalog, Git reader and evidence builder. Syntax trees can distinguish code roles that lexical ranking cannot. They cannot establish cross-file binding identity.

## Decisions

Add optional `navigation` with values `definition`, `call`, `reference`. Require one bare identifier in `query` and exclusively selected pinned .js, .mjs, .cjs or .py files. Omitted navigation preserves existing behavior. Never allow client paths, commit overrides or access beyond the catalog.

Use Acorn 8.19.2 in the private Nexus evaluation and the Python standard library ast module. Isolate each language in a bounded parser subprocess. Pass only selected source text and syntax parameters via stdin. Never run or import selected code. Respect the existing source, aggregate character and time limits. Reject the whole lookup on unsupported input, parser failure or expired budget. Sanitize failures. No lexical fallback.

Definitions cover named function and class declarations, including async functions. Direct calls require a bare name as callee. References are other bare-name reads. Exclude string and comment text, member names and binding targets from references. Keep syntax-only semantics explicit. No type inference, alias following, cross-file resolution or guarantee that names denote the same binding.

Collect unique matching lines per file in source order before keeping up to three across the request. Preserve original line text, byte range, SHA-256, claim linkage, path, commit and symbol. Set `route` to `code_navigation` on opt-in results and `git.role` to the requested role. Preserve empty result semantics.

## Risks and limits

Syntax and parser support vary by runtime. Limit the scope to trusted local operator configuration and untrusted source text. Common production provider, connector, dependency and authorization gates stay closed.
