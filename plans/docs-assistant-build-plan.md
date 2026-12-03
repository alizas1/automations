# Docs Assistant: build plan (DRAFT)

> Approved 2026-12-02. Being built.

Written **2026-12-02**.

This plan builds version 1 of the workflow in [`workflows/docs_assistant.md`](../workflows/docs_assistant.md). The work happens in seven parts. Each part ends with a pull request, and its wording is reviewed before it's merged.

## What version 1 includes

- It runs on your computer or in GitHub Actions.
- It starts from a GitHub issue or a manual run.
- It handles every outcome: nothing to change, update pages, write new pages, remove pages, and "not a docs issue".
- It checks each draft with the checks listed in the settings file, `docs_assistant.yml`. People who copy it can turn off the optional checks or swap in their own tools.
- A guided setup, `workflows/docs_assistant_setup.md`, that people go through with their AI tool.
- A README and a setup guide. The setup guide also explains how to start it on a schedule, or from merged pull requests, Jira tickets and Slack requests, in your own copy.

## Part 1. The demo docs and the source material

- Copy PostHog's product analytics docs (`contents/docs/product-analytics/`, 88 pages) into `demo-docs/`, with PostHog's copyright notice and MIT license.
- Copy The Good Docs Project's templates and style guide template into `templates/`, with their license (MIT No Attribution).
- Write the `docs-reader-walkthrough` skill in `skills/docs-reader-walkthrough/`, built on the `api-friction-walkthrough` skill in `alizas1/skills`. Once it's final, add a copy to `alizas1/skills` too.
- Write DoGBench's scoring points and the rule about kinds of pages (tutorial, how-to guide, reference, explanation) into the workflow's review step.
- Add the MIT license to this repo.

**Done when:** every file is in place, with its license.

## Part 2. The settings file and the scripts

- Install a current Python, Vale, and Node.js 26.12.1 or later for Doc Detective, each with the owner's go.
- Write `docs_assistant.yml`. By default, it lists the checks in step 6 of the workflow. Each check names the command it runs.
- Write the scripts in `tools/`: `check_requester.py`, `fetch_request.py`, `find_pages.py`, `open_followup_issue.py`, `check_links.py`, `run_vale.py`, `run_doc_detective.py`, `open_pr.py` and `reply_to_source.py`.
- Write one shared piece that every script uses to reach GitHub: the GitHub CLI if it's signed in, and a GitHub token in `.env` if not.
- Write tests for each script, using small sample files, so they run without touching GitHub.

**Done when:** each script runs on its own and its tests pass.

## Part 3. The first full runs on this computer

- Open a test issue for each outcome, five in all, and run Docs Assistant on each one by asking Claude Code.
- Check that each run decides correctly, drafts the change, runs the checks, opens a pull request (a draft pull request when a check still fails), and replies on the issue.
- Test the fallback for draft pull requests: if GitHub refuses a draft pull request, `open_pr.py` opens a normal one with "Draft:" at the start of the title. This hasn't been tested yet. In run 6, GitHub allowed a real draft pull request in this private repo, so the fallback never ran. It stays untested.
- Update the workflow file with anything learned, as this repo's instructions ask.

**Done when:** each of the five outcomes has worked once from start to finish.

## Part 4. GitHub Actions

- Write the GitHub Actions file. It starts a run when an issue is opened, or by hand with a box to type the request. It sets up the optional checks that are turned on, then runs Claude through Anthropic's Claude Code GitHub Action, following the workflow file.
- Add a separate small step that posts the reply when someone else opens an issue. The Claude GitHub Action skips issues from people without write access, so it can't post that reply itself.
- Test: open an issue and start a run by hand. Test the reply to someone else's issue with a sample issue.
- Test what the docs leave unclear: whether the Claude GitHub Action supports runs started by hand.

GitHub only runs a workflow for new issues, or shows the button to start a run by hand, when the workflow's file is on the main branch. So each change to the GitHub Actions file has to be merged before it can be tested.

**Done when:** an issue and a run started by hand each produce a pull request in GitHub Actions, and the reply step posts the reply for a sample issue.

## Part 5. The guided setup

- Write `workflows/docs_assistant_setup.md`. It asks:
  - which way the person will run Docs Assistant
  - which checks to use, and whether to install each optional one, use their own tool, or skip it

  Then it installs what they chose, finds and tries the command for any tool of their own, and saves the answers in `docs_assistant.yml`. For GitHub Actions, it writes the GitHub Actions file for their AI tool, and walks them through saving its key or token as a repository secret.
- When someone turns on the `doc_tests` check, the guided setup tells them that Doc Detective sends anonymous usage data to its makers, and lets them turn that off.
- Turn on GitHub's template setting for this repo, so copies can be made from it.
- Test: make a copy from the template, go through the guided setup, and run Docs Assistant in the copy.

**Done when:** a copy set up through the guided setup runs once, both ways.

## Part 6. The README and the setup guide

- The README explains what Docs Assistant does, how to start it and what it sends back. It includes the "Why" from the plan and a flow diagram.
- The setup guide covers copying it, both ways of running, the checks, turning off the check on who opened an issue, and the setup instructions for a schedule, merged pull requests, Jira tickets and Slack requests. These aren't tested, and the guide says so. For GitHub Actions, the setup guide says to turn on "Allow GitHub Actions to create and approve pull requests" in the repo's Actions settings.
- All wording is shown for approval before it's committed.

**Done when:** both are approved and merged.

## Part 7. Not in this plan

Making the repo public, the recorded run, and screenshots or a video. Each is a separate decision for later.

## What the owner provides

- **Part 2:** a go on each install on this Mac: a current Python, Vale, and Node.js 26.12.1 or later.
- **Part 4:**
  - Install the Claude GitHub App on this repo.
  - Save a key or token as a repository secret. The owner types the value into GitHub. It never goes in chat or a file.
  - Making a token from a paid Claude plan needs the `claude` command, which isn't installed on this Mac. The Claude Code extension in the editor doesn't add it.

## Decisions

- Demo docs: PostHog's product analytics docs, 88 pages, out of 2,587 files in PostHog's `contents/docs/`.
- The review uses a new skill, `docs-reader-walkthrough`, built on `api-friction-walkthrough`. That skill is written for API docs, and most product analytics pages aren't API docs. It goes in `skills/`, so it's easy to find with any AI tool.
- License: MIT.
- Python: a current version, installed on this Mac.
- Node.js: updated to 26.12.1 or later, the lowest 26 version Doc Detective's GitHub Action supports.
- The reply to someone else's issue is tested with a sample issue, not a second account.
- The setup instructions for a schedule, merged pull requests, Jira tickets and Slack requests aren't tested. The setup guide says so.

All decided 2026-12-02.
