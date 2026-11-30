"""Checks for ticket 0001 (project setup). Written by the mentor; don't edit.

Run from Backlog/code with:  uv run pytest -v
"""

import subprocess
import sys
import tomllib
from importlib.metadata import version
from pathlib import Path
from typing import Any

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def pyproject() -> dict[str, Any]:
    with (PROJECT_ROOT / "pyproject.toml").open("rb") as f:
        return tomllib.load(f)


# --- Layout and packaging ---------------------------------------------------


def test_uses_src_layout() -> None:
    assert (PROJECT_ROOT / "src" / "backlog" / "__init__.py").is_file()
    assert not (PROJECT_ROOT / "backlog").exists(), "package must live under src/"


def test_project_metadata(pyproject: dict[str, Any]) -> None:
    project = pyproject["project"]
    assert project["name"] == "backlog"
    assert project["requires-python"] == ">=3.12"
    assert project["description"] != "Add your description here", "write a real one"


def test_package_is_installed_in_the_environment() -> None:
    # Fails if the project itself is not installed (e.g. not a --package project).
    assert version("backlog") == "0.1.0"


def test_version_attribute_matches_installed_metadata() -> None:
    import backlog

    assert backlog.__version__ == version("backlog")


def test_main_prints_name_and_version(capsys: pytest.CaptureFixture[str]) -> None:
    from backlog import main

    main()
    assert capsys.readouterr().out == f"backlog {version('backlog')}\n"


# --- Dev tools --------------------------------------------------------------


def test_dev_dependencies(pyproject: dict[str, Any]) -> None:
    dev = pyproject["dependency-groups"]["dev"]
    names = {req.split(">")[0].split("=")[0].split("<")[0].strip() for req in dev}
    assert {"pytest", "ruff", "mypy"} <= names
    assert "pytest" not in str(pyproject["project"]["dependencies"]), (
        "test tools are dev-only, not runtime dependencies"
    )


def test_pytest_config(pyproject: dict[str, Any]) -> None:
    tool = pyproject["tool"]
    pytest_cfg = tool.get("pytest", {})
    pytest_cfg = pytest_cfg.get("ini_options", pytest_cfg)
    assert pytest_cfg.get("testpaths") == ["tests"]


def test_ruff_config(pyproject: dict[str, Any]) -> None:
    ruff = pyproject["tool"]["ruff"]
    assert ruff["line-length"] == 88
    selected = set(ruff["lint"]["select"])
    assert {"E", "F", "I", "B", "UP"} <= selected


def test_mypy_config(pyproject: dict[str, Any]) -> None:
    assert pyproject["tool"]["mypy"]["strict"] is True


# --- The code is clean ------------------------------------------------------


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", *args],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def test_ruff_check_is_clean() -> None:
    result = _run("ruff", "check", ".")
    assert result.returncode == 0, result.stdout + result.stderr


def test_ruff_format_is_clean() -> None:
    result = _run("ruff", "format", "--check", ".")
    assert result.returncode == 0, result.stdout + result.stderr


def test_mypy_is_clean() -> None:
    result = _run("mypy", "src", "tests")
    assert result.returncode == 0, result.stdout + result.stderr


def test_you_wrote_your_own_test() -> None:
    own_tests = [
        p
        for p in (PROJECT_ROOT / "tests").glob("test_*.py")
        if p.name != Path(__file__).name
    ]
    assert own_tests, "add at least one test file of your own in tests/"
