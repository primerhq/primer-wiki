---
title: "Cookbook"
summary: "End-to-end recipes in call_tool form, from running one session to running a task through prime."
order: 170
---

Recipes that chain several tools into a result, written as `call_tool` calls you can run in order. Each lists what it needs first and how to check it worked. For the idea behind the calls, read the feature pages each recipe links.

Recipes with no other entry point (the rest are linked from the feature pages they adapt):

- [Daily incident digest](cookbook/daily-incident-digest) - every weekday, an agent reads overnight incidents from a collection and posts a digest to a Slack channel.
- [Discover a capability](cookbook/discover-a-capability) - go from a vague task to the exact tool call: search the wiki, read a reference page and describe the tool.
- [Event-driven data pipeline](cookbook/event-driven-data-pipeline) - a scheduled trigger starts an agent that normalises a payload and ingests it into a collection.
- [Multi-agent research graph](cookbook/multi-agent-graph-research) - a researcher, fact-checker and writer graph with a loop back on failed sources, then run it.
- [Pull request reviewer on a schedule](cookbook/pr-reviewer-on-cron) - an hourly scheduled agent reviews new pull requests in a git workspace and comments back.
- [Run a graph and collect results](cookbook/run-a-graph-and-collect-results) - pick a graph, run it in a session and read its output.
- [Scheduled summariser](cookbook/scheduled-summariser) - run an agent every weekday morning to summarise yesterday's logs and post the result to Slack.
- [A workspace as a build environment](cookbook/workspace-as-build-env) - use a throwaway workspace as a reproducible build, run a build agent in it and collect logs and artifacts.
