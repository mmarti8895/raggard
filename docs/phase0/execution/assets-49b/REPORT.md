# Development runtime identities and reference host comparison

RG-P0-ASSETS-49B, December 20, 2026. Partial [2.5 and 5.2](../../../../openspec/changes/rg-p0-deps/tasks.md), CORE-009, CORE-011, CORE-012 and HUB-024. Inputs are the [local asset inventory](../assets-49/REPORT.md) and [Portability-45](../postgres-portability-45/REPORT.md). The lead owns this directory and the [offline tests](../../../../evaluation/dependencies/test_assets49b.py). No installations, inference, new distribution, benchmark or production selection.

## What matched

- Windows x64 Node 24.14.0 and its source tarball matched the two [release checksums](https://nodejs.org/dist/v24.14.0/SHASUMS256.txt). The [measurement](host.json) includes the source LICENSE fingerprint and versions reported by the installed executable. This checks correspondence to published hashes. Release signature verification, a reproducible build and the shipped notice set remain open.
- The WSL interpreter matched the replacement pinned in the separate profile. The isolated staging directory supplied the model server and libgomp bytes in Assets-49. First review limited measurement to static inspection. Second review kept the 14 optional CPU backends separate from the server's declared dependencies. For the server, backends and interpreter, 32 files accounted for all observed ELF dependency names. Of these, 21 matched members of the pinned llama.cpp archive, one matched staged libgomp, and ten were recorded against installed package identities. Only absent search paths and $ORIGIN runpaths were observed.
- The [reproduction](REPRODUCE.md) repeated the exact file and host comparison. The empty inventory failed all four checks. The integrated regression passed all 47 tests with 198 statements and 22 branches covered across four changed Python files. Ruff checks, formatting and mypy passed.

This is a candidate resolution under the documented search order. The test cannot identify dynamically selected plugins, loaded mappings, runtime policy, static vendor contents or other OS files. Package ownership alone does not verify a distribution archive. The snapshots do not clear advisories or establish installer provenance, exact notices, worker selection or image layers. Keep 2.5 open.

## Reference host decision

The [evaluation strategy](../../evaluation-strategy.md) requires Linux with 8 vCPU, 32 GiB RAM and SSD. This Ubuntu 24.04.5 WSL2 guest reported 24 available processors and 16,332,960 KiB of memory (15.58 GiB). It lacks the required guest memory and the specified CPU configuration. SSD backing and a connection to an approved reference machine remain unverified. Keep 5.2 open pending a matching host and access method or an explicit protocol revision. Leave this development guest unchanged.
