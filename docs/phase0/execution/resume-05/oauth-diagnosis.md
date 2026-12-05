# Callback rejection diagnosis

The owner reported Authorization callback rejected in attempt 55617. A native read-only specialist checked the current parser against the official SIWC documentation and DevKit source. Synthetic documented callbacks passed. Unknown query parameters and a 2,049-character synthetic code were rejected. These are possible compatibility differences, not observed live causes. The listener keeps waiting after an unconsumed rejected callback.

The documented callback requires code and state, returns client_id for new registration and permits scope. The current evaluator accepts this shape. Official sources are https://developers.openai.com/siwc/token-sharing-open-source/sign-in#3-handle-the-callback-and-exchange-the-code and https://github.com/openai/sign-in-with-chatgpt-devkit/blob/main/packages/local/src/oauth.ts . No private callback, browser storage or credentials were inspected.

## Diagnostic design

Preserve the existing architecture, parse(raw) signature and every validation rule. Compare a private typed rejection carrying a fixed category with an instance-local reject method that also counts. Choose the typed rejection. Validation remains separate from listener accounting. The rejected method combines those responsibilities and counts direct parser probes as live requests.

The result shape adds bounded counts keyed by a fixed rejection-category enum. The browser response remains generic. No raw request, parameter names or values, lengths, headers, exception text or URLs enter diagnostics. A supervisor kill reports diagnostics unavailable instead of zero. This is an internal observability correction and does not authorize parser relaxation or another login before review.

The worker must write failing behavioral tests before implementation, preserve exact prior acceptance behavior, execute the actual CLI with synthetic callbacks and obtain independent review.
