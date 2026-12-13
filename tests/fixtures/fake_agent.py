"""Fake external agent used by integration tests."""

import argparse
import json
import sys
from pathlib import Path


def main() -> int:
    """Simulate an external AI agent process."""
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--prompt",
        required=True,
    )

    parser.add_argument(
        "--fail",
        action="store_true",
    )

    args = parser.parse_args()

    if args.fail:
        print("Fake agent execution failed.", file=sys.stderr)
        return 1

    result = {
        "agent": "fake",
        "status": "completed",
        "prompt": str(args.prompt),
        "working_directory": str(Path.cwd()),
    }

    print(json.dumps(result))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
