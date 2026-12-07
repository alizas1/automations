# Setting up Docs Assistant

There are two ways to set it up:

- **With the guided setup (recommended).** Open your copy of this repo in your AI tool and ask it to follow [`workflows/docs_assistant_setup.md`](workflows/docs_assistant_setup.md). It asks one question at a time, installs what you choose and saves your answers.
- **By hand,** with this guide.

Either way, you can try it out on the demo docs first, or set it up in the repo where your docs already are.

## What you need

For both ways of running it:

- A GitHub account
- Git
- An AI coding tool that can read files and run scripts, such as Claude Code, installed and signed in

To run it on your computer, you also need:

- Python 3.9 or later
- The GitHub CLI (`gh`) signed in to your GitHub account, or a GitHub token saved in `.env` as `GITHUB_TOKEN`
- Whatever the checks you keep need. Vale needs Vale installed. Doc Detective needs Node.js 24.22.1 or later, or 26.12.1 or later.

Docs Assistant's tools are written for Mac. On Windows, use WSL (Windows' built-in Linux), or run it in GitHub Actions.

To run it in GitHub Actions, you also need:

- Administrator access to the repo
- A paid Claude plan or an Anthropic API key

## 1. Get a copy

**To try it out,** create your own copy of this repo from the template on GitHub, and clone it. It comes with the demo docs, a copy of PostHog's product analytics docs.

Your copy also includes files about how Docs Assistant itself was built, which you can delete: the build plan in `plans/`, the test log in `tests/end-to-end/`, and `CLAUDE.md`.

**To use it on your own docs,** copy these into the repo where your docs are:

- `tools/`, `requirements.txt` and `docs_assistant.yml`
- `workflows/docs_assistant.md`
- `skills/docs-reader-walkthrough/`
- `templates/`, if you'll use The Good Docs Project's templates
- `.vale.ini` and `.vale/styles/config/`, if you'll use Vale
- `.doc-detective.json`, if you'll use Doc Detective
- `.github/workflows/docs-assistant.yml`, if you'll run it in GitHub Actions

Then add these to your `.gitignore`:

```
.venv/
.tmp/
.vale/styles/Google/
```

## 2. The settings file

`docs_assistant.yml` holds every setting. Each one has a note next to it in the file.

The defaults are the values a fresh copy of this repo starts with. Several are set for the demo docs, so change them for your own docs.

| Setting | What it does | Default |
|---|---|---|
| `docs_folder` | The folder that holds the docs pages. | `demo-docs` |
| `exclude_folders` | Folders inside the docs folder that aren't docs, such as templates or Docs Assistant's own folders when the docs are at the top of the repo. Docs Assistant doesn't search their pages or check their links. Folders whose names start with a dot, such as `.venv`, are always left out. | None |
| `docs_url_prefix` | Where the docs start in their web addresses. The link check uses it to match a link to the page it points to. | `/docs/` |
| `published_site_url` | The site the docs are published on. Links to other parts of the site are checked there. Leave it empty to skip them. | `https://posthog.com` |
| `templates_folder` | The folder of templates for new pages. | `templates`, The Good Docs Project's templates |
| `style_guide` | The style guide Docs Assistant writes to. A web address or a file. | `https://developers.google.com/style`, Google's developer documentation style guide |
| `redirects_file` | Where redirects for removed or moved pages go. See [Redirects](#redirects). | `demo-docs/redirects.yml` |
| `only_run_for_owner` | When on, a GitHub issue from anyone but the repo owner gets a reply pointing to this guide, and nothing runs. When off, it runs for anyone who opens an issue. | `true` |
| `close_issues_automatically` | When on, an issue closes when its pull request is merged, or right after the reply if no pull request was needed. When off, issues stay open until someone closes them. | `true` |
| `noticed_problems` | What to do with problems noticed outside the request, such as a typo or a link to a missing page on a page Docs Assistant read. `open_issues`: open a follow-up issue for each one and link it in the pull request or reply. `mention`: list them in the pull request or reply. `fix`: fix them in the same pull request. `ignore`: leave them. | `open_issues` |
| `checks` | The checks, each with `run: true` or `false`. See [The checks](#3-the-checks). | All five on |

To work out `docs_url_prefix` and `published_site_url`, take any published page. If `https://example.com/docs/guides/setup` is the file `guides/setup.md` in your docs folder, then `published_site_url` is `https://example.com` and `docs_url_prefix` is `/docs/`.

### Redirects

Docs Assistant writes redirects in the format of the file `redirects_file` names, worked out from its name:

| File | Read by |
|---|---|
| `vercel.json` | Vercel |
| `_redirects` | Netlify |
| `docs.json` | Mintlify |
| any other name, such as `redirects.yml` | only Docs Assistant |

If `redirects_file` names a file other than `vercel.json`, `_redirects` or `docs.json`, such as `redirects.yml`, Docs Assistant writes its own plain list there, like [`demo-docs/redirects.yml`](demo-docs/redirects.yml). Your site doesn't read that file, so add each redirect where your site reads redirects too.

## 3. The checks

Each check in `docs_assistant.yml` runs on every change while `run` is `true`. By default, all five are on, and use these tools. You can turn any of them off, or swap in your own tool.

| Check | What it does | Default tool | Needs installing |
|---|---|---|
| `style` | Checks that the change follows the style guide | Vale, with Google's developer documentation style rules | Vale |
| `links` | Checks links between pages, links to the rest of the site, and redirects for removed pages | `tools/check_links.py` | Nothing |
| `doc_tests` | Checks that web addresses outside the site load | Doc Detective | Doc Detective |
| `reader_walkthrough` | Reads the change as a first-time reader | The [docs reader walkthrough skill](skills/docs-reader-walkthrough/SKILL.md) | Nothing |
| `quality_review` | Scores the change on accuracy, completeness, reader guidance, placement and following the repo's conventions | The five points from [DoGBench](https://arxiv.org/html/2609.39909) | Nothing |

**To install Vale** on a Mac: `brew install vale`, then `vale sync` in the repo.

**To install Doc Detective:** `npm install -g doc-detective`, then `doc-detective install all --yes` for the browsers it uses. Docs Assistant's runs don't let it update itself, so it stays on the version you installed. To update it, run `npm install -g doc-detective`, then run the checks on one page to confirm it still checks only web addresses.

Doc Detective sends anonymous usage data to its makers on each run. To turn that off, set `"send": false` under `"telemetry"` in `.doc-detective.json`.

Doc Detective can also follow the steps in your docs for real, such as signing in and clicking through a task in your app, if you give it your app's address and a test account. That isn't set up or tested here. To set it up, see [Doc Detective's docs](https://docs.doc-detective.com) and change `.doc-detective.json`.

**To turn a check off,** set its `run` to `false`.

**To use your own tool instead,** change the check's `command`. Use `{files}` for the changed pages, separated by spaces, or `{files_with_commas}` if your tool wants them separated by commas. Problems already in a page are only told apart from new ones if your tool reports each problem as `path:line:`. Otherwise, every problem it finds counts against the change.

## 4. Running it on your computer

1. Create the repo's own Python folder:
   ```
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   ```
2. Check that it can reach GitHub with `gh auth status`. If the GitHub CLI isn't signed in, run `gh auth login`, or save a GitHub token in `.env` as `GITHUB_TOKEN`.
3. Try the checks on one page:
   ```
   .venv/bin/python tools/run_checks.py PATH-TO-A-PAGE
   ```
4. Ask your AI tool to run Docs Assistant, for example: "Run Docs Assistant on issue 12," or "Run Docs Assistant: the setup page is missing the step for adding an API key."

## 5. Running it in GitHub Actions

1. **Install the Claude GitHub App** at https://github.com/apps/claude and give it access to your repo. If it's already installed on other repos, add this one to the ones already selected.
2. **Save a token or key as a repository secret.** Do this in your own Terminal, not in a chat with your AI tool.
   - With a paid Claude plan: run `claude setup-token`, sign in, and copy the token it prints. Then run this on its own and paste the token when asked:
     ```
     gh secret set CLAUDE_CODE_OAUTH_TOKEN --repo OWNER/REPO
     ```
   - With an Anthropic API key: run `gh secret set ANTHROPIC_API_KEY --repo OWNER/REPO`. Then, in `.github/workflows/docs-assistant.yml`, change the `claude_code_oauth_token` line to `anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}`.

   `gh secret list --repo OWNER/REPO` shows whether it was saved.
3. **Let GitHub Actions open pull requests:** in the repo's **Settings → Actions → General**, turn on **Allow GitHub Actions to create and approve pull requests**.
4. **Push the GitHub Actions file.** If GitHub refuses the push with a message about the `workflow` scope, run `gh auth refresh -h github.com -s workflow` and approve it in your browser.

GitHub only starts runs from a workflow file that's on the repo's main branch. After that, opening an issue starts a run, and so does **Run workflow** on the Actions tab.

## 6. Letting others run it

In this repo, Docs Assistant only runs for the repo owner, so other people can't run up costs on the owner's key. To let anyone who can open an issue run it, set `only_run_for_owner: false`. In GitHub Actions, the Claude Code GitHub Action also skips issues from people without write access to the repo, unless you change its `allowed_non_write_users` setting.

## 7. Other ways to start it

These haven't been tested. Each one ends the same way as an issue or a manual run: Docs Assistant follows `workflows/docs_assistant.md` with the request as text.

- **On a schedule.** In GitHub Actions, add a `schedule` trigger to `.github/workflows/docs-assistant.yml`, and have it pass a fixed request, such as "Check the docs for broken links and outdated pages." On your computer, use your computer's scheduler to run your AI tool with the same request.
- **From merged pull requests.** In the repo that holds your product code, add a GitHub Actions workflow that runs when a pull request is merged and starts Docs Assistant's workflow with a request describing the change, including the pull request's link.
- **From Jira tickets.** Use a Jira automation rule to send the ticket to GitHub's `repository_dispatch` API, and add a `repository_dispatch` trigger to Docs Assistant's workflow. To reply on the ticket, Docs Assistant needs a Jira API token saved as a secret.
- **From Slack requests.** Slack expects an answer within 3 seconds, which GitHub Actions can't give, so this needs a small always-running service that receives the Slack message and passes it to GitHub. To reply in the thread, it needs a Slack app.

## When something goes wrong

- **A run drafts the change but doesn't open a pull request,** and says "GitHub Actions is not permitted to create or approve pull requests". Turn on the setting in step 3 of [Running it in GitHub Actions](#5-running-it-in-github-actions), then run it again.
- **Doc Detective fails on pages with steps like "Click Save".** This happens when its settings in `.doc-detective.json` stop limiting it to checking web addresses, usually after Doc Detective is updated. It then tries to follow those steps in a browser, with no app open and no account signed in, so they fail. Go back to the version that worked, or update the settings for the new version.
- **Every change fails the style check** on problems that were already there. Your tool doesn't report problems as `path:line:`, so old problems can't be told apart from new ones. See [The checks](#3-the-checks).
- **A run in GitHub Actions fails with a Claude sign-in error.** The token may have expired. Make a new one and save it the same way.
