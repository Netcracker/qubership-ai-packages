"""Prepare and collect fixture and Git workspaces for skill cases."""

from __future__ import annotations

import json
import os
import re
import shutil
import stat
import subprocess
from pathlib import Path

from skill_case_gradle import GradleConfig, GradleTests
from skill_tree import Refusal


def workspace_git(workspace: Path, *args: str) -> bytes:
    env = dict(os.environ, GIT_NO_REPLACE_OBJECTS="1")
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE",
                 "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE"):
        env.pop(name, None)
    # A session can write .git/config; core.fsmonitor there would run a program from ls-files.
    return subprocess.run(["git", "-c", "core.hooksPath=" + os.devnull, "-c", "core.fsmonitor=false", *args],
                          cwd=workspace, env=env, check=True, stdout=subprocess.PIPE).stdout


def prepare_fixtures(case: Path, work: Path, *, dry_run: bool, skills_root: str = ".claude") -> None:
    """Copy files/ into work/session/, make it a Git repository, and run the case's build.sh there.

    skills_root names the session subdirectory the runner stages skills in; Git ignores it.
    """
    session = work / "session"
    fixtures = case / "files"
    if fixtures.is_dir():
        snapshot = work / "fixtures"
        shutil.copytree(fixtures, snapshot, symlinks=True)
        shutil.copytree(snapshot, session, dirs_exist_ok=True, symlinks=True)
    if dry_run:
        return
    workspace_git(session, "init", "-q")
    exclude = session / ".git/info/exclude"
    exclude.parent.mkdir(exist_ok=True)
    with exclude.open("a", encoding="utf-8") as file:
        file.write(f"\n/{skills_root}/\n")
    setup = case / "build.sh"
    if setup.is_file() and os.access(setup, os.X_OK):
        subprocess.run([setup, session], cwd=session, check=True)


def commit_id(path: Path) -> str:
    value = path.read_text().strip()
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", value):
        raise Refusal(f"{path} must name a full commit ID")
    return value


def fetch_range(session: Path, remote: str, target: str, base: str, *, bundle: bool) -> None:
    for depth in (10, 20, 40, 80, 160, 320, 640):
        options = [] if bundle else [f"--depth={depth}"]
        workspace_git(session, "fetch", "-q", *options, "--", remote, target)
        try:
            workspace_git(session, "rev-parse", "--verify", "--quiet", f"{base}^{{commit}}")
            workspace_git(session, "merge-base", "--is-ancestor", base, "FETCH_HEAD")
        except subprocess.CalledProcessError:
            if bundle:
                break
            continue
        shallow = session / ".git/shallow"
        if not shallow.is_file():
            return
        boundary = set(shallow.read_bytes().splitlines())
        commits = workspace_git(session, "rev-list", f"{base}..FETCH_HEAD").splitlines()
        if boundary.isdisjoint(commits):
            return
    raise Refusal(f"Could not fetch the complete range from {base} to {target} from {remote}")


def prepare_repository(case: Path, work: Path, *, review: bool = False) -> None:
    session = work / "session"
    remote = (case / "repo").read_text().strip()
    bundle = (case / remote).is_file()
    if bundle:
        remote = str((case / remote).resolve())
    base = commit_id(case / "base")
    workspace_git(session, "init", "-q")
    if review:
        fetch_range(session, remote, commit_id(case / "head"), base, bundle=bundle)
    elif (case / "tag").is_file():
        target = "refs/tags/" + (case / "tag").read_text().strip()
        fetch_range(session, remote, target, base, bundle=bundle)
    else:
        options = [] if bundle else ["--depth=2"]
        workspace_git(session, "fetch", "-q", *options, "--", remote, base)
    workspace_git(session, "checkout", "-q", "--detach", "FETCH_HEAD")
    if not review and not (case / "tag").is_file():
        workspace_git(session, "apply", "--index", "--", str(case / "change.patch"))
        workspace_git(session, "-c", "user.name=Case Author", "-c", "user.email=case@example.invalid",
                      "-c", "commit.gpgSign=false", "commit", "-q", "-F", str(case / "change-message.txt"))
    (work / "case-head").write_bytes(workspace_git(session, "rev-parse", "HEAD"))
    instructions = b""
    for name in ("CLAUDE.md", "AGENTS.md"):
        path = (session / name).resolve()
        if path.is_relative_to(session) and path.is_file():
            instructions = regular_artifact(session, path)
            break
    extra = case / "instructions.md"
    if extra.is_file():
        instructions += b"\n" + extra.read_bytes()
    (work / "instructions.md").write_bytes(instructions)


def regular_artifact(root: Path, path: Path) -> bytes:
    """Read an artifact from the workspace without following links out of it."""
    status = path.lstat()
    if path.parent.resolve() != path.parent or not stat.S_ISREG(status.st_mode) or status.st_nlink != 1:
        raise Refusal(f"{path} must be a regular file inside {root}")
    return path.read_bytes()


def validate_session(result: dict, *, require_multiple_turns: bool) -> None:
    if result["is_error"]:
        raise Refusal(f"session failed: {result.get('result') or json.dumps(result)}")
    if require_multiple_turns and (turns := result["num_turns"]) < 2:
        raise Refusal(f"Claude reported a turn count of {turns}. --require-multiple-turns requires at least 2.")


def collect_fixtures(case: Path, work: Path, capture: bytes, *, require_multiple_turns: bool) -> None:
    out = work / "out"
    skills = []
    model = None
    result = None
    for line in capture.splitlines():
        event = json.loads(line)
        if event["type"] == "system" and event.get("subtype") == "init":
            model = event["model"]
        elif event["type"] == "assistant":
            for block in event["message"]["content"]:
                if block["type"] == "tool_use" and block["name"] == "Skill":
                    skills.append(block["input"]["skill"])
        elif event["type"] == "result":
            result = event
    if result is None:
        raise Refusal("Claude's transcript has no result event")
    validate_session(result, require_multiple_turns=require_multiple_turns)
    (out / "run.txt").write_text(
        f"model: {model}\ncost_usd: {result['total_cost_usd']:.2f}\n"
        f"turns: {result['num_turns']}\nduration_s: {result['duration_ms'] / 1000:.0f}\n"
        f"skills_loaded: {', '.join(skills) or 'none'}\n", encoding="utf-8"
    )
    collect_fixture_files(case, work)


def collect_fixture_files(case: Path, work: Path, skills_root: str = ".claude") -> None:
    """Copy each file the session added to work/out/, and a diff for each fixture file it changed.

    case is the copy of the case directory taken before the session; its
    ignore-artifacts file, if any, and skills_root leave files out.
    """
    session = work / "session"
    out = work / "out"
    excludes = case / "ignore-artifacts"
    args = [f"--exclude-from={excludes}"] if excludes.is_file() else []
    files = workspace_git(session, "ls-files", "-z", "--others", f"--exclude={skills_root}/", *args)
    for raw in filter(None, files.split(b"\0")):
        name = os.fsdecode(raw)
        path = session / name
        data = regular_artifact(session, path)
        original = work / "fixtures" / name
        if original.is_file():
            before = regular_artifact(work / "fixtures", original)
            if before == data:
                continue
            target = out / (name.replace("/", "_") + ".diff")
            comparison = subprocess.run(["diff", "-u", str(original), str(path)], stdout=subprocess.PIPE)
            if comparison.returncode > 1:
                comparison.check_returncode()
            data = comparison.stdout
        else:
            target = out / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as file:
            file.write(data)


def collect_repository(case: Path, work: Path, result: dict, name: str,
                       gradle: GradleConfig | None = None) -> None:
    session = work / "session"
    out = work / "out"
    base = (case / "base").read_text().strip()
    head = (work / "case-head").read_text().strip()
    production = [line.strip() for line in (case / "production-paths").read_text().splitlines() if line.strip()]
    excluded = [f":(exclude){path}" for path in production]
    workspace_git(session, "add", "-A", "-N")
    changes = workspace_git(session, "diff", "--binary", base, "--", ".", *excluded)
    if production:
        changes = workspace_git(session, "diff", "--binary", head, "--", *production) + changes
    (out / f"{name}.diff").write_bytes(changes)
    metrics = (
        f"cost_usd: {result['total_cost_usd']:.2f}\nturns: {result['num_turns']}\n"
        f"duration_s: {result['duration_ms'] // 1000}\n"
    )
    if gradle:
        ran = (session / gradle.reports).parent.is_dir()
        metrics += f"writer_ran_tests: {'yes' if ran else 'no'}\n"
        changed = workspace_git(session, "diff", "--name-only", "-z", "--diff-filter=ACMRT", base,
                                "--", gradle.sources)
        gradle_tests = GradleTests(work, os.fsdecode(changed).split("\0"), gradle)
    (out / "run.txt").write_text(metrics, encoding="utf-8")
    build = case / "build.sh"
    with (out / f"{name}-build.txt").open("wb") as report:
        if gradle:
            report.write(gradle_tests.run("fix").encode())
        else:
            run_build(build, session, report, "fix")
        if production:
            workspace_git(session, "restore", "--source", base, "--staged", "--worktree", "--", *production)
        try:
            if gradle:
                report.write(gradle_tests.run("base").encode())
            else:
                run_build(build, session, report, "base")
        finally:
            if production:
                workspace_git(session, "restore", "--source", head, "--staged", "--worktree", "--", *production)


def run_build(build: Path, session: Path, report, label: str) -> None:
    result = subprocess.run(["sh", build, session], cwd=session, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    report.write(f"on the {label} (build.sh exited with {result.returncode}):\n".encode())
    for line in result.stdout.splitlines():
        report.write(b"  " + line + b"\n")
