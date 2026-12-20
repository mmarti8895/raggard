# Local model and runtime inventory

RG-P0-ASSETS-49, December 20, 2026, base 6982355. Partial [task 2.5](../../../../openspec/changes/rg-p0-deps/tasks.md) evidence for CORE-009, CORE-011, CORE-012 and HUB-024 after [the asset matrix](../openspec-apply-01/asset-matrix/REPORT.md). The asset reviewer owns this directory and [the regression](../../../../evaluation/dependencies/test_assets49.py). No runtime was launched. No sign-in, model prompt, dependency installation or paid call occurred.

## What the bytes establish

The [incomplete CycloneDX 1.5 inventory](models.cdx.json) covers eight local evaluation inputs for G-MODEL and G-RUNTIME. It leaves the [historical Python inventory](../resume-05/sbom/README.md) unchanged. No transitive dependency graph or observed linker map is claimed.

| Source | Observed comparison | License evidence |
| --- | --- | --- |
| [Qwen2.5-0.5B-Instruct Q4_K_M](../../../../openspec/changes/archive/2026-12-20-nexus-cw-models/evidence/runtime.json) | Both the archived GGUF and the staged model match the 491,400,032-byte pin. | The cached Apache-2.0 text matches the [pinned LICENSE](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/raw/9217f5db79a29953eb74d5343926648285ec7e67/LICENSE). |
| [llama.cpp b13368](../../../../openspec/changes/archive/2026-12-20-nexus-cw-models/evidence/runtime.json) | All 51 regular files and 10 symbolic link targets in the archive matched the staged directory. The server also matched the prior digest. | The archive MIT text matches the cached tag license. This does not inventory statically linked third-party code. |
| [libgomp1 and gcc-14-base](../../../../openspec/changes/archive/2026-12-20-nexus-cw-models/evidence/runtime.json) | Windows tar recovered the same ELF and copyright bytes as the staged Ubuntu tree. Both packages match the approved download hashes. | The existing libgomp license declaration points to the GCC exception. The base package supplies the copyright file. Its aggregate license remains unassigned. |
| [Potion](../../../../nexus/agents/potion.mjs) | The three pinned files match the local cache. The extra config.json, ONNX assets and other unselected files are outside this loader selection. | The [pinned revision](https://huggingface.co/minishlab/potion-base-8M/tree/bf8b056651a2c21b8d2565580b8569da283cab23) declares MIT on its model card. No standalone license file appears in that listing. No upstream notice was inferred. |
| [Hugging Face tokenizers 0.2.0](../../../../nexus/package-lock.json) | All 80 installed files matched the cached package authenticated with its SHA-512 lock entry. | The package includes its Apache-2.0 license text. |

Notice fields are SHA-256 fingerprints. A fingerprint cannot replace required text in a distribution. The [embedding decision](../../../adr/0012-nexus-local-embeddings.md) and workspace runtime authorization cover evaluation only. The [reproduction procedure](REPRODUCE.md) records local paths relative to the operator's cache and checkout. The initial empty inventory failed all five checks with zero components instead of eight. Five regressions then passed, covering 64 statements and 12 branches with no misses. Swapped archive hashes and a missing Qwen notice digest were rejected. The pinned schema check accepted the inventory and rejected an invalid component type. Ruff, mypy, strict change validation and the planning sandbox passed.

## Remaining units before selection

- RG-P0-ASSETS-49A, model reviewer. Resolve upstream Potion attribution and exact tokenizer provenance for the intended distribution. Check the release payload against required notices for each selected asset.
- RG-P0-ASSETS-49B, runtime reviewer. Bind the deployed interpreter, Node host, OS, native and vendored build inputs, linkage and any selected worker runtime to immutable bytes. Obtain matching sources and exact advisory dispositions. This inventory supplies no advisory clearance.
- RG-P0-ASSETS-49C, platform reviewer. G-IMAGE still lacks a selected service and layer set. Once selected, record immutable image digests, notices, component relationships and advisory evidence.

Keep 2.5 open. This observation does not freeze a benchmark model, establish a billing allowance, authorize redistribution or pass 5.1.
