"""unread.py on a hand-written map and coverage directory: the lines it credits, and the shards of the read-gap pass."""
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

    def test_a_kind_with_exactly_the_minimum_gets_a_shard(self):
        self.assertEqual("# Read-gap shards\n\n"
                         "## gap-1 (full: correctness)\n\n- lib.go: correctness 1-30\n\nTotal: 30 lines.\n\n",
                         self.gaps("", "--min-lines", "30", "--full-axes", "correctness", "--path-axes", ""))

    def test_the_shards_of_a_kind_have_near_equal_sizes(self):
        self.assertEqual("# Read-gap shards\n\n"
                         "## gap-1 (full: correctness)\n\n- lib.go: correctness 1-15\n\nTotal: 15 lines.\n\n"
                         "## gap-2 (full: correctness)\n\n- lib.go: correctness 16-30\n\nTotal: 15 lines.\n\n",
                         self.gaps("", "--full-size", "20", "--full-axes", "correctness", "--path-axes", ""))


class ReportTest(unittest.TestCase):
    """The counts and the shards for a map of two code files and one test file."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)
        os.mkdir(os.path.join(self.dir, "axes"))
        self.write("map.md", "# Code map\n\n## src/lib.go (+30)\n\nAdded: 1-30\n\n"
                             "## src/util.go (+10)\n\nAdded: 1-10\n\n"
                             "## Tests\n\n- src/lib_test.go (+5), added 1-5\n")

    def write(self, path, content):
        full = os.path.join(self.dir, path)
        with open(full, "w", encoding="utf-8") as fh:
            fh.write(content)
        return full

    def run_script(self, *args):
        result = subprocess.run([sys.executable, SCRIPT, "--map", os.path.join(self.dir, "map.md"), "--coverage",
                                 os.path.join(self.dir, "axes"), *args], capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr)
        return result

    def counts(self, result, axis):
        """Return the Added, Read, Scanned only, and Unread cells of the axis."""
        line = next(line for line in result.stdout.splitlines() if line.startswith(f"| {axis} |"))
        return [cell.strip() for cell in line.strip("|").split("|")][1:]

    def test_an_entry_credits_lines_by_its_form(self):
        for name, entry, expected in (
                ("a range list", "src/lib.go: 1-9, 12", ["40", "10", "0", "30 (75%)"]),
                ("lines outside the added ones", "src/lib.go: 21-90", ["40", "10", "0", "30 (75%)"]),
                ("the whole file", "src/lib.go: all added lines", ["40", "30", "0", "10 (25%)"]),
                ("none", "src/lib.go: none", ["40", "0", "0", "40 (100%)"]),
                ("a search", "src/lib.go: scanned 1-10 for `TODO`", ["40", "0", "10", "30 (75%)"]),
                ("a search of the whole file", "src/lib.go: scanned all for `TODO`", ["40", "0", "30", "10 (25%)"]),
                ("reading and a search", "src/lib.go: 1-10; scanned 5-20 for `TODO`", ["40", "10", "10", "20 (50%)"]),
                ("two files", "src/lib.go: 1-10; src/util.go: all", ["40", "20", "0", "20 (50%)"]),
                ("a shorter path", "util.go: all", ["40", "10", "0", "30 (75%)"])):
            with self.subTest(name):
                self.write("axes/correctness-coverage.md", f"## correctness\n\n- {entry}\n")
                result = self.run_script("--axis", "correctness")
                self.assertEqual((expected, ""), (self.counts(result, "correctness"), result.stderr))

    def test_an_entry_that_credits_no_line_is_reported_on_stderr(self):
        for name, item, report in (
                ("a limited all", "src/lib.go: all (except 20-30)", "1 coverage entries have a part that is not"),
                ("a file outside the map", "src/other.go: all", "1 entries name a file that is not a code or test"),
                ("no ranges", "src/lib.go was read in full", "1 list items of a coverage section are not")):
            with self.subTest(name):
                self.write("axes/correctness-coverage.md", f"## correctness\n\n- {item}\n")
                result = self.run_script("--axis", "correctness")
                self.assertEqual(["40", "0", "0", "40 (100%)"], self.counts(result, "correctness"))
                self.assertIn(report, result.stderr)

    def test_a_short_name_that_two_files_share_credits_neither_and_is_reported_on_stderr(self):
        self.write("map.md", "# Code map\n\n## a/lib.go (+3)\n\nAdded: 1-3\n\n## b/lib.go (+3)\n\nAdded: 1-3\n\n")
        self.write("axes/correctness-coverage.md", "## correctness\n\n- lib.go: all\n")
        result = self.run_script("--axis", "correctness")
        self.assertEqual(["6", "0", "0", "6 (100%)"], self.counts(result, "correctness"))
        self.assertIn("1 entries name a file that is not a code or test file of the map, such as lib.go",
                      result.stderr)

    def test_entries_for_one_file_in_two_coverage_files_add_up(self):
        self.write("axes/correctness--1-coverage.md", "## correctness\n\n- src/lib.go: 1-10\n")
        self.write("axes/correctness--2-coverage.md", "## correctness\n\n- src/lib.go: 11-20\n")
        self.assertEqual(["40", "20", "0", "20 (50%)"],
                         self.counts(self.run_script("--axis", "correctness"), "correctness"))

    def test_the_report_lists_the_unread_and_the_scanned_ranges_of_each_file(self):
        self.write("axes/correctness-coverage.md", "## correctness\n\n"
                                                   "- src/lib.go: 1-10; scanned 21-30 for `TODO`\n- src/util.go: all\n")
        result = self.run_script("--axis", "correctness")
        self.assertEqual("\n- src/lib.go (10 unread): unread 11-20; scanned 21-30\n",
                         result.stdout.split("## correctness\n")[1])

    def test_without_an_axis_the_report_covers_every_axis_that_reads_function_bodies(self):
        lines = self.run_script().stdout.splitlines()
        rows = lines[lines.index("| --- | ---: | ---: | ---: | ---: |") + 1:lines.index("## correctness") - 1]
        self.assertEqual(["correctness", "tests", "security", "reliability", "performance", "telemetry", "simplicity",
                          "concurrency-lifecycle"], [line.split(" | ")[0].strip("| ") for line in rows])

    def test_a_test_file_entry_that_names_the_code_it_uses_keeps_its_added_lines(self):
        for added, count in (("1-5", "5"), ("1-5, 9", "6")):
            with self.subTest(added):
                self.write("map.md", "# Code map\n\n## Tests\n\n"
                                     f"- src/lib_test.go (+{count}), added {added}: uses declarations of src/lib.go\n")
                self.assertEqual([count, "0", "0", f"{count} (100%) (no coverage)"],
                                 self.counts(self.run_script("--axis", "tests"), "tests"))

    def test_the_test_files_count_only_for_the_tests_axis(self):
        self.write("axes/group-1-coverage.md", "## tests\n\n- src/lib_test.go: all\n\n"
                                               "## correctness\n\n- src/lib_test.go: all\n")
        result = self.run_script("--axis", "tests", "--axis", "correctness")
        self.assertEqual([["45", "5", "0", "40 (89%)"], ["40", "0", "0", "40 (100%)"]],
                         [self.counts(result, "tests"), self.counts(result, "correctness")])

    def test_a_checklist_section_is_not_coverage(self):
        self.write("axes/tests-coverage.md", "## tests checklist\n\n- src/lib.go: all\n")
        result = self.run_script("--axis", "tests")
        self.assertEqual((["45", "0", "0", "45 (100%) (no coverage)"], ""),
                         (self.counts(result, "tests"), result.stderr))

    def test_a_seam_section_counts_for_the_axes_that_have_shards(self):
        self.write("axes/security--1-coverage.md", "## security\n\n- src/util.go: 1-5\n")
        self.write("axes/seams-coverage.md", "## Reader and writer\n\n- src/lib.go: 1-10\n")
        result = self.run_script("--axis", "security", "--axis", "correctness")
        self.assertEqual([["40", "15", "0", "25 (62%)"], ["40", "0", "0", "40 (100%) (no coverage)"]],
                         [self.counts(result, "security"), self.counts(result, "correctness")])

    def test_the_seam_axes_option_names_the_axes_a_seam_section_counts_for(self):
        self.write("axes/security--1-coverage.md", "## security\n\n- src/util.go: 1-5\n")
        self.write("axes/seams-coverage.md", "## Reader and writer\n\n- src/lib.go: 1-10\n")
        result = self.run_script("--axis", "security", "--axis", "correctness", "--seam-axes", "correctness")
        self.assertEqual([["40", "5", "0", "35 (88%)"], ["40", "10", "0", "30 (75%)"]],
                         [self.counts(result, "security"), self.counts(result, "correctness")])

    def test_a_scanned_line_needs_a_full_reader_and_no_path_reader(self):
        entry = "- src/lib.go: 1-10; scanned 11-20 for `TODO`\n- src/util.go: all\n"
        self.write("axes/all-coverage.md", f"## correctness\n\n{entry}\n## performance\n\n{entry}")
        result = self.run_script("--gaps", "--full-axes", "correctness", "--path-axes", "performance")
        self.assertEqual("# Read-gap shards\n\n"
                         "## gap-1 (full: correctness)\n\n- src/lib.go: correctness 11-30\n\nTotal: 20 lines.\n\n"
                         "## gap-2 (path: performance)\n\n- src/lib.go: performance 21-30\n\nTotal: 10 lines.\n\n",
                         result.stdout)

    def test_the_gap_shards_follow_the_plan_up_to_the_maximum(self):
        plan = self.write("PLAN.md", "1. src/util.go\n2. src/lib.go\n")
        result = self.run_script("--gaps", "--plan", plan, "--full-axes", "correctness", "--path-axes", "",
                                 "--full-size", "20", "--max-shards", "1")
        self.assertEqual("# Read-gap shards\n\n"
                         "## gap-1 (full: correctness)\n\n"
                         "- src/util.go: correctness 1-10\n- src/lib.go: correctness 1-10\n\n"
                         "Total: 20 lines.\n\n"
                         "## Not assigned\n\n- full kind: 20 lines in src/lib.go\n", result.stdout)

    def test_a_file_ranks_where_the_plan_names_its_whole_path(self):
        self.write("map.md", "# Code map\n\n## main.go (+1)\n\nAdded: 1\n\n## util.go (+1)\n\nAdded: 1\n\n")
        for name, plan, expected in (
                ("another file ends with the path", "pkg/auth/main.go, util.go, main.go", ["util.go", "main.go"]),
                ("another file starts with the path", "main.go.tmpl, util.go, main.go", ["util.go", "main.go"]),
                ("another file name ends with the file name", "my-main.go, util.go, main.go", ["util.go", "main.go"]),
                ("the plan never names the path", "pkg/auth/main.go, util.go", ["util.go", "main.go"]),
                ("a path in a table cell", "| api | util.go, main.go | 2 |", ["util.go", "main.go"]),
                ("a path with line ranges", "util.go:1-9; main.go 1-9", ["util.go", "main.go"]),
                ("a path in a code span at the end of a sentence", "First `util.go`, then main.go.",
                 ["util.go", "main.go"]),
                ("a path from the current directory", "./util.go, ./main.go", ["util.go", "main.go"])):
            with self.subTest(name):
                result = self.run_script("--gaps", "--plan", self.write("PLAN.md", plan + "\n"), "--full-axes",
                                         "correctness", "--path-axes", "")
                self.assertEqual(expected, [line[2:].split(":")[0] for line in result.stdout.splitlines()
                                            if line.startswith("- ")])


if __name__ == "__main__":
    unittest.main()
