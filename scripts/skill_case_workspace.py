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


# The suffix of a case repository kept as the text of `git fast-export --all`, which the runner imports.
FAST_EXPORT_SUFFIX = ".fast-export"

def workspace_git(workspace: Path, *args: str, stdin: Path | None = None) -> bytes:
    env = dict(os.environ, GIT_NO_REPLACE_OBJECTS="1")
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE",
                 "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE"):
        env.pop(name, None)
    # A session can write .git/config; core.fsmonitor there would run a program from ls-files.
    with open(stdin if stdin else os.devnull, "rb") as source:
        return subprocess.run(["git", "-c", "core.hooksPath=" + os.devnull, "-c", "core.fsmonitor=false", *args],
                              cwd=workspace, env=env, check=True, stdin=source, stdout=subprocess.PIPE).stdout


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


def fetch_range(session: Path, remote: str, target: str, base: str, *, local: bool) -> None:
    for depth in (10, 20, 40, 80, 160, 320, 640):
        options = [] if local else [f"--depth={depth}"]
        workspace_git(session, "fetch", "-q", *options, "--", remote, target)
        try:
            workspace_git(session, "rev-parse", "--verify", "--quiet", f"{base}^{{commit}}")
            workspace_git(session, "merge-base", "--is-ancestor", base, "FETCH_HEAD")
        except subprocess.CalledProcessError:
            if local:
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


def prepare_repository(case: Path, work: Path, *, review: bool = False, trigger: bytes | None = None) -> None:
    """Check out the case's commit in work/session/ and write the system prompt file work/instructions.md.

    The instruction file comes from the checkout before a review case's worktree/ and staged are applied, so an
    overlay cannot put text into the system prompt. trigger, where given, follows it after a blank line.
    """
    session = work / "session"
    remote = (case / "repo").read_text().strip()
    local = (case / remote).is_file()
    imported = work / "imported.git"
    if local and remote.endswith(FAST_EXPORT_SUFFIX):
        workspace_git(work, "init", "-q", "--bare", str(imported))
        # fast-import reads and writes no file but its repository: a stream that asks for marks files is refused.
        workspace_git(imported, "fast-import", "--quiet", stdin=case / remote)
        remote = str(imported)
    elif local:
        remote = str((case / remote).resolve())
    base = commit_id(case / "base")
    workspace_git(session, "init", "-q")
    if review:
        fetch_range(session, remote, commit_id(case / "head"), base, local=local)
    elif (case / "tag").is_file():
        target = "refs/tags/" + (case / "tag").read_text().strip()
        fetch_range(session, remote, target, base, local=local)
    else:
        options = [] if local else ["--depth=2"]
        workspace_git(session, "fetch", "-q", *options, "--", remote, base)
    workspace_git(session, "checkout", "-q", "--detach", "FETCH_HEAD")
    if imported.exists():
        shutil.rmtree(imported)
    if not review and not (case / "tag").is_file() and (case / "change.patch").is_file():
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
    if trigger is not None:
        # The blank line keeps the trigger from continuing a quote or a list item that ends the instruction file.
        instructions += b"\n\n" + trigger
    (work / "instructions.md").write_bytes(instructions)
    if review:
        apply_overlay(case, session)


def check_overlay(case: Path) -> None:
    """Refuse a worktree/ in case that holds a .git entry, in any letter case, or a symbolic link."""
    for directory, subdirs, files in os.walk(case / "worktree"):
        for name in subdirs + files:
            path = Path(directory) / name
            if name.lower() == ".git" or path.is_symlink():
                kind = "a symbolic link" if path.is_symlink() else "a .git entry"
                raise Refusal(f"{path} is {kind}; worktree/ may only add or edit regular files")


def check_overlay_destinations(case: Path, session: Path) -> None:
    """Refuse a worktree/ in case whose entries land on a symbolic link of the checkout in session, or on an entry of
    the other kind.

    A copy follows a link, and copies a file into a directory that holds its path, so the change would show at
    another path than the one the case names."""
    overlay = case / "worktree"
    for directory, subdirs, files in os.walk(overlay):
        for names, kind in ((subdirs, "a directory"), (files, "a file")):
            for name in names:
                destination = session / (Path(directory) / name).relative_to(overlay)
                if destination.is_symlink():
                    raise Refusal(f"{destination} is a symbolic link in the checkout; worktree/ may only add or edit"
                                  " regular files")
                if destination.exists() and destination.is_dir() != (kind == "a directory"):
                    raise Refusal(f"{destination} is not {kind} in the checkout, as worktree/ has it; worktree/ may"
                                  " only add or edit regular files")


def apply_overlay(case: Path, session: Path) -> None:
    """Copy the case's worktree/ over the checkout, keeping modes, then stage the paths its staged file lists."""
    overlay = case / "worktree"
    if overlay.is_dir():
        check_overlay(case)
        check_overlay_destinations(case, session)
        shutil.copytree(overlay, session, dirs_exist_ok=True)
    staged = case / "staged"
    if staged.is_file():
        paths = [os.fsdecode(line) for line in staged.read_bytes().splitlines() if line]
        if paths:
            workspace_git(session, "--literal-pathspecs", "add", "--", *paths)
        if not workspace_git(session, "diff", "--cached", "--name-only", "-z"):
            raise Refusal(f"{staged}: the index matches HEAD after staging; list a path that worktree/ changes")


def instructions_body(text: bytes, name: str) -> bytes:
    """Return an instructions file without its frontmatter, as apm compile merges it into AGENTS.md or CLAUDE.md.

    Carriage returns are dropped, so a file with CRLF line endings gives the same body, and the body ends in one
    newline.

    Raises:
        Refusal: No line "---" opens and closes the frontmatter, or only white space follows it; the message names
            the file as name.
    """
    lines = text.replace(b"\r", b"").split(b"\n")
    if lines[0] != b"---" or b"---" not in lines[1:]:
        raise Refusal(f"{name} has no frontmatter opened and closed by a line ---")
    body = b"\n".join(lines[lines.index(b"---", 1) + 1:]).rstrip(b"\n") + b"\n"
    if not body.strip():
        raise Refusal(f"{name} has nothing after its frontmatter")
    return body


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
                       gradle: GradleConfig | None = None, root: Path | None = None) -> None:
    """Write the session's diff, run.txt, and the output of build.sh or the Gradle tests to work/out/.

    build.sh gets the checkout as its argument and, where root is given, the runner's repository root as
    SKILL_CASE_REPO, which the session's environment does not hold.
    """
    session = work / "session"
    out = work / "out"
    base = (case / "base").read_text().strip()
    head = (work / "case-head").read_text().strip()
    task = not (case / "tag").is_file() and not (case / "change.patch").is_file()
    production = [] if task else [
        line.strip() for line in (case / "production-paths").read_text().splitlines() if line.strip()]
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
        if task:
            if gradle:
                report.write(gradle_tests.run("result").encode())
            else:
                run_build(build, session, report, "result", root)
            return
        if gradle:
            report.write(gradle_tests.run("fix").encode())
        else:
            run_build(build, session, report, "fix", root)
        if production:
            workspace_git(session, "restore", "--source", base, "--staged", "--worktree", "--", *production)
        try:
            if gradle:
                report.write(gradle_tests.run("base").encode())
            else:
                run_build(build, session, report, "base", root)
        finally:
            if production:
                workspace_git(session, "restore", "--source", head, "--staged", "--worktree", "--", *production)


def run_build(build: Path, session: Path, report, label: str, root: Path | None = None) -> None:
    env = None if root is None else {**os.environ, "SKILL_CASE_REPO": str(root)}
    result = subprocess.run(["sh", build, session], cwd=session, env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT)
    report.write(f"on the {label} (build.sh exited with {result.returncode}):\n".encode())
    for line in result.stdout.splitlines():
        report.write(b"  " + line + b"\n")
