---
title: "Rich answers"
summary: "Put cards, charts, tables and suggested replies in an answer: every part the console draws, with one example each."
order: 8
related: [human-in-the-loop/artifacts, sessions/messaging-other-sessions]
---
## What it is
The console draws an agent's answer as markdown. An answer can also hold **parts**: tags written like JSX, such as a chart or a figure on a card. No tool is needed. Write the tag in the answer, between the other text.

Plain text is the normal answer. Use a part when it says more than a sentence would: a figure to remember, a trend, rows to compare, a next step to offer.

## Concepts
- **Where parts are drawn:** in the answers of a session, in the console. A workspace's `.mdx` file draws them too ([below](sessions/rich-answers#mdx-and-html-files)). In any other file, a document or a person's message a tag stays text.
- **Outside the console** (Slack, Telegram, Discord, a webhook's reply) a part arrives as plain text with the same content.
- **Nothing in a tag runs** (a live block, below, is the one thing that does). A value is text, a number, `true`, `false`, or a list or object of those. An expression such as `{total / 2}` or `{rows.map(...)}` is shown as it was written. Work the value out first.
- **Text goes in quotes, everything else in braces:** `label="Passed"`, `value={12}`, `data={[...]}`.
- **Markdown works between the tags**, and so do other parts, except in `Stat` and `Reply`: their text is shown as it is.
- **A tag in a code block stays code.**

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
For an MCP toolset the person must sign in to. It shows whether they are connected, and a button that opens the sign-in in their own browser. Nothing starts until they press it. It works in an answer only, not in a live block or an `.mdx` file. See [Sign in to an upstream MCP toolset](toolsets/sign-in).

### Live blocks
A code fence marked `jsx live` holds one React component. The console runs it in a sealed frame and shows the result where the fence stands, with a button to read the code. Use it for what the person wants to try: a calculator, a converter, a what-if.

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

- **What it can be:** `export default` a component, a function called `App`, or one element. React's hooks and the parts on this page are there without an import, and `import` works for `react` only. Here the parts hold JSX, not markdown, and `Reply` is only its words.
- **It is sealed:** it cannot fetch or act in primer, has no cookies or storage, and loads no picture or font by address. Put the data in the code. It is not a place for secrets.
- **Style** with `style={{...}}` and the theme's colours, such as `var(--text)` and `var(--accent)`; do not count on class names. Plain buttons and inputs already look right.
- **Limits:** it starts once the answer is complete, in answers only. Scrolled far away it starts over. Over 50,000 characters it stays code. One that never finishes, or freezes the tab, waits for a Run next time.
- **Elsewhere** (Slack, a webhook, a file that is not `.mdx`) it is a code block.

### MDX and HTML files
A workspace file whose name ends in `.mdx` opens drawn in the console: markdown with the parts on this page and components of its own. Write one for a report the person keeps.

```jsx
export const passed = 412;

# Test run

<Stat label="Passed" value={passed} tone="good" />
```

- **The whole file is one program**, sealed like a live block. So here expressions run, a plain `{` or `<` in the text is written `\{` or `\<`, and the limits of a live block hold: `import` works for `react` only, and nothing is loaded by address. Front matter is left out.
- **A mistake** stops the whole drawing. One in how the file is written, a wrong import or a broken live block is shown with its line; one found while it runs without. Put long data in `export const`, not inside a tag: a file that takes over 15 seconds to read is not drawn.
- **An `.html` or `.htm` file** opens as code with a Preview button. The preview is sealed too: its own styles and scripts work, and nothing it names by address or in another file is loaded.

## Gotchas
- **State the result in text too.** The person may read the answer in a channel, or copy it.
- **Use real figures only.** A chart of guessed numbers looks as sure as a measured one.
- **Close every tag**, or end it with `/>`. A tag that is never closed is shown as text.
- **Start a part on its own line.** Only `Badge` and `Reply` can stand inside a sentence.
- **Only the names on this page work.** Any other tag, HTML included, is shown as text.
- **A suggested reply is not a question.** The turn ends as usual. When the work needs an answer before it can go on, use [`ask_user`](human-in-the-loop/ask-user).
- **To keep or share a result**, or for a page with buttons that do something, make an [artifact](human-in-the-loop/artifacts).

## Related
- [Artifacts](human-in-the-loop/artifacts)
- [Messaging other sessions](sessions/messaging-other-sessions)
