---
title: Purpose-mapped index
summary: What I want to do, mapped to the page that says how; the runbook set, the admin configuration flows, and Primer's own roles.
order: 1
related: [start-here/reading-this-wiki, runbooks, not-agent-callable]
---
The map of "what I want to do" to the page that says how. This is the first stop for any goal before acting: find the row for the goal, read the page it names, and follow the exact scoped tool calls and approval gates that page documents. A row marked "pending" names the milestone that lands the page; until it lands, the flow is not documented here, and an agent says so instead of exploring the raw REST API or probing the database for the mechanism.

## Admin configuration flows
The platform is configured through Primer (an admin tells Primer to configure; Primer walks the documented flow and makes the scoped tool calls). The access model and its roles: [start-here/roles-and-approvals](start-here/roles-and-approvals).

| I want to... | read |
|---|---|
| configure an LLM provider (register, fetch its models, make a model profile) | [runbooks/configure-provider](runbooks/configure-provider) |
| change the semantic search engine (the vector store the semantic search uses) | [runbooks/change-search-engine](runbooks/change-search-engine) |
| allow the private address the agent web tools refused (the egress allowlist: the stored list beside the env baseline, the metadata floor) | [runbooks/web-fetch-refused-a-private-address](runbooks/web-fetch-refused-a-private-address) |
| enable the internal collections subsystem (the platform's own wiki store: embedding provider, config, bootstrap) | [runbooks/configure-internal-collections](runbooks/configure-internal-collections) |
| change the access policy on an entity (who an agent, graph, toolset, collection, profile or provider is shared with) | [runbooks/access-policy](runbooks/access-policy) |
| change the approval policy on a tool (the gate a tool ships with, live: required or policy, who approves) | [runbooks/approval-policy](runbooks/approval-policy) |
| add a new capability (a free open-source API or MCP server, or built python code) | [runbooks/harvest-knowledge](runbooks/harvest-knowledge#harvest-a-skill) (the missing-capability flow inside "Harvest a skill") |
| register an MCP server as a toolset and grant its tools | [runbooks/harvest-knowledge](runbooks/harvest-knowledge#harvest-a-skill) + [toolsets/mcp-toolsets](toolsets/mcp-toolsets) |
| write python code as a toolset and register it | [runbooks/harvest-knowledge](runbooks/harvest-knowledge#harvest-a-skill) + [toolsets/python-toolsets](toolsets/python-toolsets) |
| let the code of a python tool run agents, use collections and files, and call other tools | [toolsets/python-tools-that-use-primer](toolsets/python-tools-that-use-primer) |
| work with workspaces, sessions and agents (create, files, start a session, manage) | [workspaces/](workspaces) + [sessions/](sessions) + [agents/](agents) |
| create or manage a workspace (from a template; its files; starting a session; what deletion destroys) | [runbooks/manage-a-workspace](runbooks/manage-a-workspace) |
| create or edit an agent (profile, tool grants as scoped ids, prompt, caps; prove it runs) | [runbooks/create-an-agent](runbooks/create-an-agent) |
| create a graph and run it (validate, run in a session, read the output, clean up) | [runbooks/create-and-run-a-graph](runbooks/create-and-run-a-graph) |
| enable semantic search on a collection (provider use, background backfill, verify hits) | [runbooks/enable-collection-search](runbooks/enable-collection-search) |
| ingest a knowledge base into a collection and search its actual text | [runbooks/ingest-a-knowledge-base](runbooks/ingest-a-knowledge-base) |
| onboard a channel end to end (provider, room, approved source, inbound binding and replies) | [runbooks/onboard-a-channel](runbooks/onboard-a-channel) |
| wire a trigger and the subscription that says what a fire does | [runbooks/wire-a-trigger](runbooks/wire-a-trigger) |
| configure an object store (register, test, activate and verify bytes) | [runbooks/configure-object-store](runbooks/configure-object-store) |
| create or rotate a secret and share it (the write-only value, the ${secret:NAME} placeholder, the access levels) | [secrets](secrets) |
| coordinate multiple agents in one workspace (the coordinator and sub-agents file pattern, the other coordination surfaces) | [collaboration](collaboration): [the coordinator pattern](collaboration/coordinator-pattern) + [the other coordination surfaces](collaboration/other-patterns) |
| build a wiki-driven agent (the prompt that teaches the wiki loop, the smallest grant, the characterization probe) | [agents/wiki-driven-agent](agents/wiki-driven-agent) |
| understand what the access model allows (the roles, the grants, what "admin" means) | [start-here/roles-and-approvals](start-here/roles-and-approvals) |
| find what an entity does before configuring it | [this-install/](this-install) (the live map of this install) + `system__describe_tool` |
| what the approval system is (the policies, the gates, who decides, the card previews) | [approvals/](approvals) |
| what channels are and how they connect (providers, rooms, bindings, replies) | [channels/](channels) |
| a worked example to adapt (a recipe for a bot or an automation on this platform) | [cookbook/](cookbook) |
| what graphs are, and how to create and run one | [graphs/](graphs) + [graphs/what-a-graph-is](graphs/what-a-graph-is) |
| keep a result for the user and give them a link to it (a report, an image, an export) | [workspaces/stored-files](workspaces/stored-files) |
| make a web page, a dashboard or a small tool for people, with an address of its own | [human-in-the-loop/artifacts](human-in-the-loop/artifacts) + [what its page can do](human-in-the-loop/artifact-pages) |
| how to show the user something, or ask them a question mid-turn (the open file, asking a person) | [human-in-the-loop/](human-in-the-loop) + [human-in-the-loop/ask-user](human-in-the-loop/ask-user) |
| what collections are (the knowledge stores, their documents, searching them) | [knowledge/](knowledge) + [knowledge/collections](knowledge/collections) |
| what triggers are, and how to fire one now | [triggers/](triggers) + [triggers/fire-now](triggers/fire-now) |
| the utility tools a flow needs (sleeping and watching files, ids, hashes and math) | [utilities/](utilities) |
| how to search the web and fetch a page (or download one) | [web/](web) + [web/search-and-fetch](web/search-and-fetch) |
| drive a real browser for a page a fetch cannot reach (click, fill, log in, past a bot wall) | [runbooks/use-a-browser](runbooks/use-a-browser) |
| keep a todo list for a workspace or for your own steps (add, show, take, finish or drop an item) | [runbooks/maintain-todos](runbooks/maintain-todos) |

The pages under [providers/](providers) are concept pages (what each provider kind is); the rows above are the flows an agent walks. The generated pages under [reference/tools](reference/tools) carry the exact, validating call for every tool a page cites.

## The runbook set
One row per runbook as it lands (the authoring rule and the citation rule: [runbooks/conventions](runbooks/conventions)). Every runbook adds its row to this page in the same PR.

| goal | runbook |
|---|---|
| change the access policy on an entity | [runbooks/access-policy](runbooks/access-policy) |
| change the approval policy on a tool | [runbooks/approval-policy](runbooks/approval-policy) |
| configure a provider (LLM provider + model profile) | [runbooks/configure-provider](runbooks/configure-provider) |
| change the search engine (semantic search provider) | [runbooks/change-search-engine](runbooks/change-search-engine) |
| allow the egress target the web tools refused (the private address behind the corporate proxy) | [runbooks/web-fetch-refused-a-private-address](runbooks/web-fetch-refused-a-private-address) |
| moderate a request (plan it, create a separate workspace, launch the agents and sessions in it) | [runbooks/moderate-a-request](runbooks/moderate-a-request) |
| read the status of every visible workspace and session (which are running, which are parked and why) | [runbooks/workspace-status](runbooks/workspace-status) |
| manage a workspace (create from a template, files, sessions, deletion) | [runbooks/manage-a-workspace](runbooks/manage-a-workspace) |
| drive a real browser in a workspace (find or create it, install once, the loop, logins, a bot-wall fallback) | [runbooks/use-a-browser](runbooks/use-a-browser) |
| maintain `.todo` lists, the shared one of a workspace and one per session (the files and their line format, adding and taking items safely, tidying, reminders) | [runbooks/maintain-todos](runbooks/maintain-todos) |
| create or edit an agent and verify its answer | [runbooks/create-an-agent](runbooks/create-an-agent) |
| create and run a graph, collect its actual output | [runbooks/create-and-run-a-graph](runbooks/create-and-run-a-graph) |
| enable or disable collection search and prove retrieval | [runbooks/enable-collection-search](runbooks/enable-collection-search) |
| ingest text and a ZIP knowledge base, then verify stored bodies and hits | [runbooks/ingest-a-knowledge-base](runbooks/ingest-a-knowledge-base) |
| onboard a messaging room and prove the actual inbound message and answer | [runbooks/onboard-a-channel](runbooks/onboard-a-channel) |
| wire a trigger, prove the worker's answer and deliberately disable or remove it | [runbooks/wire-a-trigger](runbooks/wire-a-trigger) |
| configure an object store and verify old and new reads | [runbooks/configure-object-store](runbooks/configure-object-store) |
| diagnose and repair an unexpected platform error (the facts and the evidence, a root cause or a stop, the verified fix with its record, the restart and health, the remote step per the stored preference) | [runbooks/diagnose-and-repair](runbooks/diagnose-and-repair) |
| the authoring rule for a new runbook (structure, citation, index row) | [runbooks/conventions](runbooks/conventions) |
| write a new runbook (choose the kind, the block and the body, check the tools, red-team the draft, save it to the user's runbooks collection) | [runbooks/author-a-runbook](runbooks/author-a-runbook) |
| verify work adversarially (red-team any work product: the claim ledger, the separate verifier, the evidence bar, the round limit) | [runbooks/adversarial-verification](runbooks/adversarial-verification) |
| research a topic (frame it, search and read the sources, verify the claims, write the report with the unresolved flagged) | [runbooks/research-a-topic](runbooks/research-a-topic) |
| build or edit a platform object (an agent, graph, trigger or python toolset) in a fresh session | [runbooks/build-platform-objects](runbooks/build-platform-objects) |
| plan a large task as a numbered, executable plan, without executing it | [runbooks/plan-a-large-task](runbooks/plan-a-large-task) |
| find out what already exists on the platform for a topic (agents, graphs, tools, collections, guides) | [runbooks/find-what-exists](runbooks/find-what-exists) |
| run the right tool for one self-contained request | [runbooks/run-a-tool-for-a-request](runbooks/run-a-tool-for-a-request) |
| harvest what works from the person's past sessions, or find a skill and harvest one from a link (procedures, pitfalls and their fixes; the skills mapped to primer's documents, Python toolsets, MCP toolsets and secrets; the items with their evidence, kept lean, the digest) | [runbooks/harvest-knowledge](runbooks/harvest-knowledge) |
| have primer keep what it has learned about a person (preferences, limits, context; the private collection, kept lean, consulted before acting) | [runbooks/harvest-memories](runbooks/harvest-memories) |

## Primer's own roles
Primer (the seeded `primer` agent) carries these roles; the pages that document them:

| role | what it is | documented at |
|---|---|---|
| identity | Primer knows who is prompting this session (the session's initiator: person id and role) and what that role may do; it is carried in its context per run | [start-here/roles-and-approvals](start-here/roles-and-approvals) (the access model the identity states) |
| moderator | a normal user's request: Primer plans it (a session of itself seeded with runbooks/plan-a-large-task), creates a separate workspace, and launches the respective agents/sessions in it | [runbooks/moderate-a-request](runbooks/moderate-a-request) |
| bookkeeper | the workspace-level status view: which workspaces, which sessions, which are parked or running | [runbooks/workspace-status](runbooks/workspace-status) |

## Related
- [start-here/reading-this-wiki](start-here/reading-this-wiki): how to read this wiki and how to call tools.
- [runbooks/](runbooks): the runbook set.
- [not-agent-callable](not-agent-callable): the surfaces no agent tool reaches (REST-only, human-only) - a runbook names these as the human step, never as an exploration target.
