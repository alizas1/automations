# Docs Assistant

Docs Assistant turns a docs request into a pull request for a person to review. It decides what the docs need, drafts the change, checks it, and replies where the request came from. It never publishes on its own.

## Why

I built this as an example of my automation work. It's for technical writers who want to set up a documentation automation system without starting from scratch.

Copy it, point it at your docs, and change what doesn't fit. You'll walk through settings for the style guide, templates and process settings, with industry-standard defaults provided for each.

It works on your computer or in GitHub Actions, with Claude or another AI coding tool, and leaves every change for a person to review.

## How it works

```mermaid
flowchart LR
    A[A request arrives:<br>a GitHub issue,<br>or typed by hand] --> B[Read the request<br>and find every<br>page it affects]
    B --> C{What do the<br>docs need?}
    C -->|Nothing, or not<br>a docs issue| R[Reply with why]
    C -->|Update, add or<br>remove pages| D[Draft the change]
    D --> E[Run the checks,<br>fix what they find]
    E --> F[Open a pull request,<br>marked as a draft if<br>a check still fails]
    F --> G[Reply with the link]
```

For each request, Docs Assistant decides which of these apply. One request can need more than one:

- **Update pages.** It edits every page the request affects.
- **Write new pages.** It picks the kind of page (a tutorial, how-to guide, reference or explanation, among others) and starts from a matching template from [The Good Docs Project](https://www.thegooddocsproject.dev).
- **Remove pages.** It removes them, takes out links to them, and adds a redirect from the old address.
- **Not a docs issue.** When the product itself needs to change, it says so.
- **Nothing to change.** It says why, for example because the docs already cover it.

It writes down problems it notices outside the request as follow-up issues, so the change stays focused and nothing is lost.

## How to start it, and what you get back

Docs Assistant runs whenever it's triggered, either by a GitHub issue, a request typed in GitHub, or a request to your AI tool.

- **Open a GitHub issue** describing the docs change. Docs Assistant runs in GitHub Actions, opens a pull request, and replies on the issue with the link.
- **Start it by hand** from the repo's Actions tab, typing the request. The pull request is the reply.
- **Ask your AI tool** to run it on your computer, for an issue or a request you type. You see each step as it happens.

You can also [customize it](SETUP.md#7-other-ways-to-start-it) to start from Jira tickets, Slack requests, merged pull requests or a schedule, and to reply in Jira or Slack. (These need some extra setup and haven't been tested.)

In this repo, it only runs for the repo owner. Anyone else who opens an issue gets a reply pointing to the setup guide.

## What it checks

Every change goes through a list of checks before the pull request opens. Problems found that already existed in a page are listed in a note in the PR.

- **Style:** Checks that the change follows the style guide. By default: Google's developer documentation style guide, checked with [Vale](https://vale.sh).
- **Links:** Checks that links between pages work, links to the rest of the site load, and removed pages have a redirect. By default: Docs Assistant's own link check, [`tools/check_links.py`](tools/check_links.py).
- **Web addresses:** Checks that web addresses outside the site load. By default: [Doc Detective](https://doc-detective.com).
- **Reader walkthrough:** Reviews the change the way a first-time reader would, looking for places they'd get confused or stuck. By default: the [docs reader walkthrough skill](skills/docs-reader-walkthrough/SKILL.md).
- **Quality review:** Scores the change on accuracy, completeness, reader guidance, placement and following the repo's conventions. By default: the five points from [DoGBench](https://arxiv.org/html/2609.39909), a research benchmark for docs written by AI agents.

## See it working

The demo works on a copy of [PostHog's](https://posthog.com) product analytics docs. Every test run is in the [test log](tests/end-to-end/docs-assistant-test-log.md). Some examples:

- [Nothing to change](https://github.com/alizas1/automations/issues/4): the docs already answered the question.
- [Update a page](https://github.com/alizas1/automations/pull/9): a broken link fixed.
- [Write a new page](https://github.com/alizas1/automations/pull/10): a glossary, linked from the home page so readers can find it.
- [Remove a page](https://github.com/alizas1/automations/pull/11): with its link removed and a redirect added.
- [Not a docs issue](https://github.com/alizas1/automations/issues/8): a product request, with workarounds the docs already had.
- [A check that still fails](https://github.com/alizas1/automations/pull/14): a link to a page not published yet, opened as a pull request marked as a draft.
- [Started by an issue in GitHub Actions](https://github.com/alizas1/automations/pull/19) and [started by hand](https://github.com/alizas1/automations/pull/20).

## Try it yourself

Copy this repo, then ask your AI tool to follow the guided setup in [`workflows/docs_assistant_setup.md`](workflows/docs_assistant_setup.md). It asks one question at a time. To set it up by hand instead, see [SETUP.md](SETUP.md). You can try it on the demo docs, or set it up in the repo where your own docs are.

It's set up for Claude, and has only been tested with Claude. The steps are plain instructions and scripts, so another AI coding tool that can read files and run scripts can follow them too.

## Built with

- [Claude](https://claude.com), through Claude Code and Anthropic's Claude Code GitHub Action
- [The Good Docs Project](https://gitlab.com/tgdp/templates) templates, under the MIT No Attribution license, in [`templates/`](templates/)
- [Vale](https://vale.sh) and [Doc Detective](https://doc-detective.com)
- [DoGBench](https://dogbench.ai)'s scoring points
- [PostHog](https://github.com/PostHog/posthog.com)'s product analytics docs, under the MIT license, as the demo, in [`demo-docs/`](demo-docs/)

## License

[MIT](LICENSE)
