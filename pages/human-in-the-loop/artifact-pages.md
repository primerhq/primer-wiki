---
title: "What an artifact page can do"
summary: "Write an artifact's page: what the browser allows it, how it asks the viewer, and how it runs tools, agents and graphs."
order: 6
related: [human-in-the-loop/artifacts, start-here/errors, approvals/policies]
---
## What it is
An [artifact](human-in-the-loop/artifacts) is plain HTML, CSS and JavaScript. It runs in a sealed frame: it cannot see primer, its cookies or other pages. Everything it wants from primer it asks for with the script `/a/_client/primer.js`, which gives it the object `primer`. Every call is made as the person who looks at the page, with that person's access and no more.

## Concepts
### What the frame allows
- **Its own files**, by relative address: `<img src="chart.png">`, `fetch("data.json")`. A script that imports another file has to be a module: `<script type="module" src="app.js">`.
- **Scripts and style sheets** from `cdnjs.cloudflare.com`, `cdn.jsdelivr.net`, `unpkg.com` and `esm.sh`. Everything else on other sites is blocked, unless an admin added the site.
- **No storage.** `localStorage` and cookies throw an error. Keep state in variables, or in a collection through `primer`.
- **Links** to other sites work: primer shows the address and asks first. `window.open` does the same and answers `null`.
- **Forms** are for the page's own script. Handle `submit` and call `event.preventDefault()`.

### Needs
`needs` is the list of what the page may ask for. The viewer sees it in plain words before the first call and says yes or no once. They are asked again when a new version needs more. They can take their yes back at any time.

| Item | Lets the page |
|---|---|
| `{"kind": "agent", "id": "sales-reporter"}` | run that agent |
| `{"kind": "graph", "id": "research"}` | run that graph |
| `{"kind": "tool", "id": "web__web_search"}` | call that tool; `workspace__read` and the other file tools work in the run's workspace |
| `{"kind": "collection", "id": "sales"}` | read and search that collection; with `"change": true` also change its documents |
| `{"kind": "api", "method": "GET", "path": "/v1/agents"}` | make that one API call; `/v1/agents/{id}` stands for every agent |
| `{"kind": "everything"}` | do whatever a page may do |

Name only what the page uses: a short list is one people agree to. An agent the page runs uses its own tools without items for them.

### The `primer` object
| Call | What it does |
|---|---|
| `await primer.viewer()` | who is looking, as `{name}`; the name is `null` when they are not signed in |
| `await primer.callTool(tool, args)` | calls a tool by its scoped id and answers `{output, is_error}`; `output` is text, often JSON |
| `await primer.runAgent(id, message)` | starts an agent and answers a run |
| `await primer.runGraph(id, input)` | the same for a graph |
| `await primer.fetch("/v1/...")` | `fetch` for the API; a 404 is an answer, as with `fetch` |
| `await primer.allow()` | asks the viewer again after a no; works only in a click |

A **run** has `done()`, which waits until it rests and answers `{status, text, problem}` with `done`, `stopped` or `failed`; `send(text)` to go on with it; `stop()`; `answer(value, questionId)`; and `on(event, listener)`. The events worth hearing are `text_delta` (`{delta}`, the text while it is written) and `question` (`{id, prompt}`, what the agent asks a person). The first words of the live text can be missing, so show `text` from `done()` at the end.

Runs work in the viewer's own workspace. Pass `{workspace: "artifact"}` as the last argument for the workspace the page was made in, when the work is about its files. The viewer needs `full` access to it, and everybody who may open that workspace can read the run.

### Approvals
When a tool needs approval, primer asks the viewer above the page, with the tool and its arguments. The page never gives the answer itself: it waits, and gets `rejected` after a no or a closed pop-up. When the policy names somebody else, it waits for them.

### Errors
Every call can fail with an error whose `code` says why:

| `code` | Meaning |
|---|---|
| `not-allowed` | the viewer said no, or no page may do this |
| `missing-item` | it is not in `needs`; `error.missing` says what to add |
| `rejected` | the viewer did not approve the call |
| `signed-out` | the viewer is not signed in |
| `gone` | what it asks for is not there or not the viewer's to use, or the page was changed or taken back |
| `unreachable` | primer does not answer right now |
| `failed` | primer did not take the call; `error.message` says why |

## A complete page
Save this as `index.html`, and create the artifact with `"needs": [{"kind": "agent", "id": "sales-reporter"}]`.

```html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<title>Weekly sales</title>
<h1>Weekly sales</h1>
<button id="write">Write the report</button>
<p id="status" role="status"></p>
<form id="reply" hidden>
  <label for="answer" id="question"></label>
  <input id="answer" required>
  <button>Answer</button>
</form>
<div id="report" style="white-space: pre-wrap"></div>

<script src="/a/_client/primer.js"></script>
<script>
const by = (id) => document.getElementById(id);

by("write").addEventListener("click", async () => {
  by("write").disabled = true;
  by("status").textContent = "Working";
  by("report").textContent = "";
  try {
    await primer.allow();
    const run = await primer.runAgent("sales-reporter", "Write the report for last week.");
    run.on("text_delta", ({ delta }) => { by("report").textContent += delta; });
    run.on("question", ({ id, prompt }) => {
      by("question").textContent = prompt;
      by("answer").value = "";
      by("reply").hidden = false;
      by("reply").onsubmit = (event) => {
        event.preventDefault();
        by("reply").hidden = true;
        run.answer(by("answer").value, id).catch((error) => {
          by("status").textContent = error.message;
        });
      };
    });
    const { status, text } = await run.done();
    by("status").textContent = status === "done" ? "Ready" : `The report ${status}.`;
    if (text) by("report").textContent = text;
  } catch (error) {
    by("status").textContent = error.message;
  } finally {
    by("reply").hidden = true;
    by("write").disabled = false;
  }
});
</script>
</html>
```

## Gotchas
- Start runs from a button, not while the page loads. Each one is work in the viewer's name, and without a click the page greets them with a question.
- Put answers of agents and tools into the page with `textContent`, not `innerHTML`: they can hold text from anywhere.
- A page works for people who may use its agents and tools themselves. Share those with them too, or the calls fail.
- A page can pass on what it was allowed to read, for example in a link the viewer agrees to open. Ask for no more than it needs.
- The frame keeps data in, and not every browser does so completely: some let a page look up names of other servers, and the sites it loads scripts from see which addresses it asks for. Where primer runs without HTTPS, a file of the page can also be opened in a tab of its own.
- Some things no page may do, whatever `needs` says: sharing, users and sign-in, approvals and their policies, changing or deleting an agent or a graph, changing how primer is set up, and making or changing artifacts. It may read the setup, start a trigger, and create agents and graphs.
- A tool that uses a secret by name is refused in what a page starts. Put the secret into the configuration of a toolset, and let the page use that.
- A run goes on when the page is closed. The next visit does not find it again: the person sees it among their sessions.
- `primer.viewer()` is for a greeting. Do not decide with it what to show: everything in the page's files reaches everybody who may open the page.
- Opened from the disk or anywhere else than its address in primer, a page has no `primer`. Test it with `preview_url`.

## Related
[Artifacts](human-in-the-loop/artifacts), [error types](start-here/errors), [approval policies](approvals/policies).
