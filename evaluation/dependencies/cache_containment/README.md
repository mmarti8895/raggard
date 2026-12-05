# Reproduce the bounded cache experiment

Use the retained Python 3.12 candidate environment from `evaluation/dependencies/RESUME-02.md`. Do not install another dependency set. This command uses synthetic data and makes no provider requests.

Run from the repository root. The output directory must not exist.

```sh
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 timeout --kill-after=2s 75s \
  /usr/bin/python3 -I -B evaluation/dependencies/cache_containment/qualify.py \
  --python /tmp/raggard-resume-02/candidate-venv/bin/python \
  --evidence-dir /tmp/raggard-resume-05/cache-lab/reproduction
```

The normal tool sandbox denied the parent loopback control in the observed run. The strict child launcher worked in scoped approved execution. Preserve that distinction. A setup denial does not qualify a boundary, and removing the namespace flags is not a reproduction.

The command first verifies the retained source manifest and installed source bytes. It starts a private synthetic loopback listener and verifies it from the parent. A fresh child then tests private namespaces, scratch writes, read-only root and fixture writes, an outside synthetic file and the host listener. A second child repeats those boundary observations and measures the cache cases. The parent retains each command, decoded output, hash, exit and classified observation.

Exit 0 means the fixed experiment outcomes were observed. Bare DiskCache and the named-cache fallback are expected to execute the fixed print canary. Their observed outcomes are findings, not security acceptance. Exit 1 means a behavioral mismatch. Exit 2 means setup failed, including a preliminary boundary classified as a setup failure. Partial command and decoded-output evidence remains available after handled failures.

Run the verifier checks with both commands.

```sh
python3 -I -B evaluation/dependencies/cache_containment/test_qualification.py
python3 -I -B -O evaluation/dependencies/cache_containment/test_qualification.py
```

These checks require no candidate imports or listener. They test classification and bounded capture using synthetic records and real subprocess output. The orchestration regression runs the real command entry point with injected child records and synthetic sockets, then checks its persisted status and returned exit code. That regression supplies no namespace or cache-runtime evidence.

The profile mounts Python, system library directories, the candidate environment and this fixture read-only. The root and device directory are read-only. Scratch uses a fresh 32 MiB tmpfs. The recorded process limits are 20 CPU seconds, 2 GiB address space, 16 MiB per file, 128 descriptors and 8192 processes for the real UID. The launcher deadline is 25 seconds per child. Parent capture has a 30-second deadline and retains at most 128 KiB of raw pipe bytes across stdout and stderr. It decodes those bytes as UTF-8 with replacement for invalid sequences. Re-encoding the text into the output files can occupy up to 384 KiB. ASCII output has the same byte count before and after decoding. The report names these limits separately. These are synthetic experiment limits, not an approved production profile.

No selected syscall policy or aggregate cgroup limit is supplied. The process limit also covers unrelated processes under the same real UID. The command does not test malicious process creation, tenant authorization, every cache consumer, allowed OpenAI classes, serialized keys, path races, allocation exhaustion, broker budgets or recursive execution. Product caching and recursion remain disabled.
