---
title: "Admin entry point"
summary: "Where an admin starts: the user map plus providers, agents, access, accounts and runbooks."
order: 7
audience: admin
related: [start-here/user, providers, agents, start-here/sharing-and-access, start-here/accounts-and-tokens, runbooks]
---

## What it is

The wiki entry point the Primer prompt names for admin runs. It starts from the user map and adds the admin surfaces: the pages a non-admin never needs are linked here, and the operational how-tos live under `runbooks`.

## Concepts

- Everything on the [user entry point](start-here/user) applies first: sessions, workspaces, collections, finding tools and the core kit.
- Providers are what agents run on: the LLM, embedding, cross-encoder, vector-store, storage and web backends: [providers](providers).
- Agents are the platform's working units: prompts, tool grants and model profiles: [agents](agents).
- Sharing and access decide who may read and write each entity: [sharing and access](start-here/sharing-and-access).
- Accounts, API tokens and sign-in: [accounts and tokens](start-here/accounts-and-tokens).
- Operational how-tos (configure a provider, create an agent, manage a workspace): [runbooks](runbooks).

## How stored secrets are encrypted

Provider keys, channel tokens, webhook secrets, workspace environment values, tool sign-ins and [named secrets](secrets) are encrypted in the database, all with one key that is kept outside it. That protects a copy of the database. It does not protect against somebody who controls the machine Primer runs on. The console and the API never show the key.

- **Where the key is.** Primer takes the first it finds: `PRIMER_ENCRYPTION_KEY`, the file that `PRIMER_ENCRYPTION_KEY_FILE` names, then its own key file. That is `encryption.key` beside a SQLite database, and `keys/encryption.key` in Primer's home folder with Postgres. Every Primer process needs the same key.
- **Turning it on.** With SQLite, Primer makes the key file at its first start. With Postgres it is off until somebody runs `primer encryption on` on the server and restarts every Primer process. With processes on several machines, `primer encryption on --print` prints a key to set as `PRIMER_ENCRYPTION_KEY` on each. Admins see a notice in the console until then.
- **Keep a copy of the key outside the machine.** Without its key Primer does not start, and the error names the key it needs and where it looked.
- **Changing it.** Stop every Primer process, put the new key in its place and the old one in `PRIMER_ENCRYPTION_KEY_OLD`, then start them. Everything is encrypted again with the new key, and the log says when the old one can go.
- **No copy left.** Stop every Primer process and run `primer encryption forget`. It lists what it empties or removes and asks first. Then enter everything it listed again, create the named secrets again and connect the tool sign-ins again. An emptied channel token or webhook secret shows a `${secret:ENTER_AGAIN_...}` reference: until it is entered again that channel does not connect and that webhook refuses every request. Everybody signs in again, unless the session secret is set by hand. Agents, sessions, files and collections stay.
- **Before going back to a version without this,** stop every Primer process and run `primer encryption off`: an older version cannot read encrypted values.

These commands run on the server. No tool does the same.

## Gotchas

- Admin rank grants account and provider management, not entity access: sharing is a separate decision (see [sharing and access](start-here/sharing-and-access)).
- A runbook is a recipe: read its prerequisites before its steps, and run its verify step when done.

## Related

[the user entry point](start-here/user), [providers](providers), [agents](agents), [sharing and access](start-here/sharing-and-access), [accounts and tokens](start-here/accounts-and-tokens), [runbooks](runbooks).
