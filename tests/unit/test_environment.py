"""Development and testing environment smoke tests."""

import asyncio
from pathlib import Path

import pytest


@pytest.mark.unit
async def test_async_execution() -> None:
    """Verify that asynchronous tests can be executed."""
    result = await asyncio.sleep(0, result="completed")

    assert result == "completed"


@pytest.mark.unit
def test_temporary_file(tmp_path: Path) -> None:
    """Verify that temporary test files can be isolated."""
    file_path = tmp_path / "sample.txt"

    file_path.write_text("test data", encoding="utf-8")

    assert file_path.read_text(encoding="utf-8") == "test data"


@pytest.mark.unit
def test_project_root_fixture(project_root: Path) -> None:
    """Verify that the project root fixture is valid."""
    assert (project_root / "pyproject.toml").is_file()
    assert (project_root / "src" / "orchestrator").is_dir()
