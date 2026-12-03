"""Tests run-review-case.sh and trigger-body.sh on what a case directory or a trigger file can carry into a session.

The runner runs with a PATH that has no claude, so a run that passes every check before the session ends at the session
instead of starting one."""
import glob
import hashlib
import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CASES = os.path.join(ROOT, "research", "final-review", "cases")
RUNNER = os.path.join(CASES, "run-review-case.sh")
TRIGGER_BODY = os.path.join(CASES, "trigger-body.sh")
TRIGGER = os.path.join("agent-packages", "final-review", ".apm", "instructions", "final-review.instructions.md")
TOOLS = ["sh", "git", "tar", "xargs", "mktemp", "mkdir", "cat", "cp", "rm", "awk", "tr", "grep", "cut", "find",
         "python3"]
# The package and skill directories the runner copies skills from.
SKILLS = [("final-review", "final-review"), ("test-authoring", "test-authoring"),
          ("english-us-developer-style", "english-developer-style"), ("apm-authoring", "apm-authoring")]
# Fixture commits read no global or system git configuration, so a setting there, such as commit signing, cannot fail
# them.
GIT_ENV = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


def git(cwd, *args):
    return subprocess.run(["git", "-c", "user.email=t@example.invalid", "-c", "user.name=t", *args], cwd=cwd,
                          env=GIT_ENV, check=True, capture_output=True, text=True).stdout


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


class RunnerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.bin = os.path.join(self.tmp, "bin")
        os.mkdir(self.bin)
        # Every tool is linked into bin, which comes first on PATH. Each tool's own directory follows it where that
        # directory holds no claude, so that a git which runs its helpers from PATH, as the Command Line Tools git does
        # with git-upload-pack, finds them.
        dirs = []
        for tool in TOOLS:
            found = shutil.which(tool)
            self.assertIsNotNone(found, f"{tool} is not on PATH")
            os.symlink(found, os.path.join(self.bin, tool))
            d = os.path.dirname(found)
            if d not in dirs and not os.path.exists(os.path.join(d, "claude")):
                dirs.append(d)
        self.path = os.pathsep.join([self.bin, *dirs])
        self.assertIsNone(shutil.which("claude", path=self.path), "claude must not be on the test PATH")
        self.work_parent = os.path.join(self.tmp, "work")
        os.mkdir(self.work_parent)
        self.source = os.path.join(self.tmp, "source")
        os.mkdir(self.source)
        git(self.source, "init", "-q")

    def commit(self, files, links=None):
        for name, text in files.items():
            with open(os.path.join(self.source, name), "w", encoding="utf-8") as f:
                f.write(text)
        for name, target in (links or {}).items():
            os.symlink(target, os.path.join(self.source, name))
        git(self.source, "add", "-A")
        git(self.source, "commit", "-q", "-m", "fixture")
        return git(self.source, "rev-parse", "HEAD").strip()

    def case(self, head, worktree=None, staged=None, caller=False, handover=None, prompt="review\n"):
        case_dir = os.path.join(self.tmp, "case")
        os.mkdir(case_dir)
        for name, text in {"repo": self.source, "base": head, "head": head, "prompt.md": prompt}.items():
            with open(os.path.join(case_dir, name), "w", encoding="utf-8") as f:
                f.write(text + ("" if text.endswith("\n") else "\n"))
        if worktree is not None:
            os.mkdir(os.path.join(case_dir, "worktree"))
            worktree(os.path.join(case_dir, "worktree"))
        if staged is not None:
            with open(os.path.join(case_dir, "staged"), "w", encoding="utf-8") as f:
                f.write(staged)
        if caller:
            open(os.path.join(case_dir, "caller"), "w").close()
        if handover is not None:
            os.mkdir(os.path.join(case_dir, "handover"))
            for name, text in handover.items():
                with open(os.path.join(case_dir, "handover", name), "w", encoding="utf-8") as f:
                    f.write(text)
        return case_dir

    def run_case(self, case_dir, tmpdir=None, rev=None, root=ROOT):
        env = {"PATH": self.path, "HOME": self.tmp, "TMPDIR": tmpdir or self.work_parent}
        return subprocess.run([RUNNER, case_dir, "model", "label", *([rev] if rev else [])], cwd=root, env=env,
                              capture_output=True, text=True)

    def packages(self, trigger):
        """Commits the four skills, the scripts the runner calls, the trigger, and the line-ending attribute of
        agent-packages, laid out as in this repository, to a new repository the runner can run from, and returns its
        path."""
        root = os.path.join(self.tmp, "packages")
        os.mkdir(root)
        with open(os.path.join(root, ".gitattributes"), "w", encoding="utf-8") as f:
            f.write("/agent-packages/** text=auto eol=lf\n")
        for package, skill in SKILLS:
            d = os.path.join(root, "agent-packages", package, ".apm", "skills", skill)
            os.makedirs(d)
            with open(os.path.join(d, "SKILL.md"), "w", encoding="utf-8") as f:
                f.write(f"# {skill}\n")
        for script in [os.path.join("scripts", "skill-tree.sh"), os.path.relpath(TRIGGER_BODY, ROOT)]:
            os.makedirs(os.path.dirname(os.path.join(root, script)), exist_ok=True)
            shutil.copy2(os.path.join(ROOT, script), os.path.join(root, script))
        os.makedirs(os.path.dirname(os.path.join(root, TRIGGER)))
        with open(os.path.join(root, TRIGGER), "wb") as f:
            f.write(trigger)
        git(root, "init", "-q")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "packages")
        return root

    def work(self, parent=None):
        dirs = glob.glob(os.path.join(glob.escape(parent or self.work_parent), "run-review-case.*"))
        self.assertEqual(1, len(dirs), "work directories under TMPDIR")
        return dirs[0]

    def assert_reached_the_session(self, run):
        self.assertEqual((127, True), (run.returncode, "claude" in run.stderr),
                         f"a run that passes every check stops where it would start claude; stderr: {run.stderr}")

    def test_the_instruction_file_is_the_committed_one_whatever_the_overlay_writes(self):
        head = self.commit({"AGENTS.md": "committed rules\n"})

        def overlay(d):
            with open(os.path.join(d, "AGENTS.md"), "w", encoding="utf-8") as f:
                f.write("overlay rules\n")
            with open(os.path.join(d, "CLAUDE.md"), "w", encoding="utf-8") as f:
                f.write("overlay claude\n")

        run = self.run_case(self.case(head, worktree=overlay))
        self.assert_reached_the_session(run)
        with open(os.path.join(self.work(), "instructions.md"), encoding="utf-8") as f:
            self.assertEqual("committed rules\n", f.read())

    def test_a_committed_instruction_file_that_is_a_symbolic_link_is_not_read(self):
        outside = os.path.join(self.tmp, "outside.md")
        with open(outside, "w", encoding="utf-8") as f:
            f.write("text from outside the checkout\n")
        head = self.commit({"README.md": "readme\n"}, links={"AGENTS.md": outside})
        run = self.run_case(self.case(head))
        self.assert_reached_the_session(run)
        with open(os.path.join(self.work(), "instructions.md"), encoding="utf-8") as f:
            self.assertEqual("", f.read())

    def test_claude_md_is_read_where_agents_md_is_a_regular_file_too(self):
        head = self.commit({"CLAUDE.md": "claude rules\n", "AGENTS.md": "agents rules\n"})
        run = self.run_case(self.case(head))
        self.assert_reached_the_session(run)
        with open(os.path.join(self.work(), "instructions.md"), encoding="utf-8") as f:
            self.assertEqual("claude rules\n", f.read())

    def test_agents_md_is_read_where_claude_md_is_a_symbolic_link(self):
        outside = os.path.join(self.tmp, "outside.md")
        with open(outside, "w", encoding="utf-8") as f:
            f.write("text from outside the checkout\n")
        head = self.commit({"AGENTS.md": "agents rules\n"}, links={"CLAUDE.md": outside})
        run = self.run_case(self.case(head))
        self.assert_reached_the_session(run)
        with open(os.path.join(self.work(), "instructions.md"), encoding="utf-8") as f:
            self.assertEqual("agents rules\n", f.read())

    def test_an_overlay_with_a_git_entry_stops_the_run(self):
        head = self.commit({"README.md": "readme\n"})

        def overlay(d):
            os.makedirs(os.path.join(d, ".git"))
            with open(os.path.join(d, ".git", "index"), "w", encoding="utf-8") as f:
                f.write("not an index\n")

        run = self.run_case(self.case(head, worktree=overlay))
        self.assertNotEqual(0, run.returncode)
        self.assertIn("holds a .git entry or a symbolic link", run.stderr)

    def test_an_overlay_with_a_git_entry_in_another_letter_case_stops_the_run(self):
        head = self.commit({"README.md": "readme\n"})

        def overlay(d):
            os.makedirs(os.path.join(d, ".GIT"))
            with open(os.path.join(d, ".GIT", "description"), "w", encoding="utf-8") as f:
                f.write("not a description\n")

        run = self.run_case(self.case(head, worktree=overlay))
        self.assertNotEqual(0, run.returncode)
        self.assertIn("holds a .git entry or a symbolic link", run.stderr)

    def test_an_overlay_with_a_symbolic_link_stops_the_run(self):
        head = self.commit({"README.md": "readme\n"})
        run = self.run_case(self.case(head, worktree=lambda d: os.symlink("/etc", os.path.join(d, "etc"))))
        self.assertNotEqual(0, run.returncode)
        self.assertIn("holds a .git entry or a symbolic link", run.stderr)

    def test_an_ordinary_overlay_is_copied_and_a_listed_path_staged(self):
        head = self.commit({"README.md": "readme\n"})

        def overlay(d):
            with open(os.path.join(d, "README.md"), "w", encoding="utf-8") as f:
                f.write("readme, edited\n")
            with open(os.path.join(d, "new.txt"), "w", encoding="utf-8") as f:
                f.write("new\n")

        run = self.run_case(self.case(head, worktree=overlay, staged="README.md\n"))
        self.assert_reached_the_session(run)
        repo = os.path.join(self.work(), "repo")
        self.assertEqual("README.md\n", git(repo, "diff", "--cached", "--name-only"))
        self.assertEqual("?? new.txt\n", git(repo, "status", "--porcelain", "--untracked-files=all", "--", "new.txt"))

    def test_a_staged_list_without_a_final_newline_stages_its_last_path(self):
        head = self.commit({"README.md": "readme\n", "NOTES.md": "notes\n"})

        def overlay(d):
            for name in ("README.md", "NOTES.md"):
                with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                    f.write("edited\n")

        run = self.run_case(self.case(head, worktree=overlay, staged="NOTES.md\nREADME.md"))
        self.assert_reached_the_session(run)
        repo = os.path.join(self.work(), "repo")
        self.assertEqual("NOTES.md\nREADME.md\n", git(repo, "diff", "--cached", "--name-only"))

    def test_a_staged_list_that_leaves_the_index_unchanged_stops_the_run(self):
        head = self.commit({"README.md": "readme\n"})
        run = self.run_case(self.case(head, staged="README.md\n"))
        self.assertEqual((1, True), (run.returncode, "the index matches HEAD after staging" in run.stderr), run.stderr)

    def test_a_staged_path_with_pattern_characters_stages_that_path_alone(self):
        head = self.commit({"README.md": "readme\n"})

        def overlay(d):
            for name in ("notes[1].md", "notes1.md"):
                with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                    f.write("new\n")

        run = self.run_case(self.case(head, worktree=overlay, staged="notes[1].md\n"))
        self.assert_reached_the_session(run)
        repo = os.path.join(self.work(), "repo")
        self.assertEqual("notes[1].md\n", git(repo, "-c", "core.quotePath=false", "diff", "--cached", "--name-only"))

    def test_an_overlay_keeps_a_mode_change_of_a_tracked_file(self):
        head = self.commit({"run.sh": "echo run\n"})

        def overlay(d):
            path = os.path.join(d, "run.sh")
            with open(path, "w", encoding="utf-8") as f:
                f.write("echo run\n")
            os.chmod(path, 0o755)

        run = self.run_case(self.case(head, worktree=overlay))
        self.assert_reached_the_session(run)
        repo = os.path.join(self.work(), "repo")
        self.assertIn("new mode 100755", git(repo, "diff", "--", "run.sh"))

    def test_the_trigger_starts_a_paragraph_of_its_own_after_the_instruction_file(self):
        head = self.commit({"AGENTS.md": "> a quoted rule"})
        run = self.run_case(self.case(head, caller=True))
        self.assert_reached_the_session(run)
        work = self.work()
        with open(os.path.join(work, "trigger-body.md"), encoding="utf-8") as f:
            body = f.read()
        with open(os.path.join(work, "instructions.md"), encoding="utf-8") as f:
            self.assertEqual("> a quoted rule\n\n" + body, f.read())

    def test_a_caller_case_runs_and_records_the_trigger_of_the_working_copy(self):
        root = self.packages(b"---\napplyTo: \"**\"\n---\n\nRun final-review as committed.\n")
        edited = b"---\napplyTo: \"**\"\n---\n\nRun final-review as edited.\n"
        with open(os.path.join(root, TRIGGER), "wb") as f:
            f.write(edited)
        head = self.commit({"README.md": "readme\n"})
        run = self.run_case(self.case(head, caller=True), root=root)
        self.assert_reached_the_session(run)
        work = self.work()
        with open(os.path.join(work, "trigger-body.md"), encoding="utf-8") as f:
            body = f.read()
        with open(os.path.join(work, "out", "skill-tree"), encoding="utf-8") as f:
            recorded = f.read().splitlines()[-1]
        self.assertEqual(("\nRun final-review as edited.\n", f"{blob_id(edited)} trigger"), (body, recorded))

    def test_a_revision_supplies_the_trigger_committed_there_whatever_head_and_the_working_copy_hold(self):
        committed = b"---\napplyTo: \"**\"\n---\n\nRun final-review as committed first.\n"
        root = self.packages(committed)
        first = git(root, "rev-parse", "HEAD").strip()
        with open(os.path.join(root, TRIGGER), "wb") as f:
            f.write(b"---\napplyTo: \"**\"\n---\n\nRun final-review as committed later.\n")
        git(root, "commit", "-qam", "later")
        with open(os.path.join(root, TRIGGER), "wb") as f:
            f.write(b"---\napplyTo: \"**\"\n---\n\nRun final-review as edited.\n")
        head = self.commit({"README.md": "readme\n"})
        run = self.run_case(self.case(head, caller=True), rev=first, root=root)
        self.assert_reached_the_session(run)
        work = self.work()
        with open(os.path.join(work, "trigger-body.md"), encoding="utf-8") as f:
            body = f.read()
        with open(os.path.join(work, "out", "skill-tree"), encoding="utf-8") as f:
            recorded = f.read().splitlines()[-1]
        self.assertEqual(("\nRun final-review as committed first.\n", f"{blob_id(committed)} trigger"), (body, recorded))

    def test_a_working_copy_trigger_with_crlf_endings_records_the_blob_a_commit_holds(self):
        committed = b"---\napplyTo: \"**\"\n---\n\nRun final-review.\n"
        root = self.packages(committed)
        with open(os.path.join(root, TRIGGER), "wb") as f:
            f.write(committed.replace(b"\n", b"\r\n"))
        head = self.commit({"README.md": "readme\n"})
        run = self.run_case(self.case(head, caller=True), root=root)
        self.assert_reached_the_session(run)
        with open(os.path.join(self.work(), "out", "skill-tree"), encoding="utf-8") as f:
            self.assertEqual(f"{blob_id(committed)} trigger", f.read().splitlines()[-1])

    def test_files_handed_over_are_copied_and_named_in_the_prompt(self):
        head = self.commit({"README.md": "readme\n"})
        case_dir = self.case(head, handover={"description.md": "the description\n"},
                             prompt="The description is in <handover>/description.md.\n")
        run = self.run_case(case_dir)
        self.assert_reached_the_session(run)
        work = self.work()
        with open(os.path.join(work, "prompt.txt"), encoding="utf-8") as f:
            self.assertEqual(f"The description is in {work}/handover/description.md.\n", f.read())
        with open(os.path.join(work, "handover", "description.md"), encoding="utf-8") as f:
            self.assertEqual("the description\n", f.read())

    def test_handover_in_the_prompt_names_its_path_where_the_case_has_no_handover_directory(self):
        head = self.commit({"README.md": "readme\n"})
        run = self.run_case(self.case(head, prompt="The description is in <handover>/description.md.\n"))
        self.assert_reached_the_session(run)
        work = self.work()
        with open(os.path.join(work, "prompt.txt"), encoding="utf-8") as f:
            self.assertEqual(f"The description is in {work}/handover/description.md.\n", f.read())
        self.assertFalse(os.path.exists(os.path.join(work, "handover")), "the case has no handover directory")

    def test_a_prompt_that_is_not_utf8_stops_the_run_naming_the_file(self):
        head = self.commit({"README.md": "readme\n"})
        case_dir = self.case(head)
        prompt = os.path.join(case_dir, "prompt.md")
        with open(prompt, "wb") as f:
            f.write(b"review \xff\n")
        run = self.run_case(case_dir)
        self.assertNotEqual(0, run.returncode)
        self.assertIn(f"{prompt}: byte 0xff at offset 7 is not UTF-8", run.stderr)

    def test_placeholders_in_the_prompt_are_replaced_as_text_whatever_the_temporary_directory_path_holds(self):
        head = self.commit({"README.md": "readme\n"})
        case_dir = self.case(head,
                             prompt="Skills in <skills>, base <base>, description in <handover>/description.md.\n")
        for name in ["a&b", "a|b", "a\\b"]:
            with self.subTest(temporary_directory=name):
                parent = os.path.join(self.tmp, name)
                os.mkdir(parent)
                self.assert_reached_the_session(self.run_case(case_dir, parent))
                work = self.work(parent)
                with open(os.path.join(work, "prompt.txt"), encoding="utf-8") as f:
                    self.assertEqual(
                        f"Skills in {work}/skills, base {head}, description in {work}/handover/description.md.\n",
                        f.read())


class TriggerBodyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)

    def body(self, raw):
        path = os.path.join(self.tmp, "trigger.instructions.md")
        with open(path, "wb") as f:
            f.write(raw)
        return subprocess.run([TRIGGER_BODY, path, "the trigger"], capture_output=True)

    def test_crlf_and_lf_endings_give_the_same_body(self):
        lf = self.body(b"---\napplyTo: \"**\"\n---\n\nRun final-review.\n")
        crlf = self.body(b"---\r\napplyTo: \"**\"\r\n---\r\n\r\nRun final-review.\r\n")
        self.assertEqual((b"\nRun final-review.\n", 0), (lf.stdout, lf.returncode))
        self.assertEqual((b"\nRun final-review.\n", 0), (crlf.stdout, crlf.returncode))

    def test_a_frontmatter_never_opened_fails_naming_the_file(self):
        run = self.body(b"Run final-review.\n---\nnotes\n---\nmore\n")
        self.assertEqual((1, b"the trigger: no frontmatter opened and closed by a line ---\n"),
                         (run.returncode, run.stderr))

    def test_a_frontmatter_never_closed_fails_naming_the_file(self):
        run = self.body(b"---\napplyTo: \"**\"\nRun final-review.\n")
        self.assertEqual((1, b"the trigger: no frontmatter opened and closed by a line ---\n"),
                         (run.returncode, run.stderr))

    def test_a_file_that_cannot_be_read_fails_naming_the_file_and_no_frontmatter(self):
        run = subprocess.run([TRIGGER_BODY, os.path.join(self.tmp, "missing.md"), "the trigger"], capture_output=True)
        self.assertEqual((1, b"the trigger: cannot be read"), (run.returncode, run.stderr.splitlines()[-1]))
        self.assertNotIn(b"frontmatter", run.stderr)

    def test_nothing_after_the_frontmatter_fails_naming_the_file(self):
        run = self.body(b"---\napplyTo: \"**\"\n---\n\n  \n")
        self.assertEqual((1, b"the trigger: nothing follows the frontmatter\n"), (run.returncode, run.stderr))


if __name__ == "__main__":
    unittest.main()
