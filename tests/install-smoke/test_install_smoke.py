"""Package selection of scripts/install-smoke.sh in MODE=diff.

The script runs against a throwaway repository. A stub `uvx` that fails ends it right after
it prints the selected packages, so no network or apm is needed.
"""
import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "install-smoke.sh"


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


class SelectPackagesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.repo = root / "repo"
        stub = root / "bin"
        stub.mkdir()
        (stub / "uvx").write_text("#!/bin/sh\nexit 1\n")
        (stub / "uvx").chmod(0o755)
        self.env = {
            **os.environ,
            "PATH": f"{stub}{os.pathsep}{os.environ['PATH']}",
            "GIT_CONFIG_GLOBAL": str(root / "gitconfig"),
            "APM_REQUIREMENTS": str(self.repo / "requirements.txt"),
            "MODE": "diff",
        }
        (self.repo / ".claude-plugin").mkdir(parents=True)
        (self.repo / "agent-packages" / "a").mkdir(parents=True)
        (self.repo / "agent-packages" / "b").mkdir(parents=True)
        plugins = [{"name": n, "source": f"./agent-packages/{n}"} for n in ("a", "b")]
        (self.repo / ".claude-plugin" / "marketplace.json").write_text(
            json.dumps({"name": "m", "plugins": plugins}))
        (self.repo / "requirements.txt").write_text("apm-cli==1\n")
        (self.repo / "agent-packages" / "a" / "f").write_text("1")
        (self.repo / "agent-packages" / "b" / "f").write_text("1")
        git(self.repo, "init", "-q")
        git(self.repo, "-c", "user.name=t", "-c", "user.email=t@example.com", "add", ".")
        self.commit("base")
        self.base = self.rev()

    def rev(self):
        return subprocess.run(["git", "-C", str(self.repo), "rev-parse", "HEAD"], check=True,
                              capture_output=True, text=True).stdout.strip()

    def commit(self, message):
        git(self.repo, "add", ".")
        git(self.repo, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "-m", message)

    def selected(self):
        out = subprocess.run(["bash", str(SCRIPT)], cwd=self.repo, env={**self.env, "BASE_SHA": self.base},
                             capture_output=True, text=True).stdout
        return re.findall(r"^  (\S+)$", out, re.MULTILINE)

    def test_a_package_file_selects_only_that_package(self):
        (self.repo / "agent-packages" / "a" / "f").write_text("2")
        self.commit("edit a")
        self.assertEqual(["a"], self.selected())

    def test_a_change_to_requirements_selects_every_package(self):
        (self.repo / "requirements.txt").write_text("apm-cli==2\n")
        self.commit("bump apm-cli")
        self.assertEqual(["a", "b"], sorted(self.selected()),
                         "diff touching only requirements.txt; the pinned apm-cli installs every package")

    def test_a_change_to_the_smoke_script_selects_every_package(self):
        (self.repo / "scripts").mkdir()
        (self.repo / "scripts" / "install-smoke.sh").write_text("#\n")
        self.commit("edit smoke")
        self.assertEqual(["a", "b"], sorted(self.selected()))

    def test_an_unrelated_file_selects_nothing(self):
        (self.repo / "README.md").write_text("x")
        self.commit("docs")
        self.assertEqual([], self.selected())


if __name__ == "__main__":
    unittest.main()
