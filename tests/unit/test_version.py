"""Project version synchronization tests."""

import json
import tomllib
from importlib.metadata import version
from pathlib import Path

import pytest


@pytest.mark.unit
def test_project_versions_are_synchronized(
    project_root: Path,
) -> None:
    """Verify that all project version sources agree."""
    manifest = json.loads(
        (project_root / ".release-please-manifest.json").read_text(encoding="utf-8")
    )

    project = tomllib.loads((project_root / "pyproject.toml").read_text(encoding="utf-8"))

    lock = tomllib.loads((project_root / "uv.lock").read_text(encoding="utf-8"))

    package_name = project["project"]["name"]

    lock_package = next(package for package in lock["package"] if package["name"] == package_name)

    versions = {
        "manifest": manifest["."],
        "version.txt": (project_root / "version.txt").read_text(encoding="utf-8").strip(),
        "pyproject.toml": project["project"]["version"],
        "uv.lock": lock_package["version"],
        "installed_package": version("ai-orchestrator-mcp"),
    }

    assert len(set(versions.values())) == 1, f"Version mismatch: {versions}"
