"""Shared pytest fixtures."""

from pathlib import Path

import pytest


@pytest.fixture(scope="session")
def project_root() -> Path:
    """Return the project root directory."""
    return Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def fake_agent_path(project_root: Path) -> Path:
    """Return the fake agent script path."""
    return project_root / "tests" / "fixtures" / "fake_agent.py"
