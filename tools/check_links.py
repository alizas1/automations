"""Step 6 check: links and navigation still work, and redirects are in place.

For each changed page that exists, checks that every link to another page in
the docs folder points to a page that exists (or has a redirect). Links to
other parts of the site, such as /tutorials/..., are checked against the live
site at published_site_url, if it's set. For each page
that was removed or moved, checks that no page still links to it without a
redirect. Links to web addresses are left to the doc_tests check.

Usage: check_links.py PATH [PATH ...]
Prints one problem per line as  path:line: message  and exits 1 if any.
"""

import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

import settings as settings_file

REPO_ROOT = Path(__file__).resolve().parent.parent
PAGE_SUFFIXES = (".mdx", ".md")

# Markdown links [text](target) and JSX/HTML href="target" / to="target"
LINK = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)|\b(?:href|to)=[\"']([^\"']+)[\"']")


def url_prefix(settings):
    """The address prefix the docs folder is published under, e.g. /docs/."""
    return settings.get("docs_url_prefix", "/docs/")


def load_redirects(settings):
    path = settings.get("redirects_file")
    if not path or not (REPO_ROOT / path).exists():
        return {}
    data = yaml.safe_load((REPO_ROOT / path).read_text()) or []
    return {item["from"].rstrip("/"): item["to"] for item in data}


def page_for(target, docs, prefix):
    """The file a site-relative link points to, or None if it's outside the docs folder."""
    target = target.split("#", 1)[0].split("?", 1)[0].rstrip("/")
    if not target.startswith(prefix.rstrip("/")):
        return None
    rest = target[len(prefix.rstrip("/")):].lstrip("/")
    top = rest.split("/", 1)[0]
    if not top or not (docs / top).is_dir() and not any((docs / (top + s)).exists() for s in PAGE_SUFFIXES):
        return None  # a part of the site that isn't in this docs folder
    candidates = [docs / (rest + s) for s in PAGE_SUFFIXES] + [docs / rest / ("index" + s) for s in PAGE_SUFFIXES]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


def live_status(url):
    """The HTTP status for a page on the live site, or None if it couldn't be reached."""
    request = urllib.request.Request(url, headers={"User-Agent": "docs-assistant-link-check"})
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return response.status
    except urllib.error.HTTPError as error:
        return error.code
    except (urllib.error.URLError, TimeoutError, OSError):
        return None


def check_live(targets, site, fetch=live_status):
    """Check site links against the live site. Returns {target: status or None}."""
    unique = sorted({t.split("#", 1)[0] for t in targets})
    with ThreadPoolExecutor(max_workers=8) as pool:
        statuses = pool.map(lambda t: fetch(site.rstrip("/") + t), unique)
    return dict(zip(unique, statuses))


def address_for(page, docs, prefix):
    rel = page.relative_to(docs).with_suffix("")
    if rel.name == "index":
        rel = rel.parent
    return (prefix.rstrip("/") + "/" + rel.as_posix()).rstrip("/")


def links_in(page):
    for number, line in enumerate(page.read_text(errors="replace").splitlines(), 1):
        for match in LINK.finditer(line):
            yield number, match.group(1) or match.group(2)


def check(paths, settings, fetch=live_status):
    docs = settings_file.docs_folder(settings).resolve()
    site = settings.get("published_site_url") or ""
    outside = []  # (page, line, target) for links to other parts of the site
    prefix = url_prefix(settings)
    redirects = load_redirects(settings)
    problems = []

    for raw in paths:
        page = (REPO_ROOT / raw).resolve()
        if page.suffix not in PAGE_SUFFIXES or docs not in page.parents:
            continue
        rel = page.relative_to(REPO_ROOT)
        if page.exists():
            for number, target in links_in(page):
                if not target.startswith("/"):
                    continue
                linked = page_for(target, docs, prefix)
                if linked is None:
                    if site and not target.startswith("//"):
                        outside.append((rel, number, target))
                    continue
                if linked.exists():
                    continue
                if target.split("#")[0].rstrip("/") in redirects:
                    continue
                problems.append(f"{rel}:{number}: links to {target}, which doesn't exist and has no redirect")
        else:
            address = address_for(page, docs, prefix)
            if address in redirects:
                continue
            problems.append(f"{rel}:1: was removed or moved, but has no redirect from {address}")
            for other in docs.rglob("*"):
                if other.suffix not in PAGE_SUFFIXES or not other.is_file():
                    continue
                for number, target in links_in(other):
                    if target.split("#")[0].split("?")[0].rstrip("/") == address:
                        problems.append(
                            f"{other.relative_to(REPO_ROOT)}:{number}: links to {address}, "
                            f"which was removed or moved and has no redirect"
                        )
    if outside:
        statuses = check_live([t for _, _, t in outside], site, fetch)
        unreachable = False
        for rel, number, target in outside:
            status = statuses[target.split("#", 1)[0]]
            if status is None:
                unreachable = True
            elif status >= 400:
                problems.append(f"{rel}:{number}: links to {target}, which returns {status} on {site}")
        if unreachable:
            print(f"Note: couldn't reach {site} for some links, so they weren't checked.")
    return problems


def main(argv=None):
    paths = sys.argv[1:] if argv is None else argv
    problems = check(paths, settings_file.load())
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
