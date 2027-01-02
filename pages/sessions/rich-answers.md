---
title: "Rich answers"
summary: "Put diagrams, charts, cards, tables, animations and suggested replies in an answer: every part the console draws, with one example each."
order: 8
related: [human-in-the-loop/artifacts, sessions/messaging-other-sessions]
---
## What it is
The console draws an agent's answer as markdown. An answer can also hold **parts**: tags written like JSX, such as a chart or a figure on a card. No tool is needed. Write the tag in the answer, between the other text.

A simple answer is plain text. Otherwise say the answer first and then show it:

| What you explain | Show it with |
| --- | --- |
| parts that work together, a flow, states | a [diagram](sessions/rich-answers#diagrams) |
| figures, a trend, a share | a chart, or `Stat` for one figure |
| rows to compare, options | a table, or a `Card` for each |
| what moves, or a what-if | a [live block](sessions/rich-answers#live-blocks) |

## Concepts
- **Where parts are drawn:** in the answers of a session, in the console. A workspace's `.mdx` file draws them too ([below](sessions/rich-answers#mdx-and-html-files)). In any other file, a document or a person's message a tag stays text.
- **Outside the console** (Slack, Telegram, Discord, a webhook's reply) a part arrives as plain text with the same content.
- **Nothing in a tag runs** (a live block, below, is the one thing that does). A value is text, a number, `true`, `false`, or a list or object of those. An expression such as `{total / 2}` or `{rows.map(...)}` is shown as it was written. Work the value out first.
- **Text goes in quotes, everything else in braces:** `label="Passed"`, `value={12}`, `data={[...]}`.
- **Markdown works between the tags**, and so do other parts, except in `Stat` and `Reply`: their text is shown as it is.
- **A tag in a code block stays code.**

### Diagrams
A code fence marked `mermaid` is drawn as a diagram, in an answer and in any document:

```mermaid
flowchart LR
  ask[A person asks] --> read{Is it simple?}
  read -->|yes| words[A sentence]
  read -->|no| show[Words and a diagram]
```

`sequenceDiagram`, `stateDiagram-v2`, `erDiagram`, `gantt`, `timeline` and `mindmap` work too. A label with brackets goes in quotes: `a["Retry (3 times)"]`. Leave colours out: the theme sets them. Above ten boxes, make two. In an answer, one with a mistake stays code, with the reason.

### Figures
```jsx
<Stat label="Tests passed" value="412 of 415" tone="warn" />
<Progress label="Files moved" value={18} max={24} />
```
`Stat`, `Callout` and `Badge` take a `tone`: `good`, `info`, `warn` or `danger`. Leave it out for no colour. `max` is 100 when it is left out.

Put several side by side with `Columns`:

```jsx
<Columns>
<Stat label="Open" value="12" />
<Stat label="Closed this week" value="31" tone="good" />
</Columns>
```

### Chart
```jsx
<Chart type="line" title="Runs per day" x="day" data={[
  {"day": "Mon", "ok": 12, "failed": 1},
  {"day": "Tue", "ok": 15, "failed": 0}
]} />
```
`type` is `bar`, `line` or `pie`. `x` names the field for the labels, and every other field with numbers is a series. To draw only some of them, name them: `y={["ok"]}`. A pie takes one series. A chart draws up to six series. The person can switch it to a table.

### Table
```jsx
<Table title="Slowest pages" data={[
  {"page": "/home", "seconds": 1.9},
  {"page": "/search", "seconds": 4.2}
]} />
```
A press on a column's name sorts by it. For a few rows nobody will sort, a markdown table is enough. A number is shown as written: nothing is grouped or rounded.

### Notes and structure
```jsx
<Callout title="Not saved yet" tone="warn">
The new address works only after a restart.
</Callout>

<Card title="Option A">
Keep one database. **Cheaper**, and slower at night.
</Card>

<Details title="The full log">
Text the person opens when they want it.
</Details>
```

```jsx
<Steps>
<Step title="Copy the database">Takes about a minute.</Step>
<Step title="Start the new version">It upgrades the copy.</Step>
</Steps>

<Tabs>
<Tab title="Mac">`brew install jq`</Tab>
<Tab title="Linux">`apt install jq`</Tab>
</Tabs>
```

A badge stands in a line of text: `The build is <Badge tone="good">green</Badge>.`

### Suggested replies
```jsx
<Reply>Merge it</Reply> <Reply>Show me the changes first</Reply>
```
Each one is a button (a child's is plain text in Multiplexed Chat). A press puts its text in the person's message box, below what is already there, and never sends it: they can change it first. Write it as the person would say it. The text on the button is exactly what goes in the box.

### A Connect button
```jsx
<Connect toolset="internal-kb" />
```
For an MCP toolset the person must sign in to. It shows whether they are connected, and a button that opens the sign-in in their browser. It works in an answer only, not in a live block or an `.mdx` file. See [Sign in to an upstream MCP toolset](toolsets/sign-in).

### Live blocks
A code fence marked `jsx live` holds one React component. The console runs it in a sealed frame and shows the result where the fence stands, with a button to read the code. Use it for what the person wants to try, and for a picture of your own, still or moving.

```jsx live
function App() {
  const [hours, setHours] = useState(8);
  return (
    <Card title="Cost of a run">
      <label>Hours <input type="number" value={hours} onChange={(e) => setHours(Number(e.target.value))} /></label>
      <Stat label="Total" value={"$" + (hours * 1.2).toFixed(2)} />
    </Card>
  );
}
```

A picture is plain SVG, and a timer moves it:

```jsx live
function App() {
  const names = ["Browser", "Primer", "Database"];
  const [at, setAt] = useState(0);
  useEffect(() => {
    const timer = setInterval(() => setAt((n) => (n + 1) % 3), 1000);
    return () => clearInterval(timer);
  }, []);
  return (
    <svg viewBox="0 0 480 90" role="img" aria-label="A request on its way to the database">
      {names.map((name, i) => (
        <g key={name}>
          <rect x={10 + i * 180} y="10" width="100" height="40" fill="var(--bg-2)" stroke={i === at ? "var(--accent)" : "var(--border-control)"} />
          <text x={60 + i * 180} y="35" textAnchor="middle" fontSize="13" fill="var(--text)">{name}</text>
        </g>
      ))}
      <circle cx={60 + at * 180} cy="70" r="6" fill="var(--accent)" style={{ transition: "cx .6s" }} />
    </svg>
  );
}
```

- **What it can be:** `export default` a component, a function called `App`, or one element. React's hooks and the parts on this page are there without an import, and `import` works for `react` only. Here the parts hold JSX, not markdown, and `Reply` is only its words.
- **It is sealed:** it cannot fetch or act in primer, has no cookies or storage, and loads no picture or font by address. Put the data in the code. It is not a place for secrets.
- **Style** with `style={{...}}` and the theme's colours, such as `var(--text)` and `var(--accent)`; do not count on class names. Plain buttons and inputs already look right.
- **Limits:** it starts once the answer is complete, in answers only. Scrolled far away it starts over. Over 50,000 characters it stays code. One that never finishes, or freezes the tab, waits for a Run next time.
- **Elsewhere** a file that is not `.mdx` shows its code. A channel or webhook only says there is a live picture.

### MDX and HTML files
A workspace file whose name ends in `.mdx` opens drawn in the console: markdown with the parts on this page and components of its own. Write one for a report the person keeps.

```jsx
export const passed = 412;

# Test run

<Stat label="Passed" value={passed} tone="good" />
```

- **The whole file is one program**, sealed like a live block. So here expressions run, a `mermaid` fence is drawn, a plain `{` or `<` in the text is written `\{` or `\<`, and the limits of a live block hold: `import` works for `react` only, and nothing is loaded by address. Front matter is left out.
- **A mistake** stops the whole drawing. One in the writing, an import, a diagram or a live block is shown with its line; one found while it runs without. Put long data in `export const`, not inside a tag: a file that takes over 15 seconds to read is not drawn.
- **An `.html` or `.htm` file** opens as code with a Preview button. The preview is sealed too: its own styles and scripts work, and nothing it names by address or in another file is loaded.

## Gotchas
- **State the result in text too.** The person may read it in a channel, or copy it.
- **Use real figures only.** A chart of guessed numbers looks as sure as a measured one.
- **Close every tag**, or end it with `/>`. A tag that is never closed is shown as text.
- **Start a part on its own line.** Only `Badge` and `Reply` can stand inside a sentence.
- **Only the names on this page work.** Any other tag, HTML included, is shown as text.
- **A suggested reply is not a question.** The turn ends as usual. When the work needs an answer before it can go on, use [`ask_user`](human-in-the-loop/ask-user).
- **To keep or share a result**, or for buttons that do something, make an [artifact](human-in-the-loop/artifacts).

## Related
- [Artifacts](human-in-the-loop/artifacts)
- [Messaging other sessions](sessions/messaging-other-sessions)
