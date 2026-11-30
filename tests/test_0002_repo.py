"""Checks for ticket 0002 (git repo and README). Written by the mentor; don't edit."""

import os
import re
import subprocess
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONVENTIONAL = re.compile(
    r"^(feat|fix|docs|test|refactor|chore|build|ci|style|perf)(\([\w-]+\))?!?: \S.*"
)

pytestmark = pytest.mark.skipif(
    "CI" in os.environ, reason="checks the local clone's history"
)


def git(*args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=PROJECT_ROOT, capture_output=True, text=True, check=False
    )
    return result.stdout.strip()


def test_code_is_its_own_repository() -> None:
    assert Path(git("rev-parse", "--show-toplevel")) == PROJECT_ROOT


@pytest.mark.parametrize(
    "path", [".venv/x", "src/backlog/__pycache__/x.pyc", ".env", ".mypy_cache/x"]
)
def test_generated_and_secret_files_are_ignored(path: str) -> None:
    result = subprocess.run(
        ["git", "check-ignore", "-q", path], cwd=PROJECT_ROOT, check=False
    )
    assert result.returncode == 0, f"{path} should be ignored"


def test_lockfile_and_source_are_tracked() -> None:
    tracked = git("ls-files").splitlines()
    for name in ("uv.lock", "pyproject.toml", "README.md", "src/backlog/__init__.py"):
        assert name in tracked


def test_no_generated_files_are_tracked() -> None:
    bad = [
        f
        for f in git("ls-files").splitlines()
        if f.startswith(".venv/") or "__pycache__" in f or f == ".env"
    ]
    assert bad == []


def test_history_has_several_conventional_commits() -> None:
    subjects = git("log", "--format=%s").splitlines()
    assert len(subjects) >= 2
    for subject in subjects:
        assert CONVENTIONAL.match(subject), f"not a Conventional Commit: {subject!r}"
        assert len(subject) <= 72, f"too long: {subject!r}"


def test_readme_explains_how_to_install_and_test() -> None:
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    assert readme.startswith("# ")
    assert "uv sync" in readme
    assert "uv run pytest" in readme
    assert len(readme.split()) >= 60, "say what the project is and why it exists"
