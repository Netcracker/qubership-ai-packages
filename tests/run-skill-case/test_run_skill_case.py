"""Tests for scripts/run_skill_case.py.

Most tests build a scratch git repository holding a skill under test, a
companion skill, and a case directory, and run the script there as a
subprocess: with --dry-run, or with a stand-in `claude` on PATH that prints a
fixed session. The others call its functions in the test process.

Run them through `make test`.
"""

from __future__ import annotations

import argparse
import ast
import contextlib
import errno
import fcntl
import importlib.util
import io
import json
import os
import re
import shlex
import shutil
import signal
import stat
import sqlite3
import subprocess
import sys
import textwrap
import threading
import time
import tomllib
import unittest
from pathlib import Path
from unittest import mock
import tempfile
from tempfile import TemporaryDirectory

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts/run_skill_case.py"

# run_skill_case.py imports skill_tree from its own directory, as Python does for a script.
sys.path.insert(0, str(SCRIPT.parent))

_spec = importlib.util.spec_from_file_location("run_skill_case", SCRIPT)
assert _spec is not None and _spec.loader is not None
runner = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(runner)
skill_tree = sys.modules["skill_tree"]
gradle_runner = sys.modules["skill_case_gradle"]
review_runner = sys.modules["skill_case_review"]

SKILL = "agent-packages/demo/.apm/skills/demo"
OTHER = "agent-packages/other/.apm/skills/other"
STYLE = "agent-packages/style/.apm/skills/style"

# What `codex exec --json` prints for a session that said what it does first, ran one command, and answered. The final
# message differs from the answer run_with_codex writes to the -o file, which the runner publishes.
CODEX_EVENTS = "\n".join([
    '{"type":"thread.started","thread_id":"t1"}',
    '{"type":"turn.started"}',
    '{"type":"item.completed","item":{"id":"item_p","type":"agent_message","text":"Reading the skill first."}}',
    '{"type":"item.completed","item":{"id":"item_0","type":"command_execution","command":"cat SKILL.md",'
    '"exit_code":0,"status":"completed"}}',
    '{"type":"item.completed","item":{"id":"item_1","type":"agent_message","text":"drafted text, as streamed"}}',
    '{"type":"turn.completed","usage":{"input_tokens":1000,"cached_input_tokens":800,'
    '"cache_write_input_tokens":0,"output_tokens":50,"reasoning_output_tokens":20}}',
])

# A shell command that saves the login {"tokens": "after"} as codex 0.167.0 does: it resolves $CODEX_HOME/auth.json
# and renames a temporary file onto the file it names.
CODEX_SAVE_LOGIN = ("python3 -c 'import os, sys; target = os.path.realpath(sys.argv[1]);"
                    " open(target + \".tmp\", \"w\").write(sys.argv[2]); os.replace(target + \".tmp\", target)'"
                    ' "$CODEX_HOME/auth.json" \'{"tokens": "after"}\'')

SESSION = (
    '{"is_error": false, "result": "drafted text\\n\\n", "usage": {"input_tokens": 10,'
    ' "cache_creation_input_tokens": 5, "cache_read_input_tokens": 100,'
    ' "output_tokens": 7}, "total_cost_usd": 0.123456, "num_turns": 3,'
    ' "duration_ms": 45678}'
)


# The tools on the PATH of this process and of every process it starts; see setUpModule.
TOOLS = Path()
_ORIGINAL_PATH = None


def setUpModule():
    """Replace PATH with a directory of the tools the tests and the scripts start, and no claude.

    A child that inherits PATH, or a test that builds its own with
    stand_in_path(), cannot start a claude installed on the developer's PATH,
    which would send a fixture prompt to a model at the developer's cost.
    """
    global TOOLS, _ORIGINAL_PATH
    tools = TemporaryDirectory()
    TOOLS = Path(tools.name)
    unittest.addModuleCleanup(tools.cleanup)
    for name in ("git", "sh", "cat", "touch", "sleep", "chmod", "ln", "dirname", "mkdir", "diff", "ls"):
        found = shutil.which(name)
        assert found is not None, f"{name} is not on PATH; the tests start it"
        (TOOLS / name).symlink_to(found)
    (TOOLS / "python3").symlink_to(sys.executable)
    _ORIGINAL_PATH = os.environ["PATH"]
    os.environ["PATH"] = str(TOOLS)


def tearDownModule():
    os.environ["PATH"] = _ORIGINAL_PATH


def stand_in_path(stand_ins: Path | None = None) -> str:
    """Return a PATH of stand_ins, where given, and the tools of setUpModule.

    It fails the test where a `claude` or a `codex` on it is not in stand_ins.
    """
    path = os.pathsep.join([str(stand_ins), str(TOOLS)] if stand_ins is not None else [str(TOOLS)])
    for cli in ("claude", "codex"):
        found = shutil.which(cli, path=path)
        if found is not None and Path(found).parent != stand_ins:
            raise AssertionError(f"{found} is a {cli} outside the stand-in directory {stand_ins}")
    return path


def shell_script(*lines: str) -> str:
    """Return a /bin/sh script of lines."""
    return "#!/bin/sh\n" + "".join(line + "\n" for line in lines)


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
        # The script needs an effort; tests that start it in this process or without run_script take it from here.
        patcher = mock.patch.dict(os.environ, {"EFFORT": "medium"})
        patcher.start()
        self.addCleanup(patcher.stop)
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        environ = mock.patch.dict(os.environ)
        environ.start()
        self.addCleanup(environ.stop)
        os.environ["ALLOWANCE_HOME"] = str(self.tmp / "allowance")
        os.environ.pop("ALLOWANCE_RECEIPT", None)
        os.environ.pop("ALLOWANCE_ATTEMPT", None)
        for name in ("ALLOWANCE_SESSION", *(name for name, _ in runner.SESSION_VARIABLES)):
            os.environ.pop(name, None)
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        # Outside self.tmp, which tests list.
        trap = TemporaryDirectory()
        self.addCleanup(trap.cleanup)
        self.claude_ran = Path(trap.name) / "claude-ran"
        write(Path(trap.name) / "claude", shell_script(f"touch {shlex.quote(str(self.claude_ran))}"))
        (Path(trap.name) / "claude").chmod(0o755)
        git(self.repo, "init", "-q")
        # The developer's hooks would run on the fixture's commits, and on the git calls of the code under test.
        git(self.repo, "config", "core.hooksPath", os.devnull)
        git(self.repo, "config", "maintenance.auto", "false")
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
        # The user's codex home, whose auth.json a codex run links to; outside self.tmp, which tests list.
        codex_home = TemporaryDirectory()
        self.addCleanup(codex_home.cleanup)
        self.codex_home = Path(codex_home.name).resolve()
        write(self.codex_home / "auth.json", '{"tokens": "before"}\n')
        write(self.codex_home / "AGENTS.md", "the user's own instructions\n")
        write(self.case / "prompt.md", "Write the text.\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "initial")

    def run_script(self, *args: str, env: dict | None = None, effort: str | None = "medium"):
        """Run the script with $EFFORT set to effort, or unset for None.

        Without env, a `claude` on PATH creates self.claude_ran.
        """
        env = dict(os.environ, PATH=stand_in_path(self.claude_ran.parent)) if env is None else dict(env)
        env.pop("EFFORT", None)
        if effort is not None:
            env["EFFORT"] = effort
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

    def test_dry_run_copies_working_files_and_excludes_ignored_files(self):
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
        self.assertEqual(f"{self.case}/opus-high/local\n", (out / "dest").read_text())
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

    def test_dry_run_sets_the_requested_response_language(self):
        out = self.dry_run("--language", "Russian")

        argv = (out / "claude.argv").read_text().splitlines()
        self.assertEqual('{"language":"Russian"}', argv[argv.index("--settings") + 1])

    def test_on_demand_references_are_staged_and_the_skill_selects_which_to_read(self):
        out = self.dry_run("--references", "as-needed", "--rev", "HEAD")

        prompt = (out / "prompt.txt").read_text()
        self.assertIn(f"- {out}/skills/demo/SKILL.md", prompt)
        self.assertIn(f"- {out}/skills/style/SKILL.md", prompt)
        self.assertIn("Open reference files as directed by the skills.", prompt)
        self.assertNotIn("/references/", prompt)
        self.assertIn("demo/references/a.md", self.staged(out))

    def test_repository_run_refuses_a_destination_that_holds_results(self):
        config = self.prepare_tagged_gradle_case(shell_script("exit 97"))
        dest = self.case / "opus-medium/local"
        write(dest / "result-note.md", "Pinned result\n")
        write(dest / "run.txt", "turns: 6\n")
        write(dest / "skill-tree", git(self.repo, "rev-parse", f"HEAD:{SKILL}"))
        previous = tree_state(dest)

        result = self.run_script(
            "--workspace", "repository", "--gradle-tests", str(config), str(self.case), "opus", "result",
        )

        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertIn(f"{dest} already holds results. Choose a new --run-name for this run.", result.stderr)
        self.assertFalse(self.claude_ran.exists(), str(self.claude_ran))
        self.assertEqual(previous, tree_state(dest))

    def test_fixture_run_refuses_a_destination_that_holds_results(self):
        dest = self.case / "results/result-opus-medium/local"
        write(dest / "run.txt", "turns: 6\n")
        previous = tree_state(dest)

        result = self.run_script("--workspace", "fixtures", str(self.case), "opus", "result")

        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertIn(f"{dest} already holds results. Choose a new --run-name for this run.", result.stderr)
        self.assertFalse(self.claude_ran.exists(), str(self.claude_ran))
        self.assertEqual(previous, tree_state(dest))

    def test_artifact_names_must_have_one_producer(self):
        for out_name, artifacts, names in (
            ("result", (".run.txt=draft.md",), ("result.run.txt",)),
            ("result", (".notes=first.md", ".notes=second.md"), ("result.notes",)),
            ("result", (".MD=draft.md",), ("result.MD",)),
            ("result", (".notes=first.md", ".NOTES=second.md"), ("result.NOTES",)),
            ("skill", ("-tree=draft.md",), ("skill-tree",)),
        ):
            with self.subTest(out_name=out_name, artifacts=artifacts):
                self.claude_ran.unlink(missing_ok=True)
                result = self.run_script(
                    "--rev", "HEAD", *(f"--artifact={item}" for item in artifacts),
                    str(self.case), "opus", out_name,
                )

                self.assertNotEqual(0, result.returncode, result.stdout)
                self.assertIn("--artifact", result.stderr)
                for name in names:
                    self.assertIn(name, result.stderr)
                self.assertFalse(self.claude_ran.exists(), str(self.claude_ran))

    def test_unpinned_artifact_can_publish_as_skill_tree_in_a_fresh_directory(self):
        result = self.run_with_session(
            SESSION, args=("--artifact=-tree=draft.md",), revision=None, out_name="skill",
            during="test ! -e ../out/skill-tree || exit 18; printf 'named artifact\n' > draft.md",
        )

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(b"named artifact\n", (self.case / "opus-medium/local/skill-tree").read_bytes())

    def test_artifact_session_collects_two_files_and_keeps_the_session_answer_out_of_the_draft(self):
        result = self.run_with_session(
            SESSION, args=("--artifact", ".md=draft.md", "--artifact=-note.md=note.md"),
            during="printf 'draft\n' > draft.md; printf '%s/note.md\n' \"$PWD\" > note.md",
        )

        self.assertEqual(0, result.returncode, result.stderr)
        dest = self.case / "opus-medium"
        self.assertEqual("draft\n", (dest / "result.md").read_text())
        self.assertEqual("note.md\n", (dest / "result-note.md").read_text())
        argv = (self.tmp / "captured/argv").read_text().splitlines()
        self.assertEqual("Read,Write", argv[argv.index("--tools") + 1])

    def test_missing_artifact_keeps_existing_results(self):
        dest = self.case / "opus-medium"
        write(dest / "result.md", "previous draft\n")

        result = self.run_with_session(
            SESSION, args=("--artifact", ".md=draft.md", "--artifact=-note.md=note.md"),
            during="printf 'draft\n' > draft.md",
        )

        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertIn("Claude did not write the required artifact", result.stderr)
        self.assertIn("/session/note.md", result.stderr)
        self.assertEqual("previous draft\n", (dest / "result.md").read_text())

    def test_artifact_session_refuses_a_symbolic_link(self):
        outside = self.tmp / "private.md"
        write(outside, "outside the workspace\n")

        result = self.run_with_session(
            SESSION, args=("--artifact", ".md=draft.md"),
            during=f"ln -s {shlex.quote(str(outside))} draft.md",
        )

        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertIn("must be a regular file inside", result.stderr)
        published = self.case / "opus-medium/result.md"
        self.assertFalse(published.exists(), str(published))

    def test_the_grading_of_a_fixture_case_is_not_staged_beside_the_session(self):
        write(self.case / "README.md", "how the case is graded\n")
        write(self.case / "controls/mutants.json", "[]\n")
        write(self.case / "ignore-artifacts", "*.pyc\n")
        write(self.case / "files/draft.md", "a\n")

        out = self.dry_run("--workspace", "fixtures")

        self.assertEqual(["ignore-artifacts", "prompt.md"], sorted(p.name for p in (out / "case-inputs").iterdir()))

    def test_fixture_workspace_collects_nested_outputs_diffs_and_skill_calls(self):
        write(self.case / "files/input.txt", "before\n")
        write(self.case / "ignore-artifacts", "/built.txt\n")
        setup = self.case / "build.sh"
        write(setup, shell_script('printf "built\\n" > "$1/built.txt"'))
        setup.chmod(0o755)
        session = "\n".join(map(json.dumps, [
            {"type": "system", "subtype": "init", "model": "actual-model"},
            {"type": "assistant", "message": {"content": [
                {"type": "tool_use", "name": "Skill", "input": {"skill": "demo"}},
            ]}},
            dict(json.loads(SESSION), type="result"),
        ]))

        result = self.run_with_session(
            session, effort="high", args=("--workspace", "fixtures"),
            during="test -f built.txt || exit 10; test -f .claude/skills/demo/SKILL.md || exit 11; "
                   "case \"$(git status --porcelain --untracked-files=all)\" in *'.claude/'*) exit 12;; esac; "
                   "printf 'after\n' > input.txt; mkdir sub; printf 'new\n' > sub/new.txt",
        )

        self.assertEqual(0, result.returncode, result.stderr)
        argv = (self.tmp / "captured/argv").read_text().splitlines()
        self.assertEqual(["--effort", "high"], argv[-2:], argv)
        dest = self.case / "results/result-opus-high"
        self.assertEqual("new\n", (dest / "sub/new.txt").read_text())
        self.assertIn("-before\n+after\n", (dest / "input.txt.diff").read_text())
        self.assertIn("skills_loaded: demo\n", (dest / "run.txt").read_text())
        self.assertTrue((dest / "skill-tree-style").exists(), f"{dest}/skill-tree-style")
        self.assertFalse((dest / "built.txt").exists(), f"{dest}/built.txt")

    def test_collection_reads_the_case_files_as_they_were_before_the_session(self):
        write(self.case / "files/input.txt", "before\n")
        write(self.case / "ignore-artifacts", "built.jar\n")
        case = shlex.quote(str(self.case))
        session = json.dumps(dict(json.loads(SESSION), type="result"))

        result = self.run_with_session(
            session, args=("--workspace", "fixtures"),
            during=f"/bin/rm {case}/ignore-artifacts || exit 9; mkdir probe; printf 'jar\\n' > probe/built.jar; "
                   "printf 'notes\\n' > findings.md",
        )

        self.assertEqual(0, result.returncode, result.stderr)
        dest = self.case / "results/result-opus-medium"
        self.assertEqual("notes\n", (dest / "findings.md").read_text())
        self.assertFalse((dest / "probe/built.jar").exists(), f"{dest}/probe/built.jar")

    def test_repository_collection_keeps_production_paths_removed_during_the_session(self):
        config = self.prepare_tagged_gradle_case(shell_script("exit 0"))
        case = shlex.quote(str(self.case))

        result = self.run_with_session(
            SESSION, args=("--workspace", "repository", "--gradle-tests", str(config)),
            during=f"/bin/rm {case}/production-paths || exit 9",
        )

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("on the fix: no test class changed\n", (self.case / "opus-medium/result-build.txt").read_text())

    def test_fixture_baseline_publishes_under_the_arm_directory_the_grader_reads(self):
        session = json.dumps(dict(json.loads(SESSION), type="result"))

        result = self.run_with_session(
            session, args=("--workspace", "fixtures", "--baseline", "--run-name", "trial-1"), out_name="without-skill",
        )

        self.assertEqual(0, result.returncode, result.stderr)
        arm = self.case / "results/without-skill-opus-medium"
        self.assertEqual(["trial-1"], sorted(path.name for path in arm.iterdir()))
        self.assertIn("turns: 3\n", (arm / "trial-1/run.txt").read_text())

    def test_fixture_turn_minimum_controls_publication(self):
        for turns, required, accepted in ((0, True, False), (1, True, False), (2, True, True), (1, False, True)):
            with self.subTest(turns=turns, required=required):
                session = json.dumps(dict(json.loads(SESSION), type="result", num_turns=turns))
                run_name = f"turns-{turns}-required-{required}"
                args = ("--workspace", "fixtures", "--run-name", run_name)
                if required:
                    args += ("--require-multiple-turns",)

                result = self.run_with_session(session, args=args)

                dest = self.case / "results/result-opus-medium" / run_name
                if accepted:
                    self.assertEqual(0, result.returncode, result.stderr)
                    self.assertIn(f"turns: {turns}\n", (dest / "run.txt").read_text())
                else:
                    self.assertNotEqual(0, result.returncode, result.stdout)
                    self.assertIn(f"Claude reported a turn count of {turns}.", result.stderr)
                    self.assertIn("--require-multiple-turns requires at least 2", result.stderr)
                    self.assertIn("the session's output is in", result.stderr)
                    self.assertFalse(dest.exists(), str(dest))

    def test_repository_workspace_builds_the_fix_and_base_with_the_same_tests(self):
        target = self.tmp / "target"
        target.mkdir()
        git(target, "init", "-q")
        write(target / "production.txt", "base\n")
        write(target / "AGENTS.md", "repository instructions\n")
        git(target, "add", ".")
        git(target, "commit", "-qm", "base")
        write(self.case / "repo", target.as_uri() + "\n")
        write(self.case / "base", git(target, "rev-parse", "HEAD"))
        write(target / "production.txt", "fix\n")
        write(self.case / "change.patch", git(target, "diff"))
        write(self.case / "change-message.txt", "apply the fix\n")
        write(self.case / "production-paths", "production.txt\n")
        write(self.case / "build.sh", 'cat "$1/production.txt" "$1/test.txt"\n')
        write(self.case / "instructions.md", "case instructions\n")
        write(self.case / "prompt.md", "Read <skill>/SKILL.md.\n")

        result = self.run_with_session(
            SESSION, args=("--workspace", "repository", "--run-name", "example", "--keep-workspace"),
            during="printf 'same test\n' > test.txt",
        )

        self.assertEqual(0, result.returncode, result.stderr)
        dest = self.case / "opus-medium/example"
        self.assertEqual(
            "on the fix (build.sh exited with 0):\n  fix\n  same test\n"
            "on the base (build.sh exited with 0):\n  base\n  same test\n",
            (dest / "result-build.txt").read_text(),
        )
        self.assertIn("+same test\n", (dest / "result.diff").read_text())
        self.assertEqual("drafted text\n", (dest / "result-note.md").read_text())
        work = Path(result.stdout.splitlines()[-1])
        self.assertEqual("fix\n", (work / "session/production.txt").read_text())
        self.assertEqual("repository instructions\n\ncase instructions\n", (work / "instructions.md").read_text())
        self.assertEqual(f"Read {work}/skills/demo/SKILL.md.\n", (work / "prompt.txt").read_text())

        short = json.dumps(dict(json.loads(SESSION), num_turns=1))
        refused = self.run_with_session(
            short, args=("--workspace", "repository", "--run-name", "short", "--require-multiple-turns"),
        )

        self.assertNotEqual(0, refused.returncode, refused.stdout)
        self.assertIn("Claude reported a turn count of 1. --require-multiple-turns requires at least 2", refused.stderr)
        short_dest = self.case / "opus-medium/short"
        self.assertFalse(short_dest.exists(), str(short_dest))

    def test_repository_task_starts_at_the_base_and_builds_the_result_once(self):
        target = self.tmp / "target"
        target.mkdir()
        git(target, "init", "-q")
        write(target / "chart.txt", "base\n")
        git(target, "add", ".")
        git(target, "commit", "-qm", "base")
        base = git(target, "rev-parse", "HEAD").strip()
        write(target / "chart.txt", "later commit\n")
        git(target, "commit", "-qam", "later")
        write(self.case / "repo", target.as_uri() + "\n")
        write(self.case / "base", base + "\n")
        write(self.case / "build.sh", 'cat "$1/chart.txt"; git -C "$1" rev-parse HEAD; echo "$SKILL_CASE_REPO"\n')
        write(self.case / "prompt.md", "Read <skill>/SKILL.md.\n")

        result = self.run_with_session(
            SESSION, args=("--workspace", "repository", "--run-name", "task"),
            environ={"SKILL_CASE_REPO": "/exported"},
            during='printf "edited\\n" > chart.txt; echo "session sees ${SKILL_CASE_REPO:-nothing}" > env.txt',
        )

        self.assertEqual(0, result.returncode, result.stderr)
        dest = self.case / "opus-medium/task"
        self.assertEqual(
            f"on the result (build.sh exited with 0):\n  edited\n  {base}\n  {self.repo}\n",
            (dest / "result-build.txt").read_text(),
        )
        self.assertIn("-base\n+edited\n", (dest / "result.diff").read_text())
        self.assertIn("+session sees nothing\n", (dest / "result.diff").read_text())

        missing = self.run_with_session(
            SESSION, args=("--workspace", "repository", "--baseline", "--run-name", "without-skill"))

        self.assertNotEqual(0, missing.returncode, missing.stdout)
        self.assertIn("prompt-baseline.md is required for a repository baseline", missing.stderr)

        write(self.case / "prompt-baseline.md", "Edit the chart.\n")
        baseline = self.run_with_session(
            SESSION, args=("--workspace", "repository", "--baseline", "--run-name", "without-skill",
                           "--keep-workspace"),
            during="printf 'edited without the skill\n' > chart.txt",
        )

        self.assertEqual(0, baseline.returncode, baseline.stderr)
        self.assertIn("+edited without the skill\n",
                      (self.case / "opus-medium/baseline/without-skill/result.diff").read_text())
        work = Path(baseline.stdout.splitlines()[-1])
        self.assertEqual("Edit the chart.\n", (work / "prompt.txt").read_text())
        self.assertEqual(["style"], sorted(path.name for path in (work / "skills").iterdir()))

        for present, missing in (("change-message.txt", "change.patch"), ("change.patch", "change-message.txt")):
            with self.subTest(present=present):
                write(self.case / present, "half of a change\n")
                refused = self.run_with_session(SESSION, args=("--workspace", "repository", "--run-name", "half"))

                self.assertNotEqual(0, refused.returncode, refused.stdout)
                self.assertIn(f"{missing} is required for a repository workspace", refused.stderr)
                self.assertFalse((self.case / "opus-medium/half").exists(), str(self.case / "opus-medium/half"))
                (self.case / present).unlink()

    def test_repository_tag_wins_over_a_change_patch_beside_it(self):
        target = self.tmp / "target"
        target.mkdir()
        git(target, "init", "-q")
        write(target / "chart.txt", "base\n")
        git(target, "add", ".")
        git(target, "commit", "-qm", "base")
        base = git(target, "rev-parse", "HEAD").strip()
        write(target / "chart.txt", "fix\n")
        git(target, "commit", "-qam", "fix")
        git(target, "tag", "evaluation-fix")
        write(self.case / "repo", target.as_uri() + "\n")
        write(self.case / "base", base + "\n")
        write(self.case / "tag", "evaluation-fix\n")
        write(self.case / "production-paths", "chart.txt\n")
        write(self.case / "change.patch", "not a patch\n")
        write(self.case / "change-message.txt", "not applied\n")
        write(self.case / "build.sh", 'cat "$1/chart.txt"\n')
        write(self.case / "prompt.md", "Read <skill>/SKILL.md.\n")

        result = self.run_with_session(SESSION, args=("--workspace", "repository", "--run-name", "tagged"))

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(
            "on the fix (build.sh exited with 0):\n  fix\non the base (build.sh exited with 0):\n  base\n",
            (self.case / "opus-medium/tagged/result-build.txt").read_text(),
        )

    def test_review_workspace_fetches_the_full_range_and_records_reports_and_tool_calls(self):
        target = self.tmp / "target"
        target.mkdir()
        git(target, "init", "-q")
        git(target, "commit", "--allow-empty", "-qm", "base")
        base = git(target, "rev-parse", "HEAD").strip()
        for n in range(11):
            git(target, "commit", "--allow-empty", "-qm", f"change {n}")
        head = git(target, "rev-parse", "HEAD").strip()
        git(target, "bundle", "create", str(self.case / "review.bundle"), "HEAD")
        write(self.case / "review.fast-export", git(target, "fast-export", "--all"))
        write(self.case / "base", base + "\n")
        write(self.case / "head", head + "\n")
        write(self.case / "prompt.md", "Read <skills>, then review <base>..<head>.\n")
        report = dict(json.loads(SESSION), type="result", modelUsage={
            "actual-model": {"costUSD": 0.125, "inputTokens": 3, "outputTokens": 4,
                             "cacheReadInputTokens": 5, "cacheCreationInputTokens": 6},
        })
        calls = {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Read", "input": {"file_path": "README.md"}},
            {"type": "tool_use", "name": "WebSearch", "input": {"query": "example"}},
        ]}}
        for label, remote, audit in (
            ("bundle", "review.bundle", ()),
            ("fast-export", "review.fast-export", ()),
            ("shallow", target.as_uri(), ("--audit-tools",)),
        ):
            with self.subTest(label):
                write(self.case / "repo", remote + "\n")
                session = json.dumps(report)
                if audit:
                    session = json.dumps(calls) + "\n" + session

                result = self.run_with_session(
                    session, args=("--workspace", "review", "--run-name", label, "--keep-workspace", *audit),
                )

                self.assertEqual(0, result.returncode, result.stderr)
                dest = self.case / "opus-medium" / label
                work = Path(result.stdout.splitlines()[-1])
                self.assertEqual(f"Read {work}/skills, then review {base}..{head}.\n",
                                 (work / "prompt.txt").read_text())
                self.assertEqual("11\n", git(work / "session", "rev-list", "--count", f"{base}..HEAD"))
                self.assertEqual(["prompt.txt", "session"], sorted(p.name for p in work.iterdir()
                                                                   if p.name in ("imported.git", "prompt.txt", "session")),
                                 "the repository imported from the stream is removed once the head is checked out")
                self.assertEqual("drafted text\n", (dest / "result.md").read_text())
                self.assertIn("actual-model: cost_usd 0.12, input 3, output 4", (dest / "run.txt").read_text())
                self.assertEqual(
                    f"{git(self.repo, 'rev-parse', 'HEAD:' + SKILL).strip()} demo\n"
                    f"{git(self.repo, 'rev-parse', 'HEAD:' + STYLE).strip()} style\n",
                    (dest / "skill-tree").read_text(),
                )
                if audit:
                    self.assertEqual("Read: README.md\nWebSearch: example\n", (dest / "tools.txt").read_text())
                    self.assertEqual("WebSearch: example\n", (dest / "access.txt").read_text())
                else:
                    self.assertFalse((dest / "tools.txt").exists(), f"{dest}/tools.txt")

                short = json.dumps(dict(report, num_turns=1))
                if audit:
                    short = json.dumps(calls) + "\n" + short
                refused = self.run_with_session(
                    short, args=("--workspace", "review", "--run-name", f"{label}-short",
                                 "--require-multiple-turns", *audit),
                )

                self.assertNotEqual(0, refused.returncode, refused.stdout)
                self.assertIn("Claude reported a turn count of 1. --require-multiple-turns requires at least 2",
                              refused.stderr)
                short_dest = self.case / "opus-medium" / f"{label}-short"
                self.assertFalse(short_dest.exists(), str(short_dest))

        previous = self.case / "opus-medium/shallow"
        report["result"] = "replacement report"
        repeated = self.run_with_session(
            json.dumps(report), args=("--workspace", "review", "--run-name", "shallow"),
        )

        self.assertNotEqual(0, repeated.returncode, repeated.stdout)
        self.assertIn(f"{previous} already holds results. Choose a new --run-name", repeated.stderr)
        self.assertEqual("drafted text\n", (previous / "result.md").read_text())
        self.assertEqual("WebSearch: example\n", (previous / "access.txt").read_text())

    def review_case(self, files: dict[str, str], prompt: str = "Review <base>..<head>.\n",
                    links: dict[str, str] | None = None) -> str:
        """Commit files, and symbolic links to the targets links names, to a new repository, make the case review a
        bundle of that commit, and return its ID."""
        target = self.tmp / "target"
        target.mkdir()
        git(target, "init", "-q")
        for name, text in files.items():
            write(target / name, text)
        for name, link_target in (links or {}).items():
            (target / name).parent.mkdir(parents=True, exist_ok=True)
            (target / name).symlink_to(link_target)
        git(target, "add", "-A")
        git(target, "commit", "-qm", "head")
        head = git(target, "rev-parse", "HEAD").strip()
        git(target, "bundle", "create", str(self.case / "review.bundle"), "HEAD")
        write(self.case / "repo", "review.bundle\n")
        write(self.case / "base", head + "\n")
        write(self.case / "head", head + "\n")
        write(self.case / "prompt.md", prompt)
        return head

    def run_review(self, *args: str, revision: str | None = "HEAD"):
        """Run the review case with a stand-in claude, keep the workspace, and return the run and the workspace."""
        session = dict(json.loads(SESSION), modelUsage={})
        result = self.run_with_session(json.dumps(session), revision=revision,
                                       args=("--workspace", "review", "--keep-workspace", *args))
        self.assertEqual(0, result.returncode, result.stderr)
        return Path(result.stdout.splitlines()[-1])

    def commit_trigger(self, text: str, path: str = runner.DEFAULT_TRIGGER) -> str:
        """Commit text as the instructions file at path and return its blob ID."""
        write(self.repo / path, text)
        git(self.repo, "add", "--", path)
        git(self.repo, "commit", "-qm", "trigger")
        return git(self.repo, "rev-parse", f"HEAD:{path}").strip()

    def test_review_instruction_file_comes_from_the_checkout_before_the_overlay(self):
        self.review_case({"AGENTS.md": "committed rules\n"})
        write(self.case / "worktree/AGENTS.md", "overlay rules\n")
        write(self.case / "worktree/CLAUDE.md", "overlay claude\n")

        work = self.run_review()

        self.assertEqual(("committed rules\n", "overlay rules\n"),
                         ((work / "instructions.md").read_text(), (work / "session/AGENTS.md").read_text()),
                         "the system prompt file, and AGENTS.md in the checkout after the overlay")

    def test_review_overlay_shows_as_unstaged_edits_untracked_files_and_mode_changes(self):
        self.review_case({"README.md": "readme\n", "run.sh": "echo run\n"})
        write(self.case / "worktree/README.md", "readme, edited\n")
        write(self.case / "worktree/new.txt", "new\n")
        write(self.case / "worktree/run.sh", "echo run\n")
        (self.case / "worktree/run.sh").chmod(0o755)

        work = self.run_review()

        self.assertEqual(" M README.md\n M run.sh\n?? new.txt\n",
                         git(work / "session", "status", "--porcelain", "--untracked-files=all"))

    def test_review_staged_paths_are_added_literally(self):
        self.review_case({"README.md": "readme\n", "NOTES.md": "notes\n"})
        for name in ("README.md", "NOTES.md", "notes[1].md", "notes1.md"):
            write(self.case / "worktree" / name, "edited\n")
        (self.case / "staged").write_text("NOTES.md\nnotes[1].md", encoding="utf-8")

        work = self.run_review()

        self.assertEqual("NOTES.md\nnotes[1].md\n",
                         git(work / "session", "-c", "core.quotePath=false", "diff", "--cached", "--name-only"))

    def test_review_staged_list_that_leaves_the_index_unchanged_is_refused_before_the_session(self):
        self.review_case({"README.md": "readme\n"})
        write(self.case / "staged", "README.md\n")

        result = self.run_with_session(SESSION, args=("--workspace", "review"))

        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertIn(f"{self.case / 'staged'}: the index matches HEAD after staging", result.stderr)
        self.assertFalse((self.tmp / "captured/argv").exists(), "the run started claude")

    def test_review_overlay_with_a_git_entry_or_a_symbolic_link_is_refused(self):
        self.review_case({"README.md": "readme\n"})
        for entry, kind, make in (
            (".git", "a .git entry", lambda path: write(path / "index", "not an index\n")),
            (".GIT", "a .git entry", lambda path: write(path / "description", "not a description\n")),
            ("etc", "a symbolic link", lambda path: path.symlink_to("/etc")),
        ):
            with self.subTest(entry):
                shutil.rmtree(self.case / "worktree", ignore_errors=True)
                (self.case / "worktree").mkdir()
                make(self.case / "worktree" / entry)

                stderr = self.refused("--workspace", "review", "--rev", "HEAD")

                self.assertIn(f"{self.case / 'worktree' / entry} is {kind}; worktree/ may only add or edit regular"
                              " files", stderr)

    def test_review_overlay_onto_a_symbolic_link_of_the_checkout_is_refused(self):
        self.review_case({"AGENTS.md": "rules\n", "docs/guide.md": "guide\n"},
                         links={"CLAUDE.md": "AGENTS.md", "linked": "docs"})
        for entry in ("CLAUDE.md", "linked/guide.md"):
            with self.subTest(entry):
                shutil.rmtree(self.case / "worktree", ignore_errors=True)
                write(self.case / "worktree" / entry, "edited\n")

                result = self.run_with_session(SESSION, args=("--workspace", "review"))

                self.assertNotEqual(0, result.returncode, result.stdout)
                link = entry.split("/")[0]
                self.assertIn(f"/session/{link} is a symbolic link in the checkout; worktree/ may only add or edit"
                              " regular files", result.stderr)
                self.assertFalse((self.tmp / "captured/argv").exists(), "the run started claude")

    def test_review_overlay_entry_of_the_other_kind_than_the_checkout_has_is_refused(self):
        self.review_case({"config/settings.txt": "settings\n", "notes.txt": "notes\n"})
        for entry, kind in (("config", "a file"), ("notes.txt/more.txt", "a directory")):
            with self.subTest(entry):
                shutil.rmtree(self.case / "worktree", ignore_errors=True)
                write(self.case / "worktree" / entry, "edited\n")

                result = self.run_with_session(SESSION, args=("--workspace", "review"))

                self.assertNotEqual(0, result.returncode, result.stdout)
                top = entry.split("/")[0]
                self.assertIn(f"/session/{top} is not {kind} in the checkout, as worktree/ has it", result.stderr)
                self.assertFalse((self.tmp / "captured/argv").exists(), "the run started claude")

    def test_review_handover_is_copied_and_named_in_the_prompt(self):
        self.review_case({"README.md": "readme\n"}, prompt="The description is in <handover>/description.md.\n")
        write(self.case / "handover/description.md", "the description\n")

        out = self.dry_run("--workspace", "review", "--rev", "HEAD")

        self.assertEqual(f"The description is in {out}/handover/description.md.\n", (out / "prompt.txt").read_text())
        self.assertEqual("the description\n", (out / "handover/description.md").read_text())

    def test_review_handover_placeholder_names_the_directory_where_the_case_has_none(self):
        self.review_case({"README.md": "readme\n"}, prompt="The description is in <handover>/description.md.\n")

        out = self.dry_run("--workspace", "review", "--rev", "HEAD")

        self.assertEqual(f"The description is in {out}/handover/description.md.\n", (out / "prompt.txt").read_text())
        self.assertFalse((out / "handover").exists(), f"{out}/handover")

    def test_review_placeholders_in_a_replaced_path_stay_as_they_are(self):
        head = self.review_case({"README.md": "readme\n"}, prompt="Skills in <skills>, base <base>.\n")

        out = self.dry_run("--workspace", "review", "--rev", "HEAD", out=self.tmp / "d<base>")

        self.assertEqual(f"Skills in {out}/skills, base {head}.\n", (out / "prompt.txt").read_text())

    def test_caller_trigger_follows_the_instruction_file_after_a_blank_line(self):
        self.commit_trigger('---\napplyTo: "**"\n---\n\nRun final-review.\n')
        self.review_case({"AGENTS.md": "> a quoted rule"})
        (self.case / "caller").touch()

        work = self.run_review()

        self.assertEqual("> a quoted rule\n\n\nRun final-review.\n", (work / "instructions.md").read_text())

    def test_pinned_caller_run_reads_and_records_the_trigger_of_the_revision(self):
        blob = self.commit_trigger('---\napplyTo: "**"\n---\n\nRun final-review as committed first.\n')
        first = git(self.repo, "rev-parse", "HEAD").strip()
        self.commit_trigger('---\napplyTo: "**"\n---\n\nRun final-review as committed later.\n')
        write(self.repo / runner.DEFAULT_TRIGGER, '---\napplyTo: "**"\n---\n\nRun final-review as edited.\n')
        self.review_case({"README.md": "readme\n"})
        (self.case / "caller").touch()

        out = self.dry_run("--workspace", "review", "--rev", first)

        self.assertEqual(("\nRun final-review as committed first.\n", f"{blob} trigger"),
                         ((out / "trigger-body.md").read_text(), (out / "out/skill-tree").read_text().splitlines()[-1]))

    def test_working_copy_caller_run_reads_the_edited_trigger(self):
        self.commit_trigger('---\napplyTo: "**"\n---\n\nRun final-review as committed.\n')
        write(self.repo / runner.DEFAULT_TRIGGER, '---\r\napplyTo: "**"\r\n---\r\n\r\nRun final-review as edited.\r\n')
        self.review_case({"README.md": "readme\n"})
        (self.case / "caller").touch()

        out = self.dry_run("--workspace", "review")

        self.assertEqual("\nRun final-review as edited.\n", (out / "trigger-body.md").read_text())

    def test_caller_that_names_an_instructions_file_reads_that_file(self):
        other = "agent-packages/other/.apm/instructions/other.instructions.md"
        self.commit_trigger('---\napplyTo: "**"\n---\n\nRun final-review.\n')
        blob = self.commit_trigger('---\napplyTo: "**"\n---\n\nRun the other skill.\n', other)
        self.review_case({"README.md": "readme\n"})
        write(self.case / "caller", other + "\n")

        out = self.dry_run("--workspace", "review", "--rev", "HEAD")

        self.assertEqual(("\nRun the other skill.\n", f"{blob} trigger"),
                         ((out / "trigger-body.md").read_text(), (out / "out/skill-tree").read_text().splitlines()[-1]))

    def test_caller_trigger_absent_from_the_revision_is_refused(self):
        self.review_case({"README.md": "readme\n"})
        (self.case / "caller").touch()

        stderr = self.refused("--workspace", "review", "--rev", "HEAD")

        self.assertIn(f"{runner.DEFAULT_TRIGGER} in revision HEAD is absent", stderr)

    def test_instructions_body_drops_the_frontmatter_and_carriage_returns(self):
        for name, text in (("LF", b'---\napplyTo: "**"\n---\n\nRun final-review.\n\n'),
                           ("CRLF", b'---\r\napplyTo: "**"\r\n---\r\n\r\nRun final-review.\r\n')):
            with self.subTest(name):
                self.assertEqual(b"\nRun final-review.\n", runner.instructions_body(text, "the trigger"))

    def test_instructions_body_refuses_a_file_without_a_frontmatter_or_a_body(self):
        for name, text, message in (
            ("never opened", b"Run final-review.\n---\nnotes\n---\nmore\n",
             "the trigger has no frontmatter opened and closed by a line ---"),
            ("never closed", b'---\napplyTo: "**"\nRun final-review.\n',
             "the trigger has no frontmatter opened and closed by a line ---"),
            ("white space after it", b'---\napplyTo: "**"\n---\n\n  \n', "the trigger has nothing after its frontmatter"),
        ):
            with self.subTest(name):
                with self.assertRaises(skill_tree.Refusal) as raised:
                    runner.instructions_body(text, "the trigger")
                self.assertEqual(message, str(raised.exception))

    def test_audit_does_not_flag_a_read_of_the_handover(self):
        with TemporaryDirectory() as scratch:
            work = Path(scratch).resolve()
            handover = work / "handover"
            path = str(handover / "description.md")
            self.assertEqual(
                (False, True),
                (review_runner.needs_review("Read", {"file_path": path}, work / "session", work / "skills", handover),
                 review_runner.needs_review("Read", {"file_path": path}, work / "session", work / "skills")),
                "a Read of the handover with the handover root, and without it",
            )

    def test_blank_gradle_tasks_are_refused_before_starting_claude(self):
        config = self.case / "gradle.json"
        for task in (" ", "\t"):
            with self.subTest(task=task):
                write(config, json.dumps({"task": task, "sources": "src/test/java", "reports": "build/reports"}))

                result = self.run_script("--workspace", "repository", "--gradle-tests", str(config),
                                         str(self.case), "opus", "result")

                self.assertNotEqual(0, result.returncode, result.stdout)
                self.assertIn(f"task in {config} must name a Gradle task", result.stderr)
                self.assertFalse(self.claude_ran.exists(), str(self.claude_ran))

    def test_invalid_gradle_selection_settings_are_refused_before_starting_claude(self):
        config = self.case / "gradle.json"
        for key, value in (("source_suffix", ".class"), ("always_run", ["org.example.*"])):
            with self.subTest(setting=key, value=value):
                settings = {"task": ":module:test", "sources": "src/test/java", "reports": "build/reports", key: value}
                write(config, json.dumps(settings))

                result = self.run_script("--workspace", "repository", "--gradle-tests", str(config),
                                         str(self.case), "opus", "result")

                self.assertNotEqual(0, result.returncode, result.stdout)
                self.assertIn(f"{key} in {config}", result.stderr)
                self.assertFalse(self.claude_ran.exists(), str(self.claude_ran))

    def test_calcite_gradle_config_runs_required_and_matching_changed_classes(self):
        target = self.tmp / "target"
        target.mkdir()
        git(target, "init", "-q")
        wrapper = target / "gradlew"
        write(wrapper, shell_script('printf "Gradle arguments: %s\\n" "$*"', "exit 1"))
        wrapper.chmod(0o755)
        git(target, "add", ".")
        git(target, "commit", "-qm", "base")
        git(target, "tag", "evaluation-fix")
        write(self.case / "base", git(target, "rev-parse", "HEAD"))
        write(self.case / "repo", target.as_uri() + "\n")
        write(self.case / "tag", "evaluation-fix\n")
        write(self.case / "production-paths", "")
        config = REPO_ROOT / "research/test-authoring/cases/gradle-calcite.json"
        for label, script, selected in (
            ("unchanged", "", "org.apache.calcite.test.SqlValidatorTest"),
            ("changed", "mkdir -p core/src/test/java/org/apache/calcite/test other; "
                        "touch core/src/test/java/org/apache/calcite/test/SqlValidatorTest.java "
                        "core/src/test/java/org/apache/calcite/test/ExtraTest.java "
                        "core/src/test/java/org/apache/calcite/test/Helper.java other/UnrelatedTest.java",
             "org.apache.calcite.test.ExtraTest --tests org.apache.calcite.test.SqlValidatorTest"),
        ):
            with self.subTest(changes=label):
                result = self.run_with_session(
                    SESSION, args=("--workspace", "repository", "--gradle-tests", str(config), "--run-name", label),
                    during=script,
                )

                self.assertEqual(0, result.returncode, result.stderr)
                report = (self.case / "opus-medium" / label / "result-build.txt").read_text()
                expected = f"  Gradle arguments: :core:test --rerun --quiet --tests {selected}\n"
                self.assertEqual(
                    "on the fix: no test results were available\n  Gradle exited with 1.\n" + expected
                    + "on the base: no test results were available\n  Gradle exited with 1.\n" + expected,
                    report,
                )

    def test_tagged_repository_runs_the_changed_gradle_test_on_the_fix_and_base(self):
        config = self.prepare_tagged_gradle_case(shell_script(
            'set -eu',
            'test "$*" = ":module:test --rerun --quiet --tests example.CheckCase"',
            'mkdir -p module/build/test-results/test',
            'report=module/build/test-results/test/TEST-example.CheckCase.xml',
            'if test "${GRADLE_STAND_IN_FAILURE:-}" = no-report; then',
            '  printf "Gradle diagnostics on %s\\n" "$(cat production.txt)"',
            '  exit 1',
            'fi',
            'if test "${GRADLE_STAND_IN_FAILURE:-}" = passing-report; then',
            "  printf '<testsuite><testcase name=\"checksFix\"/></testsuite>' > \"$report\"",
            '  printf "Gradle diagnostics on %s\\n" "$(cat production.txt)"',
            '  exit 1',
            'fi',
            'if test "$(cat production.txt)" = fix; then',
            "  printf '<testsuite><testcase name=\"checksFix\"/></testsuite>' > \"$report\"",
            'else',
            "  printf '<testsuite><testcase name=\"checksFix\"><failure/></testcase></testsuite>' > \"$report\"",
            '  exit 1',
            'fi',
        ))

        result = self.run_with_session(
            SESSION, args=("--workspace", "repository", "--gradle-tests", str(config)),
            during="mkdir -p module/src/test/java/example; "
                   "printf 'class CheckCase {}\n' > module/src/test/java/example/CheckCase.java",
        )

        self.assertEqual(0, result.returncode, result.stderr)
        dest = self.case / "opus-medium"
        self.assertEqual(
            "on the fix: 1 tests ran, 0 failed\non the base: 1 tests ran, 1 failed\n"
            "  Gradle exited with 1.\n  CheckCase.checksFix\n",
            (dest / "result-build.txt").read_text(),
        )
        self.assertIn("writer_ran_tests: no\n", (dest / "run.txt").read_text())

        for kind in ("passing-report", "no-report"):
            with self.subTest(kind=kind):
                result = self.run_with_session(
                    SESSION, args=("--workspace", "repository", "--gradle-tests", str(config), "--run-name", kind),
                    during="mkdir -p module/src/test/java/example; "
                           "printf 'class CheckCase {}\n' > module/src/test/java/example/CheckCase.java",
                    environ={"GRADLE_STAND_IN_FAILURE": kind},
                )

                self.assertEqual(0, result.returncode, result.stderr)
                report = (dest / kind / "result-build.txt").read_text()
                for label in ("fix", "base"):
                    self.assertIn(f"Gradle diagnostics on {label}", report)
                self.assertEqual([], list(self.tmp.glob("run_skill_case-*")))

    def test_gradle_comparison_publishes_both_outcomes_when_reports_are_unreadable(self):
        config = self.prepare_tagged_gradle_case(shell_script(
            'set -eu',
            'side=$(cat production.txt)',
            'reports=module/build/test-results/test',
            'report=$reports/TEST-example.CheckCase.xml',
            'if test "$side" = "$BROKEN_SIDE"; then',
            '  if test "$BROKEN_REPORT" = report-root-file; then',
            '    mkdir -p "${reports%/*}"',
            '    printf "Incomplete report" > "$reports"',
            '  else',
            '    if test "$BROKEN_REPORT" = report-root-link; then',
            '      mkdir -p "${reports%/*}/linked-reports"',
            '      ln -s linked-reports "$reports"',
            '    else',
            '      mkdir -p "$reports"',
            '    fi',
            '    printf "<testsuite>" > "$report"',
            '  fi',
            '  printf "Gradle diagnostics on %s\\n" "$side"',
            '  exit 7',
            'fi',
            'if test "$BROKEN_REPORT" = report-root-link && test "$side" = base; then',
            '  test -f "${reports%/*}/linked-reports/TEST-example.CheckCase.xml"',
            '  test ! -L "$reports"',
            'fi',
            'mkdir -p "$reports"',
            "printf '<testsuite><testcase name=\"checksCase\"/></testsuite>' > \"$report\"",
        ))

        for problem in ("truncated-xml", "report-root-file", "report-root-link"):
            for side, other_side in (("fix", "base"), ("base", "fix")):
                with self.subTest(problem=problem, unreadable_report_on=side):
                    run_name = f"{problem}-{side}"
                    result = self.run_with_session(
                        SESSION,
                        args=("--workspace", "repository", "--gradle-tests", str(config), "--run-name", run_name),
                        during="mkdir -p module/src/test/java/example; "
                               "touch module/src/test/java/example/CheckCase.java",
                        environ={"BROKEN_SIDE": side, "BROKEN_REPORT": problem},
                    )

                    self.assertEqual(0, result.returncode, result.stderr)
                    report = (self.case / "opus-medium" / run_name / "result-build.txt").read_text()
                    self.assertIn(f"on the {other_side}: 1 tests ran, 0 failed\n", report)
                    self.assertIn(f"on the {side}: no test results were available\n  Gradle exited with 7.\n", report)
                    self.assertIn(
                        "Cannot read Gradle test report module/build/test-results/test/TEST-example.CheckCase.xml",
                        report,
                    )
                    self.assertIn(f"Gradle diagnostics on {side}\n", report)

    def test_gradle_comparison_publishes_the_fix_when_base_cleanup_is_refused(self):
        config = self.prepare_tagged_gradle_case(shell_script(
            'set -eu',
            'test "$(cat production.txt)" = fix',
            'mkdir -p module/build/linked/test',
            'ln -s linked module/build/test-results',
            'printf "<testsuite>" > module/build/linked/test/TEST-example.CheckCase.xml',
            'printf "Gradle diagnostics on the fix\\n"',
            'exit 7',
        ))

        result = self.run_with_session(
            SESSION, args=("--workspace", "repository", "--gradle-tests", str(config), "--keep-workspace"),
            during="mkdir -p module/src/test/java/example; touch module/src/test/java/example/CheckCase.java",
        )

        self.assertEqual(0, result.returncode, result.stderr)
        report = (self.case / "opus-medium/result-build.txt").read_text()
        self.assertIn("on the fix: no test results were available\n  Gradle exited with 7.\n", report)
        self.assertIn("Gradle diagnostics on the fix\n", report)
        self.assertIn("on the base: Gradle skipped because clearing test reports failed.\n", report)
        self.assertIn("must be a directory without symlinks before clearing test reports", report)
        work = Path(result.stdout.splitlines()[-1])
        self.assertEqual("<testsuite>",
                         (work / "session/module/build/linked/test/TEST-example.CheckCase.xml").read_text())
        self.assertFalse((work / "build-base.log").exists(), str(work / "build-base.log"))

    def test_gradle_base_build_excludes_reports_left_on_the_fix(self):
        config = self.prepare_tagged_gradle_case(shell_script(
            'if test "$(cat production.txt)" = base; then exit 0; fi',
            'mkdir -p module/build/test-results/test',
            "printf '<testsuite><testcase name=\"checksCase\"/></testsuite>' "
            "> module/build/test-results/test/TEST-example.CheckCase.xml",
        ))

        result = self.run_with_session(
            SESSION, args=("--workspace", "repository", "--gradle-tests", str(config)),
            during="mkdir -p module/src/test/java/example; touch module/src/test/java/example/CheckCase.java",
        )

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(
            "on the fix: 1 tests ran, 0 failed\n"
            "on the base: no test results were available\n  Gradle exited with 0.\n",
            (self.case / "opus-medium/result-build.txt").read_text(),
        )

    def prepare_tagged_gradle_case(self, wrapper_script: str) -> Path:
        target = self.tmp / "target"
        target.mkdir()
        git(target, "init", "-q")
        wrapper = target / "gradlew"
        write(wrapper, wrapper_script)
        wrapper.chmod(0o755)
        write(target / "production.txt", "base\n")
        git(target, "add", ".")
        git(target, "commit", "-qm", "base")
        write(self.case / "base", git(target, "rev-parse", "HEAD"))
        write(target / "production.txt", "fix\n")
        git(target, "commit", "-qam", "fix")
        git(target, "tag", "evaluation-fix")
        write(self.case / "repo", target.as_uri() + "\n")
        write(self.case / "tag", "evaluation-fix\n")
        write(self.case / "production-paths", "production.txt\n")
        config = self.case / "gradle.json"
        write(config, json.dumps({"task": ":module:test", "sources": "module/src/test/java",
                                  "reports": "module/build/test-results/test"}))
        return config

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
            if skill.path == STYLE:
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

    def test_local_copy_preserves_disk_bytes_under_git_text_conversion(self):
        write(self.repo / ".gitattributes", "*.md text=auto eol=lf\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "eol")
        (self.repo / SKILL / "SKILL.md").write_bytes(b"demo skill\r\n")

        out = self.dry_run()

        self.assertEqual(b"demo skill\r\n", (out / "skills/demo/SKILL.md").read_bytes())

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
        self.assertEqual(original, (out / "out/skill-tree").read_text())

    def test_a_run_from_the_working_copy_leaves_the_repository_index_as_it_was(self):
        write(self.repo / "README.md", "staged\n")
        write(self.repo / SKILL / "SKILL.md", "staged edit\n")
        git(self.repo, "add", "README.md", f"{SKILL}/SKILL.md")
        write(self.repo / SKILL / "SKILL.md", "unstaged edit\n")
        write(self.repo / SKILL / "references/untracked.md", "new\n")
        index = self.repo / ".git/index"
        before = index.read_bytes()

        out = self.dry_run()

        self.assertEqual("unstaged edit\n", (out / "skills/demo/SKILL.md").read_text())
        self.assertEqual(before, index.read_bytes(), "the runner changed the caller's index")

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

        out = self.dry_run("--companion", globbed)

        self.assertEqual("edited\n", (out / "skills/s[ab]/SKILL.md").read_text())
        self.assertFalse((out / "skills/sa").exists())

    def test_a_references_directory_that_links_outside_the_staged_skills_is_refused(self):
        outside = self.tmp / "outside"
        write(outside / "private.md", "private\n")
        references = self.repo / SKILL / "references"
        os.rename(references, self.tmp / "moved-references")
        references.symlink_to(outside)

        stderr = self.refused()

        self.assertIn(f"{SKILL}/references (--skill) resolves to {os.path.realpath(outside)}, outside the copied skills",
                      stderr)

    def test_a_reference_that_links_outside_the_staged_skills_is_refused(self):
        outside = self.tmp / "outside"
        write(outside / "private.md", "private\n")
        (self.repo / SKILL / "references/linked.md").symlink_to(outside / "private.md")

        stderr = self.refused()

        self.assertIn(f"{SKILL}/references/linked.md (--skill) resolves to {os.path.realpath(outside / 'private.md')}",
                      stderr)

    def test_a_reference_link_inside_the_staged_skill_is_listed(self):
        (self.repo / SKILL / "references/again.md").symlink_to("a.md")

        out = self.dry_run()

        self.assertIn(f"- {out}/skills/demo/references/again.md\n", (out / "prompt.txt").read_text())

    def test_baseline_reads_the_companions_alone_and_writes_under_baseline(self):
        out = self.dry_run("--baseline")

        self.assertEqual(["style/SKILL.md", "style/references/style-notes.md"], self.staged(out))
        self.assertNotIn(f"{out}/skills/demo/SKILL.md", (out / "prompt.txt").read_text())
        self.assertEqual([], os.listdir(out / "out"), "a baseline records no skill-tree")
        self.assertEqual(f"{self.case}/opus-medium/local/baseline\n", (out / "dest").read_text())

    def test_a_skills_file_replaces_the_skill_under_test_and_keeps_its_tree(self):
        write(self.case / "skills", f"./{OTHER}\n\n")

        out = self.dry_run("--rev", "HEAD")

        self.assertEqual(["other/SKILL.md", "style/SKILL.md", "style/references/style-notes.md"], self.staged(out))
        self.assertEqual(
            git(self.repo, "rev-parse", f"HEAD:{SKILL}"),
            (out / "out/skill-tree").read_text(),
            "skill-tree names the skill under test, not the skills the case reads",
        )
        self.assertEqual(f"{self.case}/opus-medium\n", (out / "dest").read_text())

    def test_baseline_of_a_skills_case_answers_prompt_baseline_with_the_same_skills(self):
        write(self.case / "skills", f"{OTHER}\n")
        write(self.case / "prompt-baseline.md", "Write the text without the skill's input.\n")

        out = self.dry_run("--baseline")

        prompt = (out / "prompt.txt").read_text()
        self.assertIn(f"- {out}/skills/other/SKILL.md\n", prompt)
        self.assertTrue(prompt.endswith("\nWrite the text without the skill's input.\n"), prompt)
        self.assertEqual([], os.listdir(out / "out"), "a baseline records no skill-tree")
        self.assertEqual(f"{self.case}/opus-medium/local/baseline\n", (out / "dest").read_text())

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

    def allowance(self, *args, scope="task:eval"):
        node = shutil.which("node", path=_ORIGINAL_PATH)
        self.assertIsNotNone(node)
        bin_dir = self.tmp / "bin"
        bin_dir.mkdir(exist_ok=True)
        if not (bin_dir / "node").exists():
            (bin_dir / "node").symlink_to(node)
        if scope.startswith("task:"):
            os.environ["ALLOWANCE_SESSION"] = scope
        result = subprocess.run([node, str(runner.ALLOWANCE), *args, "--offline", "--json", "--session", scope],
                                capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr + result.stdout)
        return json.loads(result.stdout)

    def test_a_run_after_the_budget_stopped_is_not_reserved(self):
        self.assertFalse((self.tmp / "allowance/tasks.sqlite").exists())
        before = self.run_with_session(SESSION)
        self.assertEqual(0, before.returncode, before.stderr)
        self.allowance("start", "--usd", "1")
        self.allowance("stop")
        os.environ.pop("ALLOWANCE_SESSION")
        os.environ["T3CODE_THREAD_ID"] = "unrelated"

        after = self.run_with_session(SESSION)

        self.assertEqual(0, after.returncode, after.stderr)
        self.assertEqual(before.stderr, after.stderr)
        self.assertEqual("drafted text\n", (self.case / "opus-medium/result.md").read_text())
        history = self.allowance("history")
        self.assertEqual(1, len(history))
        self.assertEqual(0, history[0]["limits"]["usd"]["spent"])
        self.assertEqual([], history[0]["pending"])

    def test_a_run_in_a_thread_unrelated_to_a_t3_budget_is_not_reserved(self):
        self.t3_budget_for_owner(self.tmp / "home")
        os.environ["T3CODE_THREAD_ID"] = "stranger"
        os.environ.pop("ALLOWANCE_SESSION", None)

        result = self.run_with_session(SESSION)

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("drafted text\n", (self.case / "opus-medium/result.md").read_text())
        report = self.allowance("status", scope="t3:owner")
        self.assertEqual([], report["pending"])
        self.assertEqual(0, report["known_usd"])

    def test_a_child_thread_is_covered_by_the_budget_of_its_ancestor(self):
        self.t3_budget_for_owner(self.tmp / "home")
        with contextlib.closing(sqlite3.connect(self.tmp / "home/.t3/userdata/statev2.sqlite")) as db:
            db.execute("INSERT INTO orchestration_v2_projection_subagents VALUES ('owner', 'child')")
            db.commit()
        os.environ["T3CODE_THREAD_ID"] = "child"
        os.environ.pop("ALLOWANCE_SESSION", None)

        result = self.run_with_session(SESSION)

        self.assertIn("--allowance-usd", result.stderr, "a child under a budget with no estimate is refused, not run")
        self.assertFalse((self.tmp / "captured/argv").exists(), f"unexpected launch wrote {self.tmp}/captured/argv")

    def test_a_ledger_without_a_session_variable_is_ignored(self):
        self.allowance("start", "--usd", "1")
        os.environ.pop("ALLOWANCE_SESSION")

        result = self.run_with_session(SESSION)

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual([], self.allowance("status")["pending"])

    def test_an_explicit_session_without_a_ledger_is_refused(self):
        os.environ["ALLOWANCE_SESSION"] = "task:eval"

        result = self.run_with_session(SESSION)

        self.assertIn("no active allowance budget for task:eval", result.stderr)
        self.assertFalse((self.tmp / "captured/argv").exists(), f"unexpected launch wrote {self.tmp}/captured/argv")

    def test_a_ledger_without_its_table_is_no_budget(self):
        (self.tmp / "allowance").mkdir()
        sqlite3.connect(self.tmp / "allowance/tasks.sqlite").close()
        os.environ["CLAUDE_CODE_SESSION_ID"] = "native"

        result = self.run_with_session(SESSION)

        self.assertEqual(0, result.returncode, result.stderr)

    def test_an_explicit_session_and_a_ledger_without_its_table_are_refused(self):
        (self.tmp / "allowance").mkdir()
        sqlite3.connect(self.tmp / "allowance/tasks.sqlite").close()
        os.environ["ALLOWANCE_SESSION"] = "task:eval"

        result = self.run_with_session(SESSION)

        self.assertIn("cannot check allowance budgets in", result.stderr)
        self.assertFalse((self.tmp / "captured/argv").exists(), f"unexpected launch wrote {self.tmp}/captured/argv")

    @unittest.skipIf(os.geteuid() == 0, "root reads a directory whatever its mode")
    def test_a_ledger_in_a_directory_that_cannot_be_read_refuses_the_launch(self):
        folder = self.tmp / "allowance"
        self.allowance("start", "--usd", "1")
        os.environ.pop("ALLOWANCE_SESSION")
        folder.chmod(0)
        self.addCleanup(folder.chmod, 0o700)

        result = self.run_with_session(SESSION)

        self.assertIn("cannot check allowance budgets in", result.stderr)
        self.assertFalse((self.tmp / "captured/argv").exists(), f"unexpected launch wrote {self.tmp}/captured/argv")

    def test_a_native_session_beside_a_t3_budget_runs_without_the_t3_database(self):
        home = self.tmp / "home"
        self.t3_budget_for_owner(home)
        (home / ".t3/userdata/statev2.sqlite").unlink()
        os.environ["CLAUDE_CODE_SESSION_ID"] = "native"
        os.environ.pop("ALLOWANCE_SESSION", None)

        result = self.run_with_session(SESSION)

        self.assertEqual(0, result.returncode, result.stderr)

    def test_a_run_in_a_child_thread_is_charged_to_the_budget_of_its_ancestor(self):
        home = self.tmp / "home"
        self.t3_budget_for_owner(home)
        with contextlib.closing(sqlite3.connect(home / ".t3/userdata/statev2.sqlite")) as db:
            db.execute("INSERT INTO orchestration_v2_projection_subagents VALUES ('owner', 'child')")
            db.execute("INSERT INTO orchestration_v2_projection_provider_threads VALUES "
                       "('child', 'claudeAgent', '{\"nativeThreadRef\": {\"nativeId\": \"child-native\"}}')")
            db.commit()
        write(self.tmp / "config/projects/demo/child-native.jsonl", "")
        os.environ["T3CODE_THREAD_ID"] = "child"
        os.environ.pop("ALLOWANCE_SESSION", None)

        result = self.run_with_session(SESSION, args=("--allowance-usd", "0.5"))

        self.assertEqual(0, result.returncode, result.stderr)
        report = self.allowance("status", scope="t3:owner")
        self.assertEqual((0.123456, []), (report["known_usd"], report["pending"]))

    def test_an_unreadable_t3_database_refuses_a_launch_while_another_thread_has_a_budget(self):
        home = self.tmp / "home"
        self.t3_budget_for_owner(home)
        (home / ".t3/userdata/statev2.sqlite").write_text("not a database")
        os.environ["T3CODE_THREAD_ID"] = "stranger"
        os.environ.pop("ALLOWANCE_SESSION", None)

        result = self.run_with_session(SESSION)

        self.assertNotEqual(0, result.returncode)
        self.assertIn("cannot tell whether a budget of another T3 thread covers t3:stranger", result.stderr)
        self.assertFalse((self.tmp / "captured/argv").exists(), f"unexpected launch wrote {self.tmp}/captured/argv")

    def t3_budget_for_owner(self, home: Path) -> None:
        """Start a budget for the T3 thread `owner`, whose only provider thread is a Claude session with no usage."""
        database = home / ".t3/userdata/statev2.sqlite"
        database.parent.mkdir(parents=True, exist_ok=True)
        with contextlib.closing(sqlite3.connect(database)) as db:
            db.execute("CREATE TABLE orchestration_v2_projection_subagents (thread_id TEXT, child_thread_id TEXT)")
            db.execute("CREATE TABLE orchestration_v2_projection_provider_threads "
                       "(thread_id TEXT, driver TEXT, payload_json TEXT)")
            db.execute("INSERT INTO orchestration_v2_projection_provider_threads VALUES "
                       "('owner', 'claudeAgent', '{\"nativeThreadRef\": {\"nativeId\": \"owner-native\"}}')")
            db.commit()
        write(self.tmp / "config/projects/demo/owner-native.jsonl", "")
        os.environ.update(HOME=str(home), CLAUDE_CONFIG_DIR=str(self.tmp / "config"))
        self.allowance("start", "--usd", "1", scope="t3:owner")

    def test_the_runner_finds_the_current_session_in_the_order_the_cli_does(self):
        usage = runner.ALLOWANCE.with_name("usage.mjs").read_text(encoding="utf-8")
        current = usage[usage.index("export function current"):usage.index("export function budgetOwner")]

        self.assertEqual(re.findall(r"\['([A-Z0-9_]+)', '(\w+)'\]", current), list(runner.SESSION_VARIABLES))

    def test_a_codex_fixtures_run_settles_at_the_main_session_cost_as_a_lower_bound(self):
        write(self.case / "files/input.txt", "before\n")
        self.assert_codex_settles_as_a_lower_bound(answer=None, args=("--effort", "high", "--workspace", "fixtures"))

    def test_a_codex_review_run_settles_at_the_main_session_cost_as_a_lower_bound(self):
        self.review_case({"README.md": "readme\n"})
        self.assert_codex_settles_as_a_lower_bound(args=("--workspace", "review"))

    def assert_codex_settles_as_a_lower_bound(self, **run) -> None:
        self.allowance("start", "--usd", "1", "--default-estimate", "gpt-6.2-sol=1")

        result = self.run_with_codex(**run)

        self.assertEqual(0, result.returncode, result.stderr)
        report = self.allowance("status")
        self.assertEqual([], report["pending"])
        self.assertTrue(report["models"][0].get("lower_bound"), "usage of the run's subagents is not recorded")

    def test_a_claude_review_that_audits_tools_settles_at_the_cost_of_its_result_event(self):
        self.review_case({"README.md": "readme\n"})
        self.allowance("start", "--usd", "1", "--default-estimate", "opus=1")
        usage = {"actual-model": {"costUSD": 0.123456, "inputTokens": 10, "outputTokens": 7,
                                  "cacheReadInputTokens": 100, "cacheCreationInputTokens": 5}}
        events = "\n".join(['{"type": "system", "subtype": "init"}',
                            json.dumps(dict(json.loads(SESSION), type="result", modelUsage=usage))])

        result = self.run_with_session(events, args=("--workspace", "review", "--audit-tools"))

        self.assertEqual(0, result.returncode, result.stderr)
        report = self.allowance("status")
        self.assertEqual((0.123456, []), (report["known_usd"], report["pending"]))

    def test_a_ledger_that_is_not_a_database_refuses_the_launch(self):
        write(self.tmp / "allowance/tasks.sqlite", "not a database " * 100)
        os.environ["CLAUDE_CODE_SESSION_ID"] = "native"

        result = self.run_with_session(SESSION)

        self.assertIn("cannot check allowance budgets in", result.stderr)
        self.assertFalse((self.tmp / "captured/argv").exists(), f"unexpected launch wrote {self.tmp}/captured/argv")

    def test_a_reservation_that_is_not_json_refuses_the_launch(self):
        self.assert_reservation_refused("no reservation", "cannot reserve allowance:")

    def test_an_explicit_session_whose_budget_ends_before_the_reservation_is_refused(self):
        self.assert_reservation_refused("null", "no active allowance budget for task:eval")

    def assert_reservation_refused(self, printed: str, message: str) -> None:
        """Run a case under an active budget with a `node` that prints printed in place of the reservation."""
        self.allowance("start", "--usd", "1", "--default-estimate", "opus=1")
        node = self.tmp / "bin/node"
        node.unlink()
        write(node, shell_script(f"echo {shlex.quote(printed)}"))
        node.chmod(0o755)

        result = self.run_with_session(SESSION)

        self.assertIn(message, result.stderr)
        self.assertFalse((self.tmp / "captured/argv").exists(), f"unexpected launch wrote {self.tmp}/captured/argv")

    def test_four_parallel_cases_share_two_reservations_without_a_wrapper(self):
        self.allowance("start", "--claude", "1%", "--claude-weekly-usd", "200", "--default-estimate", "opus=1")
        cli = self.tmp / "bin/claude"
        release = self.tmp / "release"
        write(cli, shell_script(f"touch {shlex.quote(str(self.tmp))}/started-$$",
                                f"while [ ! -f {shlex.quote(str(release))} ]; do sleep 0.05; done",
                                "cat <<'EOF'", SESSION.replace("0.123456", "1"), "EOF"))
        cli.chmod(0o755)
        env = dict(os.environ, PATH=stand_in_path(cli.parent), TMPDIR=str(self.tmp))
        with contextlib.ExitStack() as stack:
            try:
                jobs = [stack.enter_context(subprocess.Popen(
                    [sys.executable, str(SCRIPT), "--skill", SKILL, "--companion", STYLE, "--rev", "HEAD",
                     str(self.case), "opus", f"result-{i}"], cwd=self.repo, env=env, text=True,
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE)) for i in range(4)]
                deadline = time.monotonic() + 30
                while time.monotonic() < deadline:
                    finished = [job for job in jobs if job.poll() is not None]
                    launches = list(self.tmp.glob("started-*"))
                    if len(finished) + len(launches) >= 4:
                        break
                    time.sleep(0.05)
                self.assertEqual(2, len(launches), launches)
                self.assertEqual(2, len(finished), [job.poll() for job in jobs])
                self.assertEqual([1, 1], [job.returncode for job in finished])
                self.assertEqual(2, len(self.allowance("status")["pending"]))
            finally:
                release.touch()
            errors = [job.communicate(timeout=30)[1] for job in jobs]
        self.assertEqual([0, 0, 1, 1], sorted(job.returncode for job in jobs), errors)
        self.assertEqual(2, sum("does not fit the budget" in message for message in errors), errors)
        report = self.allowance("status")
        self.assertEqual([], report["pending"])
        self.assertEqual(1, report["limits"]["claude"]["spent"])

    def test_native_session_finds_the_budget_without_a_task_variable(self):
        home = self.tmp / "config"
        write(home / "projects/demo/native.jsonl", "")
        os.environ.pop("T3CODE_THREAD_ID", None)
        os.environ.pop("ALLOWANCE_SESSION", None)
        os.environ.update(CLAUDE_CODE_SESSION_ID="native", CLAUDE_CONFIG_DIR=str(home))
        self.allowance("start", "--usd", "1", "--default-estimate", "opus=1", scope="claude:native")
        result = self.run_with_session(SESSION)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(0.123456, self.allowance("status", scope="claude:native")["known_usd"])

    def test_codex_settles_against_the_callers_budget_after_running_in_an_isolated_home(self):
        self.allowance("start", "--usd", "1", "--default-estimate", "gpt-6.2-sol=1")
        result = self.run_with_codex()
        self.assertEqual(0, result.returncode, result.stderr)
        report = self.allowance("status")
        self.assertEqual([], report["pending"])
        self.assertAlmostEqual(0.00098, report["known_usd"])

    def test_direct_runner_reserves_the_case_history_and_charges_a_failed_session(self):
        self.allowance("start", "--usd", "1")
        write(self.case / "opus/old.run.txt", "model: opus\ncost_usd: 0.8\n")
        result = self.run_with_session(SESSION, status=7)
        self.assertIn("claude exited with 7", result.stderr)
        report = self.allowance("status")
        self.assertEqual([], report["pending"])
        self.assertEqual(0.123456, report["known_usd"])

    def test_direct_runner_refuses_unpriced_or_unaffordable_work_before_launch(self):
        self.allowance("start", "--usd", "1")
        self.assertIn("--allowance-usd", self.run_with_session(SESSION).stderr)
        result = self.run_with_session(SESSION, args=("--allowance-usd", "1.01"))
        self.assertIn("does not fit the budget", result.stderr)
        self.assertNotIn("--allowance-usd", result.stderr, "a lower estimate is no way past an exhausted budget")
        self.assertFalse((self.tmp / "captured/argv").exists(), f"unexpected launch wrote {self.tmp}/captured/argv")
        self.assertEqual([], self.allowance("status")["pending"])

    def test_direct_runner_returns_the_unused_estimate_without_exposing_the_budget(self):
        self.allowance("start", "--usd", "1", "--default-estimate", "opus=1")
        result = self.run_with_session(SESSION, during='test -z "$ALLOWANCE_HOME$ALLOWANCE_SESSION" || exit 42')
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(0.876544, self.allowance("status")["remaining_usd"])

    def run_interrupted_during(self, command: str, written: bool) -> subprocess.CompletedProcess:
        """Run the script and send it SIGTERM while it waits for allowance to run command.

        The signal arrives after command has written the ledger, or before it does where written is False.
        """
        self.allowance("start", "--usd", "1", "--default-estimate", "opus=1")
        bin_dir = self.tmp / "bin"
        node = os.readlink(bin_dir / "node")
        (bin_dir / "node").unlink()
        reached, release = self.tmp / "reached", self.tmp / "release"
        output = shlex.quote(str(self.tmp / "node-output"))
        wait = (f"if [ \"$2\" = {command} ]; then touch {shlex.quote(str(reached))};"
                f" while [ ! -f {shlex.quote(str(release))} ]; do sleep 0.05; done; fi")
        write(bin_dir / "node", shell_script(
            "" if written else wait, f"{shlex.quote(node)} \"$@\" > {output}", "status=$?",
            wait if written else "", f"cat {output}", "exit $status"))
        write(bin_dir / "claude", shell_script("cat <<'EOF'", SESSION, "EOF"))
        for name in ("node", "claude"):
            (bin_dir / name).chmod(0o755)
        env = dict(os.environ, PATH=stand_in_path(bin_dir), TMPDIR=str(self.tmp))
        with subprocess.Popen([sys.executable, str(SCRIPT), "--skill", SKILL, "--companion", STYLE, "--rev", "HEAD",
                               str(self.case), "opus", "result"], cwd=self.repo, env=env, text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE) as process:
            try:
                until = time.monotonic() + 30
                while not reached.exists() and process.poll() is None and time.monotonic() < until:
                    time.sleep(0.05)
                self.assertTrue(reached.exists(), f"allowance {command} did not run; exit {process.poll()}")
                process.send_signal(signal.SIGTERM)
                time.sleep(0.2)  # an unprotected runner ends here, before allowance returns
            finally:
                release.touch()
            stdout, stderr = process.communicate(timeout=30)
        return subprocess.CompletedProcess(process.args, process.returncode, stdout, stderr)

    def test_a_signal_during_the_reservation_releases_it_and_starts_no_session(self):
        result = self.run_interrupted_during("reserve", written=True)

        self.assertEqual(-signal.SIGTERM, result.returncode, result.stderr)
        report = self.allowance("status")
        self.assertEqual((0, []), (report["known_usd"], report["pending"]))
        self.assertEqual([], [p.name for p in self.tmp.glob("run_skill_case-*")], "the work directory of no session")

    def test_a_signal_during_the_settlement_keeps_the_recorded_cost(self):
        result = self.run_interrupted_during("settle", written=False)

        self.assertEqual(-signal.SIGTERM, result.returncode, result.stderr)
        self.assertNotIn("could not record the cost", result.stderr)
        report = self.allowance("status")
        self.assertEqual((0.123456, []), (report["known_usd"], report["pending"]))

    def test_the_result_event_of_a_streamed_session_settles_its_cost_whatever_follows_it(self):
        write(self.case / "files/input.txt", "before\n")
        events = "\n".join(['{"type": "system", "subtype": "init"}', SESSION.replace("{", '{"type": "result", ', 1),
                            '{"type": "system", "subtype": "hook_response"}'])
        self.allowance("start", "--usd", "2", "--default-estimate", "opus=1")

        self.run_with_session(events, args=("--workspace", "fixtures"))

        report = self.allowance("status")
        self.assertEqual((0.123456, 122, []),
                         (report["known_usd"], report["models"][0]["tokens"], report["pending"]))

    def test_the_list_prices_of_codex_models_match_the_allowance_table(self):
        table = json.loads(runner.ALLOWANCE.with_name("prices.json").read_text(encoding="utf-8"))
        ours = {model: list(price) for model, price in runner.CODEX_PRICE_PER_MTOK.items()}
        fields = ("input", "cache_read", "output")
        self.assertEqual({model: [table[model][field] for field in fields] for model in ours}, ours)

    def test_missing_executable_releases_the_reservation(self):
        self.allowance("start", "--usd", "1", "--default-estimate", "opus=1")
        env = dict(os.environ, PATH=stand_in_path(self.tmp / "bin"))
        result = self.run_script(str(self.case), "opus", "result", env=env)
        self.assertIn("cannot start claude", result.stderr)
        report = self.allowance("status")
        self.assertEqual([], report["pending"])
        self.assertEqual(1, report["remaining_usd"])

    def test_unknown_usage_after_a_failed_launch_keeps_the_reservation(self):
        self.allowance("start", "--usd", "1")
        result = self.run_with_session("no receipt", args=("--allowance-usd", "0.7"), status=7)
        self.assertIn("claude exited with 7", result.stderr)
        self.assertIn("could not record the cost of allowance attempt", result.stderr)
        self.assertIn("allowance.mjs settle --session task:eval --attempt", result.stderr)
        self.assertEqual(0.7, self.allowance("status")["pending"][0]["usd"])

    def test_explicit_missing_budget_refuses_launch_even_with_an_unrelated_active_task(self):
        self.allowance("start", "--usd", "1")
        result = self.run_with_session(SESSION, environ={"ALLOWANCE_SESSION": "task:missing"})
        self.assertIn("no active allowance budget for task:missing", result.stderr)
        self.assertFalse((self.tmp / "captured/argv").exists(), f"unexpected launch wrote {self.tmp}/captured/argv")

    def wrapped(self, model: str = "opus") -> tuple[Path, dict[str, str]]:
        """Reserve $0.50 for model in a new $1 budget, and return the receipt path and the variables of `allowance run`."""
        self.allowance("start", "--usd", "1")
        reserved = self.allowance("reserve", "--model", model, "--case-dir", str(self.case), "--estimate", f"{model}=0.5")
        receipt = self.tmp / "receipt.json"
        return receipt, {"ALLOWANCE_RECEIPT": str(receipt), "ALLOWANCE_ATTEMPT": reserved["attempt"]}

    def test_argument_error_confirms_no_launch_to_a_wrapper(self):
        receipt, variables = self.wrapped()
        env = dict(os.environ, **variables)
        result = self.run_script("--invalid-option", str(self.case), "opus", "result", env=env)
        self.assertEqual(2, result.returncode, result.stderr)
        self.assertEqual({"not_started": True}, json.loads(receipt.read_text()))

    def test_dry_run_needs_no_estimate_and_confirms_no_launch_to_a_wrapper(self):
        receipt, variables = self.wrapped()
        os.environ.update(variables)
        self.dry_run(out=self.tmp / "wrapped")
        self.assertEqual({"not_started": True}, json.loads(receipt.read_text()))
        self.assertEqual([variables["ALLOWANCE_ATTEMPT"]], [run["id"] for run in self.allowance("status")["pending"]])

    def test_allowance_receipt_keeps_unrounded_cost_and_stays_out_of_the_evaluated_session(self):
        receipt, variables = self.wrapped()
        result = self.run_with_session(
            SESSION, environ=variables, during='if [ -n "$ALLOWANCE_RECEIPT$ALLOWANCE_ATTEMPT" ]; then exit 42; fi')

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual({"provider": "claude", "model": "opus", "usd": 0.123456, "tokens": 122},
                         json.loads(receipt.read_text()))
        pending = self.allowance("status")["pending"]
        self.assertEqual([variables["ALLOWANCE_ATTEMPT"]], [run["id"] for run in pending])

    def test_allowance_rejects_a_different_model_before_starting_claude(self):
        _, variables = self.wrapped("sonnet")
        result = self.run_with_session(SESSION, environ=variables)

        self.assertNotEqual(0, result.returncode)
        self.assertIn("allowance reserved sonnet but the case requests opus", result.stderr)
        self.assertFalse((self.tmp / "captured/argv").exists())

    def test_receipt_failure_preserves_the_published_answer(self):
        _, variables = self.wrapped()
        directory = self.tmp / "receipts"
        directory.mkdir()
        variables["ALLOWANCE_RECEIPT"] = str(directory / "receipt.json")
        result = self.run_with_session(SESSION, environ=variables, during=f"/bin/rm -r '{directory}'")

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("could not record allowance usage", result.stderr)
        self.assertEqual("drafted text\n", (self.case / "opus-medium/result.md").read_text())

    def test_variables_that_no_pending_reservation_backs_do_not_replace_one(self):
        receipt, variables = self.wrapped()
        self.allowance("settle", "--attempt", variables["ALLOWANCE_ATTEMPT"], "--actual", "opus=0.5")
        for left_over, reason in (
                ({"ALLOWANCE_RECEIPT": str(receipt)}, "ALLOWANCE_ATTEMPT names no attempt"),
                (variables, f"attempt {variables['ALLOWANCE_ATTEMPT']} is not pending")):
            with self.subTest(reason):
                refused = self.run_with_session(SESSION, environ=left_over, args=("--allowance-usd", "0.6"))

                self.assertEqual(1, refused.returncode, refused.stderr)
                self.assertIn(f"ignoring ALLOWANCE_RECEIPT: {reason}", refused.stderr)
                self.assertIn("allowance refused opus", refused.stderr)
                self.assertFalse((self.tmp / "captured/argv").exists())
                self.assertFalse(receipt.exists())

    def test_a_run_with_left_over_variables_settles_its_own_reservation(self):
        receipt, variables = self.wrapped()
        self.allowance("settle", "--attempt", variables["ALLOWANCE_ATTEMPT"], "--actual", "opus=0.5")
        result = self.run_with_session(SESSION, environ=variables, args=("--allowance-usd", "0.4"))

        self.assertEqual(0, result.returncode, result.stderr)
        status = self.allowance("status")
        self.assertEqual([], status["pending"])
        self.assertAlmostEqual(0.623456, status["known_usd"])
        self.assertFalse(receipt.exists())

    def test_a_reservation_covers_one_launch(self):
        receipt, variables = self.wrapped()
        self.assertEqual(0, self.run_with_session(SESSION, environ=variables).returncode)
        shutil.rmtree(self.tmp / "captured")
        second = self.run_with_session(SESSION, environ=variables, args=("--allowance-usd", "0.6"))

        self.assertIn(f"another launch took attempt {variables['ALLOWANCE_ATTEMPT']}", second.stderr)
        self.assertIn("allowance refused opus", second.stderr)
        self.assertFalse((self.tmp / "captured/argv").exists())

    def test_a_launch_takes_its_reservation_before_the_session_starts(self):
        receipt, variables = self.wrapped()
        result = self.run_with_session(SESSION, environ=variables, during=f"test -e '{receipt}' || exit 42")
        self.assertEqual(0, result.returncode, result.stderr)

    def run_in_allowance_run(self, script: str, during: str = ""):
        """Run a shell script under `allowance run`, which reserves $0.50 for opus. "$@" in it is a runner command."""
        os.environ.pop("ALLOWANCE_SESSION")
        with mock.patch.object(self, "run_script", side_effect=lambda *args, env, effort: subprocess.run(
                ["node", str(runner.ALLOWANCE), "run", "--offline", "--session", "task:eval", "--estimate", "opus=0.5",
                 "--", "/bin/sh", "-c", script, "run_skill_case.py", sys.executable, str(SCRIPT), "--skill", SKILL,
                 "--companion", STYLE, "--effort", effort, *args],
                cwd=self.repo, capture_output=True, text=True, env=env)):
            return self.run_with_session(SESSION, during=during)

    def test_allowance_run_settles_a_run_of_the_runner_under_one_reservation(self):
        self.allowance("start", "--usd", "0.6")
        result = self.run_in_allowance_run('"$@"')

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertNotIn("ignoring ALLOWANCE_RECEIPT", result.stderr)
        status = self.allowance("status")
        self.assertEqual([], status["pending"])
        self.assertAlmostEqual(0.123456, status["known_usd"])

    def test_a_second_launch_in_one_allowance_run_does_not_start_when_its_estimate_does_not_fit(self):
        self.allowance("start", "--usd", "0.6", "--default-estimate", "opus=0.5")
        launches = self.tmp / "launches"
        result = self.run_in_allowance_run('"$@"; "$@"', during=f"echo launched >> {shlex.quote(str(launches))}")

        self.assertEqual("launched\n", launches.read_text())
        self.assertIn("allowance refused opus", result.stderr)

    def test_a_launch_after_a_dry_run_in_one_allowance_run_is_recorded(self):
        self.allowance("start", "--usd", "1", "--default-estimate", "opus=0.5")
        result = self.run_in_allowance_run(f'"$@" --dry-run {shlex.quote(str(self.tmp / "dry"))} && "$@"')

        self.assertEqual(0, result.returncode, result.stderr)
        status = self.allowance("status")
        self.assertEqual([], status["pending"])
        self.assertAlmostEqual(0.123456, status["known_usd"])

    def test_a_pending_reservation_of_an_ended_wrapper_does_not_cover_a_launch(self):
        _, variables = self.wrapped()
        variables["ALLOWANCE_RECEIPT"] = str(self.tmp / "deleted/receipt.json")
        refused = self.run_with_session(SESSION, environ=variables, args=("--allowance-usd", "0.6"))

        self.assertIn(f"the allowance run of attempt {variables['ALLOWANCE_ATTEMPT']} has ended", refused.stderr)
        self.assertIn("allowance refused opus", refused.stderr)
        self.assertFalse((self.tmp / "captured/argv").exists())

    def test_a_wrapped_run_with_an_unreadable_ledger_does_not_launch(self):
        _, variables = self.wrapped()
        os.environ.pop("ALLOWANCE_SESSION")
        write(self.tmp / "allowance/tasks.sqlite", "not a database, but long enough to be read as the header of one")
        result = self.run_with_session(SESSION, environ=variables)

        self.assertIn("cannot check allowance attempt", result.stderr)
        self.assertFalse((self.tmp / "captured/argv").exists())

    def test_a_run_writes_the_result_its_cost_and_the_skill_tree(self):
        result = self.run_with_session(SESSION)

        self.assertEqual(0, result.returncode, result.stderr)
        dest = self.case / "opus-medium"
        self.assertEqual(f"{dest}/result.md\n", result.stdout)
        self.assertEqual("drafted text\n", (dest / "result.md").read_text())
        self.assertEqual(
            "cost_usd: 0.1235\ntokens: 122\nturns: 3\nduration_s: 45\neffort: medium\nmodel: opus\n",
            (dest / "result.run.txt").read_text(),
        )
        self.assertEqual(
            git(self.repo, "rev-parse", f"HEAD:{SKILL}"),
            (dest / "skill-tree").read_text(),
        )

    def test_a_run_requiring_multiple_turns_rejects_a_one_turn_session(self):
        session = SESSION.replace('"num_turns": 3', '"num_turns": 1')
        dest = self.case / "opus-medium/result.md"
        write(dest, "previous draft\n")

        result = self.run_with_session(session, args=("--require-multiple-turns",))

        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertIn("Claude reported a turn count of 1. --require-multiple-turns requires at least 2.", result.stderr)
        self.assertEqual("previous draft\n", dest.read_text())

    def test_a_run_requiring_multiple_turns_accepts_a_two_turn_session(self):
        session = SESSION.replace('"num_turns": 3', '"num_turns": 2')

        result = self.run_with_session(session, args=("--require-multiple-turns",))

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("turns: 2\n", (self.case / "opus-medium/result.run.txt").read_text())

    def test_a_local_run_keeps_committed_results_and_writes_a_draft_without_a_marker(self):
        published = self.case / "opus-medium"
        marker = git(self.repo, "rev-parse", f"HEAD:{SKILL}")
        write(published / "result.md", "saved result\n")
        write(published / "skill-tree", marker)
        write(self.repo / SKILL / "SKILL.md", "local edit\n")

        result = self.run_with_session(SESSION, revision=None)

        draft = published / "local"
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(f"{draft}/result.md\n", result.stdout)
        self.assertEqual("drafted text\n", (draft / "result.md").read_text())
        self.assertFalse((draft / "skill-tree").exists(), "a local run recorded a committed tree")
        self.assertEqual("saved result\n", (published / "result.md").read_text())
        self.assertEqual(marker, (published / "skill-tree").read_text())

    def test_a_local_run_uses_the_linked_worktree_files(self):
        linked = self.tmp / "linked"
        git(self.repo, "worktree", "add", "--detach", "--quiet", str(linked), "HEAD")
        self.case = linked / self.case.relative_to(self.repo)
        self.repo = linked
        write(linked / SKILL / "SKILL.md", "linked worktree edit\n")

        out = self.dry_run()

        self.assertEqual("linked worktree edit\n", (out / "skills/demo/SKILL.md").read_text())

    def test_a_local_run_refuses_sparse_checkout_before_calling_claude(self):
        git(self.repo, "sparse-checkout", "set", "--cone", SKILL, STYLE, "research")

        stderr = self.refused()

        self.assertIn("Working-copy runs need a full checkout. Disable sparse checkout or pass --rev.", stderr)

    def test_a_live_run_refuses_a_temporary_directory_inside_the_checkout(self):
        temp = self.repo / "temp"
        temp.mkdir()

        result = self.run_with_session(SESSION, environ={"TMPDIR": str(temp)})

        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertIn(f"Temporary directory {temp} is inside the checkout.", result.stderr)
        self.assertFalse((self.tmp / "captured/argv").exists(), "claude ran")
        self.assertEqual([], list(temp.iterdir()))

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
                write(self.case / "opus-medium/result.md", "the run's result\n")
                write(self.case / "opus-medium/skill-tree", "the run's tree\n")
                setup()
                try:
                    result = self.run_with_session(SESSION, args=("--baseline",))

                    self.assertEqual(0, result.returncode, result.stderr)
                    baseline = self.case / "opus-medium/baseline"
                    self.assertEqual(f"{baseline}/result.md\n", result.stdout)
                    self.assertEqual(["result.md", "result.run.txt"], sorted(os.listdir(baseline)))
                    self.assertEqual("drafted text\n", (baseline / "result.md").read_text())
                    self.assertEqual("the run's result\n", (self.case / "opus-medium/result.md").read_text())
                    self.assertEqual("the run's tree\n", (self.case / "opus-medium/skill-tree").read_text())
                finally:
                    shutil.rmtree(self.case / "opus-medium")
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
        self.assertEqual(f"{self.case}/opus-medium/result.md\n", result.stdout)
        self.assertIn(f"the results are written; removing {work} failed: ", result.stderr)
        self.assertTrue(work.name.startswith("run_skill_case-"), result.stderr)
        self.assertEqual("drafted text\n", (self.case / "opus-medium/result.md").read_text())

    def test_a_claude_run_that_names_no_effort_runs_claude_at_medium(self):
        result = self.run_with_session(SESSION, effort=None)

        self.assertEqual(0, result.returncode, result.stderr)
        argv = (self.tmp / "captured/argv").read_text().splitlines()
        self.assertEqual("medium", argv[argv.index("--effort") + 1], argv)
        self.assertEqual(["opus-medium", "prompt.md"], sorted(os.listdir(self.case)))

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
            (self.case / "opus-high/result.run.txt").read_text().endswith("effort: high\nmodel: opus\n"),
            (self.case / "opus-high/result.run.txt").read_text(),
        )
        self.assertFalse(work.exists(), "the run kept its temporary directory")

    def test_claude_runs_at_the_effort_the_runner_passes_whatever_the_shell_exports(self):
        seen = shlex.quote(str(self.tmp / "seen"))
        result = self.run_with_session(
            SESSION, effort="medium",
            environ={"CLAUDE_CODE_EFFORT_LEVEL": "high", "UNRELATED_SETTING": "kept"},
            during=f'printf "%s %s" "${{CLAUDE_CODE_EFFORT_LEVEL-unset}}" "${{UNRELATED_SETTING-unset}}" > {seen}')

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("unset kept", (self.tmp / "seen").read_text(),
                         "CLAUDE_CODE_EFFORT_LEVEL and UNRELATED_SETTING as the claude session sees them")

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
                    path = self.case / "opus-medium" / name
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
                        shutil.rmtree(self.case / "opus-medium")
                        shutil.rmtree(self.tmp / "captured", ignore_errors=True)

    def test_a_run_refuses_an_output_directory_that_is_not_a_directory_before_calling_claude(self):
        outside = self.tmp / "outside"
        outside.mkdir()
        cases = {
            "the result directory is a file": ((), "opus-medium", "regular file", lambda p: write(p, "x\n")),
            "the baseline directory is a file": (("--baseline",), "opus-medium/baseline", "regular file", lambda p: write(p, "x\n")),
            "the result directory is a dangling link": ((), "opus-medium", "symbolic link", lambda p: p.symlink_to("nowhere")),
            "the result directory links to a directory": ((), "opus-medium", "symbolic link", lambda p: p.symlink_to(outside)),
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
        (self.case / "opus-medium").mkdir()
        link = self.case / "opus-medium/result.md"

        result = self.run_with_session(SESSION, during=f"ln -s {shlex.quote(str(outside / 'kept.md'))} {shlex.quote(str(link))}")

        self.assertNotEqual(0, result.returncode)
        self.assertIn(f"{link} is a symbolic link; the run writes its result to that path", result.stderr)
        self.assertIn("the session's output is in ", result.stderr)
        work = Path(result.stderr.rsplit("the session's output is in ", 1)[1].strip())
        self.assertEqual("drafted text\n", (work / "out/result.md").read_text())
        self.assertEqual("kept\n", (outside / "kept.md").read_text())

    @unittest.skipIf(os.geteuid() == 0, "root writes to a read-only file")
    def test_a_result_made_read_only_during_the_session_ends_in_a_message_keeping_the_output(self):
        old = self.case / "opus-medium/result.md"
        write(old, "older result\n")

        result = self.run_with_session(SESSION, during=f"chmod 444 {shlex.quote(str(old))}")

        self.assertNotEqual(0, result.returncode)
        self.assertNotIn("Traceback", result.stderr)
        self.assertIn(f"Permission denied: '{old}'; the session's output is in ", result.stderr)
        self.assertIn("the session's output is in ", result.stderr)
        work = Path(result.stderr.rsplit("the session's output is in ", 1)[1].strip())
        self.assertEqual("drafted text\n", (work / "out/result.md").read_text())
        self.assertEqual("older result\n", old.read_text())

    def test_a_run_that_overwrites_a_result_keeps_its_mode(self):
        old = self.case / "opus-medium/result.md"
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
        self.assertFalse((self.case / "opus-medium").exists())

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
            "the JSON is not an object": ("[]", 0, "claude printed JSON without the session fields the run reads"
                                                   " (TypeError: list indices must be integers or slices, not str)"),
            "the JSON lacks a field": ('{"is_error": false}', 0, "claude printed JSON without the session fields"
                                                                 " the run reads (KeyError: 'result')"),
        }
        for name, (session, status, message) in cases.items():
            with self.subTest(name):
                result = self.run_with_session(session, status=status)

                self.assertNotEqual(0, result.returncode)
                self.assertNotIn("Traceback", result.stderr)
                self.assertIn(message, result.stderr)
                self.assertIn("the session's output is in ", result.stderr)
                # The path runs to the end of the line, and may hold a space.
                work = Path(re.search(r"the session's output is in (.*)", result.stderr).group(1))
                self.assertEqual(f"{session}\n", (work / "session.json").read_text())
                self.assertFalse((self.case / "opus-medium").exists(), "the run wrote a result")

    def test_results_are_utf_8_under_an_ascii_locale(self):
        # PYTHONUTF8 and PYTHONCOERCECLOCALE keep Python from switching the C locale to UTF-8.
        ascii_locale = {"LC_ALL": "C", "LANG": "C", "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0"}
        session = SESSION.replace("drafted text", "R1 \\u2014 caf\\u00e9")

        result = self.run_with_session(session, environ=ascii_locale)

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("R1 \u2014 caf\u00e9\n".encode("utf-8"), (self.case / "opus-medium/result.md").read_bytes())

    def test_a_dry_run_writes_a_non_ascii_model_as_its_bytes_under_an_ascii_locale(self):
        out = self.tmp / "dry"
        env = dict(os.environ, LC_ALL="C", LANG="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0")

        result = self.run_script("--dry-run", str(out), str(self.case), "caf\u00e9", "result", env=env)

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(os.fsencode(f"{self.case}/caf\u00e9-medium/local\n"), (out / "dest").read_bytes())
        self.assertIn(b"\n--model\ncaf\xc3\xa9\n", (out / "claude.argv").read_bytes())

    def test_skill_paths_spelled_with_dot_slash_stage_like_the_plain_path(self):
        out = self.tmp / "dry"
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--rev", "HEAD", "--skill", f"./{SKILL}/", "--companion", f"{STYLE}/",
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

    def test_two_skills_with_one_directory_name_are_refused_naming_both_directories(self):
        for name, where in (
            ("style", "are both copied to skills/style/"),
            ("STYLE", "are copied to skills/style/ and skills/STYLE/, which a case-insensitive or normalizing"
                      " file system treats as one directory"),
        ):
            with self.subTest(name=name):
                twin = f"agent-packages/twin/.apm/skills/{name}"
                write(self.repo / twin / "SKILL.md", "twin\n")
                stderr = self.refused("--companion", twin)
                self.assertIn(f"{STYLE} (--companion) and {twin} (--companion) {where}; list each skill once", stderr)

    def test_skill_names_that_differ_in_unicode_composition_are_refused(self):
        composed, decomposed = "caf\u00e9", "cafe\u0301"
        first = f"agent-packages/one/.apm/skills/{composed}"
        second = f"agent-packages/two/.apm/skills/{decomposed}"
        write(self.repo / first / "SKILL.md", "one\n")
        write(self.repo / second / "SKILL.md", "two\n")
        stderr = self.refused("--companion", first, "--companion", second)
        self.assertIn(
            f"are copied to skills/{composed}/ and skills/{decomposed}/ (spelled 'caf\\xe9' and 'cafe\\u0301'),"
            " which a case-insensitive or normalizing file system treats as one directory",
            stderr,
        )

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

    def test_a_skills_file_that_names_no_skill_under_a_baseline_without_prompt_baseline_md_is_refused_naming_it(self):
        write(self.case / "skills", "\n")
        self.assertIn(
            f"{self.case}/skills names no skill; list one skill directory per line, or delete the file"
            " to run with the companion skills",
            self.refused("--baseline"),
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

    def test_a_working_copy_run_copies_hardlinked_skill_md(self):
        skill_md = self.repo / SKILL / "SKILL.md"
        os.link(skill_md, self.tmp / "second-name.md")

        out = self.dry_run()

        copied = out / "skills/demo/SKILL.md"
        self.assertEqual(skill_md.read_bytes(), copied.read_bytes())
        self.assertEqual(1, copied.stat().st_nlink, f"{copied} must be a separate copy")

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

    def test_a_claude_that_cannot_be_started_ends_the_run_in_one_line_and_removes_its_directory(self):
        bins = self.tmp / "bin"
        bins.mkdir()
        for name, mode, error in (
            ("no claude on PATH", None, "[Errno 2] No such file or directory: 'claude'"),
            ("a claude without execute permission", 0o644, "[Errno 13] Permission denied: 'claude'"),
        ):
            with self.subTest(name):
                runs = self.tmp / f"runs-{mode}"
                runs.mkdir()
                if mode is not None:
                    write(bins / "claude", shell_script())
                    (bins / "claude").chmod(mode)
                env = dict(os.environ, PATH=stand_in_path(bins), TMPDIR=str(runs))

                result = self.run_script(str(self.case), "opus", "r", env=env)

                self.assertNotEqual(0, result.returncode, result.stdout)
                self.assertNotIn("Traceback", result.stderr)
                self.assertIn(f"cannot start claude: {error}; the run starts claude from PATH", result.stderr)
                self.assertEqual([], [n for n in os.listdir(runs) if n.startswith(("run_skill_case-", "skill_tree-"))])

    def test_an_interrupted_session_names_the_directory_that_keeps_its_output(self):
        bins = self.tmp / "bin"
        write(bins / "claude", shell_script("printf partial", "kill -INT $PPID", "sleep 10"))
        (bins / "claude").chmod(0o755)

        result = self.run_script(str(self.case), "opus", "r",
                                 env=dict(os.environ, PATH=stand_in_path(bins)))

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

        trap = mock.patch.dict(os.environ, PATH=stand_in_path(self.claude_ran.parent))
        with trap, mock.patch.object(runner.tempfile, "tempdir", str(runs)), \
                mock.patch.object(runner, "open", failing_open, create=True), self.assertRaises(OSError):
            self.main_in_repo(str(self.case), "opus", "r")

        self.assertFalse(self.claude_ran.exists(), "claude ran")
        self.assertEqual([], os.listdir(runs), "the run left its temporary directories")
        self.assertFalse((self.case / "opus-medium").exists())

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
            env=dict(os.environ, PATH=stand_in_path(self.claude_ran.parent)),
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

    def test_a_pinned_skills_case_requires_the_skill_under_test_for_the_marker(self):
        write(self.case / "skills", f"{OTHER}\n")
        missing = "agent-packages/missing/.apm/skills/missing"

        stderr = self.refused("--skill", missing, "--rev", "HEAD")

        self.assertIn(f"{missing} (--skill) does not exist in revision HEAD", stderr)

    def test_a_refused_dry_run_leaves_no_directory(self):
        out = self.tmp / "refused"
        self.refused("--companion", "agent-packages/missing/.apm/skills/missing")
        self.assertFalse(out.exists())
        self.dry_run(out=out)

    def test_an_empty_dry_run_directory_name_is_refused(self):
        result = self.run_script("--dry-run", "", str(self.case), "opus", "result")
        self.assertNotEqual(0, result.returncode)
        self.assertIn("--dry-run needs a directory", result.stderr)
        self.assertFalse((self.case / "opus-medium").exists())

    def test_a_local_dry_run_refuses_an_output_directory_inside_a_skill(self):
        out = self.repo / SKILL / "staging"

        result = self.run_script("--dry-run", str(out), str(self.case), "opus", "result")

        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertIn(f"--dry-run directory {out} is inside {SKILL}", result.stderr)
        self.assertFalse(out.exists(), f"{out} was created")

    def test_an_unknown_rev_ends_in_one_line_without_a_traceback(self):
        self.assertIn("revision no-such-rev does not name a commit in this repository",
                      self.refused("--rev", "no-such-rev"))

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
        # that snapshotted the working copy, even of the skill under test alone, would fail here.
        (self.repo / SKILL / "nested").mkdir()
        git(self.repo / SKILL / "nested", "init", "-q")
        git(self.repo / SKILL / "nested", "config", "core.hooksPath", os.devnull)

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
                        runner.stage(skill_tree.Repository(self.repo), tree, runner.Skill("evil", "--skill"), skills_dir)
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
                self.assertIn("evil/.. (--companion) would overwrite a path already in the copy of the skill", result.stderr)
                self.assertNotIn("Traceback", result.stderr)
                self.assertEqual(out == empty, out.exists(), f"{out} exists: {out.exists()}")
                self.assertEqual([], os.listdir(out) if out.exists() else [])
        with self.subTest("a real run"):
            env = dict(os.environ, TMPDIR=str(self.tmp / "runs"))
            (self.tmp / "runs").mkdir()

            result = self.run_script(*args, str(self.case), "opus", "r", env=env)

            self.assertNotEqual(0, result.returncode, result.stdout)
            self.assertIn("evil/.. (--companion) would overwrite a path already in the copy of the skill", result.stderr)
            # Other programs write to TMPDIR as well, such as Apple's git with its xcrun_db.
            left = [name for name in os.listdir(self.tmp / "runs")
                    if name.startswith(("run_skill_case-", "skill_tree-objects-"))]
            self.assertEqual([], left)
            self.assertFalse((self.case / "opus-medium").exists(), "the run wrote a result")

    def test_a_dry_run_into_an_existing_empty_directory_succeeds(self):
        out = self.tmp / "empty"
        out.mkdir()

        self.dry_run(out=out)

        self.assertEqual(["claude.argv", "dest", "out", "prompt.txt", "session", "skills"], sorted(os.listdir(out)))

    def make_checkout(self, path: Path, content: str) -> None:
        """Make a repository at path whose committed skill sk/s holds SKILL.md with content."""
        path.mkdir()
        git(path, "init", "-q")
        git(path, "config", "core.hooksPath", os.devnull)
        write(path / "sk/s/SKILL.md", content)
        write(path / "case/prompt.md", "prompt\n")
        git(path, "add", "-A")
        git(path, "commit", "-q", "-m", "msg one")

    def test_a_skills_file_that_is_not_utf_8_is_refused_naming_it(self):
        (self.case / "skills").write_bytes(b"\xff" + SKILL.encode() + b"\n")

        stderr = self.refused()

        self.assertIn(f"{self.case}/skills is not UTF-8 (byte 0xff at offset 0); save it as UTF-8", stderr)

    def test_a_case_and_dry_run_path_with_dot_dot_after_a_link_name_what_the_kernel_opens(self):
        write(self.repo / "a/case/prompt.md", "prompt A\n")
        write(self.repo / "b/case/prompt.md", "prompt B\n")
        (self.repo / "b/sub").mkdir()
        (self.repo / "a/link").symlink_to(self.repo / "b/sub")

        result = self.run_script("--dry-run", "a/link/../out", "a/link/../case", "opus", "r")

        self.assertEqual(0, result.returncode, result.stderr)
        out = self.repo / "b/out"
        self.assertTrue((out / "prompt.txt").read_text().endswith("prompt B\n"), "the run read another case")
        self.assertEqual(f"{os.path.realpath(self.repo / 'b/case')}/opus-medium/local\n", (out / "dest").read_text())
        self.assertFalse((self.repo / "a/out").exists())

    def test_a_signal_to_the_runner_stops_claude_and_names_the_directory_that_keeps_its_output(self):
        for signum in (signal.SIGTERM, signal.SIGHUP):
            with self.subTest(signal.Signals(signum).name):
                runs = self.tmp / f"runs-{signum}"
                runs.mkdir()
                bins = self.tmp / f"bin-{signum}"
                pid_file = self.tmp / f"claude-{signum}.pid"
                write(bins / "claude", shell_script(f"echo $$ > {shlex.quote(str(pid_file))}", "exec sleep 30"))
                (bins / "claude").chmod(0o755)
                runner_process = subprocess.Popen(
                    [sys.executable, str(SCRIPT), "--skill", SKILL, "--companion", STYLE, str(self.case), "opus", "r"],
                    cwd=self.repo, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                    env=dict(os.environ, PATH=stand_in_path(bins), TMPDIR=str(runs)),
                    # A suite run under nohup ignores SIGHUP, and the runner keeps a signal it starts with ignored.
                    preexec_fn=lambda signum=signum: signal.signal(signum, signal.SIG_DFL),
                )
                with deadline(20):
                    while not pid_file.exists() or not pid_file.read_text().endswith("\n"):
                        time.sleep(0.05)
                claude = int(pid_file.read_text())

                runner_process.send_signal(signum)
                _, stderr = runner_process.communicate(timeout=20)

                self.assertEqual(-signum, runner_process.returncode, stderr)
                self.assertNotIn("Traceback", stderr)
                self.assertIn(f"the run ended on {signal.Signals(signum).name}", stderr)
                kept = re.search(r"the session's output is in (.*)", stderr)
                self.assertIsNotNone(kept, stderr)
                self.addCleanup(shutil.rmtree, kept.group(1), True)
                with self.assertRaises(ProcessLookupError, msg=f"claude (pid {claude}) still runs"):
                    os.kill(claude, 0)
                self.assertEqual([], [n for n in os.listdir(runs) if n.startswith("skill_tree-objects-")])

    def test_a_run_started_with_sighup_ignored_keeps_running_on_sighup(self):
        """A run started under nohup outlives the terminal, and so does the claude it starts."""
        bins = self.tmp / "bin"
        disposition = self.tmp / "claude-sighup"
        write(bins / "claude", shell_script(
            "python3 -c 'import signal, sys; print(signal.getsignal(signal.SIGHUP) == signal.SIG_IGN)' > "
            + shlex.quote(str(disposition)),
            "exec sleep 30",
        ))
        (bins / "claude").chmod(0o755)
        runner_process = subprocess.Popen(
            [sys.executable, str(SCRIPT), "--skill", SKILL, "--companion", STYLE, str(self.case), "opus", "r"],
            cwd=self.repo, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            env=dict(os.environ, PATH=stand_in_path(bins), TMPDIR=str(self.tmp)),
            preexec_fn=lambda: signal.signal(signal.SIGHUP, signal.SIG_IGN),
        )
        self.addCleanup(runner_process.communicate)
        self.addCleanup(runner_process.send_signal, signal.SIGTERM)
        with deadline(20):
            while not disposition.exists() or not disposition.read_text().endswith("\n"):
                time.sleep(0.05)

        runner_process.send_signal(signal.SIGHUP)
        time.sleep(0.5)

        self.assertEqual(("True\n", None), (disposition.read_text(), runner_process.poll()))

    def commit_tree_at(self, path: str, entries: str) -> None:
        """Commit HEAD's tree with directory path replaced by a tree of `git mktree` entries, without a checkout."""
        def mktree(lines: str) -> str:
            return subprocess.run(["git", "mktree"], cwd=self.repo, input=lines, capture_output=True, text=True,
                                  check=True).stdout.strip()

        parts = path.split("/")
        tree = mktree(entries)
        for depth in range(len(parts) - 1, -1, -1):
            parent = "/".join(parts[:depth])
            exists = subprocess.run(["git", "cat-file", "-e", f"HEAD:{parent}"], cwd=self.repo,
                                    stderr=subprocess.DEVNULL).returncode == 0
            listing = git(self.repo, "ls-tree", f"HEAD:{parent}") if exists else ""
            kept = [line for line in listing.splitlines() if line.split("\t", 1)[1] != parts[depth]]
            tree = mktree("".join(line + "\n" for line in kept) + f"040000 tree {tree}\t{parts[depth]}\n")
        commit = git(self.repo, "commit-tree", tree, "-p", "HEAD", "-m", "skill tree").strip()
        git(self.repo, "update-ref", "HEAD", commit)

    def refusal_from(self, origin: str, path: str, *extra: str) -> str:
        """Run a dry run in which origin names skill path, and return the refusal it ends with."""
        argv = {
            "--skill": ["--skill", path, "--companion", STYLE],
            "--companion": ["--skill", SKILL, "--companion", STYLE, "--companion", path],
            "the default companion": ["--skill", SKILL],
            "the case's skills file": ["--skill", SKILL, "--companion", STYLE],
        }[origin]
        if origin == "the case's skills file":
            write(self.case / "skills", f"{path}\n")
        cwd = os.getcwd()
        os.chdir(self.repo)
        try:
            with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as raised:
                runner.main([*argv, *extra, "--dry-run", str(self.tmp / "refused"), str(self.case), "opus", "r"])
        finally:
            os.chdir(cwd)
        return str(raised.exception.code)

    def test_a_codex_dry_run_writes_the_codex_argv_and_a_destination_named_for_model_and_effort(self):
        out = self.tmp / "dry"
        env = dict(os.environ, PATH=stand_in_path(self.claude_ran.parent), CODEX_HOME=str(self.codex_home))

        result = self.run_script("--harness", "codex", "--effort", "xhigh", "--rev", "HEAD", "--dry-run", str(out),
                                 str(self.case), "gpt-6.2-sol", "result", env=env)

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(
            [
                "codex", "exec", "-m", "gpt-6.2-sol", "-c", 'model_reasoning_effort="xhigh"', "-s", "read-only",
                "--skip-git-repo-check", "--ephemeral", "--ignore-user-config", "--ignore-rules",
                "-c", "skills.bundled.enabled=false", "-c", 'web_search="disabled"',
                "--disable", "apps", "--disable", "plugins", "--disable", "image_generation",
                "--disable", "multi_agent", "--disable", "goals", "--disable", "memories",
                "--disable", "browser_use", "--disable", "computer_use", "--disable", "in_app_browser",
                "-C", f"{out}/session", "-o", f"{out}/codex-answer.md", "--json", "-",
            ],
            (out / "codex.argv").read_text().splitlines(),
        )
        self.assertFalse((out / "claude.argv").exists(), "the codex dry run wrote a claude argv")
        self.assertEqual(f"{self.case}/sol-xhigh\n", (out / "dest").read_text())

    def test_a_codex_fixture_dry_run_lets_the_session_write_and_commit_and_start_subagents(self):
        out = self.tmp / "dry"
        env = dict(os.environ, PATH=stand_in_path(self.claude_ran.parent), CODEX_HOME=str(self.codex_home))

        result = self.run_script("--harness", "codex", "--effort", "high", "--rev", "HEAD", "--workspace", "fixtures",
                                 "--dry-run", str(out), str(self.case), "gpt-6.2-sol", "result", env=env)

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(
            [
                "codex", "exec", "-m", "gpt-6.2-sol", "-c", 'model_reasoning_effort="high"', "-s", "workspace-write",
                "-c", f'sandbox_workspace_write.writable_roots=["{out}/session/.git", "{out}/home", "{out}/tmp"]',
                "-c", "sandbox_workspace_write.exclude_tmpdir_env_var=true",
                "-c", "sandbox_workspace_write.exclude_slash_tmp=true",
                "--skip-git-repo-check", "--ephemeral", "--ignore-user-config", "--ignore-rules",
                "-c", "skills.bundled.enabled=false", "-c", 'web_search="disabled"',
                "--disable", "apps", "--disable", "plugins", "--disable", "image_generation",
                "--disable", "goals", "--disable", "memories",
                "--disable", "browser_use", "--disable", "computer_use", "--disable", "in_app_browser",
                "-C", f"{out}/session", "--json", "-",
            ],
            (out / "codex.argv").read_text().splitlines(),
        )
        self.assertTrue((out / "session/.agents/skills/demo/SKILL.md").is_file(), "codex reads skills from .agents/")
        self.assertEqual([[], []], [os.listdir(out / name) for name in ("home", "tmp")])
        self.assertFalse((out / "session/.claude").exists(), "the codex dry run staged skills for claude")
        self.assertEqual(f"{self.case}/results/result-sol-high\n", (out / "dest").read_text())

    def test_a_codex_fixture_run_collects_outputs_diffs_and_the_skills_its_commands_read(self):
        write(self.case / "files/input.txt", "before\n")
        events = "\n".join([
            '{"type":"thread.started","thread_id":"t1"}',
            '{"type":"item.completed","item":{"id":"item_0","type":"command_execution",'
            '"command":"/bin/zsh -lc \'sed -n 1,200p .agents/skills/demo/SKILL.md\'","exit_code":0}}',
            '{"type":"item.completed","item":{"id":"item_2","type":"command_execution",'
            '"command":"/bin/zsh -lc \'cat .agents/skills/style/SKILL.md\'","exit_code":1}}',
            '{"type":"item.completed","item":{"id":"item_3","type":"command_execution",'
            '"command":"/bin/zsh -lc \'cat .claude/skills/style/SKILL.md\'","exit_code":0}}',
            '{"type":"item.completed","item":{"id":"item_1","type":"agent_message","text":"Done."}}',
            '{"type":"turn.completed","usage":{"input_tokens":1000,"cached_input_tokens":800,'
            '"output_tokens":50,"reasoning_output_tokens":20}}',
        ])
        captured = self.tmp / "captured"
        author, environment = (shlex.quote(str(captured / name)) for name in ("author", "environment"))

        result = self.run_with_codex(
            events=events, answer=None, args=("--effort", "high", "--workspace", "fixtures"),
            during="test -f .agents/skills/demo/SKILL.md || exit 11; "
                   "case \"$(git status --porcelain --untracked-files=all)\" in *'.agents/'*) exit 12;; esac; "
                   "printf 'after\n' > input.txt; printf 'fixed\n' > fix.txt; "
                   "git add fix.txt && git commit -q -m fix || exit 13; "
                   f"git log -1 --format='%an <%ae>' > {author}; mkdir results; printf 'new\n' > results/new.txt; "
                   f'printf "%s\\n" "$HOME" "$TMPDIR" "$PWD" > {environment}',
        )

        self.assertEqual(0, result.returncode, result.stderr)
        dest = self.case / "results/result-sol-high"
        self.assertEqual(f"{dest}/run.txt\n", result.stdout)
        self.assertEqual("new\n", (dest / "results/new.txt").read_text())
        self.assertFalse((dest / ".agents").exists(), "the staged skills were published as results")
        self.assertIn("-before\n+after\n", (dest / "input.txt.diff").read_text())
        self.assertEqual(["--- input.txt", "+++ input.txt"],
                         [line.split("\t")[0] for line in (dest / "input.txt.diff").read_text().splitlines()[:2]])
        self.assertEqual(
            "harness: codex\ncost_usd: 0.00\ncost_basis: list price, short context\ntokens: 1050\ninput_tokens: 1000\ncached_input_tokens: 800\noutput_tokens: 50\n"
            "reasoning_output_tokens: 20\nturns: n/a\ntool_items: 3\nduration_s: 0\neffort: high\n"
            "model: gpt-6.2-sol\nskills_loaded: demo\nusage_scope: main session\nsession_paths_rewritten: 2\n",
            re.sub(r"duration_s: \d+", "duration_s: 0", (dest / "run.txt").read_text()),
        )
        self.assertEqual("Skill Case <case@example.invalid>\n", (captured / "author").read_text())
        home, tmpdir, session = (captured / "environment").read_text().splitlines()
        work = Path(session).parent
        self.assertEqual((str(work / "home"), str(work / "tmp")), (home, tmpdir), "the session's HOME and TMPDIR")
        self.assertEqual("\n", (captured / "xdg").read_text(), "XDG_* variables the codex session inherited")

    def test_skills_one_codex_command_reads_are_listed_in_the_order_it_names_them(self):
        events = "\n".join([
            '{"type":"item.completed","item":{"id":"item_0","type":"command_execution","command":'
            '"/bin/zsh -lc \'cat .agents/skills/demo/SKILL.md .agents/skills/style/SKILL.md\'","exit_code":0}}',
            '{"type":"turn.completed","usage":{"input_tokens":1,"cached_input_tokens":0,'
            '"output_tokens":1,"reasoning_output_tokens":0}}',
        ])

        result = self.run_with_codex(events=events, answer=None, args=("--effort", "high", "--workspace", "fixtures"))

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("\nskills_loaded: demo, style\n", (self.case / "results/result-sol-high/run.txt").read_text(),
                      "style is staged before demo, and the command names demo first")

    def test_skills_parallel_codex_commands_read_are_listed_in_the_order_the_commands_started(self):
        events = "\n".join([
            '{"type":"item.started","item":{"id":"item_0","type":"command_execution","command":'
            '"/bin/zsh -lc \'cat .agents/skills/demo/SKILL.md\'"}}',
            '{"type":"item.started","item":{"id":"item_1","type":"command_execution","command":'
            '"/bin/zsh -lc \'cat .agents/skills/style/SKILL.md\'"}}',
            '{"type":"item.completed","item":{"id":"item_1","type":"command_execution","command":'
            '"/bin/zsh -lc \'cat .agents/skills/style/SKILL.md\'","exit_code":0}}',
            '{"type":"item.completed","item":{"id":"item_0","type":"command_execution","command":'
            '"/bin/zsh -lc \'cat .agents/skills/demo/SKILL.md\'","exit_code":0}}',
            '{"type":"turn.completed","usage":{"input_tokens":1,"cached_input_tokens":0,'
            '"output_tokens":1,"reasoning_output_tokens":0}}',
        ])

        result = self.run_with_codex(events=events, answer=None, args=("--effort", "high", "--workspace", "fixtures"))

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("\nskills_loaded: demo, style\n", (self.case / "results/result-sol-high/run.txt").read_text(),
                      "the demo read started first and completed last")

    def test_collection_after_a_codex_fixture_session_runs_no_fsmonitor_the_session_configured(self):
        marker = self.tmp / "fsmonitor-ran"
        hook = self.tmp / "fsmonitor.sh"
        write(hook, shell_script(f"touch {shlex.quote(str(marker))}"))
        hook.chmod(0o755)

        result = self.run_with_codex(
            answer=None, args=("--effort", "high", "--workspace", "fixtures"),
            during=f"git config core.fsmonitor {shlex.quote(str(hook))}; printf 'new\\n' > new.txt",
        )

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("new\n", (self.case / "results/result-sol-high/new.txt").read_text())
        self.assertFalse(marker.exists(), "the runner's ls-files ran core.fsmonitor from the session's .git/config")

    def test_allowance_receives_codex_tokens_before_cost_rounding(self):
        receipt, variables = self.wrapped("gpt-6.2-sol")
        with mock.patch.dict(os.environ, variables):
            result = self.run_with_codex(during='if [ -n "$ALLOWANCE_RECEIPT" ]; then exit 42; fi')

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual({"provider": "codex", "model": "gpt-6.2-sol", "main_only": False,
                          "turns": [{"input_tokens": 1000, "cached_input_tokens": 800, "cache_write_input_tokens": 0,
                                     "output_tokens": 50, "reasoning_output_tokens": 20}]},
                         json.loads(receipt.read_text()))

    def test_a_codex_run_writes_the_answer_its_metrics_and_the_skill_tree(self):
        result = self.run_with_codex()

        self.assertEqual(0, result.returncode, result.stderr)
        dest = self.case / "sol-high"
        self.assertEqual(f"{dest}/result.md\n", result.stdout)
        self.assertEqual("drafted text\n", (dest / "result.md").read_text())
        metrics = (dest / "result.run.txt").read_text()
        self.assertRegex(metrics, r"\nduration_s: \d+\n")
        self.assertEqual(
            "harness: codex\ncost_usd: 0.00\ncost_basis: list price, short context\ntokens: 1050\ninput_tokens: 1000\ncached_input_tokens: 800\noutput_tokens: 50\n"
            "reasoning_output_tokens: 20\nturns: n/a\ntool_items: 1\nduration_s: 0\neffort: high\nmodel: gpt-6.2-sol\n",
            re.sub(r"duration_s: \d+", "duration_s: 0", metrics),
        )
        self.assertEqual(git(self.repo, "rev-parse", f"HEAD:{SKILL}"), (dest / "skill-tree").read_text())
        captured = self.tmp / "captured"
        stdin = (captured / "stdin").read_text()
        self.assertTrue(stdin.endswith("\n\nWrite the text.\n"), stdin)

    def test_a_codex_session_sees_an_empty_home_and_a_codex_home_with_auth_json_alone(self):
        result = self.run_with_codex()

        self.assertEqual(0, result.returncode, result.stderr)
        captured = self.tmp / "captured"
        self.assertEqual("ZDOTDIR= BASH_ENV= ENV=\n", (captured / "shell-startup").read_text())
        self.assertEqual("\n", (captured / "xdg").read_text(), "XDG_* variables the codex session inherited")
        self.assertNotEqual(str(Path.home()), (captured / "home").read_text().strip())
        self.assertEqual("", (captured / "home-files").read_text())
        self.assertEqual("auth.json\n", (captured / "codex-home-files").read_text())
        self.assertEqual('{"tokens": "before"}\n', (captured / "auth").read_text())
        self.assertEqual([], [n for n in os.listdir(self.tmp) if n.startswith("run_skill_case-")],
                         "the run left a temporary directory")

    def test_a_login_codex_refreshes_lands_in_the_user_auth_json_and_in_the_file_a_link_there_names(self):
        for kind, linked in {"a file": False, "a link": True}.items():
            with self.subTest(kind):
                user_auth = self.codex_home / "auth.json"
                shared = self.codex_home / "shared-auth.json"
                user_auth.unlink()
                shared.unlink(missing_ok=True)
                write(shared if linked else user_auth, '{"tokens": "before"}\n')
                if linked:
                    user_auth.symlink_to(shared)
                seen = self.tmp / "captured/seen"
                read_back = f"cat {shlex.quote(str(user_auth))} > {shlex.quote(str(seen))}"

                result = self.run_with_codex(during=f"{CODEX_SAVE_LOGIN}; {read_back}")

                self.assertEqual(0, result.returncode, result.stderr)
                self.assertEqual('{"tokens": "after"}', seen.read_text(), "the user's auth.json while codex ran")
                self.assertEqual(linked, user_auth.is_symlink())
                self.assertEqual('{"tokens": "after"}', (shared if linked else user_auth).read_text())
                self.assertEqual([], [n for n in os.listdir(self.tmp) if n.startswith("run_skill_case-")],
                                 "the run left a temporary directory")

    def test_a_login_codex_refreshes_lands_in_the_file_the_user_auth_json_named_at_the_start(self):
        user_auth, first, later = (self.codex_home / name for name in ("auth.json", "first.json", "later.json"))
        user_auth.rename(first)
        user_auth.symlink_to(first)
        write(later, '{"tokens": "later"}\n')
        retarget = f"ln -sfn {shlex.quote(str(later))} {shlex.quote(str(user_auth))}"

        result = self.run_with_codex(during=f"{retarget}; {CODEX_SAVE_LOGIN}")

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(str(later), os.readlink(user_auth), "the stand-in retargeted the user's auth.json")
        self.assertEqual(('{"tokens": "after"}', '{"tokens": "later"}\n'), (first.read_text(), later.read_text()))

    def test_a_codex_failure_after_the_session_names_the_directory_that_keeps_its_output(self):
        failed = '{"type":"thread.started","thread_id":"t1"}\n{"type":"turn.failed","error":{"message":"quota"}}'
        cases = {
            "codex exits non-zero": (CODEX_EVENTS, "drafted text\n", 1, "codex exited with 1;"),
            "codex exits non-zero after a failed turn": (failed, None, 1, "codex exited with 1: quota;"),
            "codex answers with another model": (
                CODEX_EVENTS.replace('{"type":"turn.completed"',
                                     '{"type":"item.completed","item":{"id":"item_2","type":"error","message":'
                                     '"model rerouted: gpt-6.2-sol -> gpt-6.1-terra (HighRiskCyberActivity)"}}\n'
                                     '{"type":"turn.completed"'),
                "drafted text\n", 0,
                "codex answered with another model than gpt-6.2-sol: model rerouted: gpt-6.2-sol -> gpt-6.1-terra"),
            "the session never completes a turn": ('{"type":"turn.started"}', "drafted text\n", 0,
                                                   "codex printed no turn.completed event"),
            "codex writes no final message": (CODEX_EVENTS, None, 0, "codex wrote no final message to "),
            "a line is not JSON": ("not json", None, 0, "codex printed a line that is not JSON at line 1"),
            "an event lacks a field": ('{"type":"turn.completed"}', "drafted text\n", 0,
                                       "codex printed events without the fields the run reads (KeyError: 'usage')"),
        }
        for name, (events, answer, status, message) in cases.items():
            with self.subTest(name):
                result = self.run_with_codex(events=events, answer=answer, status=status)

                self.assertNotEqual(0, result.returncode)
                self.assertNotIn("Traceback", result.stderr)
                self.assertIn(message, result.stderr)
                work = Path(re.search(r"the session's output is in (.*)", result.stderr).group(1))
                self.addCleanup(shutil.rmtree, work, True)
                self.assertEqual(f"{events}\n", (work / "session.jsonl").read_text())
                self.assertFalse((self.case / "sol-high").exists(), "the run wrote a result")

    def test_a_codex_session_with_an_error_other_than_a_reroute_is_published(self):
        errors = {
            "a stream error codex retried": '{"type":"error","message":"Reconnecting... 1/5"}',
            "a warning item": '{"type":"item.completed","item":{"id":"item_2","type":"error",'
                              '"message":"a deprecated setting"}}',
        }
        for kind, error in errors.items():
            with self.subTest(kind):
                events = CODEX_EVENTS.replace('{"type":"turn.completed"', f'{error}\n{{"type":"turn.completed"')

                result = self.run_with_codex(events=events)

                self.assertEqual(0, result.returncode, result.stderr)
                self.assertEqual("drafted text\n", (self.case / "sol-high/result.md").read_text())
                shutil.rmtree(self.case / "sol-high")

    def test_a_codex_session_whose_every_turn_reports_zero_usage_records_no_token_counts(self):
        zero = ('{"type":"turn.completed","usage":{"input_tokens":0,"cached_input_tokens":0,'
                '"cache_write_input_tokens":0,"output_tokens":0,"reasoning_output_tokens":0}}')
        for turns in (1, 2):
            with self.subTest(turns=turns):
                events = "\n".join([*CODEX_EVENTS.splitlines()[:-1], *[zero] * turns])

                result = self.run_with_codex(events=events)

                self.assertEqual(0, result.returncode, result.stderr)
                dest = self.case / "sol-high"
                self.assertEqual("drafted text\n", (dest / "result.md").read_text())
                self.assertRegex((dest / "result.run.txt").read_text(),
                                 r"\ntokens: n/a\ninput_tokens: n/a\ncached_input_tokens: n/a\noutput_tokens: n/a\nreasoning_output_tokens: n/a\n")
                shutil.rmtree(dest)

    def test_a_codex_dry_run_asks_to_read_the_skills_without_naming_claude_s_read_tool(self):
        out = self.tmp / "dry"
        env = dict(os.environ, PATH=stand_in_path(self.claude_ran.parent), CODEX_HOME=str(self.codex_home))

        result = self.run_script("--harness", "codex", "--effort", "high", "--dry-run", str(out),
                                 str(self.case), "gpt-6.2-sol", "result", env=env)

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertTrue(
            (out / "prompt.txt").read_text().startswith(
                "Before you write anything, read each of these files in full, and follow them:\n"),
            (out / "prompt.txt").read_text())

    def test_a_codex_review_dry_run_reads_the_checkout_read_only_with_the_skills_where_codex_finds_them(self):
        self.commit_trigger('---\napplyTo: "**"\n---\n\nRun final-review "now".\n')
        head = self.review_case({"README.md": "readme\n"}, prompt="Read <skills>/demo/SKILL.md; review <base>..HEAD.\n")
        (self.case / "caller").touch()
        out = self.tmp / "dry"
        env = dict(os.environ, PATH=stand_in_path(self.claude_ran.parent), CODEX_HOME=str(self.codex_home))

        result = self.run_script("--harness", "codex", "--rev", "HEAD", "--workspace", "review", "--run-name", "trial",
                                 "--dry-run", str(out), str(self.case), "gpt-6.2-sol", "result", env=env, effort=None)

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(
            [
                "codex", "exec", "-m", "gpt-6.2-sol", "-c", 'model_reasoning_effort="high"', "-s", "read-only",
                "--skip-git-repo-check", "--ephemeral", "--ignore-user-config", "--ignore-rules",
                "-c", "skills.bundled.enabled=false", "-c", 'web_search="disabled"',
                "-c", "project_doc_max_bytes=0", "-c", 'developer_instructions="\\nRun final-review \\"now\\".\\n"',
                "--disable", "apps", "--disable", "plugins", "--disable", "image_generation",
                "--disable", "goals", "--disable", "memories",
                "--disable", "browser_use", "--disable", "computer_use", "--disable", "in_app_browser",
                "-C", f"{out}/session", "-o", f"{out}/codex-answer.md", "--json", "-",
            ],
            (out / "codex.argv").read_text().splitlines(),
        )
        self.assertEqual(f"Read {out}/session/.agents/skills/demo/SKILL.md; review {head}..HEAD.\n",
                         (out / "prompt.txt").read_text())
        self.assertEqual(["demo", "style"], sorted(os.listdir(out / "session/.agents/skills")))
        self.assertEqual(f"{self.case}/sol-high/trial\n", (out / "dest").read_text())

    def test_a_codex_review_publishes_the_message_codex_wrote_and_keeps_the_staged_skills_out_of_git_status(self):
        self.commit_trigger('---\napplyTo: "**"\n---\n\nRun final-review.\n')
        self.review_case({"AGENTS.md": "committed rules\n", "README.md": "readme\n"},
                         prompt="Read <skills>/demo/SKILL.md.\n")
        (self.case / "caller").touch()
        captured = self.tmp / "captured"
        events = "\n".join([
            '{"type":"item.completed","item":{"id":"item_0","type":"command_execution",'
            '"command":"/bin/zsh -lc \'sed -n 1,200p .agents/skills/demo/SKILL.md\'","exit_code":0}}',
            '{"type":"turn.completed","usage":{"input_tokens":1000,"cached_input_tokens":800,'
            '"output_tokens":50,"reasoning_output_tokens":20}}',
        ])

        result = self.run_with_codex(
            events=events, answer="the review\n",
            args=("--workspace", "review", "--run-name", "trial", "--keep-workspace"),
            during=f"git status --porcelain --untracked-files=all > {shlex.quote(str(captured / 'status'))}",
        )

        self.assertEqual(0, result.returncode, result.stderr)
        dest = self.case / "sol-high/trial"
        work = Path(result.stdout.splitlines()[-1])
        self.assertEqual(f"{work}/session\n", (captured / "cwd").read_text())
        self.assertEqual("", (captured / "status").read_text(), "git status in the session")
        self.assertIn('developer_instructions="committed rules\\n\\n\\n\\nRun final-review.\\n"',
                      (captured / "argv").read_text().splitlines(),
                      "the checkout's AGENTS.md, a blank line, and the trigger body, which opens with a blank line")
        self.assertEqual("the review\n", (dest / "result.md").read_text())
        metrics = re.sub(r"duration_s: \d+", "duration_s: 0", (dest / "run.txt").read_text())
        self.assertEqual(
            "harness: codex\ncost_usd: 0.00\ncost_basis: list price, short context\ntokens: 1050\ninput_tokens: 1000\ncached_input_tokens: 800\noutput_tokens: 50\nreasoning_output_tokens: 20\n"
            "turns: n/a\ntool_items: 1\nduration_s: 0\neffort: high\nmodel: gpt-6.2-sol\nskills_loaded: demo\n"
            "usage_scope: main session\nsb_index: unavailable (sb not on PATH)\nrepo_skills_disabled: 0\n"
            "session_paths_rewritten: 0\n",
            metrics,
        )
        self.assertEqual(
            [f"{git(self.repo, 'rev-parse', 'HEAD:' + SKILL).strip()} demo",
             f"{git(self.repo, 'rev-parse', 'HEAD:' + STYLE).strip()} style"],
            (dest / "skill-tree").read_text().splitlines()[:2],
        )
        self.assertFalse((dest / "tools.txt").exists(), f"{dest}/tools.txt without --audit-tools")

    def fake_sb(self, *lines: str) -> Path:
        """Put an `sb` beside the stand-in CLIs that records how the runner started it, then runs lines.

        The runner's AST_BRO_MODEL_DIR is a directory under self.tmp, which this returns.
        """
        captured = self.tmp / "captured"
        captured.mkdir(exist_ok=True)
        into = shlex.quote(str(captured))
        write(self.tmp / "bin/sb", shell_script(
            f"printf '%s\\n' \"$@\" > {into}/sb-argv", f"pwd -P > {into}/sb-cwd",
            f"printf '%s\\n' \"$AST_BRO_MODEL_DIR\" > {into}/sb-models",
            f"ls -A .agents/skills > {into}/sb-skills 2>/dev/null || : > {into}/sb-skills",
            "mkdir -p .ast-bro && touch .ast-bro/index", *lines))
        (self.tmp / "bin/sb").chmod(0o755)
        models = self.tmp / "models"
        patcher = mock.patch.dict(os.environ, {"AST_BRO_MODEL_DIR": str(models)})
        patcher.start()
        self.addCleanup(patcher.stop)
        return models

    def test_a_codex_review_gets_an_sb_index_built_before_the_skills_are_staged_and_its_model_dir(self):
        self.review_case({"README.md": "readme\n"})
        models = self.fake_sb()
        captured = self.tmp / "captured"

        result = self.run_with_codex(
            answer="the review\n", args=("--workspace", "review", "--run-name", "trial", "--keep-workspace"),
            during=f"printf '%s\\n' \"$AST_BRO_MODEL_DIR\" > {shlex.quote(str(captured / 'session-models'))}; "
                   f"git status --porcelain --untracked-files=all > {shlex.quote(str(captured / 'status'))}; "
                   f"test -f .ast-bro/index || exit 14",
        )

        self.assertEqual(0, result.returncode, result.stderr)
        work = Path(result.stdout.splitlines()[-1])
        self.assertEqual(["index", "."], (captured / "sb-argv").read_text().splitlines())
        self.assertEqual(f"{work}/session\n", (captured / "sb-cwd").read_text())
        self.assertEqual("", (captured / "sb-skills").read_text(), "skills staged when sb built the index")
        self.assertEqual(f"{models}\n", (captured / "sb-models").read_text(), "AST_BRO_MODEL_DIR of the build")
        self.assertEqual(f"{models}\n", (captured / "session-models").read_text(), "AST_BRO_MODEL_DIR of the session")
        self.assertEqual("", (captured / "status").read_text(), "git status in the session")
        self.assertIn("sb_index: built\n", (self.case / "sol-high/trial/run.txt").read_text())

    def test_a_claude_review_gets_an_sb_index_that_git_status_does_not_show_and_its_model_dir(self):
        self.review_case({"README.md": "readme\n"})
        models = self.fake_sb()
        captured = self.tmp / "captured"
        session = dict(json.loads(SESSION), modelUsage={})

        result = self.run_with_session(
            json.dumps(session), args=("--workspace", "review", "--run-name", "trial"),
            during=f"printf '%s\\n' \"$AST_BRO_MODEL_DIR\" > {shlex.quote(str(captured / 'session-models'))}; "
                   f"git status --porcelain --untracked-files=all > {shlex.quote(str(captured / 'status'))}; "
                   "test -f .ast-bro/index || exit 14",
        )

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(f"{models}\n", (captured / "session-models").read_text(), "AST_BRO_MODEL_DIR of the session")
        self.assertEqual("", (captured / "status").read_text(), "git status in the session")
        self.assertIn("sb_index: built\n", (self.case / "opus-medium/trial/run.txt").read_text())

    def test_a_review_whose_sb_index_cannot_be_built_runs_and_records_why(self):
        self.review_case({"README.md": "readme\n"})
        self.fake_sb("echo 'first line' >&2", "echo 'cannot embed' >&2", "exit 3")

        result = self.run_with_session(json.dumps(dict(json.loads(SESSION), modelUsage={})),
                                       args=("--workspace", "review", "--run-name", "trial"))

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("sb_index: unavailable (sb index exited with 3: cannot embed)\n",
                      (self.case / "opus-medium/trial/run.txt").read_text())

    def test_the_sb_model_dir_is_ast_bro_model_dir_else_the_legacy_variable_else_the_platform_cache(self):
        home = "/home/u"
        cases = [
            ("variable set", "linux", {"AST_BRO_MODEL_DIR": "/m", "XDG_CACHE_HOME": "/x"}, "/m"),
            ("both variables set", "linux", {"AST_BRO_MODEL_DIR": "/m", "AST_OUTLINE_MODEL_DIR": "/o"}, "/m"),
            ("legacy variable set", "darwin", {"AST_OUTLINE_MODEL_DIR": "/o", "XDG_CACHE_HOME": "/x"}, "/o"),
            ("macOS", "darwin", {"XDG_CACHE_HOME": "/x"}, "/home/u/Library/Caches/ast-bro/models"),
            ("Linux with XDG_CACHE_HOME", "linux", {"XDG_CACHE_HOME": "/x"}, "/x/ast-bro/models"),
            ("Linux with a relative XDG_CACHE_HOME", "linux", {"XDG_CACHE_HOME": "x"},
             "/home/u/.cache/ast-bro/models"),
            ("Linux without XDG_CACHE_HOME", "linux", {}, "/home/u/.cache/ast-bro/models"),
        ]
        for label, platform, variables, expected in cases:
            with self.subTest(label):
                environ = {name: value for name, value in os.environ.items()
                           if name not in ("AST_BRO_MODEL_DIR", "AST_OUTLINE_MODEL_DIR", "XDG_CACHE_HOME")}
                environ.update(variables, HOME=home)
                with mock.patch.dict(os.environ, environ, clear=True), \
                        mock.patch.object(runner.sys, "platform", platform):
                    self.assertEqual(Path(expected), runner.sb_model_dir())

    def test_a_codex_review_rewrites_paths_into_the_session_to_paths_in_the_checkout_and_the_staged_skills(self):
        self.review_case({"README.md": "readme\n"})

        result = self.run_with_codex(
            answer=None, args=("--workspace", "review", "--run-name", "trial"),
            during='printf "the review\\na %s/src/Foo.java:12\\nb %s/src/Bar.java\\nc [r](file://%s/README.md)\\n'
                   'd %s/.agents/skills/style/SKILL.md\\n" "$PWD" "${PWD#/private}" "$PWD" "$PWD" > "$out"',
        )

        self.assertEqual(0, result.returncode, result.stderr)
        dest = self.case / "sol-high/trial"
        self.assertEqual("the review\na src/Foo.java:12\nb src/Bar.java\nc [r](README.md)\n"
                         "d <skills>/style/SKILL.md\n", (dest / "result.md").read_text())
        self.assertIn("session_paths_rewritten: 4\n", (dest / "run.txt").read_text())

    def test_a_fixture_run_rewrites_paths_into_the_session_in_text_results_and_leaves_binary_files(self):
        session = "\n".join(map(json.dumps, [
            {"type": "system", "subtype": "init", "model": "actual-model"},
            dict(json.loads(SESSION), type="result"),
        ]))

        result = self.run_with_session(
            session, args=("--workspace", "fixtures"),
            during='mkdir results; printf "see %s/sub/x.txt\\n" "$PWD" > results/final-review.md; '
                   'printf "\\000%s/sub/x.txt" "$PWD" > results/blob.bin; pwd -P > ../session-path',
        )

        self.assertEqual(0, result.returncode, result.stderr)
        dest = self.case / "results/result-opus-medium"
        self.assertEqual("see sub/x.txt\n", (dest / "results/final-review.md").read_text())
        session_path = (self.tmp / "captured/cwd").read_text().strip()
        self.assertEqual(b"\0" + os.fsencode(session_path) + b"/sub/x.txt", (dest / "results/blob.bin").read_bytes())
        self.assertIn("session_paths_rewritten: 1\n", (dest / "run.txt").read_text())

    def test_paths_into_the_temporary_directory_are_rewritten_in_each_spelling(self):
        work = Path("/private/var/folders/ab/T/run_skill_case-x1")
        cases = [
            ("/private/var/folders/ab/T/run_skill_case-x1/session/src/Foo.java:12", "src/Foo.java:12"),
            ("/var/folders/ab/T/run_skill_case-x1/session/src/Foo.java", "src/Foo.java"),
            ("file:///private/var/folders/ab/T/run_skill_case-x1/session/docs/a.md", "docs/a.md"),
            ("file:///var/folders/ab/T/run_skill_case-x1/session/docs/a.md", "docs/a.md"),
            ("ran in /var/folders/ab/T/run_skill_case-x1/session, then", "ran in ., then"),
            ("ran in /var/folders/ab/T/run_skill_case-x1/session.", "ran in .."),
            ("/var/folders/ab/T/run_skill_case-x1/skills/demo/SKILL.md", "<skills>/demo/SKILL.md"),
            ("/var/folders/ab/T/run_skill_case-x1/handover/notes.md", "<handover>/notes.md"),
            ("--- /var/folders/ab/T/run_skill_case-x1/fixtures/input.txt", "--- input.txt"),
            ("/var/folders/ab/T/run_skill_case-x1/session.jsonl", "/var/folders/ab/T/run_skill_case-x1/session.jsonl"),
            ("/var/folders/ab/T/run_skill_case-x1/out/run.txt", "/var/folders/ab/T/run_skill_case-x1/out/run.txt"),
            ("/var/folders/ab/T/run_skill_case-x2/session/a", "/var/folders/ab/T/run_skill_case-x2/session/a"),
        ]
        for text, expected in cases:
            with self.subTest(text):
                path = self.tmp / "result.md"
                path.write_text(text)

                count = runner.rewrite_session_paths(work, [path])

                self.assertEqual((expected, int(text != expected)), (path.read_text(), count))

    def test_a_file_that_is_not_utf8_text_keeps_its_paths(self):
        work = Path("/private/var/folders/ab/T/run_skill_case-x1")
        for label, data in (("NUL byte", b"\0/var/folders/ab/T/run_skill_case-x1/session/a"),
                            ("Latin-1", b"\xe9 /var/folders/ab/T/run_skill_case-x1/session/a")):
            with self.subTest(label):
                path = self.tmp / "blob"
                path.write_bytes(data)

                count = runner.rewrite_session_paths(work, [path])

                self.assertEqual((data, 0), (path.read_bytes(), count))

    def test_a_codex_review_audit_lists_each_command_and_flags_those_that_reach_outside_the_case_inputs(self):
        self.review_case({"README.md": "readme\n"})
        events = "\n".join([
            '{"type":"item.completed","item":{"id":"item_0","type":"command_execution",'
            '"command":"/bin/zsh -lc \'cat .agents/skills/demo/SKILL.md README.md\'","exit_code":0}}',
            '{"type":"item.completed","item":{"id":"item_1","type":"command_execution",'
            '"command":"/bin/zsh -lc \'cat /etc/hosts\'","exit_code":0}}',
            '{"type":"item.completed","item":{"id":"item_2","type":"command_execution",'
            '"command":"/bin/zsh -lc \'git log --oneline 2>/dev/null\'","exit_code":0}}',
            '{"type":"item.completed","item":{"id":"item_3","type":"file_change",'
            '"changes":[{"path":"README.md","kind":"update"}],"status":"failed"}}',
            '{"type":"turn.completed","usage":{"input_tokens":1,"cached_input_tokens":0,'
            '"output_tokens":1,"reasoning_output_tokens":0}}',
        ])

        result = self.run_with_codex(events=events, args=("--workspace", "review", "--audit-tools"))

        self.assertEqual(0, result.returncode, result.stderr)
        dest = self.case / "sol-high"
        self.assertEqual(
            ("Bash: cat .agents/skills/demo/SKILL.md README.md\nBash: cat /etc/hosts\nBash: git log --oneline"
             " 2>/dev/null\nfile_change: README.md\n",
             "Bash: cat /etc/hosts\nfile_change: README.md\n"),
            ((dest / "tools.txt").read_text(), (dest / "access.txt").read_text()),
        )

    def test_a_codex_review_of_a_checkout_with_its_own_agents_skills_disables_them_and_stages_the_skills_in_home(self):
        self.review_case({".agents/skills/demo/SKILL.md": "the repository's demo\n",
                          ".agents/skills/group/nested/SKILL.md": "a nested skill\n",
                          ".agents/skills/demo/notes.md": "not a skill\n", "README.md": "readme\n"},
                         prompt="Read <skills>/demo/SKILL.md.\n")
        captured = self.tmp / "captured"

        result = self.run_with_codex(
            answer="the review\n", args=("--workspace", "review", "--run-name", "trial", "--keep-workspace"),
            during=f"ls -A \"$HOME/.agents/skills\" > {shlex.quote(str(captured / 'staged'))}; "
                   f"git status --porcelain --untracked-files=all > {shlex.quote(str(captured / 'status'))}; "
                   f"{{ git check-ignore -q .agents/skills/new/SKILL.md && echo hidden || echo shown; }}"
                   f" > {shlex.quote(str(captured / 'new-skill'))}; "
                   f"printf 'see %s/.agents/skills/demo/SKILL.md\\n' \"$PWD\" > \"$out\"; "
                   # The staged style, read from HOME, is loaded; the checkout's own demo is not the staged one.
                   """printf '{"type":"item.completed","item":{"id":"i8","type":"command_execution","""
                   """"command":"cat %s/.agents/skills/style/SKILL.md","exit_code":0}}\\n' "$HOME"; """
                   """printf '{"type":"item.completed","item":{"id":"i9","type":"command_execution","""
                   """"command":"cat .agents/skills/demo/SKILL.md","exit_code":0}}\\n'""",
        )

        self.assertEqual(0, result.returncode, result.stderr)
        work = Path(result.stdout.splitlines()[-1])
        repo_skills = work / "session/.agents/skills"
        self.assertIn(f'skills.config=[{{path = "{repo_skills}/demo/SKILL.md", enabled = false}},'
                      f' {{path = "{repo_skills}/group/nested/SKILL.md", enabled = false}}]',
                      (captured / "argv").read_text().splitlines())
        self.assertEqual(f"{work}/home\n", (captured / "home").read_text(), "the session's HOME")
        self.assertEqual("demo\nstyle\n", (captured / "staged").read_text(), "the skills in the session's HOME")
        self.assertEqual("the repository's demo\n", (repo_skills / "demo/SKILL.md").read_text())
        self.assertEqual(f"Read {work}/home/.agents/skills/demo/SKILL.md.\n", (captured / "stdin").read_text())
        self.assertEqual("", (captured / "status").read_text(), "git status in the session")
        self.assertIn("repo_skills_disabled: 2\n", (self.case / "sol-high/trial/run.txt").read_text())
        self.assertIn("\nskills_loaded: style\n", (self.case / "sol-high/trial/run.txt").read_text())
        self.assertEqual("shown\n", (captured / "new-skill").read_text(), "a new file in the checkout's .agents/skills")
        self.assertEqual("see .agents/skills/demo/SKILL.md\n", (self.case / "sol-high/trial/result.md").read_text(),
                         "a link to the checkout's own skill")

    def test_a_codex_review_of_a_checkout_with_codex_skills_disables_them_and_stages_the_skills_in_the_checkout(self):
        self.review_case({".codex/skills/demo/SKILL.md": "the repository's demo\n", "README.md": "readme\n"},
                         prompt="Read <skills>/style/SKILL.md.\n")
        captured = self.tmp / "captured"

        result = self.run_with_codex(
            answer="the review\n", args=("--workspace", "review", "--run-name", "trial", "--keep-workspace"),
            during=f"ls -A .agents/skills > {shlex.quote(str(captured / 'staged'))}; "
                   f"git status --porcelain --untracked-files=all > {shlex.quote(str(captured / 'status'))}",
        )

        self.assertEqual(0, result.returncode, result.stderr)
        work = Path(result.stdout.splitlines()[-1])
        self.assertIn(f'skills.config=[{{path = "{work}/session/.codex/skills/demo/SKILL.md", enabled = false}}]',
                      (captured / "argv").read_text().splitlines())
        self.assertEqual("demo\nstyle\n", (captured / "staged").read_text(), "the skills in the checkout's .agents/skills")
        self.assertEqual(f"Read {work}/session/.agents/skills/style/SKILL.md.\n", (captured / "stdin").read_text())
        self.assertEqual("", (captured / "status").read_text(), "git status in the session")
        self.assertIn("repo_skills_disabled: 1\n", (self.case / "sol-high/trial/run.txt").read_text())

    def test_a_codex_review_of_a_checkout_with_a_link_in_its_agents_skills_is_refused_before_starting_codex(self):
        self.review_case({"skill/SKILL.md": "a skill behind a link\n"}, links={".agents/skills/linked": "../../skill"})

        result = self.run_with_codex(args=("--workspace", "review"))

        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertIn("/session/.agents/skills/linked in .agents/skills", result.stderr)
        self.assertFalse((self.tmp / "captured/argv").exists(), "the run started codex")

    def test_codex_cost_prices_uncached_cached_and_output_tokens_of_every_turn(self):
        # gpt-6.1-terra: $1 per million uncached input, $0.05 cached, $5 output. Turn one: 600000 uncached, 400000
        # cached, 100000 output, $1.12; turn two: 2000000 cached only, $0.10.
        events = [
            {"type": "turn.completed", "usage": {"input_tokens": 1_000_000, "cached_input_tokens": 400_000,
                                                 "output_tokens": 100_000, "reasoning_output_tokens": 0}},
            {"type": "turn.completed", "usage": {"input_tokens": 2_000_000, "cached_input_tokens": 2_000_000,
                                                 "output_tokens": 0, "reasoning_output_tokens": 0}},
        ]
        args = argparse.Namespace(effort="high", model="gpt-6.1-terra")

        metrics = runner.codex_metrics(events, args, 0)

        self.assertIn("cost_usd: 1.22\ncost_basis: list price, short context\n", metrics)

    def test_codex_cost_is_unknown_for_a_model_the_price_table_does_not_list(self):
        events = [{"type": "turn.completed", "usage": {"input_tokens": 10, "cached_input_tokens": 0,
                                                       "output_tokens": 10, "reasoning_output_tokens": 0}}]
        args = argparse.Namespace(effort="high", model="gpt-unlisted")

        self.assertIn("cost_usd: n/a\ncost_basis: n/a\n", runner.codex_metrics(events, args, 0))

    def test_toml_string_gives_codex_the_instructions_byte_for_byte(self):
        text = 'a "quoted" rule\\path\n\ttabbed \x7f \x01 \u00e9 \U0001f600\n'

        value = runner.toml_string(text.encode(), Path("instructions.md"))

        self.assertEqual(text, tomllib.loads(f"x = {value}")["x"])

    def test_toml_string_refuses_instructions_that_are_not_utf_8(self):
        with self.assertRaises(skill_tree.Refusal) as raised:
            runner.toml_string(b"rule \xff", Path("instructions.md"))
        self.assertEqual("instructions.md is not UTF-8 (byte 0xff at offset 5), and codex takes developer"
                         " instructions as text", str(raised.exception))

    def test_a_codex_session_without_a_login_file_gets_an_empty_codex_home(self):
        (self.codex_home / "auth.json").unlink()

        result = self.run_with_codex()

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("", (self.tmp / "captured/codex-home-files").read_text())
        self.assertFalse((self.codex_home / "auth.json").exists())

    def test_a_codex_run_refuses_a_temporary_directory_inside_a_checkout_before_starting_codex(self):
        for kind, make in {"a directory": Path.mkdir, "a linked worktree's file": lambda p: write(p, "gitdir: x\n")}.items():
            with self.subTest(kind):
                checkout = self.tmp / f"checkout-{len(kind)}"
                temp = checkout / "tmp"
                temp.mkdir(parents=True)
                make(checkout / ".git")

                result = self.run_codex_without_session(temp)

                self.assertNotEqual(0, result.returncode, result.stdout)
                self.assertIn(f"The temporary directory {temp} is inside the checkout {checkout}", result.stderr)
                self.assertEqual([], [n for n in os.listdir(temp) if n.startswith("run_skill_case-")])

    def test_a_codex_run_accepts_a_temporary_directory_beside_codex_and_agents_files(self):
        home = self.tmp / "home"
        temp = home / "tmp"
        temp.mkdir(parents=True)
        for name in (".codex", ".agents", "AGENTS.md"):
            write(home / name / "x" if name.startswith(".") else home / name, "x\n")

        result = self.run_codex_without_session(temp)

        self.assertIn("cannot start codex", result.stderr)

    def run_codex_without_session(self, temp: Path):
        """Run --harness codex with TMPDIR=temp and no codex on PATH."""
        env = dict(os.environ, PATH=stand_in_path(self.claude_ran.parent), TMPDIR=str(temp),
                   CODEX_HOME=str(self.codex_home))
        return self.run_script("--harness", "codex", "--effort", "high", str(self.case), "gpt-6.2-sol", "result",
                               env=env)

    def test_a_codex_session_with_one_zero_usage_turn_records_the_tokens_of_the_others(self):
        zero = ('{"type":"turn.completed","usage":{"input_tokens":0,"cached_input_tokens":0,'
                '"cache_write_input_tokens":0,"output_tokens":0,"reasoning_output_tokens":0}}')

        result = self.run_with_codex(events=f"{CODEX_EVENTS}\n{zero}")

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertRegex((self.case / "sol-high/result.run.txt").read_text(),
                         r"\ntokens: 1050\ninput_tokens: 1000\ncached_input_tokens: 800\noutput_tokens: 50\nreasoning_output_tokens: 20\n")

    def test_a_signal_during_a_codex_session_keeps_its_output(self):
        interrupt = "printf partial; kill -TERM $PPID; sleep 10"

        result = self.run_with_codex(during=interrupt)

        self.assertEqual(-signal.SIGTERM, result.returncode, result.stderr)
        kept = re.search(r"the session's output is in (.*)", result.stderr)
        self.assertIsNotNone(kept, result.stderr)
        self.addCleanup(shutil.rmtree, kept.group(1), True)
        self.assertEqual("partial", (Path(kept.group(1)) / "session.jsonl").read_text())
        self.assertFalse((self.case / "sol-high").exists(), "the run wrote a result")

    def test_a_signal_during_a_codex_session_stops_the_child_that_runs_the_session(self):
        """The npm launcher of Codex runs the session in a child on some Node versions and forwards no SIGKILL."""
        child_pid = self.tmp / "child.pid"
        # The child holds none of the runner's pipes, which would keep the test waiting until it exits.
        interrupt = (f"sleep 30 </dev/null >/dev/null 2>&1 & echo $! > {shlex.quote(str(child_pid))};"
                     " kill -TERM $PPID; wait")

        result = self.run_with_codex(during=interrupt)

        self.assertEqual(-signal.SIGTERM, result.returncode, result.stderr)
        kept = re.search(r"the session's output is in (.*)", result.stderr)
        self.assertIsNotNone(kept, result.stderr)
        self.addCleanup(shutil.rmtree, kept.group(1), True)
        child = int(child_pid.read_text())
        self.addCleanup(kill_if_running, child)
        # The killed child is reparented to init, which reaps it a moment later.
        with deadline(5):
            while True:
                try:
                    os.kill(child, 0)
                except ProcessLookupError:
                    break
                time.sleep(0.05)

    def test_a_codex_that_cannot_be_started_ends_the_run_in_one_line(self):
        env = dict(os.environ, PATH=stand_in_path(self.tmp / "empty-bin"), TMPDIR=str(self.tmp),
                   CODEX_HOME=str(self.codex_home))

        result = self.run_script("--harness", "codex", "--effort", "high", str(self.case), "gpt-6.2-sol", "r",
                                 env=env)

        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertNotIn("Traceback", result.stderr)
        self.assertIn("cannot start codex: [Errno 2] No such file or directory: 'codex'", result.stderr)
        self.assertEqual([], [n for n in os.listdir(self.tmp) if n.startswith("run_skill_case-")])

    def test_a_codex_run_that_names_no_effort_runs_codex_at_high(self):
        result = self.run_with_codex(args=())

        self.assertEqual(0, result.returncode, result.stderr)
        argv = (self.tmp / "captured/argv").read_text().splitlines()
        self.assertIn('model_reasoning_effort="high"', argv)
        self.assertEqual(["prompt.md", "sol-high"], sorted(os.listdir(self.case)))
        run_txt = (self.case / "sol-high/result.run.txt").read_text()
        self.assertTrue(run_txt.endswith("effort: high\nmodel: gpt-6.2-sol\n"), run_txt)

    def run_with_codex(self, events: str = CODEX_EVENTS, answer: str | None = "drafted text\n\n",
                       status: int = 0, during: str = "", args: tuple[str, ...] = ("--effort", "high")):
        """Run the script with --harness codex and a `codex` on PATH that prints events and exits with status.

        The stand-in writes answer, unless it is None, to the file after -o. It
        records its arguments, standard input, working directory, HOME, and the
        files of CODEX_HOME under self.tmp/captured/, then runs the shell
        commands in during. The runner's CODEX_HOME is self.codex_home.
        """
        bin_dir = self.tmp / "bin"
        captured = self.tmp / "captured"
        captured.mkdir(exist_ok=True)
        into = shlex.quote(str(captured))
        write_answer = [] if answer is None else ["cat > \"$out\" <<'EOF'", answer.rstrip("\n"), "", "", "EOF"]
        write(
            bin_dir / "codex",
            shell_script(f"printf '%s\\n' \"$@\" > {into}/argv", f"cat > {into}/stdin", f"pwd -P > {into}/cwd",
                         f"printf '%s\\n' \"$HOME\" > {into}/home", f"ls -A \"$HOME\" > {into}/home-files",
                         f"ls -A \"$CODEX_HOME\" > {into}/codex-home-files",
                         f'echo "ZDOTDIR=$ZDOTDIR BASH_ENV=$BASH_ENV ENV=$ENV" > {into}/shell-startup',
                         "python3 -c 'import os; print(*sorted(n for n in os.environ if n.startswith(\"XDG_\")))'"
                         f" > {into}/xdg",
                         f"cat \"$CODEX_HOME/auth.json\" > {into}/auth",
                         'for a; do [ "$prev" = -o ] && out=$a; prev=$a; done',
                         *write_answer, during, "cat <<'EOF'", events, "EOF", f"exit {status}"),
        )
        (bin_dir / "codex").chmod(0o755)
        env = dict(os.environ, PATH=stand_in_path(bin_dir), TMPDIR=str(self.tmp), CODEX_HOME=str(self.codex_home),
                   ZDOTDIR=str(self.tmp), BASH_ENV=str(self.tmp / "bashrc"), ENV=str(self.tmp / "shrc"),
                   XDG_CACHE_HOME=str(self.tmp / "cache"), XDG_CONFIG_HOME=str(self.tmp / "config"),
                   XDG_DATA_HOME=str(self.tmp / "data"))
        return self.run_script("--harness", "codex", "--rev", "HEAD", *args, str(self.case), "gpt-6.2-sol", "result",
                               env=env, effort=None)

    def run_with_session(self, session: str, effort: str | None = "medium", args: tuple[str, ...] = (),
                         during: str = "", status: int = 0, environ: dict[str, str] | None = None,
                         revision: str | None = "HEAD", out_name: str = "result"):
        """Run the script with a `claude` on PATH that prints session and exits with status.

        The stand-in writes its arguments, one per line, its standard input,
        and its working directory to self.tmp/captured/, then runs the shell
        commands in during. environ adds to the script's environment; effort sets $EFFORT, or leaves it
        unset for None.
        """
        bin_dir = self.tmp / "bin"
        captured = self.tmp / "captured"
        captured.mkdir(exist_ok=True)
        into = shlex.quote(str(captured))
        write(
            bin_dir / "claude",
            shell_script(f"printf '%s\\n' \"$@\" > {into}/argv", f"cat > {into}/stdin", f"pwd -P > {into}/cwd",
                         during, "cat <<'EOF'", session, "EOF", f"exit {status}"),
        )
        (bin_dir / "claude").chmod(0o755)
        env = dict(os.environ, PATH=stand_in_path(bin_dir))
        # The runner keeps its temporary directory when the session fails.
        env["TMPDIR"] = str(self.tmp)
        env.update(environ or {})
        pin = ("--rev", revision) if revision else ()
        return self.run_script(*pin, *args, str(self.case), "opus", out_name, env=env, effort=effort)


def kill_if_running(pid: int) -> None:
    with contextlib.suppress(ProcessLookupError):
        os.kill(pid, signal.SIGKILL)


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
        self.tmp = Path(tmp.name).resolve()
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

    def test_failed_nested_publication_can_retry_the_same_destination(self):
        self.case.mkdir()
        for relative in ("nested/output.txt", "nested/deeper/output.txt"):
            with self.subTest(relative=relative):
                out = self.tmp / Path(relative).parent.name
                write(out / relative, "nested output\n")
                dest = self.case / out.name

                with mock.patch.object(runner.os, "write", side_effect=OSError(errno.ENOSPC, "disk full")):
                    with self.assertRaises(OSError) as raised:
                        runner.write_output(self.case, dest, out, fresh=True)

                self.assertEqual(str(dest / relative), raised.exception.filename)
                self.assertEqual({}, tree_state(dest))
                runner.write_output(self.case, dest, out, fresh=True)
                self.assertEqual("nested output\n", (dest / relative).read_text())
                with self.assertRaisesRegex(runner.Refusal, "already holds results"):
                    runner.write_output(self.case, dest, out, fresh=True)
                self.assertEqual("nested output\n", (dest / relative).read_text())

    def test_fresh_publication_refuses_a_result_that_appears_after_the_empty_check(self):
        dest = self.case / "opus"
        write(dest / "result.md", "committed result\n")
        listdir = os.listdir

        def empty_destination(path):
            # The check sees the destination as it was before a Git checkout restored result.md.
            return [] if isinstance(path, int) else listdir(path)

        with mock.patch.object(runner.os, "listdir", side_effect=empty_destination):
            with self.assertRaises(FileExistsError) as raised:
                runner.write_output(self.case, dest, self.out, fresh=True)

        self.assertEqual(str(dest / "result.md"), raised.exception.filename)
        self.assertEqual("committed result\n", (dest / "result.md").read_text())
        self.assertEqual("drafted text\n", (self.out / "result.md").read_text())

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


class GradleLaunchTest(unittest.TestCase):
    def test_build_report_reads_sibling_xml_and_keeps_process_diagnostics(self):
        config = gradle_runner.GradleConfig(":test", "src", "build/reports", ".java", ("BrokenTest", "ValidTest"))
        for problem, broken_xml, reason in (
            ("truncated XML", "<testsuite>", "no element found"),
            ("unknown encoding", '<?xml version="1.0" encoding="unknown-codec"?><testsuite/>', "unknown encoding"),
            ("unsupported encoding", '<?xml version="1.0" encoding="shift_jis"?><testsuite/>',
             "multi-byte encodings are not supported"),
            ("report is a directory", None, "expected a regular file"),
        ):
            for status in (0, 7):
                with self.subTest(problem=problem, exit_status=status), TemporaryDirectory() as scratch:
                    work = Path(scratch)
                    reports = work / "session/build/reports"
                    broken_report = reports / "TEST-BrokenTest.xml"
                    if broken_xml is None:
                        broken_report.mkdir(parents=True)
                    else:
                        write(broken_report, broken_xml)
                    write(reports / "TEST-ValidTest.xml", '<testsuite><testcase name="passes"/></testsuite>')
                    log = work / "build-fix.log"
                    write(log, "Gradle output\n")

                    summary = gradle_runner.GradleTests(work, [], config).summarize("fix", status, log)

                    self.assertIn("on the fix: 1 tests ran, 0 failed\n", summary)
                    self.assertIn(f"Gradle exited with {status}.\n", summary)
                    self.assertIn("Cannot read Gradle test report build/reports/TEST-BrokenTest.xml", summary)
                    self.assertIn(reason, summary)
                    self.assertIn("Gradle output\n", summary)

    def test_build_summary_reports_a_dangling_xml_link_and_reads_a_valid_link(self):
        classes = ("DanglingTest", "ReadableTest")
        config = gradle_runner.GradleConfig(":test", "src", "build/reports", ".java", classes)
        with TemporaryDirectory() as scratch:
            work = Path(scratch)
            reports = work / "session/build/reports"
            write(reports / "readable.xml", '<testsuite><testcase name="passes"/></testsuite>')
            (reports / "TEST-DanglingTest.xml").symlink_to("missing.xml")
            (reports / "TEST-ReadableTest.xml").symlink_to("readable.xml")
            log = work / "build-fix.log"
            write(log, "Gradle output\n")

            summary = gradle_runner.GradleTests(work, [], config).summarize("fix", 0, log)

            self.assertIn("on the fix: 1 tests ran, 0 failed\n", summary)
            self.assertIn("Cannot read Gradle test report build/reports/TEST-DanglingTest.xml", summary)
            self.assertIn("Gradle output\n", summary)

    def test_build_report_keeps_exit_diagnostics_when_tests_fail(self):
        config = gradle_runner.GradleConfig(":test", "src", "build/reports", ".java", ("FailingTest",))
        with TemporaryDirectory() as scratch:
            work = Path(scratch)
            write(work / "session/build/reports/TEST-FailingTest.xml",
                  '<testsuite><testcase name="checksCase"><failure/></testcase></testsuite>')
            log = work / "build-base.log"
            write(log, "Gradle output\n")

            summary = gradle_runner.GradleTests(work, [], config).summarize("base", 7, log)

            self.assertEqual(
                "on the base: 1 tests ran, 1 failed\n"
                "  Gradle exited with 7.\n  FailingTest.checksCase\n  Gradle output\n",
                summary,
            )

    def test_gradle_cleanup_refuses_to_cross_a_symlinked_report_parent(self):
        config = gradle_runner.GradleConfig(":test", "src", "build/reports", ".java", ("ExampleTest",))
        with TemporaryDirectory() as scratch:
            work = Path(scratch)
            session = work / "session"
            session.mkdir()
            existing = work / "outside/reports/other.txt"
            write(existing, "Outside report\n")
            (session / "build").symlink_to(work / "outside")

            summary = gradle_runner.GradleTests(work, [], config).run("base")

            self.assertEqual(
                "on the base: Gradle skipped because clearing test reports failed.\n"
                f"  {session / 'build'} must be a directory without symlinks before clearing test reports\n",
                summary,
            )
            self.assertEqual("Outside report\n", existing.read_text())
            self.assertFalse((work / "build-base.log").exists(), str(work / "build-base.log"))

    def test_build_report_records_wrapper_startup_errors(self):
        config = gradle_runner.read_gradle_config(REPO_ROOT / "research/test-authoring/cases/gradle-calcite.json")
        for failure, script, mode, status, error in (
            ("missing wrapper", None, None, 127, os.strerror(errno.ENOENT)),
            ("missing interpreter", "#!{missing_interpreter}\n", 0o755, 127, os.strerror(errno.ENOENT)),
            ("nonexecutable wrapper", "#!/bin/sh\n", 0o644, 126, os.strerror(errno.EACCES)),
        ):
            with self.subTest(failure=failure), TemporaryDirectory() as scratch:
                work = Path(scratch)
                session = work / "session"
                session.mkdir()
                wrapper = session / "gradlew"
                if script is not None:
                    write(wrapper, script.format(missing_interpreter=work / "missing-interpreter"))
                    wrapper.chmod(mode)
                build = gradle_runner.GradleTests(work, [], config)

                report = build.run("fix")

                self.assertEqual(
                    "on the fix: no test results were available\n"
                    f"  Gradle exited with {status}.\n"
                    f"  Cannot start ./gradlew in {session} ({error})\n",
                    report,
                )


class ReviewAuditTest(unittest.TestCase):
    def test_audit_flags_a_path_it_cannot_resolve_and_accepts_a_missing_session_path(self):
        with TemporaryDirectory() as scratch:
            session = Path(scratch).resolve() / "session"
            session.mkdir()
            for path in ("~no-such-user-for-the-audit/notes.md", "invalid\0name"):
                with self.subTest(path=path):
                    self.assertTrue(
                        review_runner.needs_review("Read", {"file_path": path}, session, Path(scratch) / "skills"),
                        repr(path),
                    )
            self.assertFalse(
                review_runner.needs_review("Read", {"file_path": "missing.md"}, session, Path(scratch) / "skills"),
            )


class ScriptSourceTest(unittest.TestCase):
    """Check that the fixtures use only Claude stand-ins."""

    def test_every_path_a_test_starts_a_process_with_comes_from_stand_in_path(self):
        source = Path(__file__).read_text(encoding="utf-8")
        module = ast.parse(source)
        allowed = {n for n in module.body if isinstance(n, ast.FunctionDef) and n.name in ("setUpModule",
                                                                                          "tearDownModule")}
        inside_allowed = {id(node) for function in allowed for node in ast.walk(function)}
        found = []
        for node in ast.walk(module):
            values = []
            if isinstance(node, ast.keyword) and node.arg == "PATH":
                values.append(node.value)
            elif isinstance(node, ast.Dict):
                values += [v for k, v in zip(node.keys, node.values)
                           if isinstance(k, ast.Constant) and k.value == "PATH"]
            elif (isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Store)
                  and isinstance(node.slice, ast.Constant) and node.slice.value == "PATH"
                  and id(node) not in inside_allowed):
                found.append(f"line {node.lineno}: {ast.get_source_segment(source, node)}")
            for value in values:
                if not (isinstance(value, ast.Call) and getattr(value.func, "id", "") == "stand_in_path"):
                    found.append(f"line {value.lineno}: {ast.get_source_segment(source, value)}")
        self.assertEqual([], found, "a PATH not built by stand_in_path() can reach an installed claude")

    def test_no_claude_is_on_the_path_of_the_tests(self):
        self.assertIsNone(shutil.which("claude"), os.environ["PATH"])
        self.assertIsNone(shutil.which("codex"), os.environ["PATH"])


class ParseArgsTest(unittest.TestCase):
    def parse(self, *argv: str, environ: dict | None = None):
        return runner.parse_args(list(argv), {"EFFORT": "medium"} if environ is None else environ)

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

    def test_a_run_that_names_no_effort_takes_the_default_of_its_harness(self):
        for harness, model, result_dir in (("claude", "opus", "opus-medium"),
                                           ("codex", "gpt-6.2-sol", "sol-high")):
            for environ in ({}, {"EFFORT": ""}):
                with self.subTest(harness=harness, environ=environ):
                    args = self.parse("--skill", SKILL, "--harness", harness, "case", model, "result",
                                      environ=environ)
                    self.assertEqual(result_dir, args.result_dir)

    def test_the_result_directory_names_the_class_of_a_codex_model_id(self):
        for harness, model, result_dir in (("codex", "gpt-6.2-sol", "sol-high"),
                                           ("codex", "gpt-6-luna", "luna-high"),
                                           ("codex", "gpt-6.1-terra", "terra-high"),
                                           ("codex", "gpt-5.1-codex-mini", "codex-mini-high"),
                                           ("codex", "gpt-6.2-sol-2026-11-01", "sol-high"),
                                           ("codex", "gpt-5-2025-08-07", "gpt-5-2025-08-07-high"),
                                           ("codex", "gpt-6--sol", "gpt-6--sol-high"),
                                           ("codex", "o4-mini", "o4-mini-high"),
                                           ("claude", "opus", "opus-medium"),
                                           ("claude", "gpt-6.2-sol", "gpt-6.2-sol-medium"),
                                           ("claude", "claude-opus-5-5", "claude-opus-5-5-medium")):
            with self.subTest(harness=harness, model=model):
                args = self.parse("--skill", SKILL, "--harness", harness, "case", model, "result", environ={})
                self.assertEqual(result_dir, args.result_dir)

    def test_companion_and_no_companion_exclude_each_other(self):
        with contextlib.redirect_stderr(io.StringIO()) as stderr, self.assertRaises(SystemExit):
            self.parse("--skill", SKILL, "--companion", STYLE, "--no-companion", "case", "opus", "result")
        self.assertIn("not allowed with argument", stderr.getvalue())

    def test_codex_refuses_a_repository_workspace_naming_it(self):
        with contextlib.redirect_stderr(io.StringIO()) as stderr, self.assertRaises(SystemExit):
            self.parse("--skill", SKILL, "--harness", "codex", "--effort", "high", "--workspace", "repository",
                       "case", "gpt-6.2-sol", "result")
        self.assertIn("--workspace repository runs with --harness claude only", stderr.getvalue())

    def test_codex_accepts_a_review_workspace_with_the_tool_audit(self):
        args = self.parse("--skill", SKILL, "--harness", "codex", "--workspace", "review", "--audit-tools",
                          "case", "gpt-6.2-sol", "result", environ={})
        self.assertEqual(("review", True, "sol-high"), (args.workspace, args.audit_tools, args.result_dir))

    def test_codex_refuses_the_options_only_claude_serves(self):
        cases = {
            "--artifact": (("--artifact=-x.md=x.md",), "--artifact needs a session that writes files"),
            "--require-multiple-turns": (("--require-multiple-turns",), "codex exec reports no turn count"),
            "--language": (("--language", "German"), "--language sets Claude's response language"),
        }
        for name, (option, message) in cases.items():
            with self.subTest(name), contextlib.redirect_stderr(io.StringIO()) as stderr, \
                    self.assertRaises(SystemExit):
                self.parse("--skill", SKILL, "--harness", "codex", "--effort", "high", *option,
                           "case", "gpt-6.2-sol", "result")
            self.assertIn(message, stderr.getvalue())

    def test_codex_takes_the_effort_from_the_environment(self):
        args = self.parse("--skill", SKILL, "--harness", "codex", "case", "gpt-6.2-sol", "result",
                          environ={"EFFORT": "xhigh"})
        self.assertEqual("sol-xhigh", args.result_dir)

    def test_an_effort_that_leaves_the_result_directory_is_refused(self):
        for harness, model, effort in (("codex", "gpt-6.2-sol", "high/../x"), ("codex", "gpt-6.2-sol", "../high"),
                                       ("claude", "opus", "../high")):
            with self.subTest(harness=harness, effort=effort):
                with contextlib.redirect_stderr(io.StringIO()) as stderr, self.assertRaises(SystemExit):
                    self.parse("--skill", SKILL, "--harness", harness, "--effort", effort, "case", model, "result")
                self.assertIn(f"--effort names the directory <class>-<effort> the run writes; got {effort!r}",
                              stderr.getvalue())

    def test_claude_results_go_to_a_directory_named_for_model_and_effort(self):
        args = self.parse("--skill", SKILL, "--effort", "high", "case", "opus", "result")
        self.assertEqual(("opus-high", "English"), (args.result_dir, args.language))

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
                    "model must be a single file name, since it names the directory <case>/<class>-<effort>/ the run writes",
                    stderr.getvalue(),
                )

    def test_skill_is_required(self):
        with contextlib.redirect_stderr(io.StringIO()) as stderr, self.assertRaises(SystemExit):
            self.parse("case", "opus", "result")
        self.assertIn("--skill", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
