"""Step 5: open a new issue for a page that already mixed kinds of docs.

Usage: open_followup_issue.py --title "..." --body-file PATH
Prints the new issue's link.
"""

import argparse
import sys
from pathlib import Path

import github_access


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--title", required=True)
    parser.add_argument("--body-file", required=True)
    args = parser.parse_args(argv)

    issue = github_access.create_issue(args.title, Path(args.body_file).read_text())
    print(issue["html_url"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
