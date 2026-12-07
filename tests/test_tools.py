"""Tests for the scripts in tools/. They use sample files and never reach GitHub.

Run with: .venv/bin/python -m unittest discover tests
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import check_links  # noqa: E402
import check_requester  # noqa: E402
import fetch_request  # noqa: E402
import find_pages  # noqa: E402
import open_pr  # noqa: E402
import redirects  # noqa: E402
import run_checks  # noqa: E402


class CheckRequester(unittest.TestCase):
    def test_owner_runs(self):
        self.assertTrue(check_requester.decide("Owner", "owner", True))

    def test_someone_else_stops(self):
        self.assertFalse(check_requester.decide("visitor", "owner", True))

    def test_check_turned_off(self):
        self.assertTrue(check_requester.decide("visitor", "owner", False))


class FetchRequest(unittest.TestCase):
    def test_from_issue(self):
        issue = {"number": 3, "title": "Fix retention", "body": None,
                 "user": {"login": "a"}, "html_url": "https://github.com/o/r/issues/3"}
        request = fetch_request.from_issue(issue)
        self.assertEqual(request["source"], "github_issue")
        self.assertEqual(request["text"], "")

    def test_from_text(self):
        request = fetch_request.from_text("Explain cohorts\nmore detail")
        self.assertEqual(request["source"], "manual_run")
        self.assertEqual(request["title"], "Explain cohorts")


class Pages(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        self.docs = self.root / "docs"
        (self.docs / "area").mkdir(parents=True)
        (self.docs / "area" / "one.mdx").write_text(
            "Cohorts here.\n[two](/docs/area/two)\n[gone](/docs/area/gone)\n[other](/docs/elsewhere/x)\n")
        (self.docs / "area" / "two.md").write_text("Nothing about it.\n")
        self.settings = {"docs_folder": "docs", "checks": {}}
        self._patch = [(check_links, "REPO_ROOT"), (check_links.settings_file, "REPO_ROOT"), (find_pages, "REPO_ROOT")]
        self._saved = [(m, n, getattr(m, n)) for m, n in self._patch]
        for module, name in self._patch:
            setattr(module, name, self.root)

    def tearDown(self):
        for module, name, value in self._saved:
            setattr(module, name, value)
        self.tmp.cleanup()

    def test_find_pages_counts_matches(self):
        results = find_pages.search(self.docs, ["cohorts"])
        self.assertEqual(len(results), 1)
        self.assertTrue(results[0]["page"].endswith("one.mdx"))

    def test_excluded_and_dot_folders_left_out(self):
        for folder in ("templates", ".venv/lib", "area/drafts"):
            (self.docs / folder).mkdir(parents=True)
            (self.docs / folder / "page.md").write_text("Cohorts in a non-docs file.\n[gone](./gone.md)\n")
        results = find_pages.search(self.docs, ["cohorts"], ["templates", "area/drafts"])
        self.assertEqual([r["page"] for r in results], ["docs/area/one.mdx"])
        settings = dict(self.settings, exclude_folders=["templates"])
        self.assertEqual(check_links.check(["docs/templates/page.md", "docs/.venv/lib/page.md"], settings), [])

    def test_broken_link_found_and_outside_links_skipped(self):
        problems = check_links.check(["docs/area/one.mdx"], self.settings)
        self.assertEqual(len(problems), 1)
        self.assertIn("/docs/area/gone", problems[0])

    def test_removed_page_still_linked(self):
        (self.docs / "area" / "two.md").unlink()
        problems = check_links.check(["docs/area/two.md"], self.settings)
        self.assertEqual(len(problems), 2)
        self.assertIn("has no redirect", problems[0])
        self.assertIn("removed or moved", problems[1])

    def test_links_to_rest_of_site_checked_live(self):
        settings = dict(self.settings, published_site_url="https://example.org")
        fake = {"https://example.org/docs/elsewhere/x": 404}
        problems = check_links.check(["docs/area/one.mdx"], settings, fetch=lambda url: fake.get(url, 200))
        self.assertEqual(len(problems), 2)
        self.assertTrue(any("returns 404" in p for p in problems))

    def test_unreachable_site_is_not_a_failure(self):
        settings = dict(self.settings, published_site_url="https://example.org")
        problems = check_links.check(["docs/area/one.mdx"], settings, fetch=lambda url: None)
        self.assertEqual(len(problems), 1)

    def test_file_path_and_heading_links(self):
        (self.docs / "area" / "three.md").write_text(
            "## Step 1: Set up\n```\n# not a heading\n```\n[ok](./two.md) [ok](two) [ok](#step-1-set-up)\n"
            "[gone](./gone.md) [bad](#not-a-heading) [bad](./two.md#nowhere) [web](https://example.org/x)\n")
        problems = check_links.check(["docs/area/three.md"], self.settings)
        self.assertEqual(len(problems), 3)
        self.assertIn("./gone.md, which doesn't exist", problems[0])
        self.assertIn("#not-a-heading", problems[1])
        self.assertIn("two.md has no heading or anchor #nowhere", problems[2])

    def test_removed_page_still_linked_by_file_path(self):
        (self.docs / "area" / "three.md").write_text("[two](./two.md)\n")
        (self.docs / "area" / "two.md").unlink()
        problems = check_links.check(["docs/area/two.md"], self.settings)
        self.assertTrue(any("three.md:1: links to ./two.md, which was removed" in p for p in problems))

    def test_redirect_covers_removed_page(self):
        (self.docs / "area" / "two.md").unlink()
        (self.root / "redirects.yml").write_text("- from: /docs/area/two\n  to: /docs/area/one\n")
        settings = dict(self.settings, redirects_file="redirects.yml")
        self.assertEqual(check_links.check(["docs/area/two.md"], settings), [])


class Redirects(unittest.TestCase):
    def check_round_trip(self, name, starting_text=""):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / name
            if starting_text:
                path.write_text(starting_text)
            redirects.add(path, "/docs/old", "/docs/new")
            redirects.add(path, "/docs/older", "/docs/newer")
            found = redirects.read(path)
            self.assertEqual(found["/docs/old"], "/docs/new")
            self.assertEqual(found["/docs/older"], "/docs/newer")
            return path.read_text()

    def test_format_comes_from_file_name(self):
        self.assertEqual(redirects.file_format("site/vercel.json"), "vercel")
        self.assertEqual(redirects.file_format("_redirects"), "netlify")
        self.assertEqual(redirects.file_format("docs.json"), "mintlify")
        self.assertEqual(redirects.file_format("demo-docs/redirects.yml"), "plain")

    def test_vercel_keeps_other_settings(self):
        text = self.check_round_trip("vercel.json", '{"cleanUrls": true}')
        self.assertIn('"cleanUrls": true', text)
        self.assertIn('"permanent": true', text)

    def test_netlify(self):
        text = self.check_round_trip("_redirects", "# existing\n/a /b 301")
        self.assertIn("/docs/old /docs/new 301", text)
        self.assertIn("/a /b 301", text)

    def test_mintlify(self):
        self.check_round_trip("docs.json", '{"name": "Docs"}')

    def test_plain_list_starting_empty(self):
        text = self.check_round_trip("redirects.yml", "# comment\n[]\n")
        self.assertTrue(text.startswith("# comment"))


class RunChecks(unittest.TestCase):
    def test_only_problems_on_changed_lines_are_kept(self):
        output = "a.md:3:1:old problem\na.md:9:1:new problem\nsummary line"
        cache = {"a.md": {9}}
        kept, already, located = run_checks.keep_new_problems(output, cache)
        self.assertEqual(located, 2)
        self.assertEqual(kept, ["a.md:9:1:new problem", "summary line"])
        self.assertEqual(already, ["a.md:3:1:old problem"])

    def test_new_file_keeps_everything(self):
        kept, _, _ = run_checks.keep_new_problems("b.md:3:1:x", {"b.md": None})
        self.assertEqual(kept, ["b.md:3:1:x"])


class OpenPr(unittest.TestCase):
    def test_branch_name(self):
        name = open_pr.branch_name("Update Retention page!")
        self.assertTrue(name.startswith("docs-assistant/update-retention-page-"))


if __name__ == "__main__":
    unittest.main()
