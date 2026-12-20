# 0012 Local embeddings for Nexus evaluation

Operator-approved evaluation scope, 2026-12-19. Production distribution remains unqualified.

Use [potion-base-8M](https://huggingface.co/minishlab/potion-base-8M/tree/bf8b056651a2c21b8d2565580b8569da283cab23) (MIT model card) and [Hugging Face tokenizers.js](https://github.com/huggingface/tokenizers.js) (Apache-2.0), pinned at @huggingface/tokenizers 0.2.0 in nexus/package-lock.json. The tokenizer has no runtime dependencies. The package registry showed maintenance in September 2026. npm audit --omit=dev reported zero known advisories during evaluation. Keep upstream notices and review any redistribution separately. No weights ship here.

The operator fetches three data files once. See nexus/agents/potion.mjs for lengths, full revision and SHA-256 values. Reject mismatches before parsing. Only the fixed F32 matrix layout is supported. Apply WordPiece without added tokens, skip five reserved IDs, then L2-normalize the sum. This local scoring adapter uses the [Model2Vec approach](https://github.com/MinishLab/model2vec). It makes no general accuracy or bitwise compatibility claim.

This avoids hosted disclosure, a Python server and native transformer inference dependencies. BM25 alone misses synonyms. Static English vectors can miss context or produce false positives. A small upstream or tokenizer change could alter rankings. Keep integrity pins, rerun parity on changes, bump encoder identity and rebuild derived files. A replacement encoder needs new evaluation. Removing semantic opt-in restores keyword-only indexing.
