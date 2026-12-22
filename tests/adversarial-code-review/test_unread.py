"""unread.py --gaps on a hand-written map and coverage directory: what it prints when the pass gets no shard."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "..", "agent-packages", "adversarial-code-review", ".apm",
                      "skills", "adversarial-code-review", "scripts", "unread.py")


class NoShardTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)
        os.mkdir(os.path.join(self.dir, "axes"))
        with open(os.path.join(self.dir, "map.md"), "w", encoding="utf-8") as fh:
            fh.write("# Code map\n\n## lib.go (+30)\n\nAdded: 1-30\n\n")

    def gaps(self, coverage, *extra):
        """Run the read-gap pass over lib.go, lines 1-30, with coverage as the text of the only coverage file."""
        with open(os.path.join(self.dir, "axes", "all-coverage.md"), "w", encoding="utf-8") as fh:
            fh.write(coverage)
        result = subprocess.run([sys.executable, SCRIPT, "--map", os.path.join(self.dir, "map.md"), "--coverage",
                                 os.path.join(self.dir, "axes"), "--gaps", *extra], capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr)
        return result.stdout

    def test_unread_lines_under_the_minimum_are_listed_as_not_assigned(self):
        self.assertEqual("# Read-gap shards\n\n"
                         "No shards: every line the pass left unread is listed under Not assigned.\n\n"
                         "## Not assigned\n\n"
                         "- full kind (correctness, security): 30 lines, under the minimum of 100\n"
                         "- path kind (performance, reliability): 30 lines, under the minimum of 100\n",
                         self.gaps("", "--min-lines", "100"))

    def test_a_pass_that_read_every_line_gets_no_shard_and_nothing_not_assigned(self):
        coverage = "".join(f"## {axis}\n\n- lib.go: all\n\n"
                           for axis in ("correctness", "security", "performance", "reliability"))
        self.assertEqual("# Read-gap shards\n\nNo shards: no axis of the pass left a line unread.\n\n",
                         self.gaps(coverage, "--min-lines", "100"))


if __name__ == "__main__":
    unittest.main()
