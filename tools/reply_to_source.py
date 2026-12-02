"""Step 8: reply where the request came from, with the pull request link.

For a GitHub issue, comments on the issue. For a manual run, the pull request is
the reply, so nothing is posted.

Usage: reply_to_source.py --body-file PATH
Reads .tmp/request.json to know where the request came from.
"""

import argparse
import json
import sys
from pathlib import Path

import github_access

REPO_ROOT = Path(__file__).resolve().parent.parent
REQUEST = REPO_ROOT / ".tmp" / "request.json"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--body-file", required=True)
    args = parser.parse_args(argv)

    request = json.loads(REQUEST.read_text())
    if request["source"] == "github_issue":
        comment = github_access.comment_on_issue(request["number"], Path(args.body_file).read_text())
        print(comment["html_url"])
    else:
        print("Manual run: the pull request is the reply. Nothing posted.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
