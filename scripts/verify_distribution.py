"""Validate Python distribution packages and generate checksums."""

import argparse
import hashlib
import tarfile
import zipfile
from dataclasses import dataclass
from email import policy
from email.parser import BytesParser
from pathlib import Path, PurePosixPath

PACKAGE_NAME = "ai-orchestrator-mcp"

REQUIRED_WHEEL_FILES = {
    "orchestrator/__init__.py",
    "orchestrator/adapters/__init__.py",
    "orchestrator/core/__init__.py",
    "orchestrator/models/__init__.py",
}

REQUIRED_SDIST_FILES = {
    "src/orchestrator/__init__.py",
    "src/orchestrator/adapters/__init__.py",
    "src/orchestrator/core/__init__.py",
    "src/orchestrator/models/__init__.py",
    "pyproject.toml",
    "README.md",
    "LICENSE",
    "uv.lock",
    "version.txt",
    ".release-please-manifest.json",
}

FORBIDDEN_DIRECTORIES = {
    ".git",
    ".github",
    ".venv",
    ".wheel-venv",
    ".sdist-venv",
    ".vscode",
    ".idea",
    ".pytest_cache",
    ".ruff_cache",
    "__pycache__",
    "graphify-out",
    "htmlcov",
}

FORBIDDEN_FILES = {
    "AGENTS.md",
    "CLAUDE.md",
    ".coverage",
    "coverage.xml",
    "test-results.xml",
}


class DistributionValidationError(Exception):
    """Raised when a distribution package fails validation."""


@dataclass(frozen=True, slots=True)
class PackageMetadata:
    """Metadata extracted from a distribution package."""

    name: str
    version: str


def parse_metadata(data: bytes) -> PackageMetadata:
    """Parse Python distribution metadata."""
    metadata = BytesParser(policy=policy.default).parsebytes(data)

    name = metadata.get("Name")
    version = metadata.get("Version")

    if not name or not version:
        raise DistributionValidationError("Package metadata must contain Name and Version.")

    return PackageMetadata(
        name=str(name),
        version=str(version),
    )


def validate_metadata(
    metadata: PackageMetadata,
    expected_version: str,
) -> None:
    """Validate package identity and version."""
    if metadata.name != PACKAGE_NAME:
        raise DistributionValidationError(f"Unexpected package name: {metadata.name}")

    if metadata.version != expected_version:
        raise DistributionValidationError(
            f"Expected version {expected_version}, found {metadata.version}."
        )


def validate_archive_paths(paths: set[str]) -> None:
    """Reject unsafe paths and forbidden distribution files."""
    for raw_path in paths:
        path = PurePosixPath(raw_path)

        if path.is_absolute() or ".." in path.parts or "\\" in raw_path or ":" in raw_path:
            raise DistributionValidationError(f"Unsafe archive path: {raw_path}")

        if FORBIDDEN_DIRECTORIES.intersection(path.parts):
            raise DistributionValidationError(f"Forbidden directory: {raw_path}")

        if path.name in FORBIDDEN_FILES:
            raise DistributionValidationError(f"Forbidden file: {raw_path}")

        if path.name == ".env" or path.name.startswith(".env."):
            raise DistributionValidationError(f"Environment file detected: {raw_path}")

        if path.suffix in {".pyc", ".pyo"}:
            raise DistributionValidationError(f"Compiled cache file: {raw_path}")

        if "tests/live" in path.as_posix():
            raise DistributionValidationError(f"Live test file detected: {raw_path}")


def validate_required_files(
    actual_files: set[str],
    required_files: set[str],
) -> None:
    """Ensure required distribution files are present."""
    missing_files = required_files - actual_files

    if missing_files:
        missing = ", ".join(sorted(missing_files))

        raise DistributionValidationError(f"Required distribution files are missing: {missing}")


def validate_wheel(
    wheel_path: Path,
    expected_version: str,
) -> None:
    """Validate Wheel contents and package metadata."""
    with zipfile.ZipFile(wheel_path) as archive:
        files = {item.filename for item in archive.infolist() if not item.is_dir()}

        validate_archive_paths(files)
        validate_required_files(files, REQUIRED_WHEEL_FILES)

        metadata_files = [name for name in files if name.endswith(".dist-info/METADATA")]

        if len(metadata_files) != 1:
            raise DistributionValidationError("Wheel must contain exactly one METADATA file.")

        metadata_path = metadata_files[0]
        dist_info = metadata_path.removesuffix("/METADATA")

        validate_required_files(
            files,
            {
                f"{dist_info}/METADATA",
                f"{dist_info}/WHEEL",
                f"{dist_info}/RECORD",
                f"{dist_info}/licenses/LICENSE",
            },
        )

        for name in files:
            if not name.startswith(("orchestrator/", f"{dist_info}/")):
                raise DistributionValidationError(f"Unexpected Wheel file: {name}")

        metadata = parse_metadata(archive.read(metadata_path))

        validate_metadata(metadata, expected_version)

    print(f"Wheel validation passed: {wheel_path.name}")


def validate_sdist(
    sdist_path: Path,
    expected_version: str,
) -> None:
    """Validate source distribution contents and metadata."""
    with tarfile.open(sdist_path, "r:gz") as archive:
        members = archive.getmembers()

        if any(not member.isfile() and not member.isdir() for member in members):
            raise DistributionValidationError("sdist contains unsupported archive entries.")

        files = {member.name for member in members if member.isfile()}

        validate_archive_paths({member.name for member in members})

        roots = {PurePosixPath(name).parts[0] for name in files}

        expected_root = f"ai_orchestrator_mcp-{expected_version}"

        if roots != {expected_root}:
            raise DistributionValidationError(f"Unexpected sdist root directories: {roots}")

        relative_files = {name.removeprefix(f"{expected_root}/") for name in files}

        validate_required_files(
            relative_files,
            REQUIRED_SDIST_FILES | {"PKG-INFO"},
        )

        metadata_path = f"{expected_root}/PKG-INFO"
        metadata_file = archive.extractfile(metadata_path)

        if metadata_file is None:
            raise DistributionValidationError("Unable to read sdist metadata.")

        with metadata_file:
            metadata = parse_metadata(metadata_file.read())

        validate_metadata(metadata, expected_version)

    print(f"sdist validation passed: {sdist_path.name}")


def calculate_sha256(file_path: Path) -> str:
    """Calculate the SHA-256 checksum of a file."""
    with file_path.open("rb") as file:
        return hashlib.file_digest(
            file,
            "sha256",
        ).hexdigest()


def generate_checksums(
    distribution_files: list[Path],
    output_path: Path,
) -> None:
    """Generate a SHA-256 checksum manifest."""
    lines = [f"{calculate_sha256(path)}  {path.name}" for path in sorted(distribution_files)]

    output_path.write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    print(f"Checksum manifest generated: {output_path.name}")


def verify_distribution(
    dist_directory: Path,
    expected_version: str,
) -> None:
    """Validate all distribution packages."""
    wheels = sorted(dist_directory.glob("*.whl"))
    sdists = sorted(dist_directory.glob("*.tar.gz"))

    if len(wheels) != 1 or len(sdists) != 1:
        raise DistributionValidationError("Expected exactly one Wheel and one sdist.")

    wheel = wheels[0]
    sdist = sdists[0]

    validate_wheel(wheel, expected_version)
    validate_sdist(sdist, expected_version)

    generate_checksums(
        [wheel, sdist],
        dist_directory / "SHA256SUMS.txt",
    )

    print("All distribution validation checks passed.")


def main() -> None:
    """Run distribution validation from the command line."""
    parser = argparse.ArgumentParser(description="Validate Python distribution packages.")

    parser.add_argument(
        "--dist",
        type=Path,
        default=Path("dist"),
    )

    parser.add_argument(
        "--version",
        required=True,
    )

    args = parser.parse_args()

    try:
        verify_distribution(
            dist_directory=Path(args.dist),
            expected_version=str(args.version),
        )
    except DistributionValidationError as error:
        parser.exit(
            status=1,
            message=f"Distribution validation failed: {error}\n",
        )


if __name__ == "__main__":
    main()
