"""External process execution environment tests."""

import asyncio
import contextlib
import json
import sys
from pathlib import Path

import pytest


async def run_fake_agent(
    fake_agent_path: Path,
    working_directory: Path,
    *arguments: str,
) -> tuple[int, str, str]:
    """Execute the controlled fake agent process."""
    process = await asyncio.create_subprocess_exec(
        sys.executable,
        str(fake_agent_path),
        *arguments,
        cwd=working_directory,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )

    try:
        stdout, stderr = await asyncio.wait_for(
            process.communicate(),
            timeout=10.0,
        )
    except TimeoutError:
        if process.returncode is None:
            with contextlib.suppress(ProcessLookupError):
                process.kill()

        await process.communicate()
        raise

    assert process.returncode is not None

    return (
        process.returncode,
        stdout.decode("utf-8"),
        stderr.decode("utf-8"),
    )


@pytest.mark.integration
async def test_successful_process_execution(
    fake_agent_path: Path,
    tmp_path: Path,
) -> None:
    """Verify successful external process execution."""
    return_code, stdout, stderr = await run_fake_agent(
        fake_agent_path,
        tmp_path,
        "--prompt",
        "Hello Agent",
    )

    result = json.loads(stdout)

    assert return_code == 0
    assert stderr == ""
    assert result["agent"] == "fake"
    assert result["status"] == "completed"
    assert result["prompt"] == "Hello Agent"


@pytest.mark.integration
async def test_failed_process_execution(
    fake_agent_path: Path,
    tmp_path: Path,
) -> None:
    """Verify external process failure handling."""
    return_code, stdout, stderr = await run_fake_agent(
        fake_agent_path,
        tmp_path,
        "--prompt",
        "Hello Agent",
        "--fail",
    )

    assert return_code == 1
    assert stdout == ""
    assert "Fake agent execution failed." in stderr


@pytest.mark.integration
async def test_process_working_directory(
    fake_agent_path: Path,
    tmp_path: Path,
) -> None:
    """Verify external process working directory isolation."""
    return_code, stdout, _ = await run_fake_agent(
        fake_agent_path,
        tmp_path,
        "--prompt",
        "Check working directory",
    )

    result = json.loads(stdout)

    actual_path = await asyncio.to_thread(Path(result["working_directory"]).resolve)
    expected_path = await asyncio.to_thread(tmp_path.resolve)

    assert return_code == 0
    assert actual_path == expected_path
