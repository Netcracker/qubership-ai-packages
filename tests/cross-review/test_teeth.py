"""teeth.py against a throwaway suite, driven through its command line: the verdict it gives a revert, the runs it
refuses to read, and the bytes it puts back."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "..", "agent-packages", "cross-review", ".apm", "skills",
                      "cross-review", "scripts", "teeth.py")

# A suite of named tests, each failing "always", "never", or "when-broken" (when app.txt holds the word broken). It
# copies the app.txt it read to seen.bin, writes a JUnit report, and exits 1 when a test failed, or with the exit code
# rules.json forces.
SUITE = """
import json, os
rules = json.load(open("rules.json"))
app = open("app.txt", "rb").read()
open("seen.bin", "wb").write(app)
broken = b"broken" in app
cases = []
for name, when in rules["tests"].items():
    fails = when == "always" or (when == "when-broken" and broken)
    cases.append('<testcase name="%s">%s</testcase>' % (name, "<failure/>" if fails else ""))
os.makedirs("reports", exist_ok=True)
open("reports/TEST-suite.xml", "w").write("<testsuite>%s</testsuite>" % "".join(cases))
raise SystemExit(rules.get("exit", 1 if any("failure" in c for c in cases) else 0))
"""


class TeethTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)
        self.write("suite.py", SUITE.encode())

    def write(self, name, data):
        with open(os.path.join(self.dir, name), "wb") as f:
            f.write(data)

    def read(self, name):
        with open(os.path.join(self.dir, name), "rb") as f:
            return f.read()

    def teeth(self, rules, expect=None, find="fixed", replace="broken", edits=None, glob="reports/TEST-*.xml"):
        """Run teeth.py with one revert of app.txt, by default "fixed" to "broken"; return (exit code, stdout)."""
        self.write("rules.json", json.dumps(rules).encode())
        revert = {"id": "F-001", "edits": edits or [{"file": "app.txt", "find": find, "replace": replace}]}
        if expect:
            revert["expect"] = expect
        config = {"command": [sys.executable, "suite.py"], "results_glob": glob, "reverts": [revert]}
        return self.invoke(config)

    def invoke(self, config, *args):
        self.write("teeth.json", json.dumps(config).encode())
        options = list(args) if "--dir" in args else ["--config", "teeth.json", *args]
        proc = subprocess.run([sys.executable, os.path.abspath(SCRIPT), *options], cwd=self.dir,
                              capture_output=True, encoding="utf-8")
        return proc.returncode, proc.stdout + proc.stderr

    def reports(self, baseline, reverted, expect=None):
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
                code, out = self.reports(files, [valid])
                self.assertEqual(2, code, out)
                self.assertIn("baseline: NO RESULT", out)

    def test_only_a_test_that_passed_can_demonstrate_the_regression(self):
        passed = '<testcase classname="A" name="check"/>'
        failed = '<testcase classname="A" name="check"><failure/></testcase>'
        skipped = '<testcase classname="A" name="check"><skipped/></testcase>'
        other = '<testcase classname="B" name="check"/>'
        other_error = '<testcase classname="B" name="check"><error/></testcase>'
        for before, after, expect, result in [
            (other, other + failed, None, "NO TEETH"),
            (other + skipped, other + failed, ["A.check"], "NO TEETH"),
            (passed, passed, None, "NO TEETH"),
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
                code, out = self.reports([valid], files)
                self.assertEqual(1, code, out)
                self.assertIn("F-001: NO RESULT", out)
                self.assertIn(reason, out)

    def test_invalid_requests_stop_before_running_the_suite(self):
        self.write("app.txt", b"fixed")
        self.write("rules.json", b'{"tests": {"regression":"when-broken"}}')
        edit = {"file": "app.txt", "find": "fixed", "replace": "broken"}
        revert = {"id": "one", "edits": [edit]}
        for reason, reverts, args in [
            ("absent", [revert], ["--only", "absent"]),
            ("absent", [revert], ["--only", "one", "--only", "absent"]),
            ("no revert", [], []),
            ("duplicate", [revert, revert], []),
            ("expects", [dict(revert, expects=["unrelated"])], []),
            ("expect", [dict(revert, expect=[])], []),
            ("match", [dict(revert, edits=[dict(edit, match="fixed")])], []),
        ]:
            with self.subTest(reason=reason, args=args):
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
        self.write("checks/fix.json", b'{"edits":[{"file":"app.txt","find":"fixed","replace":"broken"}]}')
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
        code, out = self.teeth({"tests": {"regression": "when-broken"}},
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
                self.assertEqual(reverted, self.read("seen.bin"), "app.txt during the revert")
                self.assertEqual(original, self.read("app.txt"), "app.txt after the restore")

    def test_an_expected_test_that_already_fails_with_the_fix_in_place_is_partial(self):
        self.write("app.txt", b"fixed\n")
        code, out = self.teeth({"tests": {"regression": "always", "unrelated": "when-broken"}},
                               expect=["regression"])
        self.assertEqual((1, "PARTIAL"), (code, out.splitlines()[-1].split()[0]), out)
        self.assertIn("regression already fails with the fix in place", out)

    def test_a_failing_exit_with_no_failed_test_gives_the_baseline_no_result(self):
        self.write("app.txt", b"fixed\n")
        code, out = self.teeth({"tests": {"regression": "when-broken"}, "exit": 3})
        self.assertEqual(2, code, out)
        self.assertIn("baseline: NO RESULT — exit 3, no failed test in the reports", out)

    def test_a_failing_exit_with_a_failed_test_gives_the_baseline_that_failure(self):
        self.write("app.txt", b"fixed\n")
        code, out = self.teeth({"tests": {"flaky": "always", "regression": "when-broken"}}, expect=["regression"])
        self.assertEqual(0, code, out)
        self.assertIn("baseline: 1 already failing, discounted from every verdict: ['flaky']", out)


if __name__ == "__main__":
    unittest.main()
