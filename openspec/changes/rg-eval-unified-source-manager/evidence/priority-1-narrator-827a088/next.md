# Proposed approval for Priority 1 task 1.5

Use only after 1.1 through 1.4 are verified. Supply this checkpoint's independently shared inputs.sha256 digest.

~~~text
$poteto-mode
$openspec-apply-change rg-eval-unified-source-manager

I approve Priority 1 task 1.5 verification only. Verify the latest
checkpoint and prerequisites first. Follow evidence/priority-1-verification/linux.md.
In private Ubuntu 24.04 test storage only, acquire and verify the listed
pinned Node, Git, four runtime packages and Chromium headless shell 1223.
Extract and run only independently SHA-256-verified artifacts. If the shell
still lacks a trusted digest, obtain its hash for separate review and stop
before execution. No substitutions, system installs or persistent changes.
Run native help, protected fixture-space query and full offline parity with
disposable synthetic grants. Recheck affected controls, G and strict OpenSpec.
Clean up only this run's verified test resources. Independently verify absence
of the two historical Windows directories named below. Respect the earlier
automatic approval rejection. If they still exist, report them and leave them
untouched for authorized independent cleanup. Preserve all holds and evidence.
Close only verified 1.5. No later groups, archive, commit or push.
~~~

The [original cleanup record](../priority-1/results.md) identifies exactly `%TEMP%\playwright_chromiumdev_profile-eN6JU6` and `%TEMP%\playwright-artifacts-vbjzrK`. Automatic approval review rejected removal despite prior explicit approval with only “blocked by policy”. This prompt grants no bypass or repeat removal. The Linux [package and browser checks](../priority-1-verification/linux.md) document the unverified browser digest and loader prerequisites.
