"""Tests for scripts/run_skill_case.py.

Most tests build a scratch git repository holding a skill under test, a
companion skill, and a case directory, and run the script there as a
subprocess: with --dry-run, or with a stand-in `claude` on PATH that prints a
fixed session. The others call its functions in the test process.

Run them through `make test`.
"""

from __future__ import annotations

import contextlib
import errno
import fcntl
import importlib.util
import io
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import textwrap
import threading
import unittest
from pathlib import Path
from unittest import mock
import tempfile
from tempfile import TemporaryDirectory

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts/run_skill_case.py"
SKILL_TREE_SH = REPO_ROOT / "scripts/skill-tree.sh"

# run_skill_case.py imports skill_tree from its own directory, as Python does for a script.
sys.path.insert(0, str(SCRIPT.parent))

_spec = importlib.util.spec_from_file_location("run_skill_case", SCRIPT)
assert _spec is not None and _spec.loader is not None
runner = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(runner)
skill_tree = sys.modules["skill_tree"]

SKILL = "agent-packages/demo/.apm/skills/demo"
OTHER = "agent-packages/other/.apm/skills/other"
STYLE = "agent-packages/style/.apm/skills/style"

SESSION = (
    '{"is_error": false, "result": "drafted text\\n\\n", "usage": {"input_tokens": 10,'
    ' "cache_creation_input_tokens": 5, "cache_read_input_tokens": 100,'
    ' "output_tokens": 7}, "total_cost_usd": 0.123456, "num_turns": 3,'
    ' "duration_ms": 45678}'
)


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-c", "user.name=test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false",
         "-c", "tag.gpgsign=false", "-c", f"core.hooksPath={os.devnull}", *args],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    ).stdout


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class RunSkillCaseTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        # Outside self.tmp, which tests list.
        trap = TemporaryDirectory()
        self.addCleanup(trap.cleanup)
        self.claude_ran = Path(trap.name) / "claude-ran"
        write(Path(trap.name) / "claude", f"#!/bin/sh\ntouch '{self.claude_ran}'\n")
        (Path(trap.name) / "claude").chmod(0o755)
        git(self.repo, "init", "-q")
        # The developer's hooks would run on the fixture's commits, and on the git calls of the code under test.
        git(self.repo, "config", "core.hooksPath", os.devnull)
        write(self.repo / ".gitignore", "*.log\n")
        write(self.repo / SKILL / "SKILL.md", "demo skill\n")
        write(self.repo / SKILL / "references/b.md", "b\n")
        write(self.repo / SKILL / "references/a.md", "a\n")
        write(self.repo / SKILL / "references/nested/deep.md", "deep\n")
        write(self.repo / SKILL / "scripts/check.sh", "#!/bin/sh\n")
        (self.repo / SKILL / "scripts/check.sh").chmod(0o755)
        write(self.repo / OTHER / "SKILL.md", "other skill\n")
        write(self.repo / STYLE / "SKILL.md", "style skill\n")
        write(self.repo / STYLE / "references/style-notes.md", "notes\n")
        self.case = self.repo / "research/demo/cases/one"
        write(self.case / "prompt.md", "Write the text.\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "initial")

    def run_script(self, *args: str, env: dict | None = None):
        """Run the script; without env, a `claude` on PATH creates self.claude_ran."""
        if env is None:
            env = dict(os.environ, PATH=f"{self.claude_ran.parent}{os.pathsep}{os.environ['PATH']}")
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--skill", SKILL, "--companion", STYLE, *args],
            cwd=self.repo,
            capture_output=True,
            text=True,
            env=env,
        )

    def dry_run(self, *args: str, out: Path | None = None) -> Path:
        out = out or self.tmp / "dry"
        result = self.run_script(*args, "--dry-run", str(out), str(self.case), "opus", "result")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertFalse(self.claude_ran.exists(), "the dry run called claude")
        return out

    def refused(self, *args: str) -> str:
        """Run a dry run that has to fail, and return its stderr."""
        out = self.tmp / "refused"
        result = self.run_script(*args, "--dry-run", str(out), str(self.case), "opus", "result")
        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertNotIn("Traceback", result.stderr)
        self.assertFalse(self.claude_ran.exists(), "the dry run called claude")
        return result.stderr

    def staged(self, out: Path) -> list[str]:
        root = out / "skills"
        return sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file())

    def test_dry_run_stages_the_files_git_would_commit_from_the_working_copy(self):
        write(self.repo / SKILL / "references/untracked.md", "new\n")
        write(self.repo / SKILL / "debug.log", "ignored\n")
        (self.repo / SKILL / "references/b.md").unlink()

        out = self.dry_run()

        self.assertEqual(
            [
                "demo/SKILL.md",
                "demo/references/a.md",
                "demo/references/nested/deep.md",
                "demo/references/untracked.md",
                "demo/scripts/check.sh",
                "style/SKILL.md",
                "style/references/style-notes.md",
            ],
            self.staged(out),
        )
        mode = (out / "skills/demo/scripts/check.sh").stat().st_mode
        self.assertTrue(mode & stat.S_IXUSR, f"mode of scripts/check.sh: {oct(mode)}")

    def test_dry_run_writes_the_prompt_argv_and_destination(self):
        out = self.dry_run("--effort", "high")

        self.assertEqual(
            textwrap.dedent(
                f"""\
                Before you write anything, read each of these files in full with the Read tool, and follow them:

                - {out}/skills/demo/SKILL.md
                - {out}/skills/demo/references/a.md
                - {out}/skills/demo/references/b.md
                - {out}/skills/style/SKILL.md

                There is no repository checkout and no network: everything you know about the change is below. Your final
                message is the deliverable: give the requested text only, with no preamble and no notes about your process.

                Write the text.
                """
            ),
            (out / "prompt.txt").read_text(),
        )
        self.assertEqual(
            [
                "claude", "-p", "--safe-mode", "--settings", '{"language":"English"}',
                "--model", "opus", "--effort", "high", "--tools", "Read",
                "--output-format", "json", "--permission-mode", "bypassPermissions",
                "--no-session-persistence",
            ],
            (out / "claude.argv").read_text().splitlines(),
        )
        self.assertEqual(f"{self.case}/opus\n", (out / "dest").read_text())
        self.assertEqual([], os.listdir(out / "session"))

    def test_rev_stages_the_committed_skill_and_records_its_tree(self):
        write(self.repo / SKILL / "SKILL.md", "edited after the commit\n")

        out = self.dry_run("--rev", "HEAD")

        self.assertEqual("demo skill\n", (out / "skills/demo/SKILL.md").read_text())
        mode = (out / "skills/demo/scripts/check.sh").stat().st_mode
        self.assertTrue(mode & stat.S_IXUSR, f"mode of scripts/check.sh: {oct(mode)}")
        self.assertEqual(
            git(self.repo, "rev-parse", f"HEAD:{SKILL}"),
            (out / "out/skill-tree").read_text(),
        )

    def test_rev_stages_an_older_commit_and_records_its_tree(self):
        older = git(self.repo, "rev-parse", "HEAD").strip()
        write(self.repo / SKILL / "SKILL.md", "second commit\n")
        write(self.repo / SKILL / "references/c.md", "c\n")
        write(self.repo / STYLE / "SKILL.md", "second style\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "second")

        out = self.dry_run("--rev", older)

        self.assertEqual("demo skill\n", (out / "skills/demo/SKILL.md").read_text())
        self.assertEqual("style skill\n", (out / "skills/style/SKILL.md").read_text(), "the companion's bytes")
        self.assertNotIn("demo/references/c.md", self.staged(out))
        self.assertEqual(git(self.repo, "rev-parse", f"{older}:{SKILL}"), (out / "out/skill-tree").read_text())

    def test_rev_names_one_tree_for_the_whole_run_when_the_branch_moves(self):
        first = git(self.repo, "rev-parse", "HEAD").strip()
        out = self.tmp / "dry"
        real = runner.stage

        def commit_then_stage(repo, tree, skill, skills_dir):
            if skill == STYLE:
                write(self.repo / STYLE / "SKILL.md", "moved style\n")
                write(self.repo / SKILL / "SKILL.md", "moved demo\n")
                git(self.repo, "commit", "-q", "-am", "moved")
            real(repo, tree, skill, skills_dir)

        cwd = os.getcwd()
        os.chdir(self.repo)
        runner.stage = commit_then_stage
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                runner.main(["--skill", SKILL, "--companion", STYLE, "--rev", "HEAD", "--dry-run", str(out),
                             str(self.case), "opus", "r"])
        finally:
            runner.stage = real
            os.chdir(cwd)
        self.assertEqual("style skill\n", (out / "skills/style/SKILL.md").read_text())
        self.assertEqual("demo skill\n", (out / "skills/demo/SKILL.md").read_text())
        self.assertEqual(git(self.repo, "rev-parse", f"{first}:{SKILL}"), (out / "out/skill-tree").read_text())

    def test_rev_stages_blob_bytes_that_git_archive_would_convert(self):
        write(self.repo / ".gitattributes", "*.cmd eol=crlf\n")
        write(self.repo / SKILL / "run.cmd", "a\nb\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "eol")

        out = self.dry_run("--rev", "HEAD")

        self.assertEqual(b"a\nb\n", (out / "skills/demo/run.cmd").read_bytes())

    def test_the_working_copy_stages_the_blob_git_add_normalizes(self):
        write(self.repo / ".gitattributes", "*.md text=auto eol=lf\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "eol")
        (self.repo / SKILL / "SKILL.md").write_bytes(b"demo skill\r\n")

        out = self.dry_run()

        self.assertEqual(b"demo skill\n", (out / "skills/demo/SKILL.md").read_bytes())

    def test_the_recorded_skill_tree_is_what_skill_tree_sh_prints_for_the_working_copy(self):
        write(self.repo / SKILL / "SKILL.md", "edited\n")
        write(self.repo / SKILL / "references/untracked.md", "new\n")
        (self.repo / SKILL / "references/b.md").unlink()

        out = self.dry_run()

        printed = subprocess.run(
            [str(SKILL_TREE_SH), SKILL], cwd=self.repo,
            capture_output=True, text=True, check=True,
        ).stdout
        self.assertEqual(printed, (out / "out/skill-tree").read_text())
        self.assertNotEqual(git(self.repo, "rev-parse", f"HEAD:{SKILL}"), printed)

    def working_copy_id(self, path: str) -> str:
        """Return the id of path in HEAD's tree with its working copy added, as git computes it."""
        with TemporaryDirectory() as index_dir:
            env = dict(os.environ, GIT_INDEX_FILE=os.path.join(index_dir, "index"), GIT_LITERAL_PATHSPECS="1")

            def run(*args: str) -> str:
                return subprocess.run(["git", *args], cwd=self.repo, env=env, check=True, capture_output=True,
                                      text=True).stdout

            run("read-tree", "HEAD")
            run("add", "-A", "--", path)
            return run("rev-parse", f"{run('write-tree').strip()}:{path}")

    def test_the_runner_and_skill_tree_sh_record_the_id_of_the_directory_a_spelling_names(self):
        colon = ":colon/.apm/skills/colon"
        write(self.repo / colon / "SKILL.md", "colon\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "colon")
        write(self.repo / SKILL / "SKILL.md", "edited\n")
        spellings = {
            SKILL: [f"./{SKILL}/", "agent-packages//demo/./.apm/skills/demo",
                    "agent-packages/x/../demo/.apm/skills/demo", f"{SKILL}/references/..",
                    f"{SKILL}/./references/../"],
            colon: [colon, f"./{colon}/"],
        }
        for canonical, names in spellings.items():
            for source, rev in {"the working copy": (), "revision HEAD": ("HEAD",)}.items():
                expected = git(self.repo, "rev-parse", f"HEAD:{canonical}") if rev else self.working_copy_id(canonical)
                for index, spelling in enumerate(names):
                    with self.subTest(spelling=spelling, source=source):
                        out = self.dry_run("--skill", spelling, *(("--rev", *rev) if rev else ()),
                                           out=self.tmp / f"dry-{len(canonical)}-{len(rev)}-{index}")
                        printed = subprocess.run([str(SKILL_TREE_SH), spelling, *rev], cwd=self.repo,
                                                 capture_output=True, text=True)

                        self.assertEqual(expected, (out / "out/skill-tree").read_text(), "the runner's skill-tree")
                        self.assertEqual(0, printed.returncode, printed.stderr)
                        self.assertEqual(expected, printed.stdout, "skill-tree.sh")

    def test_a_path_that_leaves_the_repository_is_refused_by_the_runner_and_by_skill_tree_sh(self):
        for path in (f"../{SKILL}", str(self.repo / SKILL), f"{SKILL}/../../../../.."):
            with self.subTest(path=path):
                printed = subprocess.run([str(SKILL_TREE_SH), path], cwd=self.repo, capture_output=True, text=True)

                self.assertIn(f"skill path {path} (--skill) must be relative to the repository root",
                              self.refused("--skill", path))
                self.assertNotEqual(0, printed.returncode, printed.stdout)
                self.assertIn(f"skill path {path} must be relative to the repository root", printed.stderr)

    def test_skill_tree_sh_refuses_a_path_that_names_no_directory(self):
        os.symlink("SKILL.md", self.repo / SKILL / "linked")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "link")
        gitlink = "1" * 40
        git(self.repo, "update-index", "--add", "--cacheinfo", f"160000,{gitlink},{SKILL}/module")
        git(self.repo, "commit", "-q", "-m", "submodule")
        cases = [
            ("a file", f"{SKILL}/SKILL.md", "file", ((), ("HEAD",))),
            ("a symbolic link", f"{SKILL}/linked", "symbolic link", ((), ("HEAD",))),
            # A working copy has no checkout of the submodule for git add to read.
            ("a submodule", f"{SKILL}/module", "submodule", (("HEAD",),)),
        ]
        for name, path, kind, sources in cases:
            for rev in sources:
                with self.subTest(name, rev=rev):
                    printed = subprocess.run([str(SKILL_TREE_SH), path, *rev], cwd=self.repo,
                                             capture_output=True, text=True)

                    self.assertNotEqual(0, printed.returncode, printed.stdout)
                    self.assertEqual("", printed.stdout)
                    self.assertIn(f"{path} is a {kind}; a skill is a directory", printed.stderr)

    def test_skill_tree_sh_reads_the_path_from_the_repository_root_in_a_subdirectory(self):
        write(self.repo / SKILL / "SKILL.md", "edited\n")
        for source, rev, expected in (
            ("the working copy", (), self.working_copy_id(SKILL)),
            ("revision HEAD", ("HEAD",), git(self.repo, "rev-parse", f"HEAD:{SKILL}")),
        ):
            with self.subTest(source):
                printed = subprocess.run([str(SKILL_TREE_SH), SKILL, *rev], cwd=self.repo / "research",
                                         capture_output=True, text=True)

                self.assertEqual(0, printed.returncode, printed.stderr)
                self.assertEqual(expected, printed.stdout)

    def test_skill_tree_sh_leaves_no_object_store_behind(self):
        runs = self.tmp / "runs"
        runs.mkdir()
        write(self.repo / SKILL / "SKILL.md", "edited\n")

        printed = subprocess.run([str(SKILL_TREE_SH), SKILL], cwd=self.repo, capture_output=True, text=True,
                                 env=dict(os.environ, TMPDIR=str(runs)))

        self.assertEqual(0, printed.returncode, printed.stderr)
        # Apple's git writes xcrun_db to TMPDIR as well.
        self.assertEqual([], [name for name in os.listdir(runs) if not name.startswith("xcrun_db")])

    def test_a_skill_of_a_skills_file_is_refused_naming_the_file(self):
        missing = "agent-packages/missing/.apm/skills/missing"
        for line, args, message in (
            (missing, (), f"{missing} (the case's skills file) does not exist in the working copy"),
            (missing, ("--rev", "HEAD"), f"{missing} (the case's skills file) does not exist in revision HEAD"),
            (f"../{OTHER}", (), f"skill path ../{OTHER} (the case's skills file) must be relative"),
        ):
            with self.subTest(line=line, args=args):
                write(self.case / "skills", f"{line}\n")

                self.assertIn(message, self.refused(*args))

    def test_a_replace_ref_does_not_change_the_staged_bytes(self):
        original = git(self.repo, "rev-parse", f"HEAD:{SKILL}/SKILL.md").strip()
        replacement = subprocess.run(["git", "hash-object", "-w", "--stdin"], cwd=self.repo, input="replaced\n",
                                     capture_output=True, text=True, check=True).stdout.strip()
        git(self.repo, "replace", original, replacement)
        for name, args in {"revision HEAD": ("--rev", "HEAD"), "the working copy": ()}.items():
            with self.subTest(name):
                out = self.dry_run(*args, out=self.tmp / name.replace(" ", "-"))

                self.assertEqual("demo skill\n", (out / "skills/demo/SKILL.md").read_text())

    def test_a_replaced_commit_does_not_change_the_recorded_tree(self):
        original = git(self.repo, "rev-parse", f"HEAD:{SKILL}")
        write(self.repo / SKILL / "SKILL.md", "replacement commit\n")
        git(self.repo, "commit", "-q", "-am", "replacement")
        replacement = git(self.repo, "rev-parse", "HEAD").strip()
        git(self.repo, "reset", "-q", "--hard", "HEAD~1")
        git(self.repo, "replace", git(self.repo, "rev-parse", "HEAD").strip(), replacement)

        out = self.dry_run("--rev", "HEAD")
        printed = subprocess.run([str(SKILL_TREE_SH), SKILL, "HEAD"], cwd=self.repo,
                                 capture_output=True, text=True, check=True).stdout

        self.assertEqual(original, (out / "out/skill-tree").read_text())
        self.assertEqual(original, printed)

    @unittest.skipIf(os.geteuid() == 0, "root writes to a read-only directory")
    def test_a_run_from_the_working_copy_writes_nothing_to_the_repository_object_store(self):
        write(self.repo / STYLE / "SKILL.md", "edited companion\n")
        objects = self.repo / ".git/objects"
        before = sorted(str(p.relative_to(objects)) for p in objects.rglob("*"))
        directories = [objects, *(p for p in objects.rglob("*") if p.is_dir())]
        for directory in directories:
            directory.chmod(0o555)
            self.addCleanup(directory.chmod, 0o755)
        for name, args in {"a baseline": ("--baseline",), "a run": ()}.items():
            with self.subTest(name):
                out = self.dry_run(*args, out=self.tmp / name.replace(" ", "-"))

                self.assertEqual("edited companion\n", (out / "skills/style/SKILL.md").read_text())
        printed = subprocess.run([str(SKILL_TREE_SH), STYLE], cwd=self.repo,
                                 capture_output=True, text=True)
        self.assertEqual(0, printed.returncode, printed.stderr)
        self.assertEqual(before, sorted(str(p.relative_to(objects)) for p in objects.rglob("*")))

    def test_a_repository_whose_path_holds_a_colon_runs_from_the_working_copy(self):
        moved = self.tmp / "with:colon"
        os.rename(self.repo, moved)
        self.repo, self.case = moved, moved / self.case.relative_to(self.repo)
        write(self.repo / SKILL / "SKILL.md", "edited\n")

        out = self.dry_run()

        self.assertEqual("edited\n", (out / "skills/demo/SKILL.md").read_text())
        printed = subprocess.run([str(SKILL_TREE_SH), SKILL], cwd=self.repo,
                                 capture_output=True, text=True, check=True).stdout
        self.assertEqual(printed, (out / "out/skill-tree").read_text())

    def test_a_run_from_the_working_copy_leaves_the_repository_index_as_it_was(self):
        write(self.repo / "README.md", "staged\n")
        write(self.repo / SKILL / "SKILL.md", "staged edit\n")
        git(self.repo, "add", "README.md", f"{SKILL}/SKILL.md")
        write(self.repo / SKILL / "SKILL.md", "unstaged edit\n")
        write(self.repo / SKILL / "references/untracked.md", "new\n")
        staged = git(self.repo, "ls-files", "--stage")
        status = git(self.repo, "status", "--porcelain")

        out = self.dry_run()

        self.assertEqual("unstaged edit\n", (out / "skills/demo/SKILL.md").read_text())
        self.assertEqual(staged, git(self.repo, "ls-files", "--stage"))
        self.assertEqual(status, git(self.repo, "status", "--porcelain"))

    def test_a_skill_path_with_glob_characters_reads_that_directory_alone(self):
        globbed = "agent-packages/glob/.apm/skills/s[ab]"
        sibling = "agent-packages/glob/.apm/skills/sa"
        write(self.repo / globbed / "SKILL.md", "committed\n")
        write(self.repo / sibling / "SKILL.md", "committed sibling\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "glob")
        write(self.repo / globbed / "SKILL.md", "edited\n")
        write(self.repo / sibling / "SKILL.md", "edited sibling\n")
        write(self.repo / sibling / "secret.md", "untracked secret\n")

        with skill_tree.Repository(self.repo) as repo:
            tree = repo.working_tree([globbed])
            snapshot = {
                name: repo.git("cat-file", "blob", f"{tree}:{name}")
                for name in (f"{globbed}/SKILL.md", f"{sibling}/SKILL.md")
            }
            sibling_files = repo.git("ls-tree", "-r", "--name-only", tree, "--", sibling).decode().split()

        self.assertEqual({f"{globbed}/SKILL.md": b"edited\n", f"{sibling}/SKILL.md": b"committed sibling\n"}, snapshot)
        self.assertEqual([f"{sibling}/SKILL.md"], sibling_files)
        self.assertEqual("edited\n", (self.dry_run("--companion", globbed) / "skills/s[ab]/SKILL.md").read_text())

    def test_a_working_copy_snapshot_leaves_a_split_index_readable(self):
        git(self.repo, "config", "core.splitIndex", "true")
        git(self.repo, "config", "splitIndex.sharedIndexExpire", "now")
        write(self.repo / OTHER / "SKILL.md", "staged\n")
        git(self.repo, "add", "--", OTHER)
        staged = git(self.repo, "ls-files", "--stage")
        write(self.repo / SKILL / "SKILL.md", "edited\n")
        # What `git -c core.splitIndex=true` passes to a command it starts, such as a hook.
        inherited = dict(os.environ, GIT_CONFIG_PARAMETERS="'core.splitindex=true'")
        runs = {
            "the runner": lambda: self.dry_run(out=self.tmp / "dry-split"),
            "skill-tree.sh": lambda: subprocess.run([str(SKILL_TREE_SH), SKILL], cwd=self.repo, check=True,
                                                    capture_output=True),
            "skill-tree.sh under git -c core.splitIndex=true": lambda: subprocess.run(
                [str(SKILL_TREE_SH), SKILL], cwd=self.repo, check=True, capture_output=True, env=inherited),
        }
        for name, run in runs.items():
            with self.subTest(name):
                run()

                index = subprocess.run(["git", "ls-files", "--stage"], cwd=self.repo, capture_output=True, text=True)
                self.assertEqual(0, index.returncode, index.stderr)
                self.assertEqual(staged, index.stdout)

    def test_a_working_copy_snapshot_takes_the_files_the_index_tracks(self):
        # *.log is ignored, so only the index says whether these files belong to the skill.
        write(self.repo / SKILL / "references/removed.log", "removed\n")
        git(self.repo, "add", "-f", "--", f"{SKILL}/references/removed.log")
        git(self.repo, "commit", "-q", "-m", "a tracked ignored file")
        git(self.repo, "rm", "-q", "--cached", "--", f"{SKILL}/references/removed.log")
        write(self.repo / SKILL / "references/forced.log", "forced\n")
        git(self.repo, "add", "-f", "--", f"{SKILL}/references/forced.log")
        write(self.repo / SKILL / "references/forced.log", "forced, then edited\n")
        # A tracked file that a directory replaced: the ignored file in it stays out, as git add -A leaves it.
        write(self.repo / SKILL / "references/replaced.log", "replaced\n")
        git(self.repo, "add", "-f", "--", f"{SKILL}/references/replaced.log")
        os.remove(self.repo / SKILL / "references/replaced.log")
        write(self.repo / SKILL / "references/replaced.log/secret.log", "secret\n")
        # A directory with a force-added file, replaced by a link to a directory: the link is recorded.
        write(self.repo / SKILL / "linked/kept.log", "kept\n")
        git(self.repo, "add", "-f", "--", f"{SKILL}/linked/kept.log")
        shutil.rmtree(self.repo / SKILL / "linked")
        write(self.tmp / "elsewhere/kept.log", "elsewhere\n")
        os.symlink(self.tmp / "elsewhere", self.repo / SKILL / "linked")
        # Added to the index, then deleted: nothing to add, and the run goes on.
        write(self.repo / SKILL / "references/deleted.md", "deleted\n")
        git(self.repo, "add", "--", f"{SKILL}/references/deleted.md")
        os.remove(self.repo / SKILL / "references/deleted.md")
        # Removed from the index but not ignored: git add -A takes it back.
        git(self.repo, "rm", "-q", "--cached", "--", f"{SKILL}/references/a.md")

        out = self.dry_run()
        printed = subprocess.run([str(SKILL_TREE_SH), SKILL], cwd=self.repo, capture_output=True)

        copied = self.staged(out)
        self.assertIn("demo/references/forced.log", copied)
        self.assertNotIn("demo/references/removed.log", copied)
        self.assertNotIn("demo/references/replaced.log/secret.log", copied)
        self.assertTrue((out / "skills/demo/linked").is_symlink(), "the link that replaced a directory was not copied")
        self.assertNotIn("demo/references/deleted.md", copied)
        self.assertIn("demo/references/a.md", copied)
        self.assertEqual("forced, then edited\n", (out / "skills/demo/references/forced.log").read_text())
        self.assertEqual(0, printed.returncode, printed.stderr)
        self.assertEqual((out / "out/skill-tree").read_bytes(), printed.stdout)

    def test_inherited_pathspec_settings_do_not_stop_the_run(self):
        for name in ("GIT_GLOB_PATHSPECS", "GIT_NOGLOB_PATHSPECS", "GIT_ICASE_PATHSPECS"):
            env = dict(os.environ, PATH=f"{self.claude_ran.parent}{os.pathsep}{os.environ['PATH']}", **{name: "1"})
            for rev in ((), ("--rev", "HEAD")):
                with self.subTest(name, rev=rev):
                    out = self.tmp / f"dry-{name}-{len(rev)}"
                    result = self.run_script(*rev, "--dry-run", str(out), str(self.case), "opus", "result", env=env)
                    printed = subprocess.run([str(SKILL_TREE_SH), SKILL, *rev[1:]], cwd=self.repo, env=env,
                                             capture_output=True, text=True)

                    self.assertEqual(0, result.returncode, result.stderr)
                    self.assertEqual(0, printed.returncode, printed.stderr)
                    self.assertEqual((out / "out/skill-tree").read_text(), printed.stdout)

    def test_a_references_directory_that_links_outside_the_staged_skills_is_refused(self):
        outside = self.tmp / "outside"
        write(outside / "private.md", "private\n")
        references = self.repo / SKILL / "references"
        os.rename(references, self.tmp / "moved-references")
        references.symlink_to(outside)

        stderr = self.refused()

        self.assertIn(f"{SKILL}/references resolves to {os.path.realpath(outside)}, outside the copied skills", stderr)

    def test_a_reference_that_links_outside_the_staged_skills_is_refused(self):
        outside = self.tmp / "outside"
        write(outside / "private.md", "private\n")
        (self.repo / SKILL / "references/linked.md").symlink_to(outside / "private.md")

        stderr = self.refused()

        self.assertIn(f"{SKILL}/references/linked.md resolves to {os.path.realpath(outside / 'private.md')}", stderr)

    def test_a_reference_link_inside_the_staged_skill_is_listed(self):
        (self.repo / SKILL / "references/again.md").symlink_to("a.md")

        out = self.dry_run()

        self.assertIn(f"- {out}/skills/demo/references/again.md\n", (out / "prompt.txt").read_text())

    def test_baseline_reads_the_companions_alone_and_writes_under_baseline(self):
        out = self.dry_run("--baseline")

        self.assertEqual(["style/SKILL.md", "style/references/style-notes.md"], self.staged(out))
        self.assertNotIn("demo", (out / "prompt.txt").read_text())
        self.assertEqual([], os.listdir(out / "out"), "a baseline records no skill-tree")
        self.assertEqual(f"{self.case}/opus/baseline\n", (out / "dest").read_text())

    def test_a_skills_file_replaces_the_skill_under_test_and_keeps_its_tree(self):
        write(self.case / "skills", f"./{OTHER}\n\n")

        out = self.dry_run()

        self.assertEqual(["other/SKILL.md", "style/SKILL.md", "style/references/style-notes.md"], self.staged(out))
        self.assertEqual(
            git(self.repo, "rev-parse", f"HEAD:{SKILL}"),
            (out / "out/skill-tree").read_text(),
            "skill-tree names the skill under test, not the skills the case reads",
        )
        self.assertEqual(f"{self.case}/opus\n", (out / "dest").read_text())

    def test_baseline_of_a_skills_case_answers_prompt_baseline_with_the_same_skills(self):
        write(self.case / "skills", f"{OTHER}\n")
        write(self.case / "prompt-baseline.md", "Write the text without the skill's input.\n")

        out = self.dry_run("--baseline")

        prompt = (out / "prompt.txt").read_text()
        self.assertIn(f"- {out}/skills/other/SKILL.md\n", prompt)
        self.assertTrue(prompt.endswith("\nWrite the text without the skill's input.\n"), prompt)
        self.assertEqual([], os.listdir(out / "out"), "a baseline records no skill-tree")
        self.assertEqual(f"{self.case}/opus/baseline\n", (out / "dest").read_text())

    def test_a_case_directory_without_prompt_md_is_refused(self):
        out = self.tmp / "dry"

        result = self.run_script("--dry-run", str(out), str(self.case.parent), "opus", "result")

        self.assertNotEqual(0, result.returncode)
        self.assertIn(f"{self.case.parent}/prompt.md does not exist; pass a case directory", result.stderr)
        self.assertFalse(out.exists())

    def test_a_case_whose_prompt_md_is_a_directory_is_refused_naming_the_kind(self):
        (self.case / "prompt.md").unlink()
        (self.case / "prompt.md").mkdir()
        self.assertIn(f"{self.case}/prompt.md is a directory; a case needs prompt.md as a regular file",
                      self.refused())

    def test_dry_run_refuses_a_path_that_is_not_a_directory(self):
        empty = self.tmp / "empty"
        empty.mkdir()
        cases = {
            "a link to an empty directory": ("symbolic link", lambda p: p.symlink_to(empty)),
            "a regular file": ("regular file", lambda p: write(p, "")),
        }
        for name, (kind, make) in cases.items():
            with self.subTest(name):
                out = self.tmp / "dry"
                make(out)
                try:
                    result = self.run_script("--dry-run", str(out), str(self.case), "opus", "result")

                    self.assertNotEqual(0, result.returncode)
                    self.assertIn(f"--dry-run directory {out} is a {kind}; pass a new or empty directory", result.stderr)
                    self.assertEqual([], os.listdir(empty))
                finally:
                    out.unlink()

    def test_dry_run_refuses_a_directory_that_holds_files(self):
        out = self.tmp / "dry"
        write(out / "left-over", "")

        result = self.run_script("--dry-run", str(out), str(self.case), "opus", "result")

        self.assertNotEqual(0, result.returncode)
        self.assertIn("is not empty", result.stderr)
        self.assertEqual(["left-over"], os.listdir(out))

    def test_a_run_writes_the_result_its_cost_and_the_skill_tree(self):
        result = self.run_with_session(SESSION)

        self.assertEqual(0, result.returncode, result.stderr)
        dest = self.case / "opus"
        self.assertEqual(f"{dest}/result.md\n", result.stdout)
        self.assertEqual("drafted text\n", (dest / "result.md").read_text())
        self.assertEqual(
            "cost_usd: 0.1235\ntokens: 122\nturns: 3\nduration_s: 45\neffort: default\n",
            (dest / "result.run.txt").read_text(),
        )
        self.assertEqual(
            git(self.repo, "rev-parse", f"HEAD:{SKILL}"),
            (dest / "skill-tree").read_text(),
        )

    def test_a_baseline_run_writes_under_baseline_and_keeps_the_run_results(self):
        cases = {
            "the companions alone": lambda: None,
            "prompt-baseline.md with the case's skills": lambda: (
                write(self.case / "skills", f"{OTHER}\n"),
                write(self.case / "prompt-baseline.md", "Write the text without the skill's input.\n"),
            ),
        }
        for name, setup in cases.items():
            with self.subTest(name):
                write(self.case / "opus/result.md", "the run's result\n")
                write(self.case / "opus/skill-tree", "the run's tree\n")
                setup()
                try:
                    result = self.run_with_session(SESSION, args=("--baseline",))

                    self.assertEqual(0, result.returncode, result.stderr)
                    baseline = self.case / "opus/baseline"
                    self.assertEqual(f"{baseline}/result.md\n", result.stdout)
                    self.assertEqual(["result.md", "result.run.txt"], sorted(os.listdir(baseline)))
                    self.assertEqual("drafted text\n", (baseline / "result.md").read_text())
                    self.assertEqual("the run's result\n", (self.case / "opus/result.md").read_text())
                    self.assertEqual("the run's tree\n", (self.case / "opus/skill-tree").read_text())
                finally:
                    shutil.rmtree(self.case / "opus")
                    for file in ("skills", "prompt-baseline.md"):
                        with contextlib.suppress(FileNotFoundError):
                            (self.case / file).unlink()

    @unittest.skipIf(os.geteuid() == 0, "root removes files from a read-only directory")
    def test_a_run_whose_temporary_directory_cannot_be_removed_still_succeeds(self):
        # The stand-in runs in <work>/session, so `..` is the temporary directory.
        result = self.run_with_session(SESSION, during="chmod 555 ..")

        work = Path(result.stderr.split("removing ", 1)[-1].split(" failed: ", 1)[0])
        if work.is_dir():
            work.chmod(0o755)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(f"{self.case}/opus/result.md\n", result.stdout)
        self.assertIn(f"the results are written; removing {work} failed: ", result.stderr)
        self.assertTrue(work.name.startswith("run_skill_case-"), result.stderr)
        self.assertEqual("drafted text\n", (self.case / "opus/result.md").read_text())

    def test_a_run_passes_claude_the_prompt_in_the_session_directory_with_effort_from_the_environment(self):
        result = self.run_with_session(SESSION, effort="high")

        self.assertEqual(0, result.returncode, result.stderr)
        captured = self.tmp / "captured"
        stdin = (captured / "stdin").read_text()
        first = next(line[2:] for line in stdin.splitlines() if line.startswith("- "))
        work = Path(first.removesuffix("/skills/demo/SKILL.md"))
        self.assertTrue(work.name.startswith("run_skill_case-"), first)
        self.assertEqual(os.path.realpath(work / "session"), (captured / "cwd").read_text().strip())
        self.assertEqual(
            [
                "-p", "--safe-mode", "--settings", '{"language":"English"}',
                "--model", "opus", "--effort", "high", "--tools", "Read",
                "--output-format", "json", "--permission-mode", "bypassPermissions",
                "--no-session-persistence",
            ],
            (captured / "argv").read_text().splitlines(),
        )
        self.assertIn(f"- {work}/skills/demo/SKILL.md\n- {work}/skills/demo/references/a.md\n", stdin)
        self.assertTrue(stdin.endswith("\n\nWrite the text.\n"), stdin)
        self.assertTrue(
            (self.case / "opus/result.run.txt").read_text().endswith("effort: high\n"),
            (self.case / "opus/result.run.txt").read_text(),
        )
        self.assertFalse(work.exists(), "the run kept its temporary directory")
        left = [name for name in os.listdir(self.tmp) if name.startswith("skill_tree-objects-")]
        self.assertEqual([], left, "the run kept its object store")

    def test_a_run_refuses_a_result_path_that_is_not_a_regular_file_before_calling_claude(self):
        for name in ("result.md", "result.run.txt", "skill-tree"):
            for kind, make in {
                "directory": lambda path, kept: path.mkdir(),
                "symbolic link": lambda path, kept: path.symlink_to(kept),
                "file with another hard link": lambda path, kept: os.link(kept, path),
            }.items():
                with self.subTest(name=name, kind=kind):
                    # Each case gets its own files, so a breach in one does not fail the next.
                    kept = self.tmp / "outside" / f"{name}-{kind}" / "kept.md"
                    write(kept, "kept\n")
                    path = self.case / "opus" / name
                    path.parent.mkdir()
                    make(path, kept)
                    try:
                        result = self.run_with_session(SESSION)

                        self.assertNotEqual(0, result.returncode)
                        self.assertIn(
                            f"{path} is a {kind}; the run writes its result to that path,"
                            " as a regular file with no other name",
                            result.stderr,
                        )
                        self.assertFalse((self.tmp / "captured/argv").exists(), "claude ran")
                        self.assertEqual("kept\n", kept.read_text())
                    finally:
                        shutil.rmtree(self.case / "opus")
                        shutil.rmtree(self.tmp / "captured", ignore_errors=True)

    def test_a_run_refuses_an_output_directory_that_is_not_a_directory_before_calling_claude(self):
        outside = self.tmp / "outside"
        outside.mkdir()
        cases = {
            "the model directory is a file": ((), "opus", "regular file", lambda p: write(p, "x\n")),
            "the baseline directory is a file": (("--baseline",), "opus/baseline", "regular file", lambda p: write(p, "x\n")),
            "the model directory is a dangling link": ((), "opus", "symbolic link", lambda p: p.symlink_to("nowhere")),
            "the model directory links to a directory": ((), "opus", "symbolic link", lambda p: p.symlink_to(outside)),
        }
        for name, (args, relative, kind, make) in cases.items():
            with self.subTest(name):
                path = self.case / relative
                path.parent.mkdir(exist_ok=True)
                make(path)
                try:
                    result = self.run_with_session(SESSION, args=args)

                    self.assertNotEqual(0, result.returncode)
                    self.assertIn(f"{path} is a {kind}; the run writes its result under it", result.stderr)
                    self.assertFalse((self.tmp / "captured/argv").exists(), "claude ran")
                    self.assertEqual([], os.listdir(outside))
                finally:
                    path.unlink()
                    if path.parent != self.case:
                        path.parent.rmdir()

    def test_a_link_made_at_a_result_path_during_the_session_is_refused_keeping_the_output(self):
        outside = self.tmp / "outside"
        write(outside / "kept.md", "kept\n")
        (self.case / "opus").mkdir()
        link = self.case / "opus/result.md"

        result = self.run_with_session(SESSION, during=f"ln -s '{outside}/kept.md' '{link}'")

        self.assertNotEqual(0, result.returncode)
        self.assertIn(f"{link} is a symbolic link; the run writes its result to that path", result.stderr)
        self.assertIn("the session's output is in ", result.stderr)
        work = Path(result.stderr.rsplit("the session's output is in ", 1)[1].strip())
        self.assertEqual("drafted text\n", (work / "out/result.md").read_text())
        self.assertEqual("kept\n", (outside / "kept.md").read_text())

    @unittest.skipIf(os.geteuid() == 0, "root writes to a read-only file")
    def test_a_result_made_read_only_during_the_session_ends_in_a_message_keeping_the_output(self):
        old = self.case / "opus/result.md"
        write(old, "older result\n")

        result = self.run_with_session(SESSION, during=f"chmod 444 '{old}'")

        self.assertNotEqual(0, result.returncode)
        self.assertNotIn("Traceback", result.stderr)
        self.assertIn(f"Permission denied: '{old}'; the session's output is in ", result.stderr)
        self.assertIn("the session's output is in ", result.stderr)
        work = Path(result.stderr.rsplit("the session's output is in ", 1)[1].strip())
        self.assertEqual("drafted text\n", (work / "out/result.md").read_text())
        self.assertEqual("older result\n", old.read_text())

    def test_a_run_that_overwrites_a_result_keeps_its_mode(self):
        old = self.case / "opus/result.md"
        write(old, "older result\n")
        old.chmod(0o600)

        result = self.run_with_session(SESSION)

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("drafted text\n", old.read_text())
        self.assertEqual("0o600", oct(stat.S_IMODE(old.stat().st_mode)))

    def test_a_failed_session_writes_no_result(self):
        result = self.run_with_session('{"is_error": true, "result": "rate limited"}')

        self.assertNotEqual(0, result.returncode)
        self.assertIn("session failed: rate limited", result.stderr)
        self.assertFalse((self.case / "opus").exists())

    def test_a_failed_session_without_a_result_names_what_claude_reported(self):
        result = self.run_with_session('{"is_error": true, "subtype": "error_max_turns"}')

        self.assertNotEqual(0, result.returncode)
        self.assertIn('session failed: {"is_error": true, "subtype": "error_max_turns"}', result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_a_failure_after_the_session_names_the_directory_that_keeps_its_output(self):
        cases = {
            "claude exits non-zero": ('{"is_error": true, "result": "x"}', 1, "claude exited with 1"),
            "the session reports an error": ('{"is_error": true, "result": "rate limited"}', 0,
                                             "session failed: rate limited"),
            "the output is not JSON": ("not json", 0, "claude printed no JSON: Expecting value"),
            "the JSON is not an object": ("[]", 0, "TypeError"),
        }
        for name, (session, status, message) in cases.items():
            with self.subTest(name):
                result = self.run_with_session(session, status=status)

                self.assertNotEqual(0, result.returncode)
                self.assertIn(message, result.stderr)
                self.assertIn("the session's output is in ", result.stderr)
                # The path runs to the end of the line, and may hold a space.
                work = Path(re.search(r"the session's output is in (.*)", result.stderr).group(1))
                self.assertEqual(f"{session}\n", (work / "session.json").read_text())
                self.assertFalse((self.case / "opus").exists(), "the run wrote a result")

    def test_results_are_utf_8_under_an_ascii_locale(self):
        # PYTHONUTF8 and PYTHONCOERCECLOCALE keep Python from switching the C locale to UTF-8.
        ascii_locale = {"LC_ALL": "C", "LANG": "C", "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0"}
        session = SESSION.replace("drafted text", "R1 \\u2014 caf\\u00e9")

        result = self.run_with_session(session, environ=ascii_locale)

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("R1 \u2014 caf\u00e9\n".encode("utf-8"), (self.case / "opus/result.md").read_bytes())

    def test_a_dry_run_writes_a_non_ascii_model_as_its_bytes_under_an_ascii_locale(self):
        out = self.tmp / "dry"
        env = dict(os.environ, LC_ALL="C", LANG="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0")

        result = self.run_script("--dry-run", str(out), str(self.case), "caf\u00e9", "result", env=env)

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(os.fsencode(f"{self.case}/caf\u00e9\n"), (out / "dest").read_bytes())
        self.assertIn(b"\n--model\ncaf\xc3\xa9\n", (out / "claude.argv").read_bytes())

    def test_skill_paths_spelled_with_dot_slash_stage_like_the_plain_path(self):
        out = self.tmp / "dry"
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--skill", f"./{SKILL}/", "--companion", f"{STYLE}/",
             "--dry-run", str(out), str(self.case), "opus", "r"],
            cwd=self.repo, capture_output=True, text=True,
        )
        self.assertEqual(0, result.returncode, result.stderr)

        self.assertEqual(
            [
                "demo/SKILL.md",
                "demo/references/a.md",
                "demo/references/b.md",
                "demo/references/nested/deep.md",
                "demo/scripts/check.sh",
                "style/SKILL.md",
                "style/references/style-notes.md",
            ],
            self.staged(out),
        )
        self.assertEqual(git(self.repo, "rev-parse", f"HEAD:{SKILL}"), (out / "out/skill-tree").read_text())

    def test_skill_paths_are_read_from_the_repository_root_in_a_subdirectory(self):
        out = self.tmp / "dry"
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--skill", SKILL, "--companion", STYLE,
             "--dry-run", str(out), "demo/cases/one", "opus", "r"],
            cwd=self.repo / "research", capture_output=True, text=True,
        )
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("demo/SKILL.md", self.staged(out))

    def test_a_skill_path_that_is_absolute_or_leaves_the_repository_is_refused(self):
        for path in (str(self.repo / STYLE), f"../{STYLE}", "."):
            with self.subTest(path=path):
                stderr = self.refused("--companion", path)
                self.assertIn(f"skill path {path} (--companion) must be relative to the repository root", stderr)

    def test_two_skills_with_one_directory_name_are_refused(self):
        for name in ("style", "STYLE"):
            with self.subTest(name=name):
                twin = f"agent-packages/twin/.apm/skills/{name}"
                write(self.repo / twin / "SKILL.md", "twin\n")
                stderr = self.refused("--companion", twin)
                self.assertIn(
                    f"{STYLE} (--companion) and {twin} (--companion) are both copied to skills/{name}/;"
                    " list each skill once",
                    stderr,
                )

    def test_skill_names_that_differ_in_unicode_composition_are_refused(self):
        composed, decomposed = "caf\u00e9", "cafe\u0301"
        first = f"agent-packages/one/.apm/skills/{composed}"
        second = f"agent-packages/two/.apm/skills/{decomposed}"
        write(self.repo / first / "SKILL.md", "one\n")
        write(self.repo / second / "SKILL.md", "two\n")
        stderr = self.refused("--companion", first, "--companion", second)
        self.assertIn("are both copied to skills/", stderr)

    def test_a_skills_file_that_names_the_companion_is_refused(self):
        write(self.case / "skills", f"{OTHER}\n{STYLE}\n")
        self.assertIn(f"{STYLE} (--companion) and {STYLE} (the case's skills file) are both copied", self.refused())

    def test_a_skill_under_test_that_is_the_default_companion_is_refused_naming_it(self):
        default = runner.DEFAULT_COMPANIONS[0]
        write(self.repo / default / "SKILL.md", "default companion\n")
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--skill", default, "--dry-run", str(self.tmp / "dry"),
             str(self.case), "opus", "r"],
            cwd=self.repo, capture_output=True, text=True,
        )
        self.assertNotEqual(0, result.returncode)
        self.assertIn(
            f"{default} (the default companion) and {default} (--skill) are both copied to"
            f" skills/{Path(default).name}/; pass --no-companion",
            result.stderr,
        )

    def test_a_skills_file_that_names_no_skill_is_refused(self):
        write(self.case / "skills", "\n  \n")
        self.assertIn(
            f"{self.case}/skills names no skill; list one skill directory per line, or delete the file to read --skill",
            self.refused(),
        )

    def test_a_skills_file_that_names_no_skill_for_prompt_baseline_md_is_refused_naming_it(self):
        write(self.case / "skills", "\n")
        write(self.case / "prompt-baseline.md", "Write the text without the skill's input.\n")
        self.assertIn(
            f"{self.case}/skills names no skill; list the skill directories that prompt-baseline.md is answered"
            " with, one per line",
            self.refused("--baseline"),
        )

    def test_a_companion_without_skill_md_is_refused(self):
        write(self.repo / "agent-packages/bare/.apm/skills/bare/notes.md", "no SKILL.md here\n")
        stderr = self.refused("--companion", "agent-packages/bare/.apm/skills/bare")
        self.assertIn("agent-packages/bare/.apm/skills/bare (--companion) has no SKILL.md in the working copy", stderr)

    def test_a_committed_companion_without_skill_md_is_refused_naming_the_revision(self):
        write(self.repo / "agent-packages/bare/.apm/skills/bare/notes.md", "no SKILL.md here\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "bare")
        stderr = self.refused("--companion", "agent-packages/bare/.apm/skills/bare", "--rev", "HEAD")
        self.assertIn("agent-packages/bare/.apm/skills/bare (--companion) has no SKILL.md in revision HEAD", stderr)

    def test_a_companion_whose_skill_md_is_a_link_is_refused(self):
        linked = "agent-packages/linked/.apm/skills/linked"
        (self.repo / linked).mkdir(parents=True)
        (self.repo / linked / "SKILL.md").symlink_to("../../../../style/.apm/skills/style/SKILL.md")
        stderr = self.refused("--companion", linked)
        self.assertIn(f"{linked}/SKILL.md (--companion) in the working copy is a symbolic link", stderr)

    def test_a_companion_whose_skill_md_is_a_directory_is_refused(self):
        nested = "agent-packages/nested/.apm/skills/nested"
        write(self.repo / nested / "SKILL.md/inner.md", "inner\n")
        stderr = self.refused("--companion", nested)
        self.assertIn(f"{nested}/SKILL.md (--companion) in the working copy is a directory", stderr)

    def test_a_skill_whose_skill_md_is_a_submodule_is_refused(self):
        head = git(self.repo, "rev-parse", "HEAD").strip()
        git(self.repo, "update-index", "--add", "--cacheinfo", f"160000,{head},{SKILL}/SKILL.md")
        tree = git(self.repo, "write-tree").strip()
        commit = git(self.repo, "commit-tree", tree, "-p", "HEAD", "-m", "submodule").strip()
        git(self.repo, "reset", "-q")

        stderr = self.refused("--rev", commit)

        self.assertIn(f"{SKILL}/SKILL.md (--skill) in revision {commit} is a submodule", stderr)

    def test_rev_stages_no_file_for_a_submodule_below_skill_md(self):
        head = git(self.repo, "rev-parse", "HEAD").strip()
        git(self.repo, "update-index", "--add", "--cacheinfo", f"160000,{head},{SKILL}/vendor")
        tree = git(self.repo, "write-tree").strip()
        commit = git(self.repo, "commit-tree", tree, "-p", "HEAD", "-m", "submodule").strip()
        git(self.repo, "reset", "-q")

        out = self.dry_run("--rev", commit)

        self.assertEqual(
            ["demo/SKILL.md", "demo/references/a.md", "demo/references/b.md", "demo/references/nested/deep.md",
             "demo/scripts/check.sh", "style/SKILL.md", "style/references/style-notes.md"],
            self.staged(out),
        )

    def test_a_skill_path_that_is_not_a_directory_is_refused_naming_the_source(self):
        write(self.repo / "agent-packages/flat", "a file\n")
        (self.repo / "agent-packages/linked").symlink_to("style/.apm/skills/style")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "flat and linked")
        for source, args in {"revision HEAD": ("--rev", "HEAD"), "the working copy": ()}.items():
            cases = {
                "an absent path": ("agent-packages/missing",
                                   f"agent-packages/missing (--companion) does not exist in {source}"),
                "a file": ("agent-packages/flat",
                           f"agent-packages/flat (--companion) in {source} is a regular file; a skill is a directory"),
                "a link to a skill": ("agent-packages/linked",
                                      f"agent-packages/linked (--companion) in {source} is a symbolic link;"
                                      " a skill is a directory"),
            }
            for name, (skill, message) in cases.items():
                with self.subTest(name, source=source):
                    self.assertIn(message, self.refused("--companion", skill, *args))

    def test_a_working_copy_skill_directory_that_git_adds_nothing_from_is_refused(self):
        (self.repo / "agent-packages/empty").mkdir()
        write(self.repo / "agent-packages/ignored.log/SKILL.md", "ignored\n")
        write(self.repo / "agent-packages/hidden/SKILL.md", "hidden\n")
        write(self.repo / "agent-packages/hidden/notes.md", "notes\n")
        write(self.repo / "agent-packages/hidden/.gitignore", "SKILL.md\n")
        cases = {
            "an empty directory": ("agent-packages/empty",
                                   "agent-packages/empty (--companion) has no SKILL.md in the working copy"),
            "a directory whose SKILL.md is ignored": (
                "agent-packages/hidden",
                "git adds no agent-packages/hidden/SKILL.md (--companion) from the working copy, though the file"
                " exists: it is ignored (git check-ignore -v agent-packages/hidden/SKILL.md prints the rule)",
            ),
            "an ignored directory": ("agent-packages/ignored.log",
                                     f"git add -A -- {SKILL} agent-packages/ignored.log {STYLE}"
                                     " exited with 1"),
        }
        for name, (skill, message) in cases.items():
            with self.subTest(name):
                self.assertIn(message, self.refused("--companion", skill))

    def test_a_working_copy_skill_md_in_another_letter_case_is_refused_naming_the_case(self):
        write(self.repo / "agent-packages/lower/skill.md", "lower\n")
        if not (self.repo / "agent-packages/lower/SKILL.md").is_file():
            self.skipTest("the file system tells names that differ in case apart")

        self.assertIn(
            "git adds no agent-packages/lower/SKILL.md (--companion) from the working copy, though the file"
            " exists: it is ignored (git check-ignore -v agent-packages/lower/SKILL.md prints the rule), or its"
            " name differs from SKILL.md in letter case",
            self.refused("--companion", "agent-packages/lower"),
        )

    def test_a_skills_file_line_may_hold_a_space(self):
        spaced = "agent-packages/my pkg/.apm/skills/spaced"
        write(self.repo / spaced / "SKILL.md", "spaced\n")
        write(self.case / "skills", f"{spaced}\n")

        out = self.dry_run()

        self.assertIn("spaced/SKILL.md", self.staged(out))

    def test_a_dry_run_that_fails_while_staging_removes_what_it_created(self):
        out = self.tmp / "dry"

        def fail(args, repo, plan, work, shown):
            (work / "skills").mkdir()
            sys.exit("staging failed")

        cwd, prepare = os.getcwd(), runner.prepare
        os.chdir(self.repo)
        runner.prepare = fail
        try:
            with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit):
                runner.main(["--skill", SKILL, "--companion", STYLE, "--dry-run", str(out), str(self.case), "opus", "r"])
        finally:
            runner.prepare = prepare
            os.chdir(cwd)
        self.assertEqual(["repo"], os.listdir(self.tmp), "the run left files beside the repository")

    def main_in_repo(self, *argv: str) -> None:
        """Call main() from the repository root with the companion STYLE."""
        cwd = os.getcwd()
        os.chdir(self.repo)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                runner.main(["--skill", SKILL, "--companion", STYLE, *argv])
        finally:
            os.chdir(cwd)

    def failing_staging_directory(self) -> mock._patch:
        """Patch tempfile.mkdtemp to fail for the dry run's staging directory alone."""
        real = tempfile.mkdtemp

        def mkdtemp(*args, **kwargs):
            if kwargs.get("dir") is not None:
                self.assertTrue(Path(kwargs["dir"]).is_dir(), "the parents were not made yet")
                raise OSError(errno.ENOSPC, "No space left on device")
            return real(*args, **kwargs)

        return mock.patch.object(runner.tempfile, "mkdtemp", mkdtemp)

    def test_a_run_refused_after_the_working_copy_snapshot_removes_its_object_store(self):
        runs = self.tmp / "runs"
        runs.mkdir()
        write(self.repo / "agent-packages/bare/.apm/skills/bare/notes.md", "no SKILL.md here\n")

        with mock.patch.object(runner.tempfile, "tempdir", str(runs)), self.assertRaises(SystemExit) as raised:
            self.main_in_repo("--companion", "agent-packages/bare/.apm/skills/bare", "--dry-run",
                              str(self.tmp / "dry"), str(self.case), "opus", "r")

        self.assertIn("agent-packages/bare/.apm/skills/bare (--companion) has no SKILL.md", str(raised.exception.code))
        self.assertEqual([], os.listdir(runs), "the run kept its object store")

    def test_a_claude_that_cannot_be_started_ends_the_run_in_one_line_and_removes_its_directory(self):
        bins = self.tmp / "bin"
        bins.mkdir()
        (bins / "git").symlink_to(shutil.which("git"))
        for name, mode, error in (
            ("no claude on PATH", None, "[Errno 2] No such file or directory: 'claude'"),
            ("a claude without execute permission", 0o644, "[Errno 13] Permission denied: 'claude'"),
        ):
            with self.subTest(name):
                runs = self.tmp / f"runs-{mode}"
                runs.mkdir()
                if mode is not None:
                    write(bins / "claude", "#!/bin/sh\n")
                    (bins / "claude").chmod(mode)
                env = dict(os.environ, PATH=os.pathsep.join([str(bins), "/usr/bin", "/bin"]), TMPDIR=str(runs))

                result = self.run_script(str(self.case), "opus", "r", env=env)

                self.assertNotEqual(0, result.returncode, result.stdout)
                self.assertNotIn("Traceback", result.stderr)
                self.assertIn(f"cannot start claude: {error}; the run starts claude from PATH", result.stderr)
                self.assertEqual([], [n for n in os.listdir(runs) if n.startswith(("run_skill_case-", "skill_tree-"))])

    def test_an_interrupted_session_names_the_directory_that_keeps_its_output(self):
        bins = self.tmp / "bin"
        write(bins / "claude", "#!/bin/sh\nprintf partial\nkill -INT $PPID\nsleep 10\n")
        (bins / "claude").chmod(0o755)

        result = self.run_script(str(self.case), "opus", "r",
                                 env=dict(os.environ, PATH=f"{bins}{os.pathsep}{os.environ['PATH']}"))

        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertIn("KeyboardInterrupt", result.stderr)
        kept = re.search(r"the session's output is in (.*)", result.stderr)
        self.assertIsNotNone(kept, result.stderr)
        self.addCleanup(shutil.rmtree, kept.group(1), True)
        self.assertEqual("partial", (Path(kept.group(1)) / "session.json").read_text())

    def test_a_session_json_that_cannot_be_created_ends_the_run_before_claude(self):
        runs = self.tmp / "runs"
        runs.mkdir()
        real_open = open

        def failing_open(file, *args, **kwargs):
            if str(file).endswith("/session.json"):
                raise OSError(errno.ENOSPC, "No space left on device", str(file))
            return real_open(file, *args, **kwargs)

        trap = mock.patch.dict(os.environ, PATH=f"{self.claude_ran.parent}{os.pathsep}{os.environ['PATH']}")
        with trap, mock.patch.object(runner.tempfile, "tempdir", str(runs)), \
                mock.patch.object(runner, "open", failing_open, create=True), self.assertRaises(OSError):
            self.main_in_repo(str(self.case), "opus", "r")

        self.assertFalse(self.claude_ran.exists(), "claude ran")
        self.assertEqual([], os.listdir(runs), "the run left its temporary directories")
        self.assertFalse((self.case / "opus").exists())

    def test_a_dry_run_whose_staging_directory_cannot_be_made_removes_the_parents_it_created(self):
        out = self.tmp / "new" / "deeper" / "dry"
        with self.failing_staging_directory(), self.assertRaises(OSError):
            self.main_in_repo("--dry-run", str(out), str(self.case), "opus", "r")

        self.assertEqual(["repo"], os.listdir(self.tmp))

    def test_a_failed_dry_run_keeps_a_parent_another_run_made_meanwhile(self):
        out = self.tmp / "new" / "deeper" / "dry"
        real_mkdir = Path.mkdir

        def made_by_another_run_first(path, *args, **kwargs):
            if path == self.tmp / "new":
                real_mkdir(path)
            return real_mkdir(path, *args, **kwargs)

        made = mock.patch.object(Path, "mkdir", made_by_another_run_first)
        with made, self.failing_staging_directory(), self.assertRaises(OSError):
            self.main_in_repo("--dry-run", str(out), str(self.case), "opus", "r")

        self.assertEqual(["new", "repo"], sorted(os.listdir(self.tmp)))
        self.assertEqual([], os.listdir(self.tmp / "new"))

    def test_a_dry_run_rename_that_fails_on_an_empty_directory_names_the_error(self):
        out = self.tmp / "empty"
        out.mkdir()
        failing = mock.patch.object(runner.os, "rename", side_effect=OSError(errno.EACCES, "Permission denied"))
        with failing, self.assertRaises(SystemExit) as raised:
            self.main_in_repo("--dry-run", str(out), str(self.case), "opus", "r")

        self.assertEqual(f"--dry-run directory {out} cannot be replaced: Permission denied", raised.exception.code)
        self.assertEqual([], os.listdir(out))
        self.assertEqual(["empty", "repo"], sorted(os.listdir(self.tmp)))

    def test_a_dry_run_whose_mode_cannot_be_set_leaves_its_directory_for_a_retry(self):
        out = self.tmp / "dry"
        denied = OSError(errno.EPERM, "Operation not permitted")

        with mock.patch.object(runner.os, "fchmod", side_effect=denied), self.assertRaises(OSError):
            self.main_in_repo("--dry-run", str(out), str(self.case), "opus", "r")

        self.assertEqual(["repo"], os.listdir(self.tmp))
        self.assertIn("demo/SKILL.md", self.staged(self.dry_run(out=out)))

    def test_a_dry_run_whose_rename_fails_removes_its_copy_whatever_the_mode_it_was_given(self):
        # 0o655 and 0o555 deny the owner the write or search permission a removal needs. A mode
        # without owner read is refused earlier, when the run lists the directory to see it is empty.
        for mode in (0o700, 0o655, 0o555):
            with self.subTest(mode=oct(mode)):
                out = self.tmp / f"empty-{mode:o}"
                out.mkdir()
                out.chmod(mode)
                self.addCleanup(out.chmod, 0o755)
                busy = OSError(errno.EBUSY, "Device or resource busy")

                with mock.patch.object(runner.os, "rename", side_effect=busy), self.assertRaises(SystemExit) as refused:
                    self.main_in_repo("--dry-run", str(out), str(self.case), "opus", "r")

                self.assertIn(f"--dry-run directory {out} cannot be replaced", str(refused.exception))
                self.assertEqual([], [name for name in os.listdir(self.tmp) if name.startswith(".run_skill_case-")])

    def test_a_dry_run_into_an_existing_empty_directory_keeps_its_mode(self):
        # 0o655 denies the owner search permission, so the staging would fail if the mode were applied before it.
        for mode in (0o700, 0o755, 0o655):
            with self.subTest(mode=oct(mode)):
                out = self.tmp / f"empty-{mode:o}"
                out.mkdir()
                out.chmod(mode)

                self.dry_run(out=out)

                self.assertEqual(oct(mode), oct(stat.S_IMODE(out.stat().st_mode)))
                out.chmod(0o755)

    def test_a_new_dry_run_directory_gets_the_mode_the_umask_allows(self):
        umask = os.umask(0o027)
        try:
            out = self.dry_run(out=self.tmp / "new")
        finally:
            os.umask(umask)

        self.assertEqual(oct(0o750), oct(stat.S_IMODE(out.stat().st_mode)))

    def test_a_dry_run_directory_with_a_name_of_the_longest_length_succeeds(self):
        out = self.dry_run(out=self.tmp / ("d" * 255))

        self.assertIn("demo/SKILL.md", self.staged(out))

    def test_a_dry_run_into_the_current_directory_is_refused(self):
        # Inside the repository, so the run finds it from the current directory; git does not track it.
        out = self.repo / "here"
        out.mkdir()

        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--skill", SKILL, "--companion", STYLE, "--dry-run", ".", str(self.case),
             "opus", "r"],
            cwd=out, capture_output=True, text=True,
            env=dict(os.environ, PATH=f"{self.claude_ran.parent}{os.pathsep}{os.environ['PATH']}"),
        )

        self.assertNotEqual(0, result.returncode)
        self.assertFalse(self.claude_ran.exists(), "the dry run called claude")
        self.assertIn(f"--dry-run directory {os.path.realpath(out)} is the current directory; the run replaces the"
                      " directory with a new one, which would leave the shell in a removed directory", result.stderr)
        self.assertEqual([], os.listdir(out))

    def test_a_refused_dry_run_removes_the_parents_it_created(self):
        outside = self.tmp / "outside"
        write(outside / "private.md", "private\n")
        (self.repo / SKILL / "references/linked.md").symlink_to(outside / "private.md")
        for name, out in {
            "one missing parent": self.tmp / "new" / "dry",
            "two missing parents": self.tmp / "new" / "deeper" / "dry",
        }.items():
            with self.subTest(name):
                result = self.run_script("--dry-run", str(out), str(self.case), "opus", "result")

                self.assertNotEqual(0, result.returncode, result.stdout)
                self.assertIn("outside the copied skills", result.stderr)
                self.assertEqual(["outside", "repo"], sorted(os.listdir(self.tmp)))

    def test_a_dry_run_keeps_the_parents_it_created(self):
        out = self.dry_run(out=self.tmp / "new" / "deeper" / "dry")

        self.assertEqual(["dry"], os.listdir(self.tmp / "new" / "deeper"))
        self.assertIn("demo/SKILL.md", self.staged(out))

    def test_a_dry_run_directory_filled_while_staging_keeps_the_other_files(self):
        out = self.tmp / "empty"
        out.mkdir()
        real = runner.prepare

        def fill_then_prepare(args, repo, plan, work, shown):
            write(shown / "other-run", "kept\n")
            real(args, repo, plan, work, shown)

        cwd = os.getcwd()
        os.chdir(self.repo)
        runner.prepare = fill_then_prepare
        try:
            with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as raised:
                runner.main(["--skill", SKILL, "--companion", STYLE, "--dry-run", str(out), str(self.case), "opus", "r"])
        finally:
            runner.prepare = real
            os.chdir(cwd)
        self.assertEqual(f"--dry-run directory {out} is not empty; pass a new or empty one", raised.exception.code)
        self.assertEqual(["other-run"], os.listdir(out))
        self.assertEqual(["empty", "repo"], sorted(os.listdir(self.tmp)))

    def test_a_mistyped_skill_is_refused_naming_it(self):
        missing = "agent-packages/missing/.apm/skills/missing"
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--skill", missing, "--companion", STYLE, "--dry-run", str(self.tmp / "dry"),
             str(self.case), "opus", "r"],
            cwd=self.repo, capture_output=True, text=True,
        )
        self.assertNotEqual(0, result.returncode)
        self.assertIn(f"{missing} (--skill) does not exist in the working copy", result.stderr)

    def test_a_skills_case_refuses_a_skill_under_test_without_skill_md(self):
        write(self.case / "skills", f"{OTHER}\n")
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--skill", "agent-packages/demo/.apm/skills", "--companion", STYLE,
             "--dry-run", str(self.tmp / "dry"), str(self.case), "opus", "r"],
            cwd=self.repo, capture_output=True, text=True,
        )
        self.assertNotEqual(0, result.returncode)
        self.assertIn("agent-packages/demo/.apm/skills (--skill) has no SKILL.md in the working copy", result.stderr)

    def test_a_refused_dry_run_leaves_no_directory(self):
        out = self.tmp / "refused"
        self.refused("--companion", "agent-packages/missing/.apm/skills/missing")
        self.assertFalse(out.exists())
        self.dry_run(out=out)

    def test_an_empty_dry_run_directory_name_is_refused(self):
        result = self.run_script("--dry-run", "", str(self.case), "opus", "result")
        self.assertNotEqual(0, result.returncode)
        self.assertIn("--dry-run needs a directory", result.stderr)
        self.assertFalse((self.case / "opus").exists())

    def test_a_dry_run_directory_inside_the_skill_does_not_enter_what_it_measures(self):
        inner = self.repo / SKILL / "staging"

        outside = self.dry_run()

        out = self.dry_run(out=inner)

        self.assertEqual(self.staged(outside), self.staged(out))
        self.assertEqual(git(self.repo, "rev-parse", f"HEAD:{SKILL}"), (out / "out/skill-tree").read_text())

    def test_a_tracked_directory_replaced_by_a_link_stages_the_link(self):
        (self.repo / SKILL / "references/nested/deep.md").unlink()
        (self.repo / SKILL / "references/nested").rmdir()
        (self.repo / SKILL / "references/nested").symlink_to("../scripts")

        out = self.dry_run()

        link = out / "skills/demo/references/nested"
        self.assertTrue(link.is_symlink(), f"{link} is not a link")
        self.assertEqual("../scripts", os.readlink(link))
        self.assertNotIn("demo/references/nested/deep.md", self.staged(out))

    def test_an_unknown_rev_ends_in_one_line_without_a_traceback(self):
        self.assertIn("exited with", self.refused("--rev", "no-such-rev"))

    def test_the_case_prompt_keeps_its_bytes(self):
        (self.case / "prompt.md").write_bytes(b"Line one.\r\nLine two.\r\n")

        out = self.dry_run()

        expected = b"\n\nLine one.\r\nLine two.\r\n"
        self.assertEqual(expected, (out / "prompt.txt").read_bytes()[-len(expected):])

    def test_a_tracked_file_replaced_by_a_directory_stages_the_directory_contents(self):
        (self.repo / SKILL / "references/b.md").unlink()
        write(self.repo / SKILL / "references/b.md/inner.txt", "inner\n")

        out = self.dry_run()

        self.assertIn("demo/references/b.md/inner.txt", self.staged(out))

    def test_hidden_and_dangling_references_are_staged_but_not_listed(self):
        write(self.repo / SKILL / "references/.draft.md", "draft\n")
        (self.repo / SKILL / "references/gone.md").symlink_to("nowhere.md")

        out = self.dry_run(out=self.tmp / "run[1]")

        self.assertIn("demo/references/.draft.md", self.staged(out))
        link = out / "skills/demo/references/gone.md"
        self.assertTrue(link.is_symlink(), f"{link} is not a link")
        listed = [line[2:] for line in (out / "prompt.txt").read_text().splitlines() if line.startswith("- ")]
        self.assertEqual(
            [
                f"{out}/skills/demo/SKILL.md",
                f"{out}/skills/demo/references/a.md",
                f"{out}/skills/demo/references/b.md",
                f"{out}/skills/style/SKILL.md",
            ],
            listed,
        )

    def test_a_reference_whose_name_is_not_utf8_keeps_its_bytes(self):
        name = os.fsdecode(b"\xff.md")
        try:
            write(self.repo / SKILL / "references" / name, "latin\n")
        except (OSError, UnicodeEncodeError):
            self.skipTest("the file system refuses a name that is not UTF-8")

        out = self.dry_run()

        self.assertIn(b"/skills/demo/references/\xff.md\n", (out / "prompt.txt").read_bytes())

    def test_no_companion_baseline_reads_nothing(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--skill", SKILL, "--no-companion", "--baseline",
             "--dry-run", str(self.tmp / "dry"), str(self.case), "opus", "r"],
            cwd=self.repo, capture_output=True, text=True,
        )
        self.assertEqual(0, result.returncode, result.stderr)

        self.assertEqual(
            "There is no repository checkout and no network: everything you know about the change is below. Your final\n"
            "message is the deliverable: give the requested text only, with no preamble and no notes about your process.\n"
            "\n"
            "Write the text.\n",
            (self.tmp / "dry/prompt.txt").read_text(),
        )

    def test_a_skill_free_baseline_reads_nothing_from_the_working_copy(self):
        # git add -A cannot index a nested repository with no commit, so a run
        # that snapshotted the working copy would fail here.
        (self.repo / "nested").mkdir()
        git(self.repo / "nested", "init", "-q")
        git(self.repo / "nested", "config", "core.hooksPath", os.devnull)

        self.test_no_companion_baseline_reads_nothing()

    def test_files_that_git_archive_would_leave_out_are_staged(self):
        write(self.repo / ".gitattributes", "a.md export-ignore\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "export-ignore")

        for args in ((), ("--rev", "HEAD")):
            with self.subTest(args=args):
                out = self.dry_run(*args, out=self.tmp / f"dry{len(args)}")

                self.assertEqual("a\n", (out / "skills/demo/references/a.md").read_text())
                self.assertIn(f"- {out}/skills/demo/references/a.md\n", (out / "prompt.txt").read_text())

    def test_staged_files_have_the_modes_git_records_under_any_umask(self):
        old = os.umask(0o002)
        try:
            out = self.dry_run()
        finally:
            os.umask(old)

        root = out / "skills"
        modes = {
            str(p.relative_to(root)): oct(stat.S_IMODE(p.stat().st_mode))
            for p in root.rglob("*") if p.is_file()
        }
        self.assertEqual(
            {
                "demo/SKILL.md": "0o644",
                "demo/references/a.md": "0o644",
                "demo/references/b.md": "0o644",
                "demo/references/nested/deep.md": "0o644",
                "demo/scripts/check.sh": "0o755",
                "style/SKILL.md": "0o644",
                "style/references/style-notes.md": "0o644",
            },
            modes,
        )

    def commit_entries(self, *entries: tuple[str, str, str]) -> None:
        """Commit HEAD's tree plus (mode, path, content) entries, without a checkout."""
        for mode, path, content in entries:
            blob = subprocess.run(
                ["git", "hash-object", "-w", "--stdin"], cwd=self.repo, input=content,
                capture_output=True, text=True, check=True,
            ).stdout.strip()
            git(self.repo, "update-index", "--add", "--cacheinfo", f"{mode},{blob},{path}")
        tree = git(self.repo, "write-tree").strip()
        commit = git(self.repo, "commit-tree", tree, "-p", "HEAD", "-m", "aliases").strip()
        git(self.repo, "update-ref", "HEAD", commit)

    def test_tree_paths_that_name_one_file_are_refused(self):
        probe = self.tmp / "probe"
        write(probe, "")
        if not (self.tmp / "PROBE").exists():
            self.skipTest("the file system tells names that differ in case apart")
        outside = self.tmp / "outside"
        write(outside / "victim", "outside\n")
        cases = {
            "a link, then a file beneath its alias": [
                ("120000", f"{SKILL}/A", str(outside)),
                ("100644", f"{SKILL}/a/victim", "staged\n"),
            ],
            "a file, then a link at its alias": [
                ("100644", f"{SKILL}/B.md", "b\n"),
                ("120000", f"{SKILL}/b.md", str(outside / "victim")),
            ],
            "two files": [
                ("100644", f"{SKILL}/C.md", "C\n"),
                ("100644", f"{SKILL}/c.md", "c\n"),
            ],
            "two directories": [
                ("100644", f"{SKILL}/D/y.md", "y\n"),
                ("100644", f"{SKILL}/d/x.md", "x\n"),
            ],
        }
        for name, entries in cases.items():
            with self.subTest(name):
                git(self.repo, "reset", "-q", "--hard", "HEAD")
                base = git(self.repo, "rev-parse", "HEAD").strip()
                self.addCleanup(git, self.repo, "reset", "-q", "--hard", base)
                self.commit_entries(*entries)

                stderr = self.refused("--companion", SKILL, "--baseline", "--rev", "HEAD")

                self.assertIn("would overwrite a path already in the copy of the skill", stderr)
                self.assertEqual("outside\n", (outside / "victim").read_text())
                self.assertFalse((self.tmp / "refused").exists())
                git(self.repo, "reset", "-q", "--hard", base)

    def test_no_pair_of_tree_entries_writes_outside_the_staged_copy(self):
        # git mktree accepts what git fsck rejects, such as one name listed twice,
        # and a fetch with default settings accepts such a tree too.
        def hash_object(content: str) -> str:
            return subprocess.run(
                ["git", "hash-object", "-w", "--stdin"], cwd=self.repo, input=content,
                capture_output=True, text=True, check=True,
            ).stdout.strip()

        def mktree(lines: list[str]) -> str:
            return subprocess.run(
                ["git", "mktree"], cwd=self.repo, input="".join(lines),
                capture_output=True, text=True, check=True,
            ).stdout.strip()

        outside = self.tmp / "outside"
        outside.mkdir()
        write(self.tmp / "probe", "")
        folds_case = (self.tmp / "PROBE").exists()
        victim = mktree([f"100644 blob {hash_object('staged')}\tvictim\n"])
        kinds = {
            "a file": lambda name: f"100644 blob {hash_object('file')}\t{name}\n",
            "a link out of the copy": lambda name: f"120000 blob {hash_object(str(outside))}\t{name}\n",
            "a directory": lambda name: f"040000 tree {victim}\t{name}\n",
        }
        names = {"one name": ("A", "A"), "names that differ in case": ("A", "a")}
        for (first, make_first), (second, make_second), (relation, (one, two)) in (
            (f, s, r) for f in kinds.items() for s in kinds.items() for r in names.items()
        ):
            with self.subTest(first=first, second=second, names=relation):
                skill = mktree([f"100644 blob {hash_object('evil skill')}\tSKILL.md\n",
                                make_first(one), make_second(two)])
                skills_dir = Path(tempfile.mkdtemp(dir=self.tmp))
                one_file = relation == "one name" or folds_case
                try:
                    with contextlib.redirect_stderr(io.StringIO()):
                        tree = mktree([f"040000 tree {skill}\tevil\n"])
                        runner.stage(skill_tree.Repository(self.repo), tree, "evil", skills_dir)
                    refused = None
                except SystemExit as exit:
                    refused = str(exit.code)
                except OSError as error:
                    refused = f"{type(error).__name__}: {error}"
                self.assertEqual([], os.listdir(outside), "the staging wrote outside its copy")
                if one_file:
                    self.assertIn("would overwrite a path already in the copy of the skill",
                                  refused or "nothing refused")
                else:
                    self.assertIsNone(refused)

    def commit_skill_with_a_dot_dot_entry(self) -> str:
        """Commit a top-level skill `evil` whose tree holds SKILL.md and an entry named `..`."""
        def hash_object(content: str) -> str:
            return subprocess.run(
                ["git", "hash-object", "-w", "--stdin"], cwd=self.repo, input=content,
                capture_output=True, text=True, check=True,
            ).stdout.strip()

        def mktree(lines: str) -> str:
            return subprocess.run(
                ["git", "mktree"], cwd=self.repo, input=lines,
                capture_output=True, text=True, check=True,
            ).stdout.strip()

        skill = mktree(
            f"100644 blob {hash_object('evil skill')}\tSKILL.md\n"
            f"100644 blob {hash_object('escaped')}\t..\n"
        )
        root = mktree(git(self.repo, "ls-tree", "HEAD") + f"040000 tree {skill}\tevil\n")
        commit = git(self.repo, "commit-tree", root, "-p", "HEAD", "-m", "dot-dot").strip()
        git(self.repo, "update-ref", "HEAD", commit)
        return "evil"

    def test_a_tree_entry_named_dot_dot_is_refused_and_leaves_nothing(self):
        skill = self.commit_skill_with_a_dot_dot_entry()
        args = ("--companion", skill, "--baseline", "--rev", "HEAD")
        empty = self.tmp / "empty"
        empty.mkdir()

        for name, out in {"a new directory": self.tmp / "new", "an empty directory": empty}.items():
            with self.subTest(name):
                result = self.run_script(*args, "--dry-run", str(out), str(self.case), "opus", "r")

                self.assertNotEqual(0, result.returncode, result.stdout)
                self.assertIn("evil/.. would overwrite a path already in the copy of the skill", result.stderr)
                self.assertNotIn("Traceback", result.stderr)
                self.assertEqual(out == empty, out.exists(), f"{out} exists: {out.exists()}")
                self.assertEqual([], os.listdir(out) if out.exists() else [])
        with self.subTest("a real run"):
            env = dict(os.environ, TMPDIR=str(self.tmp / "runs"))
            (self.tmp / "runs").mkdir()

            result = self.run_script(*args, str(self.case), "opus", "r", env=env)

            self.assertNotEqual(0, result.returncode, result.stdout)
            self.assertIn("evil/.. would overwrite a path already in the copy of the skill", result.stderr)
            # Other programs write to TMPDIR as well, such as Apple's git with its xcrun_db.
            left = [name for name in os.listdir(self.tmp / "runs")
                    if name.startswith(("run_skill_case-", "skill_tree-objects-"))]
            self.assertEqual([], left)
            self.assertFalse((self.case / "opus").exists(), "the run wrote a result")

    def test_a_dry_run_into_an_existing_empty_directory_succeeds(self):
        out = self.tmp / "empty"
        out.mkdir()

        self.dry_run(out=out)

        self.assertEqual(["claude.argv", "dest", "out", "prompt.txt", "session", "skills"], sorted(os.listdir(out)))

    def run_with_session(self, session: str, effort: str | None = None, args: tuple[str, ...] = (),
                         during: str = "", status: int = 0, environ: dict[str, str] | None = None):
        """Run the script with a `claude` on PATH that prints session and exits with status.

        The stand-in writes its arguments, one per line, its standard input,
        and its working directory to self.tmp/captured/, then runs the shell
        commands in during. environ adds to the script's environment.
        """
        bin_dir = self.tmp / "bin"
        captured = self.tmp / "captured"
        captured.mkdir(exist_ok=True)
        write(
            bin_dir / "claude",
            f"#!/bin/sh\nprintf '%s\\n' \"$@\" > '{captured}/argv'\ncat > '{captured}/stdin'\n"
            f"pwd -P > '{captured}/cwd'\n{during}\ncat <<'EOF'\n{session}\nEOF\nexit {status}\n",
        )
        (bin_dir / "claude").chmod(0o755)
        env = dict(os.environ, PATH=f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
        env.pop("EFFORT", None)
        if effort:
            env["EFFORT"] = effort
        # The runner keeps its temporary directory when the session fails.
        env["TMPDIR"] = str(self.tmp)
        env.update(environ or {})
        return self.run_script(*args, str(self.case), "opus", "result", env=env)


def tree_state(root: Path) -> dict[str, object]:
    """Return each path below root with its kind, and the bytes and mode of a regular file."""
    state: dict[str, object] = {}
    for directory, subdirs, files in os.walk(root):
        for name in subdirs + files:
            path = Path(directory) / name
            status = os.lstat(path)
            relative = str(path.relative_to(root))
            if stat.S_ISLNK(status.st_mode):
                state[relative] = ("symbolic link", os.readlink(path))
            elif stat.S_ISDIR(status.st_mode):
                state[relative] = "directory"
            elif stat.S_ISREG(status.st_mode):
                state[relative] = ("regular file", path.read_bytes(), stat.S_IMODE(status.st_mode))
            else:
                state[relative] = "special file"
    return state


@contextlib.contextmanager
def deadline(seconds: int):
    """Raise TimeoutError in the block after seconds, such as when an open waits on a FIFO."""

    def expire(signum, frame):
        raise TimeoutError(f"the block ran longer than {seconds} s")

    previous = signal.signal(signal.SIGALRM, expire)
    signal.alarm(seconds)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)


class WriteOutputTest(unittest.TestCase):
    """check_output, before the session, and write_output, after it, on the paths the session may change."""

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.case = self.tmp / "case"
        self.out = self.tmp / "out"
        write(self.out / "result.md", "drafted text\n")
        self.outside = self.tmp / "outside"

    def kept_file(self, name: str) -> Path:
        """Return a new file outside the case that no run may change."""
        kept = self.outside / name / "kept.md"
        write(kept, "kept\n")
        return kept

    def test_every_kind_of_path_at_every_output_position_keeps_writes_inside_the_case(self):
        # One fault at a time: a position of the output, what another process
        # puts there, and whether it is there when the run checks the paths
        # before the session or appears during the session.
        results = {"result.md": b"drafted text\n", "result.run.txt": b"cost\n", "skill-tree": b"tree\n"}
        dest_parts = ["opus", "baseline"]
        positions = ["/".join(dest_parts[:depth]) for depth in range(1, len(dest_parts) + 1)]
        positions += [f"{positions[-1]}/{name}" for name in results]
        # Each kind: the kind the refusal names, and how to make it.
        kinds = {
            "absent": ("absent", None),
            "regular file": ("regular file", lambda path, outside: (
                write(path, "older content, longer than the new one\n"), path.chmod(0o640))),
            "hard link to a file outside": ("file with another hard link",
                                            lambda path, outside: os.link(outside / "target.md", path)),
            "symbolic link to a file outside": ("symbolic link",
                                                lambda path, outside: path.symlink_to(outside / "target.md")),
            "symbolic link to a directory outside": ("symbolic link",
                                                     lambda path, outside: path.symlink_to(outside / "dir")),
            "dangling symbolic link": ("symbolic link", lambda path, outside: path.symlink_to(outside / "missing.md")),
            "directory": ("directory", lambda path, outside: path.mkdir()),
            "FIFO": ("special file", lambda path, outside: os.mkfifo(path)),
        }
        umask = os.umask(0)
        os.umask(umask)
        for position in positions:
            name = position.rsplit("/", 1)[-1]
            is_result = name in results
            for kind, (reported, make) in kinds.items():
                for moment in ("before the session", "during the session"):
                    with self.subTest(position=position, kind=kind, moment=moment):
                        root = Path(tempfile.mkdtemp(dir=self.tmp))
                        case, out, outside = root / "case", root / "out", root / "outside"
                        case.mkdir()
                        (outside / "dir").mkdir(parents=True)
                        write(outside / "target.md", "kept\n")
                        for result, data in results.items():
                            write(out / result, data.decode())
                        dest = case.joinpath(*dest_parts)
                        planted = case / position
                        valid = kind == "absent" or kind == ("regular file" if is_result else "directory")
                        if is_result:
                            expected = (f"{planted} is a {reported}; the run writes its result to that path,"
                                        " as a regular file with no other name")
                            # The other result that sorts first exists already and the third is absent, so a
                            # run that wrote before refusing would change the one and create the other.
                            existing = sorted(set(results) - {name})[0]
                            write(dest / existing, "older result\n")
                        else:
                            expected = f"{planted} is a {reported}; the run writes its result under it, into a directory"

                        def plant() -> None:
                            if make is not None:
                                planted.parent.mkdir(parents=True, exist_ok=True)
                                make(planted, outside)

                        if moment == "before the session":
                            plant()
                        case_before, outside_before = tree_state(case), tree_state(outside)
                        if moment == "before the session" and not valid:
                            with self.assertRaises(SystemExit) as raised:
                                runner.check_output(case, dest, list(results))
                            self.assertEqual(expected, raised.exception.code)
                        else:
                            runner.check_output(case, dest, list(results))
                        self.assertEqual(case_before, tree_state(case), "the check before the session changed the case")
                        self.assertEqual(outside_before, tree_state(outside), "the check before the session wrote outside")
                        if moment == "during the session":
                            plant()
                        case_before = tree_state(case)

                        if valid:
                            with deadline(10):
                                runner.write_output(case, dest, out)
                            for result, data in results.items():
                                self.assertEqual(data, (dest / result).read_bytes(), result)
                                kept_mode = planted == dest / result and kind == "regular file"
                                mode = 0o640 if kept_mode else 0o666 & ~umask
                                self.assertEqual(oct(mode), oct(stat.S_IMODE((dest / result).stat().st_mode)), result)
                        else:
                            with deadline(10), self.assertRaises(SystemExit) as raised:
                                runner.write_output(case, dest, out)
                            self.assertEqual(expected, raised.exception.code)
                            case_after = tree_state(case)
                            self.assertEqual(
                                case_before,
                                {path: state for path, state in case_after.items() if path in case_before},
                                "a result changed",
                            )
                            self.assertEqual(
                                {}, {path: state for path, state in case_after.items()
                                     if path not in case_before and state != "directory"},
                                "a result was created",
                            )
                        self.assertEqual(outside_before, tree_state(outside), "a write landed outside the case")

    @unittest.skipIf(os.geteuid() == 0, "root writes to a read-only file")
    def test_a_result_without_write_permission_raises_the_os_error(self):
        old = self.case / "opus/result.md"
        write(old, "older result\n")
        old.chmod(0o444)

        with self.assertRaises(PermissionError) as raised:
            runner.write_output(self.case, self.case / "opus", self.out)

        self.assertEqual(str(old), raised.exception.filename)

        self.assertEqual("older result\n", old.read_text())

    def chmod(self, path: Path, mode: int) -> None:
        """Set mode on path, restoring a mode the cleanup can remove it with."""
        path.chmod(mode)
        self.addCleanup(path.chmod, 0o755)

    @unittest.skipIf(os.geteuid() == 0, "root ignores the permission bits")
    def test_an_os_error_names_the_path_it_concerns(self):
        cases = {
            "an output directory the run cannot create": ("", 0o555, "opus"),
            "an output directory the run cannot open": ("opus", 0o300, "opus"),
            "a result the run cannot create": ("opus", 0o555, "opus/result.md"),
        }
        for label, (directory, mode, failing) in cases.items():
            with self.subTest(label):
                self.case = self.tmp / label.replace(" ", "-")
                (self.case / directory).mkdir(parents=True)
                self.chmod(self.case / directory, mode)

                with self.assertRaises(PermissionError) as raised:
                    runner.write_output(self.case, self.case / "opus", self.out)

                self.assertEqual(str(self.case / failing), raised.exception.filename)

    def test_a_missing_session_output_is_named_in_the_os_error(self):
        self.case.mkdir()
        shutil.rmtree(self.out)

        with self.assertRaises(FileNotFoundError) as raised:
            runner.write_output(self.case, self.case / "opus", self.out)

        self.assertEqual(str(self.out), raised.exception.filename)

    @unittest.skipIf(os.geteuid() == 0, "root ignores the permission bits")
    def test_a_result_the_run_cannot_create_leaves_the_existing_ones_unchanged(self):
        # result.md sorts first, so a run that wrote each result as it created the next would change it.
        write(self.out / "result.run.txt", "cost_usd: 1\n")
        write(self.case / "opus/result.md", "older result\n")
        self.chmod(self.case / "opus", 0o555)

        with self.assertRaises(PermissionError):
            runner.write_output(self.case, self.case / "opus", self.out)

        self.assertEqual("older result\n", (self.case / "opus/result.md").read_text())
        self.assertEqual(["result.md"], os.listdir(self.case / "opus"))

    def test_a_file_system_without_flock_writes_the_results_unlocked(self):
        self.case.mkdir()
        for code in sorted({errno.ENOLCK, errno.EOPNOTSUPP, errno.ENOTSUP}):
            with self.subTest(errno=errno.errorcode[code]):
                with mock.patch.object(runner.fcntl, "flock", side_effect=OSError(code, os.strerror(code))):
                    runner.write_output(self.case, self.case / "opus", self.out)

                self.assertEqual("drafted text\n", (self.case / "opus/result.md").read_text())
                (self.case / "opus/result.md").unlink()

    def test_a_flock_that_fails_otherwise_raises_naming_the_directory(self):
        self.case.mkdir()
        with mock.patch.object(runner.fcntl, "flock", side_effect=OSError(errno.EIO, "Input/output error")), \
                self.assertRaises(OSError) as raised:
            runner.write_output(self.case, self.case / "opus", self.out)

        self.assertEqual(errno.EIO, raised.exception.errno)
        self.assertEqual(str(self.case / "opus"), raised.exception.filename)
        self.assertEqual([], os.listdir(self.case / "opus"))

    def test_a_run_waits_while_another_run_writes_to_the_same_directory(self):
        dest = self.case / "opus"
        dest.mkdir(parents=True)
        held = os.open(dest, os.O_RDONLY)
        self.addCleanup(os.close, held)
        fcntl.flock(held, fcntl.LOCK_EX)
        writer = threading.Thread(target=runner.write_output, args=(self.case, dest, self.out), daemon=True)

        writer.start()
        writer.join(0.5)
        self.assertTrue(writer.is_alive(), "the run did not wait for the lock")
        self.assertEqual([], os.listdir(dest))
        fcntl.flock(held, fcntl.LOCK_UN)
        writer.join(10)

        self.assertFalse(writer.is_alive(), "the run did not finish after the lock was released")
        self.assertEqual("drafted text\n", (dest / "result.md").read_text())

    def appear_before_creating(self, name: str, make) -> mock._patch:
        """Patch os.open so that make(path) runs just before name is created."""
        real_open = os.open

        def open_after_make(path, flags, *args, **kwargs):
            if path == name and flags & os.O_CREAT:
                make(self.case / "opus" / name)
            return real_open(path, flags, *args, **kwargs)

        return mock.patch.object(runner.os, "open", open_after_make)

    def test_a_run_that_gets_the_lock_at_once_prints_nothing(self):
        dest = self.case / "opus"
        dest.mkdir(parents=True)
        stderr = io.StringIO()

        with contextlib.redirect_stderr(stderr):
            runner.write_output(self.case, dest, self.out)

        self.assertEqual("", stderr.getvalue())
        self.assertEqual("drafted text\n", (dest / "result.md").read_text())

    def test_a_run_that_waits_for_the_lock_first_names_the_results_it_holds(self):
        dest = self.case / "opus"
        dest.mkdir(parents=True)
        holder = os.open(dest, os.O_RDONLY)
        fcntl.flock(holder, fcntl.LOCK_EX)
        stderr = io.StringIO()
        printed_before_waiting: list[str] = []
        real_flock = fcntl.flock

        def flock(fd, operation):
            if operation == fcntl.LOCK_EX and fd != holder:
                # The blocking request: record what the waiting run has said, then let it through.
                printed_before_waiting.append(stderr.getvalue())
                os.close(holder)
            return real_flock(fd, operation)

        with mock.patch.object(runner.fcntl, "flock", flock), contextlib.redirect_stderr(stderr):
            runner.write_output(self.case, dest, self.out)

        self.assertEqual(
            [f"waiting for another run to finish writing to {dest}; the results to write are in {self.out}\n"],
            printed_before_waiting,
        )
        self.assertEqual("drafted text\n", (dest / "result.md").read_text())

    def test_the_lock_is_held_while_a_result_is_created_and_while_the_cleanup_removes_one(self):
        write(self.out / "result.run.txt", "cost_usd: 1\n")
        dest = self.case / "opus"
        dest.mkdir(parents=True)
        observed: list[tuple[str, str]] = []

        def try_lock(step: str) -> None:
            other = os.open(dest, os.O_RDONLY)
            try:
                fcntl.flock(other, fcntl.LOCK_EX | fcntl.LOCK_NB)
                observed.append((step, "free"))
            except BlockingIOError:
                observed.append((step, "held"))
            finally:
                os.close(other)

        def creating(path: Path) -> None:
            try_lock("creating result.run.txt")
            write(path, "another process\n")

        real_unlink = os.unlink

        def unlink(path, *args, **kwargs):
            try_lock(f"removing {path}")
            return real_unlink(path, *args, **kwargs)

        with self.appear_before_creating("result.run.txt", creating), mock.patch.object(runner.os, "unlink", unlink):
            with self.assertRaises(FileExistsError):
                runner.write_output(self.case, dest, self.out)

        self.assertEqual([("creating result.run.txt", "held"), ("removing result.md", "held")], observed)

    def test_results_created_before_a_failed_creation_are_removed_sparing_the_file_in_the_way(self):
        write(self.out / "result.run.txt", "cost_usd: 1\n")
        (self.case / "opus").mkdir(parents=True)

        appear = self.appear_before_creating("result.run.txt", lambda path: write(path, "another process\n"))
        with appear, self.assertRaises(FileExistsError):
            runner.write_output(self.case, self.case / "opus", self.out)

        self.assertEqual(["result.run.txt"], os.listdir(self.case / "opus"))
        self.assertEqual("another process\n", (self.case / "opus/result.run.txt").read_text())

    def test_the_cleanup_spares_a_file_renamed_over_a_created_result(self):
        write(self.out / "result.run.txt", "cost_usd: 1\n")
        (self.case / "opus").mkdir(parents=True)
        renamed = self.tmp / "renamed.md"
        write(renamed, "another process\n")

        def rename_over_result_md(path: Path) -> None:
            os.rename(renamed, self.case / "opus/result.md")
            write(path, "another process\n")

        with self.appear_before_creating("result.run.txt", rename_over_result_md), self.assertRaises(FileExistsError):
            runner.write_output(self.case, self.case / "opus", self.out)

        self.assertEqual("another process\n", (self.case / "opus/result.md").read_text())

    def test_a_link_made_where_an_absent_result_goes_is_not_followed(self):
        kept = self.kept_file("created")

        (self.case / "opus").mkdir(parents=True)
        appear = self.appear_before_creating("result.md", lambda path: path.symlink_to(kept))
        with appear, self.assertRaises(FileExistsError):
            runner.write_output(self.case, self.case / "opus", self.out)

        self.assertEqual("kept\n", kept.read_text())


class UnmigratedRunnersTest(unittest.TestCase):
    """The runners under research/ that still copy a skill with git archive."""

    def test_a_runner_that_records_skill_tree_archives_with_replace_refs_ignored(self):
        # skill-tree.sh ignores replace refs, and git archive follows them unless told not to.
        scripts = subprocess.run(["git", "ls-files", "-z", "research/**/*.sh"], cwd=REPO_ROOT, check=True,
                                 capture_output=True, text=True).stdout.split("\0")
        archives = []
        for script in filter(None, scripts):
            text = (REPO_ROOT / script).read_text(encoding="utf-8")
            if "scripts/skill-tree.sh" not in text:
                continue
            for number, line in enumerate(text.splitlines(), 1):
                command = line.strip()
                if "git archive" not in command or command.startswith("#"):
                    continue
                archives.append(f"{script}:{number}")
                with self.subTest(f"{script}:{number}"):
                    self.assertRegex(command, r"^GIT_NO_REPLACE_OBJECTS=1 git archive ")
        # Eleven runners copy with git archive; fewer lines found means the scan, not the runners, changed.
        self.assertGreaterEqual(len(archives), 11, archives)


class ParseArgsTest(unittest.TestCase):
    def parse(self, *argv: str, environ: dict | None = None):
        return runner.parse_args(list(argv), environ or {})

    def test_english_developer_style_is_the_default_companion(self):
        args = self.parse("--skill", SKILL, "case", "opus", "result")
        self.assertEqual(
            ["agent-packages/english-us-developer-style/.apm/skills/english-developer-style"],
            args.companion,
        )

    def test_companions_given_replace_the_default(self):
        args = self.parse("--skill", SKILL, "--companion", OTHER, "--companion", STYLE, "case", "opus", "result")
        self.assertEqual([OTHER, STYLE], args.companion)

    def test_effort_defaults_to_the_environment(self):
        args = self.parse("--skill", SKILL, "case", "opus", "result", environ={"EFFORT": "high"})
        self.assertEqual("high", args.effort)

    def test_effort_given_overrides_the_environment(self):
        args = self.parse("--skill", SKILL, "--effort", "max", "case", "opus", "result", environ={"EFFORT": "high"})
        self.assertEqual("max", args.effort)

    def test_effort_is_none_with_neither(self):
        self.assertIsNone(self.parse("--skill", SKILL, "case", "opus", "result").effort)

    def test_companion_and_no_companion_exclude_each_other(self):
        with contextlib.redirect_stderr(io.StringIO()) as stderr, self.assertRaises(SystemExit):
            self.parse("--skill", SKILL, "--companion", STYLE, "--no-companion", "case", "opus", "result")
        self.assertIn("not allowed with argument", stderr.getvalue())

    def test_an_empty_rev_is_refused(self):
        with contextlib.redirect_stderr(io.StringIO()) as stderr, self.assertRaises(SystemExit):
            self.parse("--skill", SKILL, "--rev", "", "case", "opus", "result")
        self.assertIn("--rev needs a revision; omit it to take the skills from the working copy", stderr.getvalue())

    def test_an_out_name_with_a_directory_is_refused(self):
        for value in ("../result", "/tmp/result", "..", ".", ""):
            with self.subTest(out_name=value):
                with contextlib.redirect_stderr(io.StringIO()) as stderr, self.assertRaises(SystemExit):
                    self.parse("--skill", SKILL, "case", "opus", value)
                self.assertIn(
                    "out_name must be a single file name, since it names the files <out_name>.* the run writes",
                    stderr.getvalue(),
                )

    def test_a_model_with_a_directory_is_refused(self):
        for value in ("../opus", "/tmp/opus", "..", ".", ""):
            with self.subTest(model=value):
                with contextlib.redirect_stderr(io.StringIO()) as stderr, self.assertRaises(SystemExit):
                    self.parse("--skill", SKILL, "case", value, "result")
                self.assertIn(
                    "model must be a single file name, since it names the directory <case>/<model>/ the run writes",
                    stderr.getvalue(),
                )

    def test_skill_is_required(self):
        with contextlib.redirect_stderr(io.StringIO()) as stderr, self.assertRaises(SystemExit):
            self.parse("case", "opus", "result")
        self.assertIn("--skill", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
