"""render-ledger.py on small review.json files: the order of findings and of their groups, held findings with and
without open code findings, findings the change did not make, the fields of a previous finding, the not-checked line,
the section on recurring families, the retest line, empty fields, evidence links, the reproducer and suggestion blocks,
and the exit status for a file it cannot render."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import jsonschema

SKILL = os.path.join(os.path.dirname(__file__), "..", "..", "agent-packages", "review-delivery", ".apm", "skills",
                     "review-delivery")
SCRIPT = os.path.join(SKILL, "scripts", "render-ledger.py")


def finding(fid, severity, cls=None, gate="none", **extra):
    """Return a finding whose title is built from its id."""
    data = {"id": fid, "title": f"title {fid}", "kind": "defect", "severity": severity, "confidence": "high",
            "axis": "tests", "class": cls, "gate": gate, "location": None, "problem": "p",
            "proposed_solution": "s"}
    data.update(extra)
    return data


def older(fid, severity, disposition, **extra):
    return finding(fid, severity, origin="preexisting", disposition=disposition, **extra)


def stacked(fid, severity, **extra):
    return finding(fid, severity, origin="stack",
                   introduced_by={"commit": "c1", "request": "https://example.test/pr/0"}, **extra)


def family(rounds, recurring=True):
    return {"id": "FAM1", "name": "reload error kinds", "property": "Which fetch errors keep the old keys.",
            "sites": ["Keys.reload"], "recurring": recurring, "rounds": rounds}


def review(findings, **extra):
    data = {"schema_version": 1, "target": {"platform": "github", "url": "https://example.test/pr/1"},
            "revision": {"base": "b", "head": "h"}, "result": "request_changes", "findings": findings}
    data.update(extra)
    return data


# (name, review, index of the major finding that forbids the approval)
APPROVALS_BESIDE_A_MAJOR = (
    ("an approval beside a major", review([finding("F1", "nit"), finding("F2", "major")], result="approve"), 1),
    ("an approval beside a major marked as made by the change",
     review([finding("F1", "major", origin="change")], result="approve"), 0),
    ("an approval beside a major held until the code is settled",
     review([finding("F1", "major", gate="code_settled")], result="approve"), 0))


class SchemaTest(unittest.TestCase):
    def errors(self, data):
        """Return the path of each part of data that review.schema.json rejects."""
        with open(os.path.join(SKILL, "schema", "review.schema.json"), encoding="utf-8") as fh:
            schema = json.load(fh)
        return [list(e.absolute_path) for e in jsonschema.Draft202012Validator(schema).iter_errors(data)]

    def test_an_approval_beside_a_major_the_change_makes_is_rejected_at_that_finding(self):
        for name, data, n in APPROVALS_BESIDE_A_MAJOR:
            with self.subTest(name):
                self.assertEqual([["findings", n]], self.errors(data))
                self.assertEqual([], self.errors(dict(data, result="request_changes")))

    def test_an_approval_beside_a_major_the_change_did_not_make_is_accepted(self):
        self.assertEqual([], self.errors(review([older("F1", "major", "follow_up"), stacked("F2", "major")],
                                                result="approve")))


class RenderLedgerTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)

    def run_script(self, data, *output):
        src = os.path.join(self.dir, "review.json")
        with open(src, "w", encoding="utf-8") as fh:
            json.dump(data, fh)
        return subprocess.run([sys.executable, SCRIPT, src, *output], capture_output=True, text=True)

    def ledger(self, data):
        result = self.run_script(data)
        self.assertEqual(0, result.returncode, result.stderr)
        with open(os.path.join(self.dir, "ledger.md"), encoding="utf-8") as fh:
            return fh.read()

    def headings(self, data, prefix):
        return [line for line in self.ledger(data).splitlines() if line.startswith(prefix)]

    def test_findings_of_one_severity_are_ordered_by_the_number_in_their_id(self):
        data = review([finding("F10", "minor"), finding("F2", "minor"), finding("F1", "major")])
        self.assertEqual(["### F1 major: title F1 (tests)", "### F2 minor: title F2 (tests)",
                          "### F10 minor: title F10 (tests)"], self.headings(data, "### "))

    def test_findings_are_ordered_by_severity_before_the_number_in_their_id(self):
        data = review([finding("F1", "nit"), finding("F2", "minor"), finding("F3", "major")])
        self.assertEqual(["### F3 major: title F3 (tests)", "### F2 minor: title F2 (tests)",
                          "### F1 nit: title F1 (tests)"], self.headings(data, "### "))

    def test_groups_are_ordered_by_their_highest_severity_with_unclassed_findings_as_a_group(self):
        data = review([finding("F1", "major"), finding("F2", "nit", cls="C1"), finding("F3", "minor", cls="C2")],
                      classes=[{"id": "C1", "title": "nits"}, {"id": "C2", "title": "minors"}])
        self.assertEqual(["## Findings without a class", "## Class C2: minors", "## Class C1: nits"],
                         self.headings(data, "## "))

    def test_a_group_ranks_by_its_highest_severity_whichever_finding_has_it(self):
        data = review([finding("F1", "nit", cls="C1"), finding("F2", "major", cls="C1"),
                       finding("F3", "minor", cls="C2")],
                      classes=[{"id": "C2", "title": "minors"}, {"id": "C1", "title": "mixed"}])
        self.assertEqual(["## Class C1: mixed", "## Class C2: minors"], self.headings(data, "## "))

    def test_a_class_shows_its_root_cause(self):
        data = review([finding("F1", "minor", cls="C1")],
                      classes=[{"id": "C1", "title": "limits", "root_cause": "Two places read the limit."}])
        self.assertIn("## Class C1: limits\n\nRoot cause: Two places read the limit.\n\n### F1 ", self.ledger(data))

    def test_the_ledger_names_the_reviewed_revision(self):
        self.assertIn("https://example.test/pr/1 · revision 0123abc\n",
                      self.ledger(review([], revision={"base": "b", "head": "0123abc"})))

    def test_the_line_of_a_finding_says_where_it_is(self):
        for name, extra, expected in (
                ("an added line", {}, "`a.py:3`"),
                ("a range", {"end_line": 5}, "`a.py:3-5`"),
                ("a removed line", {"side": "old"}, "`a.py:3` (removed line)"),
                ("a line outside the diff", {"in_diff": False}, "`a.py:3` (outside the diff)")):
            with self.subTest(name):
                location = {"path": "a.py", "side": "new", "start_line": 3, "in_diff": True, **extra}
                self.assertIn(f"\n{expected} · Confidence: high\n",
                              self.ledger(review([finding("F1", "minor", location=location)])))

    def test_an_incomplete_review_shows_its_coverage_gap_in_place_of_the_counts(self):
        data = review([finding("F1", "minor")], result="review_incomplete", coverage_gap="src/big.sql was too large")
        self.assertIn("\nResult: REVIEW_INCOMPLETE\nCoverage: src/big.sql was too large\n", self.ledger(data))

    def test_open_questions_are_listed_as_needed_to_complete_the_review(self):
        data = review([], open_questions=["Which releases are supported?"])
        self.assertIn("## Needed to complete the review\n\n- Which releases are supported?\n", self.ledger(data))

    def test_the_ledger_goes_to_the_path_given_and_its_path_is_printed(self):
        path = os.path.join(self.dir, "named.md")
        result = self.run_script(review([]), path)
        self.assertEqual((0, path + "\n"), (result.returncode, result.stdout), result.stderr)
        self.assertEqual(["named.md", "review.json"], sorted(os.listdir(self.dir)))

    def test_a_field_with_a_value_the_ledger_cannot_use_is_named_and_no_ledger_is_written(self):
        untitled = finding("F2", "minor")
        del untitled["title"]
        deferred = {"thread_url": "https://example.test/t/1", "status": "scope_deferred", "reason": "later."}
        for name, data, field in (
                ("an unknown result", review([], result="rejected"), "result"),
                ("an incomplete review without its gap", review([], result="review_incomplete"), "coverage_gap"),
                ("a finding without a title", review([finding("F1", "nit"), untitled]), "findings[1]: missing 'title'"),
                ("an unknown severity", review([finding("F1", "blocker")]), "findings[0].severity"),
                ("an unknown gate", review([finding("F1", "minor", gate="later")]), "findings[0].gate"),
                ("an unknown origin", review([finding("F1", "minor", origin="base")]), "findings[0].origin"),
                *((name, data, f"findings[{n}].severity") for name, data, n in APPROVALS_BESIDE_A_MAJOR),
                ("two findings with one id", review([finding("F1", "minor"), finding("F2", "nit"),
                                                     finding("F1", "nit")]), "findings[2].id"),
                ("a deferral without its issue", review([], previous_findings=[deferred]),
                 "previous_findings[0].follow_up_url"),
                ("a deferral whose issue is null", review([], previous_findings=[dict(deferred, follow_up_url=None)]),
                 "previous_findings[0].follow_up_url")):
            with self.subTest(name):
                result = self.run_script(data)
                self.assertEqual((2, f"render-ledger: {field}"), (result.returncode, result.stderr[:15 + len(field)]))
                self.assertFalse(os.path.exists(os.path.join(self.dir, "ledger.md")), "a ledger was written")

    def test_a_branch_request_is_held_while_a_major_code_finding_is_open(self):
        data = review([finding("F1", "major"), finding("F2", "nit", gate="code_settled")])
        self.assertEqual(["## Findings without a class", "### F1 major: title F1 (tests)",
                          "## Held until the code is settled", "### F2 nit: title F2 (tests)"],
                         self.headings(data, "##"))

    def test_a_branch_request_is_not_held_when_only_a_minor_remains(self):
        data = review([finding("F1", "minor"), finding("F2", "nit", gate="code_settled")], result="approve")
        self.assertEqual(["## Findings without a class", "### F1 minor: title F1 (tests)",
                          "### F2 nit: title F2 (tests)"], self.headings(data, "##"))

    def test_a_branch_request_is_not_held_when_only_nits_remain(self):
        data = review([finding("F1", "nit"), finding("F2", "nit", gate="code_settled")])
        self.assertEqual(["## Findings without a class", "### F1 nit: title F1 (tests)",
                          "### F2 nit: title F2 (tests)"], self.headings(data, "##"))

    def test_an_unaccepted_fix_continued_as_a_nit_does_not_hold_a_branch_request(self):
        data = review([finding("F1", "nit"), finding("F2", "nit", gate="code_settled")], previous_findings=[{
            "thread_url": "https://example.test/t/1", "status": "fix_not_accepted", "reason": "still there.",
            "finding_id": "F1"}])
        self.assertEqual(["## Findings without a class", "### F1 nit: title F1 (tests)",
                          "### F2 nit: title F2 (tests)", "## Previous findings"], self.headings(data, "##"))

    def test_an_unaccepted_fix_without_a_finding_holds_a_branch_request(self):
        data = review([finding("F2", "nit", gate="code_settled")], previous_findings=[{
            "thread_url": "https://example.test/t/1", "status": "fix_not_accepted", "reason": "still there."}])
        self.assertEqual(["## Held until the code is settled", "### F2 nit: title F2 (tests)", "## Previous findings"],
                         self.headings(data, "##"))

    def test_an_unaccepted_fix_naming_a_finding_not_in_the_file_holds_a_branch_request(self):
        data = review([finding("F2", "nit", gate="code_settled")], previous_findings=[{
            "thread_url": "https://example.test/t/1", "status": "fix_not_accepted", "reason": "still there.",
            "finding_id": "F9"}])
        self.assertEqual(["## Held until the code is settled", "### F2 nit: title F2 (tests)", "## Previous findings"],
                         self.headings(data, "##"))

    def test_a_previous_finding_keeps_its_replies_and_follow_up(self):
        data = review([], result="approve", previous_findings=[{
            "thread_url": "https://example.test/t/1", "status": "scope_deferred", "reason": "moved to a follow-up.",
            "reply_urls": ["https://example.test/r/1"], "follow_up_url": "https://example.test/issue/9"}])
        self.assertIn("- https://example.test/t/1: scope_deferred; moved to a follow-up. "
                      "Replies: https://example.test/r/1. Follow-up: https://example.test/issue/9.",
                      self.ledger(data).splitlines())

    def test_accepted_fixes_share_one_line_of_links_after_the_other_statuses(self):
        data = review([], result="approve", previous_findings=[
            {"thread_url": "https://example.test/t/1", "status": "fix_accepted", "reason": "long recheck one."},
            {"thread_url": "https://example.test/t/2", "status": "withdrawn", "reason": "the claim was wrong."},
            {"thread_url": "https://example.test/t/3", "status": "fix_accepted", "reason": "long recheck three."}])
        ledger = self.ledger(data)
        self.assertIn("- https://example.test/t/2: withdrawn; the claim was wrong.\n"
                      "- fix_accepted (2): [1](https://example.test/t/1), [2](https://example.test/t/3).\n",
                      ledger)
        self.assertNotIn("long recheck", ledger)

    def test_previous_findings_sent_in_one_review_body_are_told_apart_by_their_earlier_ids(self):
        body = "https://example.test/review/1"
        data = review([finding("F50", "minor")], previous_findings=[
            {"thread_url": body, "previous_id": "F40", "status": "fix_accepted", "reason": "fixed."},
            {"thread_url": body, "previous_id": "F50", "status": "fix_not_accepted", "reason": "still there.",
             "finding_id": "F50"}])
        self.assertIn(f"- F50, {body}: fix_not_accepted (continued by F50); still there.\n"
                      f"- fix_accepted (1): [F40]({body}).\n", self.ledger(data))

    def test_the_result_line_counts_only_the_findings_the_change_makes(self):
        data = review([finding("F1", "minor"), older("F2", "major", "follow_up"), stacked("F3", "major"),
                       older("F4", "major", "extend_scope")], result="approve")
        self.assertIn("Result: APPROVE (0 major, 1 minor, 0 nit)", self.ledger(data))

    def test_findings_the_change_did_not_make_get_their_own_sections(self):
        data = review([finding("F1", "minor"), older("F2", "major", "follow_up"), stacked("F3", "major"),
                       older("F4", "minor", "extend_scope"),
                       older("F5", "nit", "extend_scope", follow_up_url="https://example.test/issues/9")])
        self.assertEqual(["## Findings without a class", "### F1 minor: title F1 (tests)",
                          "### F4 minor, pre-existing: title F4 (tests)", "## Older than this change",
                          "### F2 major, pre-existing: title F2 (tests)",
                          "### F5 nit, pre-existing: title F5 (tests)", "## Made by other requests",
                          "### F3 major: title F3 (tests)"],
                         [line for line in self.ledger(data).splitlines() if line.startswith("##")])

    def test_an_older_defect_left_to_a_follow_up_does_not_hold_a_branch_request(self):
        data = review([older("F1", "major", "follow_up"), stacked("F2", "major"),
                       finding("F3", "nit", gate="code_settled")])
        self.assertEqual(["## Findings without a class", "### F3 nit: title F3 (tests)", "## Older than this change",
                          "### F1 major, pre-existing: title F1 (tests)", "## Made by other requests",
                          "### F2 major: title F2 (tests)"], self.headings(data, "##"))

    def test_an_older_defect_proposed_for_this_change_does_not_hold_a_branch_request(self):
        data = review([older("F1", "major", "extend_scope"), finding("F2", "nit", gate="code_settled")],
                      result="approve")
        self.assertEqual(["## Findings without a class", "### F1 major, pre-existing: title F1 (tests)",
                          "### F2 nit: title F2 (tests)"], self.headings(data, "##"))

    def test_a_branch_request_the_change_did_not_make_is_rendered_once(self):
        data = review([finding("F1", "minor"), stacked("F2", "nit", gate="code_settled")])
        self.assertEqual(1, self.ledger(data).count("### F2 "))

    def test_an_older_defect_shows_its_commit_and_follow_up(self):
        text = self.ledger(review([older("F1", "minor", "follow_up", introduced_by={"commit": "abc", "request": None},
                                         follow_up_url="https://example.test/issues/9")]))
        self.assertIn("- Introduced by: abc\n- Disposition: follow_up\n- Follow-up: https://example.test/issues/9\n",
                      text)

    def test_the_axes_line_shows_the_reason_of_an_axis_that_ran_and_of_one_that_was_skipped(self):
        data = review([], axes=[{"axis": "tests", "status": "ran", "reason": "group-1, profile low"},
                                {"axis": "comments", "status": "ran"},
                                {"axis": "security", "status": "skipped", "reason": "no input handling changed"}])
        lines = [line for line in self.ledger(data).splitlines() if line.startswith("Axes run:")]
        self.assertEqual(["Axes run: tests (group-1, profile low), comments; "
                          "skipped: security (no input handling changed); failed: none"], lines)

    def test_a_retest_is_printed_only_for_a_finding_that_has_one(self):
        data = review([finding("F1", "major", retest="parse('') returns an empty list"),
                       finding("F2", "minor", retest=None)])
        self.assertEqual(["- Retest: parse('') returns an empty list"],
                         [line for line in self.ledger(data).splitlines() if line.startswith("- Retest:")])

    def test_an_empty_problem_and_proposed_solution_print_no_line(self):
        data = review([finding("F1", "nit", problem="", proposed_solution="",
                               evidence=[{"text": "A.java:3 `// old`", "basis": "fact"}])])
        lines = self.ledger(data).splitlines()
        self.assertEqual([], [line for line in lines if line.startswith(("- Problem:", "- Proposed solution:"))])
        self.assertIn("- Evidence:", lines)
        self.assertIn("  - fact: A.java:3 `// old`", lines)

    def test_a_suggestion_is_printed_as_a_code_block_tagged_with_the_file_language(self):
        location = {"path": "src/A.java", "side": "new", "start_line": 3, "end_line": 5, "in_diff": True}
        data = review([finding("F1", "nit", location=location, suggestion="    int a;\n\n    int b;")])
        ledger = self.ledger(data)
        self.assertIn("- Suggestion:\n\n  ```java\n      int a;\n\n      int b;\n  ```\n", ledger)

    def test_a_reproducer_is_printed_as_a_code_block_tagged_with_its_language_before_the_solution(self):
        data = review([finding("F1", "minor", reproducer={"language": "java", "code": "f(null);\n// throws NPE"})])
        self.assertIn("- Reproducer:\n\n  ```java\n  f(null);\n  // throws NPE\n  ```\n\n- Proposed solution: s",
                      self.ledger(data))

    def test_the_code_of_a_question_is_printed_as_a_scenario_to_check(self):
        data = review([finding("F1", "minor", kind="question",
                               reproducer={"language": "sql", "code": "DELETE FROM orders WHERE id = 7;"})])
        self.assertIn("- To check:\n\n  ```sql\n  DELETE FROM orders WHERE id = 7;\n  ```\n", self.ledger(data))

    def test_an_evidence_url_is_printed_after_the_text_and_an_item_without_one_ends_at_the_text(self):
        data = review([finding("F1", "minor", evidence=[
            {"text": "requests 2.32 drops the header on redirect", "basis": "fact",
             "url": "https://example.test/requests/blob/v2.32.0/sessions.py#L310"},
            {"text": "app/client.py:40 passes the token as a header", "basis": "fact"}])])
        lines = self.ledger(data).splitlines()
        start = lines.index("- Evidence:")
        self.assertEqual(["  - fact: requests 2.32 drops the header on redirect "
                          "https://example.test/requests/blob/v2.32.0/sessions.py#L310",
                          "  - fact: app/client.py:40 passes the token as a header"], lines[start + 1:start + 3])

    def test_a_reproducer_holding_a_code_block_is_fenced_with_more_backticks_than_it_holds(self):
        data = review([finding("F1", "minor",
                               reproducer={"language": "markdown", "code": "Run:\n```bash\nmake\n```"})])
        self.assertIn("- Reproducer:\n\n  ````markdown\n  Run:\n  ```bash\n  make\n  ```\n  ````\n\n",
                      self.ledger(data))

    def test_a_suggestion_holding_a_code_block_is_fenced_with_more_backticks_than_it_holds(self):
        location = {"path": "README.md", "side": "new", "start_line": 3, "in_diff": True}
        data = review([finding("F1", "nit", location=location, suggestion="````text\nout\n````")])
        self.assertIn("- Suggestion:\n\n  `````markdown\n  ````text\n  out\n  ````\n  `````\n",
                      self.ledger(data))

    def test_an_empty_suggestion_deletes_the_lines_and_is_printed_as_an_empty_block(self):
        location = {"path": "src/a.unknown", "side": "new", "start_line": 3, "in_diff": True}
        data = review([finding("F1", "nit", location=location, suggestion="")])
        self.assertIn("- Suggestion:\n\n  ```text\n  ```\n", self.ledger(data))

    def test_a_stack_finding_without_its_request_exits_with_status_2_and_names_it(self):
        result = self.run_script(review([finding("F1", "minor", origin="stack", introduced_by={"commit": "c"})]))
        self.assertEqual(2, result.returncode)
        self.assertIn("findings[0].introduced_by.request", result.stderr)

    def test_an_older_defect_without_a_disposition_exits_with_status_2_and_names_it(self):
        result = self.run_script(review([finding("F1", "minor", origin="preexisting")]))
        self.assertEqual(2, result.returncode)
        self.assertIn("findings[0].disposition", result.stderr)

    def test_a_split_out_finding_shows_both_solution_lines_in_one_item_and_its_follow_up(self):
        text = self.ledger(review([finding("F1", "major", disposition="split_out",
                                           proposed_solution="In this change: drop X.\nSeparate change: compute Y.",
                                           follow_up_url="https://example.test/issues/7")]))
        self.assertIn("- Proposed solution: In this change: drop X.\n  Separate change: compute Y.\n", text)
        self.assertIn("- Disposition: split_out\n- Follow-up: https://example.test/issues/7\n", text)

    def test_split_out_on_a_finding_the_change_did_not_make_exits_with_status_2_and_names_it(self):
        result = self.run_script(review([older("F1", "minor", "follow_up"),
                                         stacked("F2", "minor", disposition="split_out")]))
        self.assertEqual(2, result.returncode)
        self.assertIn("findings[1].disposition", result.stderr)

    def test_a_missing_top_level_field_exits_with_status_2_and_names_it(self):
        data = review([])
        del data["revision"]
        result = self.run_script(data)
        self.assertEqual((2, "render-ledger: missing top-level field 'revision'\n"),
                         (result.returncode, result.stderr))

    def test_a_missing_nested_field_exits_with_status_2_and_names_it(self):
        broken = finding("F1", "major")
        broken["evidence"] = [{"text": "t"}]
        result = self.run_script(review([broken]))
        self.assertEqual((2, "render-ledger: missing field 'basis'\n"), (result.returncode, result.stderr))


    def test_the_not_checked_line_follows_the_out_of_scope_line(self):
        data = review([], scope_exclusions=["the CLI"], unchecked=["reloads under load; no test runs them."])
        lines = self.ledger(data).splitlines()
        start = lines.index("Out of scope: the CLI")
        self.assertEqual(["Out of scope: the CLI", "Not checked: reloads under load; no test runs them"],
                         lines[start:start + 2])

    def test_an_empty_unchecked_list_prints_no_not_checked_line(self):
        self.assertNotIn("Not checked:", self.ledger(review([], unchecked=[])))

    def test_a_recurring_family_lists_each_round_with_its_members_fixes_and_root_cause(self):
        data = review([finding("F4", "major")], families=[family(rounds=[
            {"head": "aaaaaaaaaaaa", "members": []},
            {"head": "hhhhhhhhhhhh", "members": ["F4"], "root_cause": "F4",
             "fixes": [{"finding_id": "F2", "shape": "adds_case", "commits": ["cccccccccccc"]},
                       {"finding_id": "F3", "shape": "removes_cause"}]}])])
        self.assertEqual(["### FAM1 (reload error kinds)", "", "Which fetch errors keep the old keys.", "",
                          "- aaaaaaaaa: members none",
                          "- hhhhhhhhh: members F4; fixes F2 adds_case (ccccccccc), F3 removes_cause; root cause F4"],
                         self.section(data, "### FAM1", 6))

    def test_a_family_without_a_name_is_headed_by_its_id_alone(self):
        fam = family(rounds=[{"head": "hhhhhhhhhhhh", "members": ["F4"]}])
        del fam["name"]
        self.assertIn("### FAM1\n", self.ledger(review([finding("F4", "major")], families=[fam])))

    def test_a_family_that_is_not_recurring_gets_no_section(self):
        fam = family(rounds=[{"head": "hhhhhhhhhhhh", "members": ["F4"]}], recurring=False)
        self.assertNotIn("Recurring defects", self.ledger(review([finding("F4", "major")], families=[fam])))

    def test_the_site_table_is_the_one_of_the_reviewed_head_with_each_symbol_kept_in_its_cell(self):
        data = review([finding("F4", "major")], revision={"base": "b", "head": "hhhhhhhhhhhh"}, families=[family(rounds=[
            {"head": "aaaaaaaaaaaa", "members": [], "site_verdicts": [{"symbol": "Old.site", "verdict": "wrong"}]},
            {"head": "hhhhhhhhhhhh", "members": ["F4"], "site_verdicts": [
                {"symbol": "Keys.reload", "location": "keys.go:40", "verdict": "wrong", "finding_id": "F4"},
                {"symbol": "a|b", "location": "keys.go:12", "verdict": "right"},
                {"symbol": "Spec.`reloads keys`", "location": "SpecTest.kt:7", "verdict": "right"}]}])])
        self.assertEqual(["Sites at hhhhhhhhh: 1 of 3 wrong.", "", "| Symbol | Location | Verdict | Finding |",
                          "| --- | --- | --- | --- |", "| `Keys.reload` | keys.go:40 | wrong | F4 |",
                          "| `a\\|b` | keys.go:12 | right |  |",
                          "| `` Spec.`reloads keys` `` | SpecTest.kt:7 | right |  |"],
                         self.section(data, "Sites at", 7))

    def test_a_family_with_no_entry_for_the_reviewed_head_prints_no_older_site_table(self):
        data = review([], revision={"base": "b", "head": "hhhhhhhhhhhh"}, families=[family(rounds=[
            {"head": "aaaaaaaaaaaa", "members": ["F4"], "site_verdicts": [{"symbol": "Old.site", "verdict": "wrong"}]}])])
        self.assertNotIn("Sites at", self.ledger(data))

    def test_an_answer_is_printed_after_the_thread_it_continues(self):
        text = self.ledger(review([finding("F1", "major", prior_thread="https://example.test/t/1",
                                           answer="No: the reload must keep failing keys out.")]))
        self.assertIn("- Continues: https://example.test/t/1\n- Answer in the thread: No: the reload must keep failing keys "
                      "out.\n", text)

    def section(self, data, first, count):
        lines = self.ledger(data).splitlines()
        start = next(n for n, line in enumerate(lines) if line.startswith(first))
        return lines[start:start + count]

if __name__ == "__main__":
    unittest.main()
