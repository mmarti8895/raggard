# Next prompt for operator review

Sending the first prompt approves only the amendment and bounded, model-free feasibility work described there. The second prompt is for later use after both boundaries pass and the artifacts have separate approval. Neither permits a conversation.

## 1. Validate isolation before provisioning

~~~text
$poteto-mode
$openspec-apply-change rg-eval-hermes-stdio

Read C:/Users/mmart/Documents/Raggard-OpenSpec-Poteto.md.
Execute E then D under all applicable contracts for Task 3.2 only.

Verify the original seven-file review record
46b0ae31bb5b988f83be4323dda23183f4776f879bfa29a433f2944471c1ac1b
and the 51-input partial checkpoint
c151def639c1c852664f18abceb7ae7c8b2ce2c01e7f6c5867df44b4cb0b8628.

I approve the proposed Task 3.2 amendment in evidence/3.2/prerequisites/proposed.patch only.
Patch SHA-256
efac1d9eda40556a9d6ec065322455698569f5ac239827a159884467fc794f96
Resulting planning aggregate SHA-256
76a5681e67b1e0d0606697ad1f949c3c04aabd63c89ea0fe520e7b4ea29cb68a

Preserve the original review record and prior evidence. Use git -c core.autocrlf=false apply for checks, application and disposable reversal. Preserve exact LF bytes without changing Git configuration. Verify the patch, all 51 checkpoint entries and the live seven-file planning aggregate before edits. If the live plan matches the original, apply the reviewed patch exactly once. If it already matches the proposed aggregate, skip application and verify that reversing the patch in a disposable copy recovers the exact original plan. Stop on any other state or unexplained drift. Confirm candidate.sha256 by the original algorithm, preserve completed checkboxes and strictly validate the change and tree.

I authorize only disposable, synthetic, model-free isolation checks inside disconnected Windows Sandbox and a fresh private WSL namespace. Use existing approved tools, no host changes. Retain all P controls outside the T test. First establish a feasible guest-only per-role endpoint restriction on both hosts. WSL currently reports Landlock ABI 3. Do not assume TCP rules are available. If enforcement is missing, stop before binding on that host and identify the smallest separately reviewable prerequisite. Continue independent checks.

Only after verifying containment, I authorize a temporary test-owned non-inference listener on guest 127.0.0.1:18181, one guest at a time, synthetic bytes only. No host exposure. Prove client-only access, rejection of wrong destinations, port substitution, proxy, redirects and unauthorized processes, no external routes, denied MCP child networking, process ownership, interruption and deterministic cleanup. Verify CPU, memory, executable identities and offline staging feasibility. Do not enable guest external networking or clipboard. Do not change host policies, install, download, load models, start Hermes, access profiles, create grants or make inference calls.

Use behavioral red/green tests and 100% unit coverage for changed code, native independent verification, relevant regressions and strict OpenSpec checks. Preserve unrelated edits. Record redacted evidence, blockers, exact next approvals and a new partial manifest. Keep 3.2 and 3.3 unchecked. No 3.3 work, archive, commit, push, merge, deploy or publish.
~~~

## 2. Provision and verify metadata only after stage 1

~~~text
$poteto-mode
$openspec-apply-change rg-eval-hermes-stdio

Read C:/Users/mmart/Documents/Raggard-OpenSpec-Poteto.md.
Execute E then D for Task 3.2 offline provisioning and metadata only.
Require planning SHA-256 76a5681e67b1e0d0606697ad1f949c3c04aabd63c89ea0fe520e7b4ea29cb68a,
my separately confirmed stage 1 manifest, verified containment on both hosts and explicit current approval of every artifact and staging action. Stop on missing authority or changed inputs.

Use evidence/3.2/prerequisites/README.md and artifacts.md. Verify availability, approved provenance, exact package and model hashes, license, SBOM, vulnerability disposition, template, native libraries, memory and CPU compatibility first. Use separately approved offline files only. No downloads or global installation. Recheck actual Node, Git, Hermes, SDK and Python identities. Test all new guards before use with 100% coverage.

I authorize reversible guest-local staging of those approved assets, disposable local model loading without generation and one guest-only llama.cpp b13368 CPU listener on 127.0.0.1:18181 at a time within the verified stage 1 boundary. Use the reviewed Qwen3-4B-Instruct-2507 Q4_K_M conversion and alias rg-qwen3-4b-2507-q4km only. Require no warmup, no UI, no proxy, no automatic calls, no server tools, no logging of sensitive data and no external connectivity. Stop before launch if those conditions are uncertain.

Use bounded local GET metadata only. Verify process ownership, /health, /v1/models, /props, exactly one served alias, effective 65536 tokens per slot, chat template capability, no unexpected access and teardown. Do not exercise a generation API. Keep 20 s startup and 5 s cleanup. Report both hosts, independent findings, proof of disposal, exact verified target and an approval prompt for genuine turns. No prompts, Hermes conversations, real credentials, grants or external providers. Do not relax limits, change the host, begin 3.3, archive, commit, push, merge, deploy or publish.
~~~

Stage 2 still needs independent permission to obtain missing files and to stage the Linux wheel. Genuine T needs a further decision after both metadata runs. No package or model substitution is implicit.
