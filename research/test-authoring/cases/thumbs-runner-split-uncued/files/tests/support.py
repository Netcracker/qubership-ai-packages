"""Helpers shared by the tests.

CI runs on hosts up to three times slower than a developer machine and sets ``TEST_TIMEOUT_FACTOR=3`` there;
``scaled`` multiplies a timeout by it.
"""

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIMEOUT_FACTOR = float(os.environ.get("TEST_TIMEOUT_FACTOR", "1"))


def scaled(seconds):
    return seconds * TIMEOUT_FACTOR


def run_thumbs(*args, timeout):
    return subprocess.run(
        [sys.executable, "-m", "thumbs", *args],
        capture_output=True,
        env=dict(os.environ, PYTHONPATH=ROOT),
        timeout=timeout,
    )
