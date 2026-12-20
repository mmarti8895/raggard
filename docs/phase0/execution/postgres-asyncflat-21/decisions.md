# AsyncFlat21 decisions

Add a fifth case, async_flat_sync_bootstrap, without replacing any original case. Its public synchronous setup initializes a fresh flat schema. After that connection closes, a separate native asynchronous store uses the same schema for three writes and a nearest-vector search. No private migration manipulation or vendor edits are allowed.

Bind the handoff with actual table OIDs, migration records, schema resolution and extension identity. Prove backend continuity separately on each connection. Their PIDs are not expected to match. Failure to close the bootstrap connection prevents runtime connection creation.

The selected async setup documentation requires initial setup. This composition is therefore an experiment, not a documented upstream lifecycle guarantee. Issue10015 reports a similar workaround on a different package version; local selected-artifact evidence must decide the result.

Preserve the direct async-flat error and original positive controls. A successful fifth observation would qualify only the tested composition. It cannot close whole-task acceptance or clear the retained security, licensing, transport, recovery and replacement gaps. The existing interruption observer covers post-extension-load shutdown, before this handoff begins.

No additional owner approval is required for this additive Phase0 experiment. It does not change approved security controls, versions or requirements. The independent scope and security reviews are retained alongside the exact source review.
