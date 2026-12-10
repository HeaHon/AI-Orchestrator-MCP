"""Package installation smoke tests."""

import importlib
from importlib.metadata import version

import pytest


@pytest.mark.unit
@pytest.mark.parametrize(
    "module_name",
    [
        "orchestrator",
        "orchestrator.adapters",
        "orchestrator.core",
        "orchestrator.models",
    ],
)
def test_package_import(module_name: str) -> None:
    """Verify that each package can be imported."""
    module = importlib.import_module(module_name)

    assert module.__name__ == module_name


@pytest.mark.unit
def test_package_metadata() -> None:
    """Verify that distribution metadata is available."""
    package_version = version("ai-orchestrator-mcp")

    assert package_version
