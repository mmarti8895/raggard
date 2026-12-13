# Budget20 integration decisions

The approved amendment requires a selected deadline in evidence. Replace the old ambiguous scalar bounds.stalled_child_seconds with a per-case mapping and use that mapping at the actual dispatch. Add the selected timeout_seconds to each process receipt and rewrite its standalone JSON before persisting aggregate evidence. This keeps one selection authoritative without changing the shared process API.

A discovered existing edge permits check_stalled_connect to return pass for complete managed events with timed_out=true and exit_code=0. Preserve that classifier function exactly, but extend the caller's existing output-limit rejection to reject a timed-out managed case only when the classifier otherwise returns pass. This enforces the expressly approved timeout-cannot-pass invariant and does not permit new outcomes. Test the real orchestration on both profiles with this contradictory receipt. Preserve the expected unclosed timeout classification.

Independent review narrowed the override to status==pass so existing timeout/termination behavior_failure classifications also remain unchanged. Both successful-looking timeout receipts and existing failed classifications receive regression coverage.
