# Docs Assistant: end-to-end test log

Each run starts from a real GitHub issue in this repo and goes through every step of the workflow to a real reply, and a pull request when one is needed. The five test issues cover the five outcomes Docs Assistant can decide on. Each issue ends with "This is a test request for Docs Assistant."

Runs 1 to 6 are on a computer: Claude Code follows `workflows/docs_assistant.md`. Runs 7 and 8 are in GitHub Actions.

## Run 1: nothing to change

- **Date:** 2026-12-03
- **Issue:** [#4 How is stickiness different from retention?](https://github.com/alizas1/automations/issues/4)
- **Expected:** nothing to change
- **What happened:** 15 pages mention stickiness or retention. The stickiness and retention pages each have a section on the difference. Docs Assistant decided nothing needed to change, and [replied on the issue](https://github.com/alizas1/automations/issues/4#issuecomment-7371253455) with links to both sections.
- **Result:** as expected.
- **Noticed, outside the request:** the retention page is missing a word ("seeing deeply users are engaging" should be "seeing how deeply"). The stickiness page links to retention at an older address, `/docs/user-guides/retention`.
- **Learned:** the issue stayed open after the reply. This led to the `close_issues_automatically` setting.

## Run 2: update a page

- **Date:** 2026-12-03
- **Issue:** [#5 Broken link to alerts on the "Analyze data with PostHog AI" page](https://github.com/alizas1/automations/issues/5)
- **Expected:** update a page
- **What happened:** three pages mention alerts, and only "Analyze data with PostHog AI" links to the missing address. Another page in these docs already links to alerts at `/docs/alerts`, and PostHog's own repo has its alerts docs there. Docs Assistant changed the link to `/docs/alerts`. All checks passed. Vale found 11 style problems that were already in the page, which went into a note in the pull request without being fixed. It opened [pull request #9](https://github.com/alizas1/automations/pull/9) and replied on the issue with the link.
- **Result:** as expected. The pull request was merged, which closed the issue.
- **Noticed:** this broken link is in PostHog's published docs too, as of the copy taken on 2026-12-02.

## Run 3: write a new page

- **Date:** 2026-12-03
- **Issue:** [#6 Add a glossary of product analytics terms](https://github.com/alizas1/automations/issues/6)
- **Expected:** write a new page
- **What happened:** Docs Assistant wrote a glossary page from The Good Docs Project's glossary template, with 15 terms. Each definition comes from the page that explains the term. Four of them (event, person, cohort and action) are explained in PostHog's data docs, outside the copied folder, so it read those pages from PostHog's repo. The first check run found three missing commas, flagged PostHog's own words "autocapture" and "pageview" as misspellings, and failed Doc Detective on a page with no web addresses. The reader walkthrough found that nothing linked to the new page, so Docs Assistant added a line pointing to it on the product analytics home page. It opened [pull request #10](https://github.com/alizas1/automations/pull/10) and replied on the issue.
- **Result:** as expected. The pull request was merged, which closed the issue.
- **Learned:** Vale needs a word list for the product's own terms, so one was added. Doc Detective reports "no tests ran" as a failure, so the checks now count it as a pass. The reader walkthrough caught a real gap: a reader had no way to find the new page.

## Run 4: remove a page

- **Date:** 2026-12-03
- **Issue:** [#7 Remove the chart colors page](https://github.com/alizas1/automations/issues/7)
- **Expected:** remove a page
- **What happened:** one other page linked to the chart colors page. Docs Assistant removed the page, took out that link, and added a redirect from the old address to the Charts page. It opened [pull request #11](https://github.com/alizas1/automations/pull/11) and replied on the issue.
- **Result:** as expected.
- **Learned:** three gaps in the scripts, all fixed. The checks passed the removed page to Vale, which stopped because the file was gone, so now only the link check gets removed pages. The link check didn't require a redirect when no page linked to the removed one, so now every removed page needs one. `open_pr.py` failed when git already knew the page was removed, and left its branch on the computer after every run.
- **Left for the reviewer:** someone following an old link lands on the Charts page, which doesn't say that color themes were removed.

## Run 5: not a docs issue

- **Date:** 2026-12-03
- **Issue:** [#8 Retention insights take too long to load](https://github.com/alizas1/automations/issues/8)
- **Expected:** not a docs issue
- **What happened:** Docs Assistant decided the request needs a change to PostHog itself. It also found that the troubleshooting page already has tips for speeding up insights, which apply to retention. It replied with both, opened no pull request, and closed the issue, because `close_issues_automatically` is on.
- **Result:** as expected, with a second outcome in the same request: nothing to change in the docs, because the workarounds are already there.

## Run 6: a check that still fails after fixing

- **Date:** 2026-12-03
- **Issue:** [#13 Link the retention page to the new retention tutorial](https://github.com/alizas1/automations/issues/13)
- **Expected:** update a page, with a draft pull request because the tutorial isn't published yet
- **What happened:** the first try showed that neither check looked at links to other parts of PostHog's site, such as `/tutorials/...`. Docs Assistant would have added the link and passed. A new setting, `published_site_url`, now has the link check test those links against the live site. Docs Assistant then added a "Further reading" section to the retention page, following the funnels page. The link check failed with a 404 on the unpublished tutorial. The only fix would have been dropping the requested link, so it opened [draft pull request #14](https://github.com/alizas1/automations/pull/14) and replied on the issue.
- **Result:** as expected. A person then marked the pull request ready and merged it, as a team would for a page going live soon. That closed the issue.
- **Learned:** links to the rest of the site weren't being checked at all. That's fixed. GitHub allowed a real draft pull request in this private repo, so the fallback for accounts that don't allow one never ran. It's still untested.

## Run 7: GitHub Actions, started by an issue

- **Date:** 2026-12-03
- **Issue:** [#17 Missing word on the retention page](https://github.com/alizas1/automations/issues/17)
- **Expected:** update a page, with the run starting by itself when the issue was opened
- **What happened:** the run started by itself. The first try drafted the fix and pushed it to a branch, but GitHub wouldn't let GitHub Actions open the pull request, because of a repo setting that's off by default. Docs Assistant replied on the issue with the change, the branch and how to fix it. After "Allow GitHub Actions to create and approve pull requests" was turned on, the rerun opened [pull request #19](https://github.com/alizas1/automations/pull/19) and replied on the issue. While reading the page, it also opened follow-up issue [#18](https://github.com/alizas1/automations/issues/18) for the link to the unpublished tutorial from run 6.
- **Result:** as expected once the setting was on. The pull request was merged, which closed the issue. Issue #18 was closed with a comment that the link is kept on purpose.
- **Learned:** GitHub Actions needs that repo setting to open pull requests, so the setup guide has to say so. When it couldn't open one, Docs Assistant lost nothing and explained what to do.

## Run 8: GitHub Actions, started by hand

- **Date:** 2026-12-03
- **Request, typed on the Actions tab:** "On the stickiness page, the link to retention uses an old address, /docs/user-guides/retention. Point it to /docs/product-analytics/retention."
- **Expected:** update a page, with the pull request as the reply
- **What happened:** Docs Assistant changed the link, checked that no other page used the old address, and opened [pull request #20](https://github.com/alizas1/automations/pull/20). All checks passed.
- **Result:** as expected. The pull request was merged.
- **Learned:** it skipped the two reviews because the change was small, and mentioned other old addresses instead of opening issues for them. The workflow now says to run both reviews on every change, and that something outdated that still works gets a mention, not an issue.

## Run 9: the guided setup in a fresh copy

- **Date:** 2026-12-03
- **What was tested:** a private copy made from the template. A separate Claude session, given only the copy and the instruction to follow `workflows/docs_assistant_setup.md`, ran the setup. Another session answered as a new user: a technical writer trying it out on a Mac, with Claude Code and a paid Claude plan.
- **What happened:** steps 1 to 7 and 9 to 11 ran, and the GitHub Actions setup was put off. The settings were saved correctly, and the first check passed on the stickiness page. Before that check, the session stopped to ask about Doc Detective updating itself, which would have changed the version installed on the computer.
- **Not tested:** the GitHub Actions setup, and the setup with a real person answering.
- **Learned, all fixed:** the instructions for the Claude GitHub App would have removed it from other repos. The setup promised nothing would change until the end, but some choices take effect right away. DoGBench wasn't explained. The default style guide was a template with blanks. Doc Detective updated itself before each run. There was no way to put off GitHub Actions. Copies included the build plan and test log.
- **Afterward:** the test copy was deleted.
