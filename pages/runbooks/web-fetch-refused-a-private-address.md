---
title: Web fetch refused a private address
summary: An agent web tool refused a private address; find the range it needs, add it to the egress allowlist (admin), and know what the floor will not allow.
audience: admin
tools: [system__get_egress_policy, system__set_egress_policy]
related: [providers/web-search-and-fetch, runbooks/conventions]
runbook:
  kind: procedure
  does: "Allow the egress target an agent web tool refused (a private range behind the corporate proxy) and verify the call then succeeds."
  inputs:
    - "the refusal text (the host and the resolved private address)"
    - "the CIDR, single IP or exact host name that covers the target"
  outputs:
    - "the entry in the stored egress allowlist, and the retried call answering normally"
---

## Goal
"Web fetch refused a private address": an agent web tool (`http_request`, `web_fetch`'s local adapter, `download`) answered `refused: <host> resolves to a private address (<ip>); an admin can allow it in Settings, Web, Allowed internal addresses (or with system__set_egress_policy)`. The outbound request guard resolved the host to an address that is not a public unicast (loopback, RFC1918, CGNAT 100.64.0.0/10, link-local, ULA, and the IPv4-mapped forms of those). This runbook allows the needed range in the egress allowlist.

## Preconditions
- the caller is `admin`: the setting and the tools are admin-only (a non-admin call is `forbidden`).
- the refusal text names the resolved address. For a corporate proxy behind a DNS name, the range that covers the proxy's address is what to add; a host-name entry matches that exact name only.

## Roles and gates
- runner: `admin`. The egress allowlist is an admin setting; the `set_` tool is an admin-role tool.

## Steps
### 1. Read the refusal
The tool's output names the host and the resolved address. Note the class: `127.0.0.1` is loopback (not under the floor: an admin may allow it on purpose); `10.x`, `172.16-31.x` and `192.168.x` are RFC1918; `169.254.x` is link-local (under the floor, see Refusal and failure); `100.64.0.0/10` is CGNAT.

### 2. Read the current setting
Call `system__get_egress_policy` ([reference](reference/tools/system/get_egress_policy)) -> expected: `{allow, baseline}`: the stored list (the setting) beside the env baseline (`AppConfig.egress_allow`, `PRIMER_EGRESS_ALLOW`, read-only; the setting does not change it). The effective allowlist is the union of both.

### 3. Add the range
Two equivalent admin-only ways:
- console: **Settings, Web, "Allowed internal addresses"** - one entry per line; the baseline is shown read-only below.
- or the tool: `system__set_egress_policy` ([reference](reference/tools/system/set_egress_policy)) replaces the WHOLE stored list, so read the current one (step 2) first, keep the entries still needed, and add the new one:

```json
{"tool": "system__set_egress_policy", "arguments": {"allow": ["100.64.0.0/10", "proxy.corp.internal"]}}
```

Expected: `{allow, baseline}` with the new list. The REST `PUT` applies in its own process at once; a `set_` tool call may run in another process, so every process picks the change up within 5 seconds (each process refreshes the setting every 5 seconds).

### 4. Retry the request
Repeat the refused call. Expected: the normal answer (for `http_request`, a JSON body with `status`, `headers` and `body`), not the refusal text.

## Verification
- `system__get_egress_policy` lists the entry in `allow`.
- the retried call answers normally.

## Refusal and failure
- `type=validation-error` naming the entry: the floor. A stored entry covering `169.254.0.0/16` (the IPv4-mapped `::ffff:169.254.0.0/112` form included) or `fe80::/10`, or the names `metadata.google.internal` / `metadata`, is refused, and a wider CIDR (`169.0.0.0/8` covering the range, `0.0.0.0/0`, `::/0`) is refused whole; nothing is stored. The floor is on the stored list only: the env baseline keeps its existing behaviour (it is the operator's own machine setting).
- still refused after the entry is in: the retry raced the 5 s refresh (a process that cannot read the row keeps its last installed list) - retry after a few seconds. Or the entry does not cover the resolved address: the guard tries every A/AAAA record and refuses if ANY of them resolves to a refused address, so a split-horizon name needs every address it can resolve to covered.
- `type=forbidden`: the caller is not an admin.

## Related
- [providers/web-search-and-fetch](providers/web-search-and-fetch): the egress allowlist setting, its two tools and the floor.
- [runbooks/conventions](runbooks/conventions): the runbook conventions.
