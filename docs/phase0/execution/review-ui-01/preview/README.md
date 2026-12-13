# Raggard interaction preview

Disposable design prototype with synthetic data only. Not a production frontend. No real connection, node execution, permissions, storage, provider calls or paid usage. Refresh resets changes.

From the repository root:

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory docs/phase0/execution/review-ui-01/preview
```

Open http://127.0.0.1:8765 on this computer. The current demonstration server uses the identical scratch files at `/tmp/raggard-ui-preview`. Keep the server loopback-only.

Try source search and status filters, Table/Cards, Add source (blank-name validation then create a draft), Details and demo pause/resume, Context nodes inspection, Approvals with a required sample reason, and Reset demo. All data and decisions are illustrative.

Table is the recommended desktop default for scanning across health, counts and owners. Cards provide more room per source and suit narrow screens. The prototype retains both for comparison.

Guidance: [WCAG 2.2](https://www.w3.org/WAI/standards-guidelines/wcag/new-in-22/) and [GOV.UK error summaries](https://design-system.service.gov.uk/components/error-summary/). UI/UX Pro Max was not installed or invoked. This is not a claim of full accessibility conformance.
