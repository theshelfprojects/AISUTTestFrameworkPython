import argparse
import sys
from typing import List


def run_tests(args: List[str]) -> int:
    """Run pytest with given CLI args.

    This provides a tiny wrapper so Windows users can run the tests with
    `python runner.py` and pass additional pytest arguments.
    """
    try:
        import pytest
    except Exception as e:
        print("pytest not installed. Please install requirements from README_TESTING.md")
        return 2
    return pytest.main(args)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run AI SUT test suite")
    parser.add_argument("pytest_args", nargs=argparse.REMAINDER, help="Additional pytest args")
    parsed = parser.parse_args()
    rc = run_tests(parsed.pytest_args or [])
    sys.exit(rc)

