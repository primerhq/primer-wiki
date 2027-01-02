---
title: "Sign in to an upstream MCP toolset"
summary: "Understand personal browser sign-ins, shared client credentials, callback binding and reconnects."
order: 8
related: [start-here/accounts-and-tokens, toolsets/mcp-toolsets, approvals/policies]
---
## What it is

An HTTP or SSE MCP toolset can authenticate to its upstream server with an
OAuth browser grant or client credentials.

- A **browser sign-in** belongs to one person. Each person who may use the
  toolset (it is shared with them, or one of its tools is public) signs in for
  themselves, and a run sends only the token of the person it acts for: never
  another person's, and never a fallback when that person has not signed in.
- A **client-credentials sign-in** is one shared sign-in per toolset, used by
  every caller. Someone with full access on the toolset connects it.

Anyone who may use the toolset may read its status: their own sign-in for a
browser grant, the shared one for client credentials.

The provider sends the browser back to the address the person has the console
open at, for example `http://localhost:8800`. The browser says which one, so no
setting is needed, behind a proxy either. `PRIMER_PUBLIC_URL` pins one address
for everyone, for an install that people open at several. Without it, and without
a `static_client`, someone with full access on the toolset connects first. Register
a `static_client` at the provider with
`<console address>/v1/toolsets/<toolset id>/oauth/callback`. Some providers accept
only addresses on their own list: a refused one (`invalid_redirect_uri`) is added
there, or the console is opened at one that is on it.

## Concepts

A browser sign-in is the upstream account of the person a run acts for: the
person who sent the turn, an API token's owner, a trigger's owner, the parent
run's person for a sub-agent. A run that acts for nobody (an unattributed run)
gets no browser token. A model cannot select another user, token, or OAuth
principal. Editing the URL or any OAuth setting is admin-only, and an accepted
change forgets every sign-in of the toolset (every person's and the shared one)
so credentials cannot silently follow a changed identity or endpoint.

The public states, for the person asking:

- `connected`: they have a usable sign-in (the shared one for client
  credentials).
- `needs_sign_in`: they must connect it themselves (client credentials: someone
  with full access on the toolset must).
- `error`: the last OAuth operation failed; read `reason` before retrying.
- `not_applicable`: the toolset uses no OAuth sign-in.

`per_user` is `true` for a browser sign-in (this status is the caller's own) and
`false` for client credentials.

Status responses never include an access token, refresh token, or client
secret.

## Lifecycle

A person connects their own browser sign-in from the console: with the Connect
button an agent put in its answer, or in Toolsets, the toolset, Connect. Primer discovers
the upstream endpoints, creates a PKCE authorization request, and opens the
provider. The callback is public so the upstream redirect does not need a
Primer session cookie, but it must return to the browser that started the
sign-in: the start answer sets a short-lived `primer_mcp_oauth` cookie that the
callback requires. An authorize URL completed in any other browser is refused
as `invalid_state` and connects nothing. The callback writes the sign-in of the
person who started it, and only when that person still exists, is enabled, may
still use the toolset, and is not someone else signed in to Primer in that
browser; otherwise it is `invalid_state` too. Browser callbacks receive a 303 back to
the toolset's page in the console, which says why when it did not work; API clients receive JSON and must carry the cookie from the start
answer to the callback themselves. Replayed, expired, denied, or edited
callbacks write no token.

A client-credentials toolset connects without a browser (only people with full
access on the toolset can connect it). Primer
sends the configured client credentials to the discovered or configured token
endpoint. The call's token (its person's, or the shared one) is attached to every
MCP request. A 401 causes one refresh and one retry. If the server rejects the
refreshed token as well, that browser sign-in is signed out (`needs_sign_in`,
reason `The MCP server rejected the access token.`) and its person connects
again; a client-credentials toolset shows `error` with that reason and tries a
fresh exchange on its next call. Refresh runs under a lease on that one sign-in,
shared across pods, so two people refreshing at once never touch each other's.

Disconnect ends only the caller's own browser sign-in (other people's stay) and
any sign-in of theirs still pending, so a Reconnect left open on the provider's
page cannot connect them again afterwards; for client credentials it ends the
shared sign-in and needs full access. There is no action that ends every
person's sign-in: deleting the toolset, or changing its URL or OAuth settings,
does, whichever way it is done: the console or the REST API, or the
`system__delete_toolset` tool. A
toolset created again under the same id needs everyone to connect again. Setting
or changing the encryption key [the described way](start-here/admin#how-stored-secrets-are-encrypted)
keeps every sign-in.

## Tool calls

`system__get_toolset_auth_status` reads one toolset's sign-in status for the
person the run acts for. It is read-only and requires the user role; a run whose
person may not use the toolset gets the same `not-found` answer as for a missing
toolset.

No tool can start a browser sign-in, because only the browser that starts one can
finish it: `toolset_oauth__start_toolset_sign_in` answers `bad-request` for one.
Write `<Connect toolset="<id>" />` on a line of the answer instead, and the person
gets a button ([rich answers](sessions/rich-answers#a-connect-button)). For a
client-credentials toolset the tool connects at once.

If an MCP call cannot use a sign-in, the tool result says, for a browser sign-in,
`the MCP server <id> needs the person this run acts for to sign in (Toolsets > <id> > Connect in the console)`,
and for client credentials `the MCP server <id> needs an operator to reconnect it`.
The error is in the transcript of whoever sent the turn. If the server cannot
list its tools, Primer leaves that toolset out of the current turn and tells the
model which toolset was unavailable and why, in a fixed word (needs sign-in,
unreachable, timed out or failed).

## How to

### Check whether a toolset is connected

Call `system__get_toolset_auth_status`:

```json
{"toolset_id": "internal-kb"}
```

Response when the person this run acts for has not signed in:

```json
{
  "toolset_id": "internal-kb",
  "mode": "oauth_browser",
  "state": "needs_sign_in",
  "reason": "Not connected.",
  "expires_at": null,
  "connected_at": null,
  "refreshed_at": null,
  "scope": null,
  "redirect_uri": null,
  "per_user": true
}
```

The sign-in is theirs to make. Put the button in the answer and end the turn:

```jsx
<Connect toolset="internal-kb" />
```

Outside the console it arrives as the way there in words. For `per_user: false`
someone with full access on the toolset connects it. Do not retry the failing MCP call until the status
changes.

### Confirm a successful sign-in

Call `system__get_toolset_auth_status` again after the person completes the
browser flow:

```json
{"toolset_id": "internal-kb"}
```

An abridged connected response looks like:

```json
{
  "toolset_id": "internal-kb",
  "mode": "oauth_browser",
  "state": "connected",
  "reason": null,
  "expires_at": "2026-10-22T18:00:00Z",
  "scope": "search",
  "per_user": true
}
```

The toolset is ready for that person's runs once their status is `connected`;
another person's runs still need that person's own sign-in.

## Gotchas

- A client-credentials sign-in is shared: every caller acts as that one client.
  Use a browser grant when each person should act as their own upstream account.
- Changing only extra HTTP headers does not sign out an OAuth toolset. Changing
  the URL or any OAuth setting does, whichever way it is changed: the console or
  the REST API and the `system__update_toolset` tool.
- Primer does not call an OAuth endpoint the MCP server names on another host
  when it is on a private, loopback or link-local address (the start answers 400
  naming the URL). An operator whose authorization server is on a private
  network turns on `PRIMER_WORKSPACE_ALLOW_PRIVATE_URL_SOURCES` (it never opens
  link-local or cloud-metadata addresses).
- `oauth.resource_uri` must be the MCP server's URL or a parent of it on the same
  origin (scheme, host and port), such as the origin itself; a create or update
  that names another one (another origin, or a sibling path) is refused as a
  validation error naming `config.config.oauth.resource_uri`. A sign-in also refuses a server
  whose protected-resource metadata describes another server.
- Tokens, pending PKCE verifiers, and dynamically registered client secrets are
  encrypted. A static client secret typed into the toolset remains in the
  toolset row under the normal masking and origin-binding rules.
- [The encryption key](start-here/admin#how-stored-secrets-are-encrypted) must be
  the same on every API and worker process. A key set by hand is a long random
  value, not a password: `secrets.token_urlsafe(48)` makes one.
- Without an encryption key, Primer warns and encrypts sign-ins with a key it
  derives from the session secret. Changing the session secret then makes them
  unreadable, and everybody connects again.
- A process given another key than the others refuses to start. One left running
  while the key was changed fails only its own calls as `needs_sign_in` and logs
  an ERROR naming the toolset; the sign-in stays in place for the processes that
  can read it. Restart it with the same key as the others (`PRIMER_ENCRYPTION_KEY`
  or the key file) rather than reconnecting.

## Additional operation reference

The following operations belong to this feature family. The role shown is the minimum role, not a grant of entity access or an approval exemption. Read the linked live argument, result and default-policy facts before a call; owner checks, cookie-only routes and human decision rules still apply. Generated writes can require approval even when an older curated read or operation does not.

| Operation | Use for | Role floor |
|---|---|---|
| [`toolset_oauth__complete_toolset_sign_in`](reference/tools/toolset_oauth/complete_toolset_sign_in) | complete_toolset_sign_in. | user |
| [`toolset_oauth__disconnect_toolset_sign_in`](reference/tools/toolset_oauth/disconnect_toolset_sign_in) | disconnect_toolset_sign_in. | user |
| [`toolset_oauth__start_toolset_sign_in`](reference/tools/toolset_oauth/start_toolset_sign_in) | start_toolset_sign_in. | user |
| [`toolset_oauth__toolset_sign_in_status`](reference/tools/toolset_oauth/toolset_sign_in_status) | toolset_sign_in_status. | user |

## Related

- [MCP exposure](toolsets/mcp-exposure) explains Primer's inbound `/v1/mcp` server,
  which is separate from the outbound MCP toolsets covered here.
- [Auth and tokens](start-here/accounts-and-tokens) covers authentication to Primer itself.
- [Internal tool via MCP](cookbook/internal-tool-via-mcp) shows how to
  register and expose an MCP-backed toolset.
