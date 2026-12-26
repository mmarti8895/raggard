# B · Publication and native limits

SECTION-INDEX/1.1–1.2, archived 1.2, FR-02 and CW-06. Original scope: Human preview, explicit publication, native launcher size rejection. Windows partial, section-index/v1. [Run inputs](../inputs.md).

The [A command](A.md) exited 0. [CLI checks](../results/AB.txt) covered human coverage and reuse, cancellation, interrupted publication, safe narrowing instructions and machine output. The [native supplement](../results/B-native.txt) ran through `node --input-type=module -` using the two Windows command sequences from [the plan](../../../verification.md), exit 0. The repository builder staged one selected docs file with 100000 or 100001 ASCII x characters and no trailing newline. Each launch used closed stdin, paths with spaces, a fresh destination and a 20 s timeout.

For each launcher at the cap, the human preview contained the indexed section count. JSON parsed as one value, named one selected source and the expected pin. Preview left neither output. Only explicit publication created both files, returned 0 and matched the preview. At 100001 both preview and publication exited 2, stdout was empty, stderr matched the 100000-unit limit and --exclude guidance, with no 25-character source substring. Neither output existed. Security review confirmed the cap summaries and test coverage. The assertions above describe the operator observations, since the native log does not retain raw output.

Linux operator must repeat both caps using native ./raggard. No Windows result is transferred. See [cleanup and status](../review.md).
