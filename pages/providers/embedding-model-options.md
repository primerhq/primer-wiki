---
title: "Embedding model options"
summary: "The option set for the internal-collections embedding model: HuggingFace models in three memory tiers, plus any HuggingFace model."
audience: admin
order: 8
related: [providers/embedding, runbooks/configure-internal-collections]
---
## What this is
The enable-internal-collections flow ([runbooks/configure-internal-collections](runbooks/configure-internal-collections)) presents these options when the user has not named a model. This page is the option SET - data, not code: re-dict it here and the flow presents what this table says.

Two facts the flow relies on:

- A clean install already carries a working local embedder: the reserved provider id `huggingface` with model `BAAI/bge-small-en-v1.5` (see [embedding providers](providers/embedding)). Choosing that row of the small tier needs no registration at all - the flow uses the seeded row. The weights download from the Hub on first use when they are not in the local cache.
- The user may instead name ANY HuggingFace model id. The flow checks it with [`system__check_huggingface_models`](reference/tools/system/check_huggingface_models), tests the draft with [`system__test_embedding_provider`](reference/tools/system/test_embedding_provider), and registers it with [`system__create_embedding_provider`](reference/tools/system/create_embedding_provider) (provider `huggingface`, the model id in `models`), exactly like any other embedding provider.

## The option set
Measured 2026-12-27 through primer's own adapters on a standard GitHub Linux machine (4 virtual CPUs, 16 GB, no GPU), every model on the same machine, two passes. The Python process with the library alone takes 1.0 GB, so the model delta column is the model's own cost. The texts are pieces of the platform wiki as primer splits them (about 670 characters on average).

| tier | model id | dim | languages | peak RSS | model delta | 150 texts | one question | notes |
|---|---|---|---|---|---|---|---|---|
| small | `BAAI/bge-small-en-v1.5` | 384 | English | 1.8 GB | ~750 MB | 11 s | 10 ms | Seeded on a new install. The safe pick when the user says "just pick one" (still confirmed, never silent). MIT. |
| small | `ibm-granite/granite-embedding-97m-multilingual-r2` | 384 | many | 2.0 GB | ~920 MB | 7 s | 8 ms | Many languages at small memory. Apache-2.0. |
| mid | `microsoft/harrier-oss-v1-270m` | 640 | many | 2.4 GB | ~1.3 GB | 32 s | 25 ms | Better than granite in many languages; on English, level with the seeded model. MIT. |
| large | `microsoft/harrier-oss-v1-0.6b` | 1024 | many | 3.1 GB | ~2.0 GB | 96 s | 68 ms | Best published quality across many languages. MIT. |
| large | `Qwen/Qwen3-Embedding-0.6B` | 1024 | many | 3.1 GB | ~2.1 GB | 97 s | 68 ms | Best published quality on English. Apache-2.0. |

Published quality (MTEB retrieval averages), best first:

- English: `Qwen3-Embedding-0.6B`, then `harrier-oss-v1-0.6b`, then `harrier-oss-v1-270m` level with `bge-small-en-v1.5`, then `granite-embedding-97m-multilingual-r2`.
- Many languages: `harrier-oss-v1-0.6b`, then `harrier-oss-v1-270m`, then `Qwen3-Embedding-0.6B`, then `granite-embedding-97m-multilingual-r2`. `bge-small-en-v1.5` reads English only.

So for English-only text the mid model brings nothing over the seeded one.

## The optional reranker
The config's reranker field is optional (the vector search runs without one). A reranker scores every candidate of a search, 100 of them by default (`top_n`). On the same machine:

| reranker | languages | peak RSS | 100 texts | notes |
|---|---|---|---|---|
| `cross-encoder/ettin-reranker-17m-v1` | English | 1.8 GB | 3 s | Seeded on a new install. |
| `Horizon-Labs/multilingual-reranker-small` | 40+ | 2.6 GB | 20 s | |
| `cross-encoder/ettin-reranker-150m-v1` | English | 2.7 GB | 43 s | Stronger than the 17m one. |
| `BAAI/bge-reranker-v2-m3` | many | 4.9 GB | 98 s | |

Without a GPU only the first answers a search in a few seconds: the others need a GPU or a smaller `top_n`. An install made before the seeded reranker changed keeps `cross-encoder/ms-marco-MiniLM-L-6-v2`. To use the new one, add it to the models of `huggingface-ce` with [`system__update_cross_encoder_provider`](reference/tools/system/update_cross_encoder_provider) (the console does not edit a built-in provider), then name it where the old one is named: a collection's search block, or the config's `cross_encoder` field.

Register a reranker as a `cross_encoder_provider` the same way as an embedding provider, and name it in the config's `cross_encoder` field - it stays editable while the subsystem is active. A change there takes effect at the next [`internal_collections__bootstrap`](reference/tools/internal_collections/bootstrap), which keeps the vectors.

## How to choose
- English text: the seeded small model. The large tier scores higher, at a peak of 3.1 GB against 1.8 GB and about nine times longer to index.
- Text in other languages: `granite-embedding-97m-multilingual-r2` when memory is tight, `harrier-oss-v1-270m` for more quality, `harrier-oss-v1-0.6b` for the best.
- The user names a model: check it on the Hub, test the draft, register it. The dimension is learned from the first chunk at index time - a mismatch against existing vectors is a `dimension-mismatch` at re-index, which is why the vector-space fields freeze once the subsystem is active.
- The memory and time numbers are that one machine's; a different CPU, a different sentence-transformers version, or a longer document shifts them. Treat the tier as the unit of choice, not the megabyte.

## Related
- [embedding providers](providers/embedding): the provider rows these models register under.
- [runbooks/configure-internal-collections](runbooks/configure-internal-collections): the flow that presents this set.
