"""The manifest names the one host the extension connects to."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

from handlers.common import DEFAULT_ALLOWED_HOST

ROOT = Path(__file__).resolve().parents[1]
IMPORTS_SUBPROCESS = re.compile(r"^\s*(import subprocess|from subprocess import)", re.MULTILINE)


def test_egress_declares_the_discogs_api_host():
    manifest = yaml.safe_load((ROOT / "extension.yaml").read_text(encoding="utf-8"))
    assert manifest["egress"] == {"hosts": [DEFAULT_ALLOWED_HOST]}


def test_the_release_archive_carries_no_developer_scripts_that_start_processes():
    shipped = [p for p in ROOT.rglob("*.py") if not {".github", "tests"} & set(p.parts)]
    starters = [p for p in shipped if IMPORTS_SUBPROCESS.search(p.read_text(encoding="utf-8"))]
    assert [p.relative_to(ROOT).as_posix() for p in starters] == []
