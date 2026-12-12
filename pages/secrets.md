---
title: "Secrets"
summary: "Write-only secrets that a run resolves as ${secret:NAME} placeholders: create, rotate and share them."
order: 8
tools: [system__list_secrets, system__create_secret, system__update_secret, system__delete_secret]
related: [start-here/sharing-and-access, agents/prompts-and-parts]
---
## What it is
A secret is a named value the platform keeps sealed: a write carries the value in plaintext and the platform seals it before anything is stored, and no read of any kind returns it. Every read serves the mask `***` and the value's fingerprint, the first 8 hex characters of its SHA-256, so you can tell two values apart without seeing either. A run gets the value through a `${secret:NAME}` placeholder, which the platform substitutes on the caller's behalf; the substituted value never appears in an answer, a tool output or an error message.

## Concepts
- The `name` is unique across the install: a letter or underscore, then up to 63 more letters, digits or underscores. It is the identity a `${secret:NAME}` placeholder names. The `id` is optional on create and is assigned `secret-<hex>`; the `name` is what you share.
- The `value` is write-only. A write carries a plaintext, and the platform seals it and stamps the row's `fingerprint` from that plaintext. A write that carries back the mask `***` a read served changes the value not at all: the stored value is kept. A write that carries a sealed value is a `validation-error`, because only the platform seals, and the fingerprint must always come from the plaintext it sealed. A create that carries the mask is a `validation-error` too: there is nothing stored to restore.
- A `${secret:NAME}` placeholder is resolved where a field or an argument holds it: the run's person must be able to see the secret (the owner, a grant, or public; an admin sees all of them). A name the person cannot see, or that does not exist, is a refusal that names the placeholder, before anything is sent to a model or a tool. Each resolution moves the row's `last_used_at`.
- The access levels follow the shared model: `read` means "may be resolved in a placeholder", `full` means "may update, share or delete". Sharing is the standard access sub-resource (owners, `read` and `full` grants, the public switch, the rev a 409 on a stale write).

## Naming a secret in a credential field

A credential field names a secret by holding the whole value as `${secret:NAME}`. A field mixing a literal with a placeholder is not a reference; it stays masked and is not offered in the console. The table lists the credential fields that may name a secret and who may write them.

| Object | Credential fields | Who may write it |
|---|---|---|
| A prompt or a graph input | the exec command and web fetch headers | the run |
| An LLM provider | `api_key` and the other credential fields | an admin |
| An embedding or cross-encoder provider | `api_key` and the other credential fields | an admin |
| A toolset | `headers`, `env` values and the OAuth `client_secret` | any user for http/sse, an admin for stdio/python/internal URLs |
| A workspace template or overrides | the `env` values | the owner |
| A channel or channel provider | the tokens and the signing secrets | an admin |
| A web search or fetch provider | the `api_key` | an admin |
| An artifact storage provider | the access keys | an admin |
| An OIDC (SSO) provider | the `client_secret` | an admin |
| A webhook trigger | the HMAC secret | the trigger's owner |
| A workspace provider | the Kubernetes `token` and container `tls_key` | an admin |

Every stored row resolves a reference as the person who last wrote it, the `secret_referrer`, looked up live with their current role; a disabled or deleted person, or one who lost `read`, makes the build fail closed naming the secret. A prompt or a graph input resolves it as the run's person each call. A row with no recorded referrer keeps today's behaviour and resolves as nobody. A workspace template alone resolves as the workspace's owner.
- **Write-time check.** Saving a reference needs the writer to be able to use the secret (at least `read`; an admin always may). A refused save answers a `422` `secret_not_usable` naming the field and the secret, never the value. An environment-only name, a `PRIMER_SECRET_<NAME>` with no row, passes.
- **Read shape.** A reference is a name, not a value, so a read serves it as itself, unmasked; a literal keeps the mask. An update that sends the reference back keeps it, like a mask keeps a stored literal.
- **Invalidation.** Changing, deleting or unsharing a secret refreshes every provider, toolset, channel and other row build that references it, so the next use resolves again and fails closed when the secret is gone or no longer usable.

Worked examples sit on the owning feature pages, [LLM providers](providers/llm#name-a-secret) for a provider `api_key` and [MCP toolsets](toolsets/mcp-toolsets#name-a-secret) for an http `Authorization` header. The console's Secrets page also lists, per secret, the rows that reference it (a `GET /v1/secrets/{secret_id}/references` read, console-only).

## How to
1. Create the secret with the value in plaintext. The answer is the mask and the fingerprint, never the value.
2. Name it in a prompt, a graph input or any other resolved field as `${secret:NAME}`.
3. Rotate it by updating with the new plaintext, or send the served mask back to keep the stored value.
4. Share it the way any owned entity is shared; a `read` grant lets another person's runs resolve it.

## Tool calls
### Create a secret
`system__create_secret` seals and stores a new value. Needs the user role; the creator becomes the owner.

```json
{"tool": "system__create_secret", "arguments": {"entity": {"name": "deploy_key", "description": "CI deploy key", "value": "deploy-key-REPLACE"}}}
```

The answer serves `value: "***"` and the value's `fingerprint`. A name another row holds is a `conflict`.

Reference: [`system__create_secret`](reference/tools/system/create_secret)

### List the secrets you can see
`system__list_secrets` lists the rows the caller may see: their own, the granted, the public; an admin, all of them. Every row serves the mask, never the value.

```json
{"tool": "system__list_secrets", "arguments": {}}
```

Reference: [`system__list_secrets`](reference/tools/system/list_secrets)

### Rotate a value
`system__update_secret` replaces the metadata and, when the `value` carries a new plaintext, the stored value. Carrying the served mask back keeps the stored value; a new plaintext seals and re-fingerprints.

```json
{"tool": "system__update_secret", "arguments": {"id": "secret-ab12cd34", "entity": {"name": "deploy_key", "description": "CI deploy key (rotated)", "value": "deploy-key-ROTATED-REPLACE"}}}
```

Reference: [`system__update_secret`](reference/tools/system/update_secret)

### Delete a secret
`system__delete_secret` removes the row. Runs that still name it resolve it no more: the placeholder is a refusal until the row is recreated.

```json
{"tool": "system__delete_secret", "arguments": {"id": "secret-ab12cd34"}}
```

Reference: [`system__delete_secret`](reference/tools/system/delete_secret)

## Additional operation reference
The route surface also exposes the generated operations of the resource; they reach the same rows and serve the same mask. The role shown is the minimum role, not a grant of entity access.

| Operation | Use for | Role floor |
|---|---|---|
| [`secrets__find`](reference/tools/secrets/find) | Find Secret with predicate. | user |
| [`secrets__get`](reference/tools/secrets/get) | Get Secret (the mask and the fingerprint, never the value). | user |
| [`secrets__get_access`](reference/tools/secrets/get_access) | Who Secret is shared with. | user |
| [`secrets__put_access`](reference/tools/secrets/put_access) | Change who Secret is shared with (owners only). | user |

## Gotchas
- The value is write-only everywhere: a create that carries the mask, and a write that carries a sealed value, is a `validation-error` on `value`.
- The `name` is the identity the placeholder uses; renaming changes what `${secret:NAME}` names. Keep the name stable and rotate the value instead.
- The `fingerprint` changes with the value, so a row's fingerprint is how you prove a rotation landed.
- A resolved value never reaches a model, an answer or an error message: a failure that would have quoted it is scrubbed before it is reported.
- A workspace's template env is re-resolved when the process re-attaches (a restart), as the workspace's owner. If the owner no longer holds read on a non-public secret the env names, the workspace fails to attach with a status that names the secret; re-share it with the owner or remove it from the template.
- Anyone who can run commands in a workspace can use the secrets in its environment: a template env value the platform substitutes is in the shell's environment, and redaction of tool output is best-effort (an encoded or split value is not recognised). Share the workspace with people who should be able to use those secrets.
- Platform-internal secrets such as `primer_postgres_password` must NOT be in `private` scope: the platform itself (internal builds — database connections, bootstrap, migrations) resolves them, and a private scope makes those builds fail closed once the creator loses read. Keep them at a scope the platform's internal builds can resolve.

## Related
- [Sharing and access](start-here/sharing-and-access) - the access levels and the share flow this page uses.
- [Prompts and parts](agents/prompts-and-parts) - where a `${secret:NAME}` placeholder sits in a prompt.
