"""round-digest.py on a scratch repository and hand-written notes: which earlier findings count as sent, how a rewritten
branch is reported, and which mentions are still waiting for an answer."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "..", "agent-packages", "adversarial-code-review", ".apm",
                      "skills", "adversarial-code-review", "scripts", "round-digest.py")


class RoundDigestTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)
        self.repo = os.path.join(self.dir, "repo")
        os.mkdir(self.repo)
        self.git("init", "-q")
        self.base = self.commit("base", {"a.txt": "a\n"})
        self.earlier = self.commit("earlier round", {"a.txt": "b\n"})

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@example.test", *args],
                              capture_output=True, text=True, check=True).stdout

    def commit(self, message, files):
        for path, content in files.items():
            with open(os.path.join(self.repo, path), "w") as fh:
                fh.write(content)
        self.git("add", "--all")
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "HEAD").strip()

    def digest(self, findings, notes, head="HEAD"):
        previous = {"revision": {"base": self.base, "head": self.earlier}, "findings": findings}
        paths = {}
        for name, value in (("previous", previous), ("notes", notes)):
            paths[name] = os.path.join(self.dir, name + ".json")
            with open(paths[name], "w") as fh:
                json.dump(value, fh)
        return subprocess.run([sys.executable, SCRIPT, "--previous", paths["previous"], "--notes", paths["notes"],
                               "--base", self.base, "--head", head, "--repo", self.repo],
                              capture_output=True, text=True, check=True).stdout

    def note(self, created_at, body, author="reviewer", thread=None, commit=None):
        return {"thread": thread, "url": f"https://example.test/{created_at}", "author": author,
                "created_at": created_at, "body": body, "commit": commit, "resolved": False if thread else None,
                "outdated": False if thread else None}


def finding(fid, path="a.txt", prior_thread=None):
    return {"id": fid, "severity": "minor", "gate": "none", "location": {"path": path}, "prior_thread": prior_thread}


def row(digest, fid):
    """Return the cells of a finding's row in the earlier round's table."""
    table = digest.split("## Findings of the earlier round")[1].split("\n\n## ")[0]
    line = next(line for line in table.splitlines() if line.startswith(f"| {fid} |"))
    return [cell.strip() for cell in line.strip("|").split("|")]


def sent_column(digest):
    """Map each finding of the earlier round's table to its Sent cell, reduced to thread, body, or no."""
    table = digest.split("## Findings of the earlier round")[1].split("\n\n## ")[0]
    rows = re.findall(r"^\| (F\d+) \| [^|]* \| [^|]* \| (no|\[thread\]|\[body\])", table, re.M)
    return {fid: cell.strip("[]") for fid, cell in rows}


class SentTest(RoundDigestTest):
    def test_a_finding_counts_as_sent_only_where_a_note_at_the_earlier_head_opens_with_it(self):
        self.commit("fix", {"a.txt": "c\n"})
        notes = [
            self.note("2026-01-01T00:00:00Z", "**F1 minor** in a thread", thread="t1", commit=self.earlier),
            self.note("2026-01-01T00:00:01Z", "Summary.\n\n**F2 minor** in the review body", commit=self.earlier),
            self.note("2026-01-01T00:00:02Z", "**F3 minor** at the round before", thread="t3", commit=self.base),
            self.note("2026-01-01T00:00:03Z", "**F1 minor** again", thread="t1", author="author",
                      commit=self.earlier),
            self.note("2026-01-01T00:00:04Z", "See **F4** later", thread="t4", commit=self.earlier),
        ]
        digest = self.digest([finding(f"F{i}") for i in range(1, 6)], notes)
        self.assertEqual({"F1": "thread", "F2": "body", "F3": "no", "F4": "no", "F5": "no"}, sent_column(digest))
        self.assertEqual(["no, the id was sent at another head", "no"], [row(digest, "F3")[3], row(digest, "F5")[3]])

    def test_a_finding_sent_at_another_head_is_listed_apart(self):
        self.commit("fix", {"a.txt": "c\n"})
        notes = [
            self.note("2026-01-01T00:00:00Z", "**F3 minor** at the round before", thread="t3", commit=self.base),
            self.note("2026-01-01T00:00:01Z", "**F4 minor** in that round's body", commit=self.base),
            self.note("2026-01-02T00:00:00Z", "F4 is fixed.", author="author"),
        ]
        digest = self.digest([finding("F3"), finding("F4")], notes)
        other = digest.split("## Findings sent at other heads")[1]
        self.assertIn(f"| F3 | {self.base[:8]} | [thread](https://example.test/2026-01-01T00:00:00Z) | open | none |",
                      other)
        self.assertIn(f"| F4 | {self.base[:8]} | [body](https://example.test/2026-01-01T00:00:01Z) | | 1, last by "
                      "author on 2026-01-02 (https://example.test/2026-01-02T00:00:00Z) |", other)
        self.assertEqual("no, the id was sent at another head", row(digest, "F4")[3])

    def test_a_reply_listed_before_the_finding_it_answers_counts_as_a_reply(self):
        self.commit("fix", {"a.txt": "c\n"})
        notes = [self.note("2026-01-03T00:00:00Z", "Fixed.", thread="t1", author="author"),
                 self.note("2026-01-01T00:00:00Z", "**F1 minor** x", thread="t1", commit=self.earlier)]
        self.assertEqual("1, last by author on 2026-01-03 (https://example.test/2026-01-03T00:00:00Z)",
                         row(self.digest([finding("F1")], notes), "F1")[5])

    def test_a_thread_whose_notes_do_not_say_whether_it_is_resolved_has_an_unknown_state(self):
        self.commit("fix", {"a.txt": "c\n"})
        note = self.note("2026-01-01T00:00:00Z", "**F1 minor** x", thread="t1", commit=self.earlier)
        self.assertEqual("state unknown", row(self.digest([finding("F1")], [dict(note, resolved=None)]), "F1")[4])

    def test_the_severity_the_author_saw_is_shown_where_it_differs(self):
        self.commit("fix", {"a.txt": "c\n"})
        notes = [self.note("2026-01-01T00:00:00Z", "**F1 major** first\n\n**F2 minor** second", commit=self.earlier)]
        digest = self.digest([finding("F1"), finding("F2")], notes)
        self.assertEqual(["minor, sent as major", "minor"], [row(digest, "F1")[1], row(digest, "F2")[1]])


    def test_only_a_tag_with_a_severity_marks_a_finding_sent(self):
        self.commit("fix", {"a.txt": "c\n"})
        body = "**F1** was held until the code settles.\n\n**F2 minor, pre-existing** in the body"
        notes = [self.note("2026-01-01T00:00:00Z", body, commit=self.earlier)]
        self.assertEqual({"F1": "no", "F2": "body"},
                         sent_column(self.digest([finding("F1"), finding("F2")], notes)))

    def test_a_tag_inside_a_code_block_marks_nothing_sent(self):
        self.commit("fix", {"a.txt": "c\n"})
        body = "**F2 minor** see the example\n\n```markdown\n**F1 minor** an example tag\n```"
        notes = [self.note("2026-01-01T00:00:00Z", body, thread="t2", commit=self.earlier)]
        self.assertEqual({"F1": "no", "F2": "thread"},
                         sent_column(self.digest([finding("F1"), finding("F2")], notes)))

    def test_a_note_without_a_commit_is_placed_at_the_head_its_reviewed_at_line_names(self):
        self.commit("fix", {"a.txt": "c\n"})
        notes = [
            self.note("2026-01-01T00:00:00Z", f"**F1 minor** general\n\nReviewed at [`{self.earlier[:8]}`](x)"),
            self.note("2026-01-01T00:00:01Z", "**F2 minor** general, with no head named"),
        ]
        self.assertEqual({"F1": "body", "F2": "no"},
                         sent_column(self.digest([finding("F1"), finding("F2")], notes)))

    def test_a_finding_continued_in_an_older_thread_counts_as_sent_there(self):
        self.commit("fix", {"a.txt": "c\n"})
        notes = [
            self.note("2026-01-01T00:00:00Z", "**F1 minor** first said", thread="t1", commit=self.base),
            self.note("2026-01-02T00:00:00Z", "Not fixed yet.", thread="t1", author="author", commit=self.base),
            self.note("2026-01-03T00:00:00Z", "**F1 minor** still holds", thread="t1", commit=self.base),
            self.note("2026-01-04T00:00:00Z", "Fixed now.", thread="t1", author="author", commit=self.base),
            self.note("2026-01-01T00:00:01Z", "**F2 minor** first said", thread="t2", commit=self.base),
        ]
        root, reply = "https://example.test/2026-01-01T00:00:00Z", "https://example.test/2026-01-02T00:00:00Z"
        findings = [finding("F1", prior_thread=root), finding("F2", prior_thread="F2"),
                    finding("F3", prior_thread=reply)]
        digest = self.digest(findings, notes)
        self.assertEqual({"F1": "thread", "F2": "no", "F3": "thread"}, sent_column(digest))
        self.assertEqual("1, last by author on 2026-01-04 (https://example.test/2026-01-04T00:00:00Z)",
                         row(digest, "F1")[5])
        self.assertNotIn(f"| F1 | {self.base[:8]} |", digest)
        self.assertIn(f"| F2 | {self.base[:8]} |", digest)

    def test_a_continued_thread_is_found_whatever_the_letter_case_of_its_url(self):
        self.commit("fix", {"a.txt": "c\n"})
        urls = ["https://github.com/Example-Org/Widgets/pull/7#discussion_r1",
                "https://github.com/example-org/widgets/pull/7#discussion_r2"]
        notes = [dict(self.note(f"2026-01-01T00:00:0{i}Z", "Please rename it.", thread=f"t{i}", commit=self.base),
                      url=url) for i, url in enumerate(urls)]
        findings = [finding("F1", prior_thread="https://github.com/example-org/widgets/pull/7#discussion_r1"),
                    finding("F2", prior_thread="https://github.com/Example-Org/Widgets/pull/7#discussion_r2"),
                    finding("F3", prior_thread="https://github.com/Example-Org/Widgets/pull/7#discussion_r3")]
        self.assertEqual({"F1": "thread", "F2": "thread", "F3": "no"}, sent_column(self.digest(findings, notes)))

    def test_a_thread_note_without_a_url_marks_nothing_sent(self):
        self.commit("fix", {"a.txt": "c\n"})
        note = self.note("2026-01-01T00:00:00Z", "Please rename it.", thread="t1", commit=self.base)
        for url in ("", None):
            with self.subTest(url=url):
                digest = self.digest([finding("F1", prior_thread=None)], [dict(note, url=url)])
                self.assertEqual({"F1": "no"}, sent_column(digest))


class CellsTest(RoundDigestTest):
    def test_a_thread_row_shows_its_state_and_the_replies_after_the_finding(self):
        self.commit("fix", {"a.txt": "c\n"})
        notes = [
            dict(self.note("2026-01-01T00:00:00Z", "**F1 minor** finding", thread="t1", commit=self.earlier),
                 resolved=True, outdated=True),
            self.note("2026-01-02T00:00:00Z", "Fixed.", thread="t1", author="author", commit=self.earlier),
            self.note("2026-01-03T00:00:00Z", "**F1 minor** still holds", thread="t1", commit=self.earlier),
        ]
        self.assertEqual(["F1", "minor", "none", "[thread](https://example.test/2026-01-01T00:00:00Z)",
                          "resolved, outdated",
                          "1, last by author on 2026-01-02 (https://example.test/2026-01-02T00:00:00Z)", "yes"],
                         row(self.digest([finding("F1")], notes), "F1"))

    def test_a_body_finding_counts_the_later_notes_that_cite_its_id(self):
        self.commit("fix", {"a.txt": "c\n"})
        notes = [
            self.note("2026-01-01T00:00:00Z", "**F1 minor** one\n\n**F10 minor** ten", commit=self.earlier),
            self.note("2026-01-02T00:00:00Z", "F10 is fixed.", author="author"),
            self.note("2026-01-03T00:00:00Z", "**F2 minor** two, beside F1", author="reviewer"),
        ]
        digest = self.digest([finding("F1", path=None), finding("F10", path=None)], notes)
        self.assertEqual(["none", "1, last by author on 2026-01-02 (https://example.test/2026-01-02T00:00:00Z)"],
                         [row(digest, "F1")[5], row(digest, "F10")[5]])

    def test_an_untagged_note_by_the_account_that_sent_the_finding_counts_as_a_reply(self):
        self.commit("fix", {"a.txt": "c\n"})
        notes = [
            self.note("2026-01-01T00:00:00Z", "**F1 minor** in a thread", thread="t1", commit=self.earlier),
            self.note("2026-01-02T00:00:00Z", "**F2 minor** in a body", commit=self.earlier),
            self.note("2026-01-03T00:00:00Z", "Fixed.", thread="t1", commit=self.earlier),
            self.note("2026-01-04T00:00:00Z", "F2 is by design."),
        ]
        digest = self.digest([finding("F1"), finding("F2")], notes)
        self.assertEqual(["1, last by reviewer on 2026-01-03 (https://example.test/2026-01-03T00:00:00Z)",
                          "1, last by reviewer on 2026-01-04 (https://example.test/2026-01-04T00:00:00Z)"],
                         [row(digest, "F1")[5], row(digest, "F2")[5]])

    def test_a_file_renamed_since_counts_as_changed_under_its_old_and_its_new_path(self):
        self.git("mv", "a.txt", "b.txt")
        self.git("commit", "-q", "-m", "rename")
        digest = self.digest([finding("F1"), finding("F2", path="b.txt"), finding("F3", path="c.txt")], [])
        self.assertEqual(["yes", "yes", "no"], [row(digest, fid)[6] for fid in ("F1", "F2", "F3")])

    def test_a_file_with_a_non_ascii_name_changed_since_counts_as_changed(self):
        self.commit("touch it", {"résumé.txt": "b\n"})
        digest = self.digest([finding("F1", path="résumé.txt")], [])
        self.assertEqual("yes", row(digest, "F1")[6])


class HistoryTest(RoundDigestTest):
    def test_commits_since_an_earlier_head_that_is_an_ancestor_are_listed(self):
        fix = self.commit("fix the finding", {"a.txt": "c\n"})
        digest = self.digest([], [])
        self.assertIn(f"{self.earlier[:8]} is an ancestor of the head {fix[:8]}", digest)
        self.assertIn(f"- {fix[:7]} fix the finding", digest)

    def test_commits_merged_from_the_base_are_counted_and_left_out_of_the_list(self):
        self.git("checkout", "-q", "-b", "target", self.base)
        merged_base = self.commit("upstream work", {"u.txt": "u\n"})
        self.git("checkout", "-q", "-B", "topic", self.earlier)
        self.git("merge", "-q", "--no-edit", "-m", "merge the target", "target")
        fix = self.commit("fix the finding", {"a.txt": "c\n"})
        self.base = merged_base
        digest = self.digest([finding("F1", path="u.txt")], [])
        commits = digest.split("## Commits since\n\n")[1].split("\n\n")[0]
        self.assertEqual(["merge the target", "fix the finding"],
                         [line.split(" ", 2)[2] for line in commits.splitlines()], f"up to {fix[:7]}")
        self.assertIn("The branch also took 1 commit from its base", digest)
        self.assertEqual("yes", row(digest, "F1")[6], "u.txt changed only in the merged commit")

    def test_commits_the_base_gained_and_the_branch_did_not_merge_are_not_reported(self):
        self.git("checkout", "-q", "-b", "target", self.base)
        moved_base = self.commit("upstream work", {"u.txt": "u\n"})
        self.git("checkout", "-q", "-B", "topic", self.earlier)
        self.commit("fix the finding", {"a.txt": "c\n"})
        self.base = moved_base
        digest = self.digest([], [])
        self.assertNotIn("from its base", digest)
        self.assertIn("Files changed since: 1.", digest)

    def test_an_earlier_head_the_checkout_lacks_still_gets_the_findings_and_the_mentions(self):
        self.earlier = "0123456789abcdef0123456789abcdef01234567"
        notes = [
            self.note("2026-01-01T00:00:00Z", "**F1 minor** finding", thread="t1", commit=self.earlier),
            self.note("2026-01-02T00:00:00Z", "@architect, please decide.", thread="t1", author="author",
                      commit=self.earlier),
        ]
        digest = self.digest([finding("F1"), finding("F2", path=None)], notes)
        self.assertIn(f"The checkout does not hold {self.earlier}", digest)
        self.assertEqual({"F1": "thread", "F2": "no"}, sent_column(digest))
        self.assertEqual(["unknown", "no file"], [row(digest, "F1")[6], row(digest, "F2")[6]])
        self.assertEqual(["architect"], re.findall(r"^- @(\S+),", digest, re.M))

    def test_a_rewritten_branch_names_the_comparison_of_its_commits_and_the_one_of_its_trees(self):
        self.git("reset", "-q", "--hard", self.base)
        rewritten = self.commit("reworded", {"a.txt": "b\n"})
        digest = self.digest([], [])
        self.assertIn(f"`git range-diff {self.base[:8]}..{self.earlier[:8]} {self.base[:8]}..{rewritten[:8]}`", digest)
        self.assertIn(f"`git diff {self.earlier[:8]} {rewritten[:8]}`", digest)

    def test_the_commits_of_a_rewritten_branch_are_listed(self):
        self.git("reset", "-q", "--hard", self.base)
        rewritten = self.commit("reworded", {"a.txt": "b\n"})
        self.assertIn(f"## Commits of the rewritten branch\n\n- {rewritten[:7]} reworded\n", self.digest([], []))


class MentionTest(RoundDigestTest):
    def test_a_mention_in_a_continued_thread_counts_from_the_continuation(self):
        self.commit("fix", {"a.txt": "c\n"})
        notes = [
            self.note("2026-01-01T00:00:00Z", "**F1 minor** first said", thread="t1", commit=self.base),
            self.note("2026-01-02T00:00:00Z", "**F1 minor** still holds", thread="t1", commit=self.base),
            self.note("2026-01-03T00:00:00Z", "@architect, please decide.", thread="t1", author="author",
                      commit=self.base),
            self.note("2026-01-04T00:00:00Z", "**F2 minor** new", thread="t2", commit=self.earlier),
        ]
        findings = [finding("F1", prior_thread="https://example.test/2026-01-01T00:00:00Z"), finding("F2")]
        section = self.digest(findings, notes).split("## Mentions with no later note")[1]
        self.assertEqual(["architect"], re.findall(r"^- @(\S+),", section, re.M))

    def test_a_mention_is_listed_until_the_person_mentioned_writes(self):
        self.commit("fix", {"a.txt": "c\n"})
        notes = [
            self.note("2026-01-01T00:00:00Z", "**F1 minor** finding", thread="t1", commit=self.earlier),
            self.note("2026-01-02T00:00:00Z", "@architect, @lead, and `@literal`, please confirm.", author="author"),
            self.note("2026-01-03T00:00:00Z", "Confirmed.", author="lead"),
            self.note("2026-01-04T00:00:00Z", "As @author said, and @Owner too.", author="author"),
            self.note("2026-01-05T00:00:00Z", "```suggestion\n@Override\n```", author="author"),
            self.note("2026-01-06T00:00:00Z", "Yes.", author="owner"),
        ]
        section = self.digest([finding("F1")], notes).split("## Mentions with no later note")[1]
        self.assertEqual(["architect"], re.findall(r"^- @(\S+),", section, re.M))

    def test_an_email_address_mentions_nobody(self):
        self.commit("fix", {"a.txt": "c\n"})
        notes = [
            self.note("2026-01-01T00:00:00Z", "**F1 minor** finding", thread="t1", commit=self.earlier),
            self.note("2026-01-02T00:00:00Z", "Ask bob@example.test or @architect.", author="author"),
        ]
        section = self.digest([finding("F1")], notes).split("## Mentions with no later note")[1]
        self.assertEqual(["architect"], re.findall(r"^- @(\S+),", section, re.M))

    def test_with_nothing_sent_a_mention_counts_from_the_earlier_head_commit(self):
        notes = [
            self.note("2000-01-01T00:00:00Z", "@before, please look.", author="author"),
            self.note("2999-01-01T00:00:00Z", "@after, please look.", author="author"),
        ]
        section = self.digest([finding("F1")], notes).split("## Mentions with no later note")[1]
        self.assertEqual(["after"], re.findall(r"^- @(\S+),", section, re.M))


FAKE_GH = """#!PYTHON
import json, sys
args = sys.argv[1:]

def comment(url, state="COMMENTED"):
    return {"url": url, "author": {"login": "reviewer"}, "createdAt": "2026-01-01T00:00:0" + url[-1] + "Z",
            "body": "text of " + url, "originalCommit": {"oid": "abc1234"}, "pullRequestReview": {"state": state}}

if args[:2] == ["api", "graphql"]:
    if "cursor=threads-2" in args:
        print(json.dumps({"data": {"repository": {"pullRequest": {"reviewThreads": {
            "pageInfo": {"hasNextPage": False, "endCursor": None},
            "nodes": [{"id": "t2", "isResolved": True, "isOutdated": True, "comments": {
                "pageInfo": {"hasNextPage": False, "endCursor": None},
                "nodes": [comment("u/6")]}}]}}}}}))
    elif any("reviewThreads" in a for a in args):
        print(json.dumps({"data": {"repository": {"pullRequest": {"reviewThreads": {
            "pageInfo": {"hasNextPage": True, "endCursor": "threads-2"},
            "nodes": [{"id": "t1", "isResolved": False, "isOutdated": False, "comments": {
                "pageInfo": {"hasNextPage": True, "endCursor": "c1"},
                "nodes": [comment("u/1")]}}]}}}}}))
    else:
        print(json.dumps({"data": {"node": {"comments": {
            "pageInfo": {"hasNextPage": False, "endCursor": None},
            "nodes": [comment("u/2"), comment("u/3", state="PENDING")]}}}}))
elif args[-1].endswith("/reviews"):
    print(json.dumps([[{"state": "PENDING", "body": "draft", "html_url": "r/9", "user": {"login": "reviewer"},
                        "commit_id": "abc1234"},
                       {"state": "COMMENTED", "body": "sent", "html_url": "r/4", "user": {"login": "reviewer"},
                        "submitted_at": "2026-01-01T00:00:04Z", "commit_id": "abc1234"}],
                      [{"state": "APPROVED", "body": "last page", "html_url": "r/7", "user": {"login": "reviewer"},
                        "submitted_at": "2026-01-01T00:00:07Z", "commit_id": "abc1234"}]]))
else:
    print(json.dumps([[{"html_url": "i/5", "user": {"login": "author"}, "created_at": "2026-01-01T00:00:05Z",
                        "body": "c"}]]))
"""


class FetchTest(unittest.TestCase):
    def fetch(self, gh_source):
        """Run the fetch with a `gh` on PATH whose source is gh_source."""
        bin_dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, bin_dir)
        gh = os.path.join(bin_dir, "gh")
        with open(gh, "w") as fh:
            fh.write(gh_source)
        os.chmod(gh, 0o755)
        return subprocess.run([sys.executable, SCRIPT, "--fetch-github", "o/r#1"], capture_output=True, text=True,
                              env=dict(os.environ, PATH=bin_dir + os.pathsep + os.environ["PATH"]))

    def test_the_fetch_reads_every_page_and_leaves_out_what_is_pending(self):
        result = self.fetch(FAKE_GH.replace("PYTHON", sys.executable))
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual([("u/1", "reviewer"), ("u/2", "reviewer"), ("r/4", "reviewer"), ("i/5", "author"),
                          ("u/6", "reviewer"), ("r/7", "reviewer")],
                         [(n["url"], n["author"]) for n in json.loads(result.stdout)])

    def test_a_fetched_note_carries_its_place_its_text_and_the_state_of_its_thread(self):
        result = self.fetch(FAKE_GH.replace("PYTHON", sys.executable))
        self.assertEqual(0, result.returncode, result.stderr)
        notes = {n["url"]: n for n in json.loads(result.stdout)}
        for name, expected in (
                ("the root of a thread", {
                    "thread": "t1", "url": "u/1", "author": "reviewer", "created_at": "2026-01-01T00:00:01Z",
                    "body": "text of u/1", "commit": "abc1234", "resolved": False, "outdated": False}),
                ("a reply", {
                    "thread": "t1", "url": "u/2", "author": "reviewer", "created_at": "2026-01-01T00:00:02Z",
                    "body": "text of u/2", "commit": "abc1234", "resolved": False, "outdated": False}),
                ("a resolved, outdated thread", {
                    "thread": "t2", "url": "u/6", "author": "reviewer", "created_at": "2026-01-01T00:00:06Z",
                    "body": "text of u/6", "commit": "abc1234", "resolved": True, "outdated": True}),
                ("a review body", {
                    "thread": None, "url": "r/4", "author": "reviewer", "created_at": "2026-01-01T00:00:04Z",
                    "body": "sent", "commit": "abc1234", "resolved": None, "outdated": None}),
                ("a comment on the conversation", {
                    "thread": None, "url": "i/5", "author": "author", "created_at": "2026-01-01T00:00:05Z",
                    "body": "c", "commit": None, "resolved": None, "outdated": None})):
            with self.subTest(name):
                self.assertEqual(expected, notes[expected["url"]])

    def test_a_failing_gh_ends_the_fetch_with_its_command_and_its_error(self):
        result = self.fetch("#!/bin/sh\necho 'HTTP 401: Bad credentials (https://api.github.com/graphql)' >&2\n"
                            "exit 1\n")
        self.assertEqual((1, ""), (result.returncode, result.stdout), result.stderr)
        # The query argument shows as its first 40 characters; the arguments after it, as they are.
        self.assertRegex(result.stderr, r"\Around-digest: gh api graphql -f query=.{34}\.\.\. -f owner=o -f name=r"
                                        r" -F number=1 exited with 1: HTTP 401: Bad credentials"
                                        r" \(https://api\.github\.com/graphql\)\n\Z")


if __name__ == "__main__":
    unittest.main()
