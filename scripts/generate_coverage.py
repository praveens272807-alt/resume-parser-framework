"""
Generate HTML coverage report.

Run:
    python scripts/generate_coverage.py
"""

import subprocess
import sys


def generate_coverage():
    result = subprocess.run(
        [
            sys.executable, "-m", "pytest",
            "tests/",
            "--cov=src/resume_parser",
            "--cov-report=html",
            "--cov-report=term-missing",
            "-v",
        ],
        capture_output=False,
    )
    if result.returncode == 0:
        print("\n Coverage report generated in htmlcov/index.html")
    else:
        print("\n Tests failed")
        sys.exit(result.returncode)


if __name__ == "__main__":
    generate_coverage()
