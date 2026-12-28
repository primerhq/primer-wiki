---
title: "LLM providers"
summary: "Admin: register the model servers agents talk to and list the models a provider offers."
audience: admin
order: 1
tools: [system__list_llm_providers, system__get_llm_provider, system__create_llm_provider, system__update_llm_provider, system__delete_llm_provider, system__find_llm_providers, system__fetch_llm_provider_models]
related: [providers/model-profiles, agents/create-and-edit]
---
## What it is
An `LLMProvider` row is a model server agents talk through: which backend, how to reach it, and the limits the server can take. Every tool on this page needs an admin. The row does not carry its models: what a provider serves is the set of [model profiles](providers/model-profiles) that point at it.

## Concepts
- `provider` names the backend: `openresponses`, `openchat`, `gemini`, `anthropic`, `ollama`, `openrouter`, `claude_code` and, as [agent runtimes](providers/agent-runtimes) (a locally installed CLI the operator has logged in, not a model server), `codex` and `antigravity`. `config` must match it. The two OpenAI-compatible backends take a `url` and an optional `api_key`. `openresponses` sends standard Responses requests and `openchat` standard Chat Completions requests, each to any server that speaks them. Strata is a local inference server that listens on `http://127.0.0.1:8080` by default, so set `url` to `http://127.0.0.1:8080/v1`; it serves both wires from one process, its `api_key` is optional, and its Responses endpoint is stateless (the request carries `store: false` and no conversation state). `gemini` and `anthropic` take an optional `api_key`. `ollama` takes a `url` and an optional `api_key`. `openrouter` takes a required `api_key` and optional `app_name` and `app_url`, and its base URL is fixed. `claude_code` takes a `binary_path` and an optional `pass_env` list, and no credential. `codex` takes a `binary_path`, an optional `codex_home` (the Codex home holding the `auth.json` the child authenticates from) and an optional `pass_env` list. `antigravity` takes a `binary_path`, an optional `gemini_home` and an optional `pass_env` list.
- On `openchat` a profile's reasoning level is sent as `reasoning_effort`, which vLLM, LM Studio (0.4.8 and later), Ollama and Strata read; vLLM turns the model's thinking off for `none` and on for any other value. Use it for a vLLM server, also behind an OpenAI-compatible gateway: vLLM ignores the level on `openresponses`. Qwen4, Qwen3.8 and K2 Horizon get the nearest effort they take (K2 Horizon cannot be turned off), OpenAI models get the effort their family takes, or nothing where the model has no such setting, and any other model gets the level's own name, with `none` for off and `high` for xhigh and max. For an OpenAI reasoning model, `temperature` and `top_p` are not sent unless reasoning is off on a model that can turn it off.
- `limits` budgets the server. `max_concurrency` is required, and a single-slot server (LM Studio) wants 1. The rest default: `request_timeout_seconds` 300, `max_retries` 3, `retry_delay_seconds` 5 and `retry_backoff_seconds` 300. A failed model call is retried `max_retries` times, waiting the retry delay to twice that before each. When those fail too, an agent's turn waits the backoff and starts again, until the model answers or a person stops, pauses or cancels the session. It goes on from the text it already has, and a retry adds nothing to the history the model reads. A request the provider refuses (a bad key, an unknown model, a spent quota) goes straight to the backoff, so the session carries on once that is fixed. The wait does not count against the agent's `max_turn_seconds`. The console says that it is retrying. A run that nobody can stop, such as an agent invoked over MCP, gets the retries only and then fails, and so do embedding and speech calls. `max_retries` 0 means no quick retries: each failure waits the backoff.
- The row carries probe state, not a model list: `last_probe_at`, `last_probe_ok` and `last_error`. `system__fetch_llm_provider_models` is the one tool that actually calls a stored provider, and it stamps these fields with the outcome.
- Secrets are write-only: an `api_key` (or a URL password) comes back masked on every read, and a mask sent back unchanged keeps the stored secret. An `api_key` that is exactly one `${secret:NAME}` reference is not a literal and is served as itself (a name, not a value); the save is in [Name a secret](#name-a-secret).
- The `id` is optional on create: the server assigns `llm-provider-<hex>`, and it is immutable after creation.

## How to
1. Create the provider row with its config and limits.
2. Ask it which models it serves: the live probe answers with the upstream catalogue.
3. Register what you want to use: one [model profile](providers/model-profiles) per model, each pointing at the provider.
4. Point agents at the profiles, never at the provider alone: [create and edit an agent](agents/create-and-edit).

## Tool calls
### Create a provider
`system__create_llm_provider` registers the server. Needs an admin.

```json
{"tool": "system__create_llm_provider", "arguments": {"entity": {"id": "anthropic-1", "provider": "anthropic", "config": {"api_key": "sk-ant-REPLACE"}, "limits": {"max_concurrency": 4}}}}
```

Reference: [`system__create_llm_provider`](reference/tools/system/create_llm_provider)

### Fetch the models it serves
`system__fetch_llm_provider_models` probes the upstream with the stored config and stamps the probe fields.

```json
{"tool": "system__fetch_llm_provider_models", "arguments": {"provider_id": "anthropic-1"}}
```

Reference: [`system__fetch_llm_provider_models`](reference/tools/system/fetch_llm_provider_models)

### Update a provider
`system__update_llm_provider` replaces the whole row: pass the id and the full entity.

```json
{"tool": "system__update_llm_provider", "arguments": {"id": "anthropic-1", "entity": {"id": "anthropic-1", "provider": "anthropic", "config": {"api_key": "sk-ant-REPLACE"}, "limits": {"max_concurrency": 8}}}}
```

Reference: [`system__update_llm_provider`](reference/tools/system/update_llm_provider)

### Name a secret
The `api_key` may hold a `${secret:NAME}` reference in place of a literal. Set the whole field to the reference and save; the writer must be able to use the secret, or the save answers a `422` `secret_not_usable` naming the field and the secret. On read the reference is served as itself, and the row resolves it as the person who last wrote it. The fields that may name a secret and the rules are on [secrets](secrets#naming-a-secret-in-a-credential-field).

```json
{"tool": "system__update_llm_provider", "arguments": {"id": "anthropic-1", "entity": {"id": "anthropic-1", "provider": "anthropic", "config": {"api_key": "${secret:OPENAI_KEY}"}, "limits": {"max_concurrency": 4}}}}
```

Reference: [`system__update_llm_provider`](reference/tools/system/update_llm_provider)

### Find providers
`system__find_llm_providers` filters rows by field values.

```json
{"tool": "system__find_llm_providers", "arguments": {"predicate": {"kind": "predicate", "left": {"kind": "field", "name": "provider"}, "op": "=", "right": {"kind": "value", "value": "anthropic"}}}}
```

Reference: [`system__find_llm_providers`](reference/tools/system/find_llm_providers)

### Get a provider
`system__get_llm_provider` fetches one row by id, secrets masked.

```json
{"tool": "system__get_llm_provider", "arguments": {"id": "anthropic-1"}}
```

Reference: [`system__get_llm_provider`](reference/tools/system/get_llm_provider)

### Delete a provider
`system__delete_llm_provider` removes the row and drops its cached adapter at once.

```json
{"tool": "system__delete_llm_provider", "arguments": {"id": "anthropic-1"}}
```

Reference: [`system__delete_llm_provider`](reference/tools/system/delete_llm_provider)

### List providers
`system__list_llm_providers` browses the rows as a page.

```json
{"tool": "system__list_llm_providers", "arguments": {"limit": 20}}
```

Reference: [`system__list_llm_providers`](reference/tools/system/list_llm_providers)

## Gotchas
- Every tool on this page needs an admin; a run below the floor is a `forbidden`.
- Deleting a provider does not check its model profiles: the profiles stay, and they start failing at turn time, when the agent's profile is resolved. Delete or re-point the profiles first.
- A masked secret sent back unchanged keeps the stored value, but only when the row's origin (scheme, host, port) is unchanged. Change the URL and the update is refused: re-enter the secret.
- A config shaped for another backend is a `validation-error`. `openrouter` refuses a `url` outright, and a config that does not match `provider` names the field.
- A failed probe writes `last_error` with the row's own key scrubbed out of the message.

## Related
[model profiles](providers/model-profiles), [create and edit an agent](agents/create-and-edit).
