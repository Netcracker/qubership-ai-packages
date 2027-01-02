"""teeth.py against a throwaway suite, driven through its command line: the verdict it gives a revert, the runs it
refuses to read, and the bytes the suite sees."""
import json
import os
import signal
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "..", "agent-packages", "cross-review", ".apm", "skills",
                      "cross-review", "scripts", "teeth.py")

# A suite of named tests, each failing "always", "never", or "when-broken" (when app.txt holds the word broken). It
# copies the app.txt it read to seen.bin, writes a JUnit report, and exits 1 when a test failed, or with the exit code
# rules.json forces.
SUITE = """
import json, os, sys
rules = json.load(open("rules.json"))
app = open("app.txt", "rb").read()
if len(sys.argv) > 1:
    open(sys.argv[1], "wb").write(app)
broken = b"broken" in app
cases = []
for name, when in rules["tests"].items():
    fails = when == "always" or (when == "when-broken" and broken)
    cases.append('<testcase name="%s">%s</testcase>' % (name, "<failure/>" if fails else ""))
os.makedirs("reports", exist_ok=True)
open("reports/TEST-suite.xml", "w").write("<testsuite>%s</testsuite>" % "".join(cases))
raise SystemExit(rules.get("exit", 1 if any("failure" in c for c in cases) else 0))
"""


# A stand-in for a Gradle launcher: it records its arguments in the file $ARGS_OUT names and writes a passing JUnit
# report.
FAKE_LAUNCHER = """#!%s
import json, os, sys
json.dump(sys.argv[1:], open(os.environ["ARGS_OUT"], "w"))
os.makedirs("reports", exist_ok=True)
open("reports/TEST-suite.xml", "w").write('<testsuite><testcase name="t"/></testsuite>')
""" % sys.executable


class TeethTest(unittest.TestCase):
    def setUp(self):
        self.env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        self.scratch = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.scratch)
        self.dir = os.path.join(self.scratch, "candidate")
        os.mkdir(self.dir)
        self.seen = Path(self.scratch, "seen.bin")
        self.write("suite.py", SUITE.encode())

    def write(self, name, data):
        with open(os.path.join(self.dir, name), "wb") as f:
            f.write(data)

    def read(self, name):
        with open(os.path.join(self.dir, name), "rb") as f:
            return f.read()

    def teeth(self, rules, expect, find="fixed", replace="broken", edits=None, glob="reports/TEST-*.xml"):
        """Run one revert of app.txt and return the exit code and combined output."""
        self.write("rules.json", json.dumps(rules).encode())
        revert = {"id": "F-001", "expect": expect,
                  "edits": edits or [{"file": "app.txt", "find": find, "replace": replace}]}
        config = {"command": [sys.executable, "suite.py", str(self.seen)], "results_glob": glob,
                  "reverts": [revert]}
        return self.invoke(config)

    def invoke(self, config, *args):
        self.write("teeth.json", json.dumps(config).encode())
        options = list(args) if "--dir" in args else ["--config", "teeth.json", *args]
        proc = subprocess.run([sys.executable, os.path.abspath(SCRIPT), *options], cwd=self.dir,
                              env=dict(self.env, TMPDIR=self.scratch), capture_output=True, encoding="utf-8")
        return proc.returncode, proc.stdout + proc.stderr

    def reports(self, baseline, reverted, expect):
        self.write("app.txt", b"fixed")
        self.write("suite.py", b"""
import json
from pathlib import Path
reports = json.loads(Path("rules.json").read_text())
contents = reports["baseline" if Path("app.txt").read_bytes() == b"fixed" else "reverted"]
for index, xml in enumerate(contents):
    Path(f"TEST-{index}.xml").write_text(xml)
""")
        self.write("TEST-previous.xml", b'<testsuite><testcase name="old"/></testsuite>')
        os.utime(os.path.join(self.dir, "TEST-previous.xml"), (1, 1))
        return self.teeth({"baseline": baseline, "reverted": reverted}, expect, glob="TEST-*.xml")

    def test_unusable_baseline_reports_cannot_establish_a_pass(self):
        valid = '<testsuite><testcase name="test"/></testsuite>'
        for files in [[], ["<truncated"], [valid, "<truncated"], ["<testsuite/>"],
                      ['<testsuite><testcase name="test"><skipped/></testcase></testsuite>']]:
            with self.subTest(files=files):
                code, out = self.reports(files, [valid], ["test"])
                self.assertEqual(2, code, out)
                self.assertIn("baseline: NO RESULT", out)

    def test_only_a_test_that_passed_can_demonstrate_the_regression(self):
        passed = '<testcase classname="A" name="check"/>'
        failed = '<testcase classname="A" name="check"><failure/></testcase>'
        skipped = '<testcase classname="A" name="check"><skipped/></testcase>'
        other = '<testcase classname="B" name="check"/>'
        other_error = '<testcase classname="B" name="check"><error/></testcase>'
        for before, after, expect, result in [
            (other, other + failed, ["A.check"], "NO TEETH"),
            (other + skipped, other + failed, ["A.check"], "NO TEETH"),
            (passed, passed, ["A.check"], "NO TEETH"),
            (passed, failed, ["check"], "teeth"),
            (passed + other_error, failed + other_error, ["A.check"], "teeth"),
            (passed + other, failed + other, ["check"], "PARTIAL"),
            (passed + other, failed, ["check"], "PARTIAL"),
            (passed + other, failed + other, ["B.check"], "PARTIAL"),
            (passed + other, failed + other_error, ["B.check"], "teeth"),
        ]:
            with self.subTest(before=before, after=after, expect=expect):
                code, out = self.reports([f"<testsuite>{before}</testsuite>"],
                                         [f"<testsuite>{after}</testsuite>"], expect)
                self.assertEqual(0 if result == "teeth" else 1, code, out)
                self.assertIn(f"F-001: {result} —", out)

    def test_revert_must_write_a_fresh_readable_report(self):
        valid = '<testsuite><testcase name="test"/></testsuite>'
        for files, reason in [([], "no report written"), (["<truncated"], "TEST-0.xml")]:
            with self.subTest(files=files):
                code, out = self.reports([valid], files, ["test"])
                self.assertEqual(1, code, out)
                self.assertIn("F-001: NO RESULT", out)
                self.assertIn(reason, out)

    def test_canceling_a_revert_never_changes_the_live_file(self):
        self.write("app.txt", b"fixed")
        self.write("suite.py", b"""
import os, pathlib, signal
if pathlib.Path("app.txt").read_bytes() == b"broken":
    os.kill(os.getppid(), signal.SIGTERM)
else:
    pathlib.Path("TEST.xml").write_text('<testsuite><testcase name="test"/></testsuite>')
""")
        code, out = self.teeth({}, expect=["test"], glob="TEST.xml")
        self.assertEqual(-signal.SIGTERM, code, out)
        self.assertEqual(b"fixed", self.read("app.txt"))

    def test_timed_out_suite_cannot_supply_a_verdict(self):
        self.write("app.txt", b"fixed")
        self.write("suite.py", b"""
from pathlib import Path
import time
Path("TEST.xml").write_text('<testsuite><testcase name="test"/></testsuite>')
if Path("app.txt").read_bytes() == b"broken":
    time.sleep(2)
""")
        code, out = self.invoke({"command": [sys.executable, "suite.py"], "results_glob": "TEST.xml",
                                 "timeout": 1, "reverts": [{"id": "slow", "expect": ["test"], "edits": [
                                     {"file": "app.txt", "find": "fixed", "replace": "broken"}]}]})
        self.assertEqual(1, code, out)
        self.assertIn("slow: NO RESULT", out)
        self.assertIn("timed out", out)
        self.assertEqual(b"fixed", self.read("app.txt"))

    def test_restoring_from_git_includes_added_and_deleted_files_in_the_selected_repo(self):
        selected = os.path.join(self.scratch, "selected")
        os.mkdir(selected)

        def git(*args):
            subprocess.run(["git", "-C", selected, *args], env=self.env, capture_output=True, check=True)

        git("init")
        old, new = Path(selected, "old.txt"), Path(selected, "new.txt")
        old.write_text("old")
        tracked = Path(selected, "tracked.txt")
        tracked.write_text("previous")
        git("add", "old.txt", "tracked.txt")
        git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-m", "initial")
        old.unlink()
        new.write_text("new")
        tracked.write_text("candidate")
        Path(selected, ".gitignore").write_text("*.tmp\n")
        Path(selected, "staged.tmp").write_text("staged")
        git("add", "-f", "staged.tmp")
        Path(selected, "ignored.tmp").touch()
        Path(selected, "suite.py").write_text("""
from pathlib import Path
assert Path("staged.tmp").read_text() == "staged"
assert not Path("ignored.tmp").exists()
assert not Path("marker").exists()
Path("marker").touch()
old, new = Path("old.txt"), Path("new.txt")
if old.exists():
    assert old.read_text() == "old" and not new.exists()
    assert Path("tracked.txt").read_text() == "previous"
    result = "<failure/>"
else:
    assert new.read_text() == "new"
    assert Path("tracked.txt").read_text() == "candidate"
    result = ""
Path("TEST.xml").write_text(f'<testsuite><testcase name="test">{result}</testcase></testsuite>')
""")
        shared = {"command": [sys.executable, "suite.py"], "results_glob": "TEST.xml"}
        revert = {"expect": ["test"], "restore_from": "HEAD", "paths": ["old.txt", "new.txt", "tracked.txt"]}
        os.mkdir(os.path.join(self.dir, "checks"))
        self.write("checks/_config.json", json.dumps(shared).encode())
        for name in ("first", "second"):
            self.write(f"checks/{name}.json", json.dumps(revert).encode())
        code, out = self.invoke({}, "--dir", "checks", "--repo", selected, "--all")
        self.assertEqual(0, code, out)
        for name in ("first", "second"):
            self.assertIn(f"{name}: teeth", out)
        self.assertFalse(old.exists(), old)
        self.assertEqual("new", new.read_text())
        self.assertEqual("candidate", tracked.read_text())
        marker = Path(selected, "marker")
        self.assertFalse(marker.exists(), marker)
        invalid = dict(revert, id="bad", restore_from="no-such-ref", paths=["new.txt"])
        code, out = self.invoke(dict(shared, reverts=[invalid]), "--repo", selected)
        self.assertNotEqual(0, code, out)
        self.assertIn("no-such-ref", out)

    def test_invalid_requests_stop_before_running_the_suite(self):
        self.write("app.txt", b"fixed")
        self.write("rules.json", b'{"tests": {"regression":"when-broken"}}')
        edit = {"file": "app.txt", "find": "fixed", "replace": "broken"}
        revert = {"id": "one", "expect": ["regression"], "edits": [edit]}
        unnamed = {"id": "one", "edits": [edit]}
        for reason, reverts, args in [
            ("absent", [revert], ["--only", "absent"]),
            ("absent", [revert], ["--only", "one", "--only", "absent"]),
            ("no revert", [], []),
            ("duplicate", [revert, revert], []),
            ("expects", [dict(revert, expects=["unrelated"])], []),
            ("one: expect must list the tests", [unnamed], []),
            ("one: expect must list the tests", [unnamed], ["--baseline-only"]),
            ("one: expect must list the tests", [unnamed, dict(revert, id="two")], ["--only", "two"]),
            ("one: expect must list the tests", [dict(revert, expect=[])], []),
            ("one: expect must list the tests", [dict(revert, expect="regression")], []),
            ("match", [dict(revert, edits=[dict(edit, match="fixed")])], []),
            ("repository-relative", [dict(revert, edits=[dict(edit, file="../app.txt")])], []),
            ("repository-relative", [dict(revert, paths=[self.dir], restore_from="HEAD")], []),
        ]:
            with self.subTest(reason=reason, reverts=reverts, args=args):
                code, out = self.invoke({"command": [sys.executable, "suite.py"],
                                         "results_glob": "reports/*.xml", "reverts": reverts}, *args)
                self.assertNotEqual(0, code, out)
                self.assertIn(reason, out)
                self.assertNotIn("baseline: running", out)

    def test_directory_baseline_needs_no_reverts_but_all_does(self):
        self.write("app.txt", b"fixed")
        self.write("rules.json", b'{"tests": {"regression":"when-broken"}}')
        os.mkdir(os.path.join(self.dir, "checks"))
        shared = {"command": [sys.executable, "suite.py"], "results_glob": "reports/*.xml"}
        self.write("checks/_config.json", json.dumps(shared).encode())
        code, out = self.invoke({}, "--dir", "checks", "--baseline-only")
        self.assertEqual(0, code, out)
        code, out = self.invoke({}, "--dir", "checks", "--all")
        self.assertNotEqual(0, code, out)
        self.write("checks/fix.json", b'{"expect":["regression"],'
                                      b'"edits":[{"file":"app.txt","find":"fixed","replace":"broken"}]}')
        code, out = self.invoke({}, "--dir", "checks", "--only", "fix")
        self.assertEqual(0, code, out)
        self.assertIn("fix: teeth", out)
        self.write("checks/_config.json", json.dumps(dict(shared, expects=[])).encode())
        code, out = self.invoke({}, "--dir", "checks", "--all")
        self.assertNotEqual(0, code, out)
        self.assertIn("expects", out)

    def test_a_revert_puts_back_the_original_bytes_of_a_crlf_file(self):
        self.write("app.txt", b"fixed\r\nsecond\r\n")
        code, out = self.teeth({"tests": {"regression": "when-broken"}}, expect=["regression"])
        self.assertEqual((0, "teeth"), (code, out.splitlines()[-1].split()[0]), out)
        self.assertEqual(b"fixed\r\nsecond\r\n", self.read("app.txt"))

    def test_a_revert_that_stops_at_an_unmatched_edit_puts_back_the_original_bytes(self):
        self.write("app.txt", b"fixed\r\nsecond\r\n")
        code, out = self.teeth({"tests": {"regression": "when-broken"}}, expect=["regression"],
                               edits=[{"file": "app.txt", "find": "fixed", "replace": "broken"},
                                      {"file": "app.txt", "find": "absent", "replace": "x"}])
        self.assertEqual((1, "PATCH"), (code, out.splitlines()[-1].split()[0]), out)
        self.assertEqual(b"fixed\r\nsecond\r\n", self.read("app.txt"))

    def test_a_line_break_in_an_edit_stands_for_whichever_ending_the_file_has(self):
        # (case, app.txt, find, replace, app.txt the suite reads during the revert)
        cases = [
            ("lf find, crlf file", b"keep\r\nfixed\r\nline\r\n", "fixed\nline", "broken\nline",
             b"keep\r\nbroken\r\nline\r\n"),
            ("lf find, lf file with a stray crlf line", b"stray\r\nfixed\nline\n", "fixed\nline", "broken\nline",
             b"stray\r\nbroken\nline\n"),
            ("lf find spanning mixed endings", b"fixed\r\nline\nend\n", "fixed\nline\nend", "broken\nline\nend",
             b"broken\r\nline\nend\n"),
            ("crlf written in replace", b"fixed\r\nline\r\n", "fixed\nline", "broken\r\nline",
             b"broken\r\nline\r\n"),
            ("replace adds a line to a single-line find", b"fixed\r\nline\r\n", "fixed", "broken\nextra",
             b"broken\r\nextra\r\nline\r\n"),
            ("replace adds a line to an unterminated last line", b"line\r\nfixed", "fixed", "broken\nextra",
             b"line\r\nbroken\r\nextra"),
        ]
        for case, original, find, replace, reverted in cases:
            with self.subTest(case):
                self.write("app.txt", original)
                code, out = self.teeth({"tests": {"regression": "when-broken"}}, expect=["regression"],
                                       find=find, replace=replace)
                self.assertEqual((0, "teeth"), (code, out.splitlines()[-1].split()[0]), out)
                self.assertEqual(reverted, self.seen.read_bytes(), "app.txt during the revert")
                self.assertEqual(original, self.read("app.txt"), "app.txt after the restore")

    def test_an_expected_test_that_already_fails_with_the_fix_in_place_is_partial(self):
        self.write("app.txt", b"fixed\n")
        code, out = self.teeth({"tests": {"regression": "always", "unrelated": "when-broken"}},
                               expect=["regression"])
        self.assertEqual((1, "PARTIAL"), (code, out.splitlines()[-1].split()[0]), out)
        self.assertIn("regression already fails with the fix in place", out)

    def test_a_failing_exit_with_no_failed_test_gives_the_baseline_no_result(self):
        self.write("app.txt", b"fixed\n")
        code, out = self.teeth({"tests": {"regression": "when-broken"}, "exit": 3}, expect=["regression"])
        self.assertEqual(2, code, out)
        self.assertIn("baseline: NO RESULT — exit 3, no failed test in the reports", out)

    def test_a_failing_exit_with_a_failed_test_gives_the_baseline_that_failure(self):
        self.write("app.txt", b"fixed\n")
        code, out = self.teeth({"tests": {"flaky": "always", "regression": "when-broken"}}, expect=["regression"])
        self.assertEqual(0, code, out)
        self.assertIn("baseline: 1 already failing, discounted from every verdict: ['flaky']", out)

    def arguments_seen(self, launcher, command):
        """Install FAKE_LAUNCHER under the name launcher on PATH, run the baseline of command, and return the
        arguments the launcher received."""
        bin_dir = os.path.join(self.scratch, "bin")
        os.makedirs(bin_dir, exist_ok=True)
        path = os.path.join(bin_dir, launcher)
        with open(path, "w", encoding="utf-8") as f:
            f.write(FAKE_LAUNCHER)
        os.chmod(path, 0o755)
        seen = os.path.join(self.scratch, "args.json")
        self.env = dict(self.env, PATH=bin_dir + os.pathsep + self.env["PATH"], ARGS_OUT=seen)
        self.write("app.txt", b"fixed")
        code, out = self.invoke({"command": command, "results_glob": "reports/*.xml"}, "--baseline-only")
        self.assertEqual(0, code, out)
        return json.loads(Path(seen).read_text())

    def test_the_installed_gradle_gets_the_freshness_arguments(self):
        self.assertEqual(["--quiet", "test", "--no-watch-fs", "--console=plain", "--rerun"],
                         self.arguments_seen("gradle", ["gradle", "--quiet", "test"]))

    def test_a_command_that_only_passes_a_gradle_path_is_left_as_it_is(self):
        self.assertEqual(["tests/gradle"], self.arguments_seen("lint-build", ["lint-build", "tests/gradle"]))
