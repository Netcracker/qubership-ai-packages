"""Helpers for the command-line tests: a copy of the sample logs and a run of ``python -m tally``."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "tests", "data")


class CliTestCase(unittest.TestCase):
    """Copies tests/data into a temporary directory and runs the command line there."""

    @classmethod
    def setUpClass(cls):
        cls.workdir = tempfile.mkdtemp(prefix="tally-")
        shutil.copytree(DATA, os.path.join(cls.workdir, "data"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.workdir)

    def write_log(self, name, text):
        path = os.path.join(self.workdir, "data", name)
        with open(path, "w", encoding="utf-8") as log:
            log.write(text)
        return path

    def run_tally(self, *args, env=None):
        environment = dict(os.environ, PYTHONPATH=ROOT)
        environment.update(env or {})
        return subprocess.run(
            [sys.executable, "-m", "tally", *args],
            capture_output=True,
            cwd=self.workdir,
            env=environment,
            timeout=60,
        )
