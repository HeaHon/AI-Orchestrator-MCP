"""Tests for distribution validation utilities."""

from pathlib import Path

import pytest
from scripts.verify_distribution import (
    DistributionValidationError,
    PackageMetadata,
    calculate_sha256,
    generate_checksums,
    parse_metadata,
    validate_archive_paths,
    validate_metadata,
    validate_required_files,
)


@pytest.mark.unit
def test_parse_metadata() -> None:
    data = b"Metadata-Version: 2.4\nName: ai-orchestrator-mcp\nVersion: 0.1.0\n\n"

    result = parse_metadata(data)

    assert result.name == "ai-orchestrator-mcp"
    assert result.version == "0.1.0"


@pytest.mark.unit
def test_parse_metadata_missing_version() -> None:
    data = b"Name: ai-orchestrator-mcp\n\n"

    with pytest.raises(DistributionValidationError):
        parse_metadata(data)


@pytest.mark.unit
def test_validate_metadata() -> None:
    metadata = PackageMetadata(
        name="ai-orchestrator-mcp",
        version="0.1.0",
    )

    validate_metadata(metadata, "0.1.0")


@pytest.mark.unit
def test_validate_metadata_version_mismatch() -> None:
    metadata = PackageMetadata(
        name="ai-orchestrator-mcp",
        version="0.1.0",
    )

    with pytest.raises(DistributionValidationError):
        validate_metadata(metadata, "0.2.0")


@pytest.mark.unit
def test_validate_metadata_name_mismatch() -> None:
    metadata = PackageMetadata(
        name="invalid-package",
        version="0.1.0",
    )

    with pytest.raises(DistributionValidationError):
        validate_metadata(metadata, "0.1.0")


@pytest.mark.unit
@pytest.mark.parametrize(
    "file_path",
    [
        "../invalid.py",
        "/invalid.py",
        "C:/invalid.py",
        "orchestrator/.env",
        "orchestrator/.env.local",
        "orchestrator/__pycache__/module.pyc",
        ".github/workflows/ci.yml",
        "AGENTS.md",
        "CLAUDE.md",
        "graphify-out/graph.json",
        "tests/live/test_agent.py",
    ],
)
def test_validate_forbidden_paths(file_path: str) -> None:
    with pytest.raises(DistributionValidationError):
        validate_archive_paths({file_path})


@pytest.mark.unit
def test_validate_allowed_paths() -> None:
    validate_archive_paths(
        {
            "orchestrator/__init__.py",
            "orchestrator/core/__init__.py",
            "README.md",
            "LICENSE",
        }
    )


@pytest.mark.unit
def test_validate_required_files() -> None:
    validate_required_files(
        actual_files={"README.md", "LICENSE"},
        required_files={"README.md"},
    )


@pytest.mark.unit
def test_validate_missing_required_files() -> None:
    with pytest.raises(DistributionValidationError):
        validate_required_files(
            actual_files={"README.md"},
            required_files={"README.md", "LICENSE"},
        )


@pytest.mark.unit
def test_calculate_sha256(tmp_path: Path) -> None:
    file_path = tmp_path / "sample.txt"
    file_path.write_bytes(b"abc")

    expected = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"

    assert calculate_sha256(file_path) == expected


@pytest.mark.unit
def test_generate_checksums(tmp_path: Path) -> None:
    package = tmp_path / "sample.whl"
    package.write_bytes(b"abc")

    output = tmp_path / "SHA256SUMS.txt"

    generate_checksums([package], output)

    expected = f"{calculate_sha256(package)}  sample.whl\n"

    assert output.read_text(encoding="utf-8") == expected
