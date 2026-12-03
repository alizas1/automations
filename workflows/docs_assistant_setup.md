# Docs Assistant: guided setup

## Objective

Set up Docs Assistant with the person, one question at a time: either in a copy of this repo, to try it out, or in the repo where their docs already are. At the end, `docs_assistant.yml` holds their answers, everything they chose is installed, and one check has run.

## How to run this setup

- Ask one question at a time. Say what each choice does before asking, in plain words.
- When something is the person's choice, offer the options and wait. Don't choose for them.
- Never ask for a key, token or password in the chat. When one is needed, tell them the command to run or the page to open, and have them type or paste the value there themselves.
- Skip any step that doesn't apply to how they'll run it (step 2).
- Keep a list of their answers as you go. Answers are saved to `docs_assistant.yml` only at step 9. Some choices take effect as they're made, such as installing a tool, downloading Vale's rules, turning off Doc Detective's usage data and creating the repo's Python folder. Say so before doing each one.

## Steps

### 1. Trying it out, or using it on their docs

Ask which they want:
- **Trying it out.** They work in their own copy of this repo, made from the template. They can keep the demo docs or bring in a few pages of their own. Their copy also includes files about how Docs Assistant itself was built: the build plan in `plans/`, the test log in `tests/end-to-end/`, and `CLAUDE.md`, the instructions for AI tools working in this repo. Ask whether to remove them from their copy.
- **Using it on their docs.** Set it up in the repo where their docs already are. Copy these into that repo, asking before replacing any file that already exists there:
  - `tools/`, `requirements.txt` and `docs_assistant.yml`
  - `workflows/docs_assistant.md`
  - `skills/docs-reader-walkthrough/`

  Some files depend on later answers. Copy each one when it's chosen:
  - `templates/`, if they keep The Good Docs Project's templates (step 4)
  - `.vale.ini` and `.vale/styles/config/`, if they use Vale (step 5)
  - `.doc-detective.json`, if they use Doc Detective (step 5)
  - `.github/workflows/docs-assistant.yml`, if they run it in GitHub Actions (step 2)

  Add `.venv/`, `.tmp/` and `.vale/styles/Google/` to their `.gitignore`. From here on, work in their repo.

### 2. Which way they'll run it

Ask whether they'll run Docs Assistant:
- **on their computer:** they ask their AI tool to run it, and see each step as it happens
- **in GitHub Actions:** it starts by itself when an issue is opened, or by hand from the Actions tab
- **both**

On a computer, Docs Assistant's tools are written for Mac. On Windows, suggest WSL (Windows' built-in Linux) or GitHub Actions.

### 3. Their docs

Ask, one at a time:
1. **Where the docs are.** The folder that holds the docs pages (`docs_folder`). If they're trying it out with their own pages, help them copy those in, then ask whether to remove the demo docs in `demo-docs/`.
2. **One published page.** Ask for the web address of any published docs page, and which file it is. For example, `https://example.com/docs/guides/setup` is the file `guides/setup.md` in the docs folder. If they're keeping the demo docs, show the example from them instead: `demo-docs/product-analytics/stickiness.mdx` is published at `https://posthog.com/docs/product-analytics/stickiness`. Ask them to confirm the settings that come from it. From that, work out:
   - `published_site_url`: the site, here `https://example.com`. Links to other parts of the site are checked there.
   - `docs_url_prefix`: where the docs start on that site, here `/docs/`. The link check uses it to match links to pages.

   Show both and ask them to confirm. If the docs aren't published yet, leave `published_site_url` empty and ask what `docs_url_prefix` will be.
3. **Where their site keeps redirects.** When a page is removed or moved, Docs Assistant adds a redirect from its old address. Ask which file their site reads redirects from, and set `redirects_file` to it. Docs Assistant writes to these in their own format: Vercel's `vercel.json`, Netlify's `_redirects` and Mintlify's `docs.json`. For any other file, or if they don't have one, use Docs Assistant's plain list instead: a `redirects.yml` file like `demo-docs/redirects.yml`. Tell them their site doesn't read that file, so each redirect also needs adding where the site reads them.

### 4. How it writes

1. **Templates for new pages** (`templates_folder`). Whether to keep The Good Docs Project's templates in `templates/`, or point to their own.
2. **Style guide** (`style_guide`). By default, Google's developer documentation style guide, which Vale's style check also uses. Ask whether to keep it or use their own. If they want their own, ask whether they already have one or will write it from scratch. If they have one, point `style_guide` to it. If they're writing from scratch, The Good Docs Project's style guide template in `templates/style-guide/` is a starting point.

### 5. The checks

Go through the checks in `docs_assistant.yml` one at a time.

**Style (`style`, Vale) and web addresses (`doc_tests`, Doc Detective).** For each, ask whether to:
- **use it.** On their computer, install it:
  - Vale: `brew install vale`, then `vale sync`
  - Doc Detective: needs Node.js 24.22.1 or later, or 26.12.1 or later. Install with `npm install -g doc-detective`, then `doc-detective install all --yes` for the browsers it uses.

    Docs Assistant's runs don't let Doc Detective update itself, so it stays on the installed version. To update it, run `npm install -g doc-detective`, then run the checks on one page to confirm Doc Detective still checks only web addresses.

  In GitHub Actions, there's nothing to install. The GitHub Actions file sets both up on each run.
- **use their own tool instead.** Ask which tool. Find the command that runs it on a list of files. Try it once on one page. Set the check's `command`, using `{files}` for the pages (separated by spaces), or `{files_with_commas}` if the tool wants them separated by commas. If the tool doesn't report each problem as `path:line:`, warn them: problems already in a page can't be told apart from new ones, so they'll count against every change. For GitHub Actions, add a step to `.github/workflows/docs-assistant.yml` that installs the tool, before the step that runs Claude.
- **skip it.** Set `run: false`.

For Doc Detective, also explain: each time it runs, it sends anonymous information about the run, such as which version ran and how long it took, to the people who make it. Ask whether to keep that on. To turn it off, set `"send": false` under `"telemetry"` in `.doc-detective.json`.

**Links (`links`), reader walkthrough (`reader_walkthrough`) and quality review (`quality_review`).** These need nothing installed. Ask whether to keep each one. To turn one off, set `run: false`.

The quality review scores each change on the five points DoGBench uses: accuracy, completeness, reader guidance, placement and following the repo's conventions. DoGBench is a research benchmark that tests whether AI agents can write docs changes that experienced technical writers would accept ([paper](https://arxiv.org/html/2609.39909)).

### 6. How it behaves

Ask, one at a time:
1. **Only run for the repo owner** (`only_run_for_owner`). When it's on, a GitHub issue from anyone else gets a reply pointing them to the setup guide, and nothing runs. This keeps strangers from running up costs on their key.
2. **Close issues by itself** (`close_issues_automatically`). When it's on, an issue closes when its pull request is merged, or right after the reply if no pull request was needed.
3. **Problems it notices outside the request** (`noticed_problems`), such as a typo on a page it read. `open_issues`: open a follow-up issue for each one. `mention`: list them in the pull request or reply. `fix`: fix them in the same pull request. `ignore`: leave them.

### 7. Setting up their computer

Only if they'll run it on their computer.

1. Create the repo's own Python folder and install its add-on:
   ```
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   ```
   It needs Python 3.9 or later. If `python3` is older, use a newer Python's command, such as `python3.14`.
2. Check that the tools can reach GitHub. Run `gh auth status`. If the GitHub CLI isn't installed or signed in, offer two choices: sign in with `gh auth login`, or create a GitHub token and save it in `.env` as `GITHUB_TOKEN`. They type the token into `.env` themselves.

### 8. Setting up GitHub Actions

Only if they'll run it in GitHub Actions. If they'd rather set it up later, list what's left (installing the Claude GitHub App, saving a token or key, and letting GitHub Actions open pull requests), then go on to step 9.

1. **Their AI tool.** Ask which AI tool they use. For Claude, `.github/workflows/docs-assistant.yml` is ready. For another tool that has its own GitHub Action, write a version of that file for their tool, following its docs, and tell them it has only been tested with Claude.
2. **The Claude GitHub App.** Walk them through installing it at https://github.com/apps/claude, giving it access to their repo. If the app is already installed on other repos, they add this repo to the ones already selected, so the others keep it.
3. **A token or key.** Ask which they'll use:
   - **A token from a paid Claude plan.** In their own Terminal, they run `claude setup-token`, sign in, and copy the token it prints.
   - **An Anthropic API key,** from the Anthropic Console.

   Then, in their own Terminal, they run one of these on its own, and paste the value when asked:
   ```
   gh secret set CLAUDE_CODE_OAUTH_TOKEN --repo OWNER/REPO
   gh secret set ANTHROPIC_API_KEY --repo OWNER/REPO
   ```
   Use their repo's owner and name. If they use an API key, change `claude_code_oauth_token` in `.github/workflows/docs-assistant.yml` to `anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}`. Check it worked with `gh secret list --repo OWNER/REPO`.
4. **Let GitHub Actions open pull requests.** In their repo on GitHub: **Settings → Actions → General → Allow GitHub Actions to create and approve pull requests**. Without it, runs draft the change but can't open the pull request.
5. **Permission to change GitHub Actions files.** If they'll push changes to `.github/workflows/` with the GitHub CLI, its sign-in needs the `workflow` permission. Check with `gh auth status`. If it's missing, they run `gh auth refresh -h github.com -s workflow` and approve it in their browser.

### 9. Save their answers

Write their answers to `docs_assistant.yml`, keeping the comments that explain each setting. Show them the file and ask them to confirm it.

### 10. A first test

1. On their computer, run the checks on one page:
   ```
   .venv/bin/python tools/run_checks.py PATH-TO-A-PAGE
   ```
   Explain the result. Problems listed as already there aren't counted against a change.
2. Suggest a first request, such as fixing a typo they know about, and how to start it: by asking their AI tool, by opening an issue, or from the Actions tab.

### 11. Other ways to start it

Tell them the setup guide explains how to start Docs Assistant on a schedule, or from merged pull requests, Jira tickets and Slack requests, and that those instructions haven't been tested.

## Edge cases

- **They don't know an answer,** such as the start of their docs' web addresses. Explain how to find it, for example by opening a published page and looking at its address. Leave the default until they know.
- **An install fails.** Show the error, suggest a fix, and offer to skip that check for now with `run: false`.
- **They paste a key or token into the chat.** Tell them not to, and that they should make a new one, since the one in the chat is no longer secret.
