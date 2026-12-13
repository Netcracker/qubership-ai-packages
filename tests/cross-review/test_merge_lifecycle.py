"""Exercise review artifacts across merges, retries, and the final handoff."""
import json
from pathlib import Path

from test_review_run import ReviewRunCase, finding, group


FIXED = {"id": "F-001", "kind": "fixed", "fix_shape": "removes_cause", "rationale": "r", "evidence": "e"}


class MergeLifecycleTest(ReviewRunCase):
    def artifact(self, name, n=1):
        return Path(self.round_file(n, name + ".json"))

    def set_report(self, leg="claude", **fields):
        report = json.loads(self.artifact("claude.findings").read_text("utf-8"))
        report.update(fields)
        self.artifact(leg + ".findings").write_text(json.dumps(report), "utf-8")

    def test_inconclusive_coverage_keeps_the_reason_and_actionable_findings(self):
        self.start_run(1, legs="codex,claude")
        self.review([finding("c", 10, "Missing guard")])
        self.set_report("codex", reviewer="codex", verdict="approve", findings=[])
        self.set_report(verdict="inconclusive", checked_without_findings="Could not open the generated API")
        self.run_script("merge-prep")
        self.run_script("merge-auto")
        self.assertEqual(["Missing guard"], [item["title"] for item in self.items(1)])
        self.decide(1, [FIXED])
        out = self.emitted("report")
        self.assertEqual(("items remaining", ["claude"]), (out["verdict"], out["degraded"]))
        for path in (self.artifact("merged"), Path(out["file"])):
            with self.subTest(path=path.name):
                self.assertIn("Could not open the generated API", path.read_text("utf-8"))

    def test_a_report_in_both_files_only_counts_for_its_producer(self):
        self.start_run(1, legs="codex,claude")
        self.review([{**finding("c", 10, "Missing guard"), "confidence": 0.4}])
        self.set_report("codex")
        self.run_script("merge-prep")
        result = self.emitted("merge-auto")
        self.assertEqual((["codex"], [("claude", False)]),
                         (result["degraded"], [(i["agreement"], i["blocking"]) for i in self.items(1)]))

    def test_preexisting_problems_are_visible_once_without_blocking(self):
        self.start_run(2)
        self.review([])
        self.set_report(preexisting=["Old issue with a stale cache"])
        self.run_script("merge-prep")
        self.run_script("merge-auto")
        self.decide(1, [])
        out = self.emitted("report")
        self.assertEqual("clean", out["verdict"])
        for path in (self.artifact("merged"), Path(out["file"])):
            with self.subTest(path=path.name):
                self.assertEqual(1, path.read_text("utf-8").count("Old issue with a stale cache"))

    def test_a_drop_needs_an_exact_duplicate_in_a_retained_group_of_the_same_reviewer(self):
        self.start_run(1, legs="codex,claude")
        self.review([finding("a", 10, "Missing guard"), finding("b", 20, "Missing guard")])
        self.set_report("codex", reviewer="codex", findings=[finding("c", 10, "Missing guard")])
        self.run_script("merge-prep")
        for duplicate, target in (("b", "a"), ("b", None), ("b", ""), ("c", "a")):
            with self.subTest(duplicate=duplicate, target=target):
                drop = {"reviewer": "codex" if duplicate == "c" else "claude", "local_id": duplicate,
                        "duplicate_of": target, "reason": "same"}
                groups = [group("a", None)]
                if duplicate == "b":
                    groups[0]["members"].append({"reviewer": "codex", "local_id": "c"})
                else:
                    groups.append(group("b", None))
                path = self.artifact("merger-output")
                path.write_text(json.dumps({"groups": groups, "dropped": [drop]}), "utf-8")
                proc = self.run_script("merge-apply", "--decisions", str(path), check=False)
                self.assertNotEqual(0, proc.returncode)
                self.assertIn("duplicate", proc.stderr)

    def test_a_contradiction_can_have_only_one_peer_in_either_direction(self):
        self.start_run(1)
        self.review([finding(key, line, key) for key, line in zip("abc", (10, 20, 30))])
        for links in ({"a": "b", "b": "c"}, {"a": "b", "c": "b"}, {"a": "b"}, {"a": "b", "b": "a"}):
            with self.subTest(links=links):
                proc = self.merge_apply(1, [dict(group(k, None), contradicts=links.get(k)) for k in "abc"])
                if "c" in links or "c" in links.values():
                    self.assertNotEqual(0, proc.returncode)
                    self.assertIn("contradiction", proc.stderr)
                else:
                    self.assertEqual(0, proc.returncode, proc.stderr)
                    self.assertEqual(["F-002", "F-001", None], [i["contradiction"] for i in self.items(1)])

    def refile(self, prior, extra=False):
        self.start_run(3)
        claims = [finding("a", 10, "Missing guard")]
        self.review(claims + ([finding("b", 20, "Unclosed file")] if extra else []))
        self.run_script("merge-auto")
        self.decide(1, [{"id": i["id"], "kind": prior, "rationale": "irrelevant", "evidence": "old proof",
                         "origin": "preexisting", "follow_up": "change parser"} for i in self.items(1)])
        self.review(claims)
        self.run_script("merge-auto")

    def test_only_one_decision_per_id_for_the_current_round_is_accepted(self):
        self.refile("rejected")
        fixed = FIXED
        path = self.artifact("fix-report", 2)
        for report, message in (({"round": 1, "decisions": [fixed]}, "round"),
                                ({"decisions": [fixed]}, "round"),
                                ({"round": 2, "decisions": [fixed, fixed]}, "F-001")):
            with self.subTest(report=report):
                path.write_text(json.dumps(report), "utf-8")
                proc = self.run_script("ledger-apply", "--fix-report", str(path), check=False)
                self.assertNotEqual(0, proc.returncode)
                self.assertIn(message, proc.stderr)

    def test_a_fixed_refile_gets_reviewed_even_when_the_blocker_set_repeats(self):
        self.refile("rejected")
        self.assertEqual(False, self.decide(2, [FIXED])["stop"])

    def test_a_fixed_refile_gets_reviewed_when_other_blockers_disappeared(self):
        self.refile("rejected", extra=True)
        self.assertEqual(False, self.decide(2, [FIXED])["stop"])

    def test_an_unrefuted_refile_stops_when_other_blockers_disappeared(self):
        self.refile("rejected", extra=True)
        result = self.decide(2, [{"id": "F-001", "kind": "rejected", "rationale": "r", "evidence": "proof"}])
        self.assertEqual(True, result["stop"])

    def assert_open_refile(self):
        path = self.artifact("fix-report", 2)
        path.write_text(json.dumps({"round": 2, "merged_digest": self.merged_digest(2), "decisions": []}), "utf-8")
        applied = self.emitted("ledger-apply", "--fix-report", str(path), "--allow-partial")
        self.assertEqual(1, applied["open_blocking"])
        out = self.emitted("report")
        self.assertEqual("items remaining", out["verdict"])
        self.assertEqual(["F-001"], self.emitted("status")["ledger_open"])
        self.assertIn("old proof", Path(out["file"]).read_text("utf-8"))

    def test_an_undecided_refile_reopens_a_rejection(self):
        self.refile("rejected")
        self.assert_open_refile()

    def test_an_undecided_refile_reopens_a_deferral(self):
        self.refile("deferred")
        self.assert_open_refile()

    def test_a_single_leg_resumes_at_the_first_unfinished_step_even_after_repreparation(self):
        self.start_run(2)
        self.emitted("snapshot")
        self.file_report(1, [])
        self.assertIn("merge-prep", self.emitted("status")["next"])
        self.run_script("merge-prep")
        self.assertIn("merge-auto", self.emitted("status")["next"])
        self.run_script("merge-auto")
        self.assertIn("ledger-apply", self.emitted("status")["next"])
        self.decide(1, [])
        self.assertIn("report", self.emitted("status")["next"])
        self.file_report(1, [finding("a", 10, "Missing guard")])
        self.assertIn("merge-prep", self.emitted("status")["next"])
        self.run_script("merge-prep")
        self.assertIn("merge-auto", self.emitted("status")["next"])

    def test_repreparation_invalidates_the_previous_merge_and_its_decisions(self):
        self.start_run(2, legs="codex,claude")
        self.review([])
        self.set_report("codex", reviewer="codex")
        self.run_script("merge-prep")
        self.run_script("merge-auto")
        self.decide(1, [])
        self.file_report(1, [finding("a", 10, "Missing guard")])
        self.run_script("merge-prep")
        with self.subTest(command="status"):
            self.assertIn("merge-apply", self.emitted("status")["next"])
        with self.subTest(command="snapshot"):
            proc = self.run_script("snapshot", check=False)
            self.assertNotEqual(0, proc.returncode)
        with self.subTest(command="ledger-apply"):
            proc = self.run_script("ledger-apply", "--fix-report", str(self.artifact("fix-report")), check=False)
            self.assertNotEqual(0, proc.returncode)
            self.assertIn("merge", proc.stderr)

    def test_a_degraded_round_resumes_at_decisions_and_stops_at_the_limit(self):
        self.start_run(2, legs="codex,claude")
        for n, next_step in ((1, "snapshot"), (2, "report")):
            self.review([])
            self.run_script("merge-auto")
            with self.subTest(round=n, phase="merged"):
                self.assertIn("ledger-apply", self.emitted("status")["next"])
            applied = self.decide(n, [])
            with self.subTest(round=n, phase="decided"):
                self.assertIn(next_step, applied["next"])
                self.assertIn(next_step, self.emitted("status")["next"])
        self.assertEqual("items remaining", self.report()[0])

    def test_a_different_head_makes_an_otherwise_matching_report_stale(self):
        self.start_run(1)
        self.review([])
        target = json.loads(self.artifact("claude.findings").read_text("utf-8"))["target"]
        self.set_report(target=dict(target, head_oid="other"))
        self.assertEqual(True, self.emitted("merge-prep")["stale"])

    def test_an_automatic_drop_follows_its_retained_member_when_the_merger_renames_the_group(self):
        self.start_run(1)
        self.review([finding("a", 10, "Missing guard"), finding("b", 10, "Missing guard")])
        proc = self.merge_apply(1, [group("a", None)])
        self.assertEqual(0, proc.returncode, proc.stderr)
        dropped = json.loads(self.artifact("merged").read_text("utf-8"))["dropped"]
        self.assertEqual(["a"], [d["duplicate_of"] for d in dropped])

    def test_merge_prep_and_status_send_a_single_reviewer_to_the_same_automatic_merge(self):
        self.start_run(1)
        self.review([])
        prep = self.emitted("merge-prep")
        self.assertEqual("review_run.py merge-auto 1", prep["next"])
        self.assertEqual(prep["next"], self.emitted("status")["next"])

    def test_an_explicit_stop_during_review_goes_to_the_report(self):
        self.start_run(2)
        self.emitted("snapshot")
        self.run_script("stop", "--reason", "requested")
        status = self.emitted("status")
        self.assertEqual((["report"], True), (status["next_run"], "rerun every tooth" in status["next"]),
                         status["next"])

    def test_changed_artifacts_resume_from_the_step_that_produced_them(self):
        self.start_run(1)
        self.review([])
        self.run_script("merge-auto")
        self.decide(1, [])
        for artifact, step in (("merged", "merge-auto"), ("merge-input", "merge-prep")):
            with self.subTest(artifact=artifact):
                self.artifact(artifact).write_text("{}", "utf-8")
                self.assertIn(step, self.emitted("status")["next"])

    def test_a_nonblocking_plan_edit_needs_review_before_implementation(self):
        plan = Path(self.repo, "plan.md")
        plan.write_text("# Plan\nUse the old default.", "utf-8")
        self.run_dir = self.emitted("init", "--scope", "file:" + str(plan), "--legs", "claude")["review_dir"]
        item = dict(finding("c", 2, "Outdated default", path="plan.md"), severity="minor")
        self.review([item])
        self.run_script("merge-auto")
        plan.write_text("# Plan\nUse the new default.", "utf-8")
        self.assertEqual(False, self.decide(1, [FIXED])["stop"])
        self.assertEqual("incomplete", self.report()[0])
        self.review([])
        self.run_script("merge-auto")
        self.assertEqual(True, self.decide(2, [])["stop"])
        self.assertEqual("clean", self.report()[0])

    def test_a_revision_request_without_a_finding_cannot_be_settled(self):
        self.start_run(1)
        self.review([])
        self.set_report(verdict="revise", checked_without_findings="Build fails")
        self.run_script("merge-prep")
        self.run_script("merge-auto")
        self.decide(1, [])
        out = self.emitted("report")
        self.assertEqual(("items remaining", ["claude"]), (out["verdict"], out["degraded"]))
        self.assertIn("Build fails", Path(out["file"]).read_text("utf-8"))

    def test_decision_cannot_transfer_to_a_replacement_finding_in_the_same_round(self):
        self.start_run(2)
        self.review([finding("c", 1, "Missing guard")])
        self.run_script("merge-auto")
        self.decide(1, [FIXED])
        self.file_report(1, [finding("c", 30, "Stale count")])
        self.run_script("merge-prep")
        merged = self.emitted("merge-auto")
        proc = self.run_script("ledger-apply", "--fix-report", str(self.artifact("fix-report")), check=False)
        self.assertNotEqual(0, proc.returncode)
        self.assertIn("merged_digest", proc.stderr)
        self.assertEqual(merged["merged_digest"], self.emitted("status")["merged_digest"])
        self.decide(1, [dict(FIXED, rationale="Recompute count")])
