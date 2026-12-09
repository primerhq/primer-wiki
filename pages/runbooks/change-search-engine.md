---
title: Change the search engine
summary: Point the platform's semantic search at a different vector store; register the provider, re-point the collection, verify a search hits.
audience: admin
tools: [system__create_semantic_search_provider, system__list_semantic_search_providers, system__invalidate_semantic_search_provider, collections_api__enable_collection_search]
related: [purpose-map, knowledge, runbooks/conventions]
runbook:
  kind: procedure
  does: "Point the platform's semantic search at a different vector store provider."
  inputs:
    - "the target vector store backend this install supports and its connection fields"
    - "the collection to re-point at it"
  outputs:
    - "the new provider registered, the collection pointed at it, and a search hitting a known document"
---

## Goal
"Change the search engine": the semantic search the collections use runs on a semantic search provider (the vector store). This runbook points it at a different one.

## Preconditions
- the target backend is available to this install: `pgvector` and `pgvectorscale` need the Postgres the install runs on (with the extension), `lance` is a local backend.
  - check: the install's live map (the live map under [this-install](this-install)) names the database and the providers of this install; the concept page under [knowledge](knowledge) states which backends this install's database supports.
- where the collection being re-pointed needs an embedding provider: one exists and answers.
  - check: the embedding provider row exists and its test passes (the embedding how-to is the sibling pending page, M2): a collection cannot search semantically without embeddings.

## Roles and gates
- runner: `admin`.
- gated steps (a fresh install ships; the live gate is read with `system__describe_tool` at run time):
  - step 3 (`collections_api__enable_collection_search`): a fresh install seeds one required gate row per non-read generated route write, disabled, so the step runs until an operator enables the row; while it is on, the call parks until a person decides.
  - the provider reads and writes of steps 1 and 2 are admin-role configuration and ship no gate row on a fresh install; a running install may have added one.

## Steps
### 1. Read the current provider
Call `system__list_semantic_search_providers` ([reference](reference/tools/system/list_semantic_search_providers)) -> expected: the provider rows, each with its id, backend type and config. Note which one the collections in scope use.

### 2. Register the new provider
Call `system__create_semantic_search_provider` ([reference](reference/tools/system/create_semantic_search_provider)) with the target backend:

```json
{"tool": "system__create_semantic_search_provider", "arguments": {"entity": {"id": "pgv-2", "provider": "pgvector", "config": {"hostname": "<host>", "username": "<user>", "password": "<password>", "database": "<database>"}}}}
```

Expected: the row. `pgvectorscale` takes the same fields; `lance` takes a single `path`. (The per-backend config shape is documented on the generated reference page for the tool and the [knowledge](knowledge) concept page.)

### 3. Point the collection's search at it
The collection's search binding is a write of the collection (which embedding provider and which semantic search provider back its search), and the route tool `collections_api__enable_collection_search` ([reference](reference/tools/collections_api/enable_collection_search)) makes it (`PUT /v1/collections/{id}/search`):

```json
{"tool": "collections_api__enable_collection_search", "arguments": {"collection_id": "<the collection id>", "body": {"embedder": {"provider_id": "<the embedding provider id>", "model": "<the embedding model>"}, "vector_store_provider_id": "<the new provider id>"}}}
```

Expected: the updated collection row, with its search block (`state` and `error` plus the providers it names). The backfill runs in the background: the call answers at once with the state `indexing`, the status read settles to `ready` or `error` as the run lands, a failure leaves the partial index and the state in error, and re-issuing retries. The caller needs owner on the collection (`forbidden` otherwise); the role floor is `user`.

### 4. Watch the indexing state and verify a search
After the re-point, the collection re-indexes its documents into the new store: watch the collection's indexing state until it settles, then run a search that must hit:

- the behavioral check: a search on a known phrase from a known document of the collection returns that document.

## Verification
- `system__list_semantic_search_providers` lists the new provider; the collection's search config (the REST read of the collection) names it.
- the indexing state has settled (no in-flight re-index).
- the behavioral search returns the known document (hits > 0 for a phrase only the document contains).

## Refusal and failure
- type=validation-error (the provider config) -> the backend's connection fields are wrong for this install (a pgvector backend against a database without the extension): read the [knowledge](knowledge) page for the backend's requirements and pick the backend the install supports.
- the re-point stalls in indexing -> the store is unreachable: the provider row's config is the thing to check; `system__invalidate_semantic_search_provider` ([reference](reference/tools/system/invalidate_semantic_search_provider)) drops a provider's cached state when it answers stale.
- a search returns no hits after the index settled -> the embeddings are missing or mismatched (the collection's embedding provider does not answer): the precondition check is the read that proves it.

## Related
- [purpose-map](purpose-map): the index row this runbook serves.
- [knowledge](knowledge): the collection search concept.
- [runbooks/configure-provider](runbooks/configure-provider): the sibling configuration (the LLM provider and model profile).
