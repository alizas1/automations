"""Reads docs_assistant.yml, the settings file at the top of the repo."""

from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
SETTINGS_FILE = REPO_ROOT / "docs_assistant.yml"


def load(path=SETTINGS_FILE):
    with open(path) as f:
        settings = yaml.safe_load(f) or {}
    settings.setdefault("docs_folder", "docs")
    settings.setdefault("only_run_for_owner", True)
    settings.setdefault("close_issues_automatically", True)
    settings.setdefault("noticed_problems", "open_issues")
    settings.setdefault("checks", {})
    return settings


def docs_folder(settings):
    return REPO_ROOT / settings["docs_folder"]
