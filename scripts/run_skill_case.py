#!/usr/bin/env python3
"""Run one regression case of a skill the way a consumer of the skill would.

The skill under test and its companion skills are copied out of the checkout
into a temporary directory. By default, `claude -p` runs there in safe mode
with only the Read tool. The session reads the copied skills, then answers
the case's prompt.md. It starts without installed skills or instructions
from the runner's checkout.

A case directory may hold two files that change the run:

- `skills`: the skill directories the session reads instead of the skill
  under test, one per line. A case uses it when its reader is not the
  skill's own user, such as the agent that writes code under an ADR.
- `prompt-baseline.md`: with `skills` present, --baseline answers this prompt
  with the same skills, so the baseline differs from the run only in the input
  the skill under test produces.

Without `prompt-baseline.md`, --baseline reads the companion skills alone,
which shows what a check catches when the skill under test is absent. A
`skills` file that names no skill is refused.

Usage:

    scripts/run_skill_case.py --skill agent-packages/<pkg>/.apm/skills/<name> \\
        [--companion <skill directory>... | --no-companion] [--baseline] [--rev <rev>] \\
        [--effort <level>] [--language <name>] [--require-multiple-turns] \\
        [--references as-needed] [--workspace fixtures|repository|review] \\
        [--artifact SUFFIX=FILE ...] \\
        [--run-name <name>] [--keep-workspace] [--dry-run <directory>] \\
        <case directory> <model> <out name>

`--references as-needed` lets the skills direct which reference files to read.
The default prompt lists every top-level Markdown reference of each measured skill.
This setting applies to runs without a workspace.

`--artifact SUFFIX=FILE` gives the session Write and collects FILE as
`<out name>SUFFIX`. If an artifact supplies `<out name>.md`, it takes the
place of the final response. Each required file must be present before any
result is published. Choose suffixes that give each output a distinct name
after case folding and Unicode normalization.
The runner reserves `.run-skill-case.lock` for publication. Choose other
names for result directories and artifacts.

`--workspace fixtures` copies files/, runs an executable build.sh if present,
and makes the staged skills available through Claude's project settings.
The runner collects new files, diffs for changed inputs, and the session
metrics under results/<out name>-<model>/. The case's optional
ignore-artifacts file uses Git ignore patterns.

`--workspace repository` tests a patched base or a tagged fix checkout.
It records the session's diff and the build output on the fix and the base.
Use `--gradle-tests CONFIG` to run Java test classes and summarize Gradle's
XML reports.
`--workspace review` reads repo, base, and head, and writes the review and
per-model metrics. Use `--audit-tools` to collect tool calls and flag calls
that may reach outside the case inputs.
`--keep-workspace` retains the scratch directory and prints its path.
Workspace dry runs skip the fetch and builds.

Skill paths are relative to the repository root. Start the runner from a full
checkout or linked worktree. Two skills with the same directory name cannot
be copied to the same session. With --rev, every skill is read from the same
commit. Without it, the runner copies current working-tree bytes, including
untracked files Git does not ignore.

Without --workspace, pinned runs write to <case directory>/<model>/.
Working-copy runs add local/, and baselines add baseline/.

    <out name>.md       the session's final message
    <out name>.run.txt  the session's cost, tokens, turns, duration, and effort
    skill-tree          the committed tree id of the skill under test, written
                        for pinned runs that answer prompt.md outside baseline mode

`--run-name` adds a final directory component. Repository runs use
`RUN_NAME` if you omit `--run-name`. Both forms reserve the names of automatic
`local/` and `baseline/` directories under the same parent, regardless of case.
Every workspace run needs an empty or new destination. Use a fresh run name
when the destination already holds results, including when you change the
output name. A destination that already contains `run.txt` also requires a
fresh run name for runs without a workspace, including when a previous run
published `run.txt` as a named artifact. Outside workspace modes, only a run
that records its pinned skill tree can replace an existing skill-tree file.

Where `claude` cannot be started, the run removes its temporary directory.
Where the session fails, is interrupted (by Ctrl-C, SIGTERM, or SIGHUP), or
its results cannot be written, the run keeps its temporary directory, which
holds what `claude` printed on standard output, unparsed, in `session.json`,
and names it in the message. Where the file system supports flock, writers
take turns checking and updating a destination. Each writer applies the same
rules for existing results. Without flock, the runner refuses publication
while another run holds the destination's publication claim.

--dry-run takes a new or empty directory
outside the local skill inputs and different from the current directory.
It fills the directory in one rename, and an existing directory keeps its mode. The
directory holds the copied skills, the prompt (`prompt.txt`), the `claude`
argument vector one argument per line (`claude.argv`), `out/skill-tree` where
the run records one, and a file `dest` that names the output directory.
The command preview uses `session/` as its working directory and
`prompt.txt` as its standard input. Repository and review dry runs skip
the checkout and omit the system prompt file assembled from it.

The runner uses the standard library and the helper modules beside this
file, so plain `python3` runs it.
"""

from __future__ import annotations

import argparse
import contextlib
import errno
import fcntl
import json
import os
import posixpath
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import unicodedata
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

from skill_case_gradle import read_gradle_config
from skill_case_review import collect_review
from skill_case_workspace import (
    collect_fixtures, collect_repository, commit_id, prepare_fixtures, prepare_repository, regular_artifact,
    validate_session,
)
from skill_tree import KINDS, Refusal, Repository, normalize, not_a_skill

# The result that holds the tree id of the skill under test.
SKILL_TREE = "skill-tree"
PUBLICATION_CLAIM = ".run-skill-case.lock"

DEFAULT_COMPANIONS = [
    "agent-packages/english-us-developer-style/.apm/skills/english-developer-style"
]


def parse_args(argv: list[str], environ=os.environ) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="run_skill_case.py",
        description="Run one regression case of a skill through claude -p.",
    )
    parser.add_argument(
        "--skill",
        required=True,
        help="the skill under test, as agent-packages/<pkg>/.apm/skills/<name>",
    )
    companions = parser.add_mutually_exclusive_group()
    companions.add_argument(
        "--companion",
        action="append",
        metavar="DIR",
        help="a skill the session reads in every run, baseline included; repeat for "
        "several (default: english-developer-style)",
    )
    companions.add_argument(
        "--no-companion",
        action="store_true",
        help="read no companion skill",
    )
    parser.add_argument(
        "--baseline",
        action="store_true",
        help="run without the skill under test. A case with `skills` and `prompt-baseline.md` answers prompt-baseline.md"
        " with the same skills instead",
    )
    parser.add_argument(
        "--rev", help="copy every skill from this commit, branch, or tag (default: copy local files for a draft)"
    )
    parser.add_argument(
        "--effort",
        default=environ.get("EFFORT") or None,
        help="pass --effort to claude (default: $EFFORT, else claude's default)",
    )
    parser.add_argument(
        "--language", default="English", help="set Claude's response language (default: English)"
    )
    parser.add_argument(
        "--require-multiple-turns",
        action="store_true",
        help="reject a session that ends before a second turn",
    )
    parser.add_argument(
        "--dry-run",
        metavar="DIR",
        help="copy the skills into DIR, write the prompt and the claude argv, and stop",
    )
    parser.add_argument("--workspace", choices=("fixtures", "repository", "review"),
                        help="run with fixture files or in a Git checkout for testing or review")
    parser.add_argument("--references", choices=("all", "as-needed"), default=None,
                        help="read all top-level Markdown references by default, or follow the skills' directions")
    parser.add_argument("--audit-tools", action="store_true", help="record tool calls for a review workspace")
    parser.add_argument("--gradle-tests", metavar="CONFIG", type=Path,
                        help="run Java test classes using the Gradle settings in CONFIG")
    parser.add_argument("--artifact", metavar="SUFFIX=FILE", action="append", default=[],
                        help="collect FILE from the session as <out_name>SUFFIX; repeat for several files")
    parser.add_argument("--run-name",
                        help="write results in a named subdirectory. Automatic local/ and baseline/ directories "
                             "reserve their names under the same parent, regardless of case "
                             "(repository default: $RUN_NAME)")
    parser.add_argument("--keep-workspace", action="store_true",
                        help="print and retain the temporary directory after success")
    parser.add_argument("case_dir", help="the case directory, holding prompt.md")
    parser.add_argument("model", help="a claude --model alias")
    parser.add_argument("out_name", help="the base name of the result files")
    args = parser.parse_args(argv)
    if args.workspace == "repository" and args.run_name is None:
        args.run_name = environ.get("RUN_NAME") or None
    if args.dry_run == "":
        parser.error("--dry-run needs a directory")
    if args.rev == "":
        parser.error("--rev needs a revision; omit it to take the skills from the working copy")
    for name, use in (("model", "the directory <case>/<model>/"), ("out_name", "the files <out_name>.*")):
        value = getattr(args, name)
        if value in ("", ".", "..") or "/" in value or os.sep in value:
            parser.error(
                f"{name} must be a single file name, since it names {use} the run writes; got {value!r}"
            )
    if args.run_name is not None and (args.run_name in ("", ".", "..") or "/" in args.run_name):
        parser.error("--run-name must be a single directory name")
    if args.workspace and args.artifact:
        parser.error("--artifact applies to cases with a Read and Write session")
    if args.audit_tools and args.workspace != "review":
        parser.error("--audit-tools requires --workspace review")
    if args.gradle_tests is not None and args.workspace != "repository":
        parser.error("--gradle-tests requires --workspace repository")
    if args.workspace and args.references is not None:
        parser.error("--references applies to runs without --workspace")
    artifacts = []
    for spec in args.artifact:
        suffix, equals, source = spec.partition("=")
        if not (equals and suffix.startswith((".", "-")) and "/" not in suffix
                and all(part not in ("", ".", "..") for part in source.split("/"))):
            parser.error("--artifact takes SUFFIX=FILE with a session-relative file path")
        artifacts.append((args.out_name + suffix, source))
    args.artifact = artifacts
    args.default_companion = not args.no_companion and args.companion is None
    if args.no_companion:
        args.companion = []
    elif args.companion is None:
        args.companion = list(DEFAULT_COMPANIONS)
    return args


class Skill(NamedTuple):
    """A skill directory, as a normalized repository path, and the argument or file that named it.

    A message names a skill through str() or sub(), which put the origin after
    the path, so a refusal names where the path came from.
    """

    path: str
    origin: str

    def __str__(self) -> str:
        return f"{self.path} ({self.origin})"

    @property
    def name(self) -> str:
        """The directory name the skill is copied to under skills/."""
        return posixpath.basename(self.path)

    def sub(self, relative: str) -> str:
        """Return the message form of path relative below the skill: `<skill>/<relative> (<origin>)`."""
        return f"{posixpath.join(self.path, relative)} ({self.origin})"


class Plan:
    """What one invocation reads, writes, and passes to claude.

    `read_skills` are the skills listed before the companions in the prompt,
    with any references required by the run. A case with skills and
    prompt-baseline.md keeps its listed skills in a baseline run. Other
    baselines read the companions alone and leave read_skills empty.
    A pinned run that answers prompt.md records the tree of the skill under test.
    """

    def __init__(self, args: argparse.Namespace, case_dir: Path):
        prompt = case_dir / "prompt.md"
        listed = case_dir / "skills"
        baseline = args.baseline
        if listed.is_file():
            content = listed.read_bytes()
            try:
                lines = content.decode("utf-8").splitlines()
            except UnicodeDecodeError as error:
                sys.exit(
                    f"{listed} is not UTF-8 (byte 0x{content[error.start]:02x} at offset {error.start});"
                    " save it as UTF-8, one skill directory per line"
                )
            origin = "the case's skills file"
            read_skills = [skill_path(line.strip(), origin) for line in lines if line.strip()]
            alternative = case_dir / "prompt-baseline.md"
            if not read_skills:
                if baseline and alternative.is_file():
                    remedy = "list the skill directories that prompt-baseline.md is answered with, one per line"
                elif baseline:
                    remedy = "list one skill directory per line, or delete the file to run with the companion skills"
                else:
                    remedy = "list one skill directory per line, or delete the file to read --skill"
                sys.exit(f"{listed} names no skill; {remedy}")
            if baseline and alternative.is_file():
                prompt = alternative
                baseline = False
        else:
            read_skills = [args.skill]
        self.prompt = prompt
        self.read_skills = [] if baseline else read_skills
        self.records_tree = bool(args.rev) and not baseline and prompt.name == "prompt.md"
        self.commit: str | None = None
        self.skill_tree: bytes | None = None  # what skill-tree holds, if recorded
        self.case_dir = case_dir
        self.fresh_results = args.workspace is not None
        self.results: list[str] = []  # the file names the run writes to dest
        self.dest = case_dir / args.model
        if args.workspace == "fixtures":
            self.dest = case_dir / "results" / f"{args.out_name}-{args.model}"
        automatic_children = set()
        if args.rev:
            automatic_children.add("local")
        else:
            self.dest /= "local"
        if args.workspace != "fixtures":
            if baseline or prompt.name != "prompt.md":
                self.dest /= "baseline"
                automatic_children.clear()
            else:
                automatic_children.add("baseline")
        if args.run_name:
            name = portable_name(args.run_name)
            if name in automatic_children:
                raise Refusal(
                    f"Run name {args.run_name!r} would use the automatic result directory "
                    f"{self.dest / name}. Choose a different run name."
                )
            self.dest /= args.run_name
        self.companion_trees: dict[str, bytes] = {}


def skill_path(path: str, origin: str) -> Skill:
    """Return path in its normal form, named by origin; a refusal names origin too."""
    return Skill(normalize(path, origin), origin)


def stage(repo: Repository, tree: str | None, skill: Skill, skills_dir: Path) -> None:
    """Copy a skill from a pinned commit or the working tree."""
    files = repo.files(tree, skill.path) if tree is not None else repo.working_files(skill.path)
    target = skills_dir / skill.name
    try:
        target.mkdir()
    except FileExistsError:
        sys.exit(f"{skill} would be copied to {target}, which another skill already uses")
    # A case-insensitive or normalizing file system can map two tree paths to
    # one file, a tree can list one name twice, and a `.` or `..` entry names
    # a directory that exists already. A write beneath a link would leave
    # `target`, so every path that exists already is refused, and a parent
    # must be a directory this call made.
    directories: set[str] = set()

    def claim(relative: str) -> Path:
        if os.path.lexists(target / relative):
            sys.exit(
                f"{skill.sub(relative)} would overwrite a path already in the copy of the skill:"
                " two paths of the skill name one file on this file system, the tree"
                " lists the name twice, or the path is . or .."
            )
        return target / relative

    for mode, path, content in files:
        parts = path.split("/")
        for depth in range(1, len(parts)):
            directory = "/".join(parts[:depth])
            if directory not in directories:
                claim(directory).mkdir()
                directories.add(directory)
        file = claim(path)
        if KINDS.get(mode) == "symbolic link":
            os.symlink(os.fsdecode(content), file)
        else:
            with open(file, "xb") as stream:
                stream.write(content)
            file.chmod(0o755 if mode == b"100755" else 0o644)
    if file_kind(target / "SKILL.md") != "regular file":
        sys.exit(f"{skill} has no copied SKILL.md. Check its spelling or pass --rev.")


def refuse_outside(path: Path, root: str, label: str) -> None:
    """Refuse path where a link in it resolves outside root."""
    real = os.path.realpath(path)
    if os.path.commonpath([real, root]) != root:
        sys.exit(
            f"{label} resolves to {real}, outside the copied skills; a skill's"
            " references must stay inside the skills the run copies"
        )


def build_prompt(work: Path, shown: Path, plan: Plan, args: argparse.Namespace) -> bytes:
    """Return the prompt for skills copied under work/ that claude reads under shown/."""
    root = os.path.realpath(work / "skills")
    files = []
    for skill in plan.read_skills:
        name = skill.name
        files.append(f"{shown}/skills/{name}/SKILL.md")
        references = work / "skills" / name / "references"
        if references.is_dir():
            refuse_outside(references, root, skill.sub("references"))
            # As the shell runners' references/*.md glob with [ -e ] does,
            # dotfiles and dangling links are left out.
            for entry in sorted(os.listdir(references)):
                if entry.endswith(".md") and not entry.startswith(".") and os.path.exists(references / entry):
                    refuse_outside(references / entry, root, skill.sub(f"references/{entry}"))
                    if args.references != "as-needed":
                        files.append(f"{shown}/skills/{name}/references/{entry}")
    files.extend(f"{shown}/skills/{s.name}/SKILL.md" for s in args.companion)
    lines = []
    if files:
        lines += [
            "Before you write anything, read each of these files in full with the Read"
            " tool, and follow them:",
            "",
        ]
        lines += [f"- {f}" for f in files]
        lines.append("")
        if args.references == "as-needed":
            lines += ["Open reference files as directed by the skills.", ""]
    if args.artifact:
        lines += [
            "The case input is below. Do not send or file anything.",
            "Write only the requested files, in this order:",
            *(f"- {shown}/session/{source}" for source in args.artifact.values()),
            "",
        ]
    else:
        lines += [
            "There is no repository checkout and no network: everything you know about"
            " the change is below. Your final",
            "message is the deliverable: give the requested text only, with no preamble"
            " and no notes about your process.",
            "",
        ]
    preamble = "\n".join(lines) + "\n"
    return preamble.encode("utf-8", "surrogateescape") + plan.prompt.read_bytes()


def claude_argv(args: argparse.Namespace, work: Path) -> list[str]:
    settings = json.dumps({"language": args.language}, separators=(",", ":"))
    if args.workspace == "fixtures":
        argv = ["claude", "-p", "--model", args.model, "--setting-sources", "project", "--strict-mcp-config",
                "--settings", settings, "--no-session-persistence", "--permission-mode", "bypassPermissions",
                "--output-format", "stream-json", "--verbose"]
        if args.effort:
            argv += ["--effort", args.effort]
        return argv
    argv = ["claude", "-p", "--safe-mode", "--settings", settings, "--model", args.model]
    if args.effort:
        argv += ["--effort", args.effort]
    if args.workspace in ("repository", "review"):
        argv += ["--append-system-prompt-file", str(work / "instructions.md")]
    else:
        argv += ["--tools", "Read,Write" if args.artifact else "Read"]
    argv += ["--output-format", "stream-json", "--verbose"] if args.audit_tools else ["--output-format", "json"]
    argv += ["--permission-mode", "bypassPermissions", "--no-session-persistence"]
    return argv


def prepare(args: argparse.Namespace, repo: Repository, plan: Plan, work: Path, shown: Path) -> None:
    """Stage skills and workspace inputs, and write the prompt and tree markers.

    Claude starts in work/session/. The prompt names files under shown/,
    the path work/ has when the caller inspects it or Claude reads it.
    """
    for sub in ("skills", "out", "session"):
        (work / sub).mkdir()
    skills_dir = work / "skills"
    if args.workspace == "fixtures":
        prepare_fixtures(plan.case_dir, work, dry_run=shown != work)
        skills_dir = work / "session/.claude/skills"
        skills_dir.mkdir(parents=True, exist_ok=True)
    elif args.workspace in ("repository", "review") and shown == work:
        prepare_repository(plan.case_dir, work, review=args.workspace == "review")
    for skill in args.companion + plan.read_skills:
        stage(repo, plan.commit, skill, skills_dir)
    if plan.skill_tree is not None:
        (work / "out" / SKILL_TREE).write_bytes(plan.skill_tree)
    for name, tree in plan.companion_trees.items():
        (work / "out" / name).write_bytes(tree)
    if args.workspace == "repository":
        skill = os.fsencode(shown / "skills" / plan.read_skills[0].name)
        prompt = plan.prompt.read_bytes().replace(b"<skill>", skill)
    elif args.workspace == "review":
        prompt = plan.prompt.read_bytes()
        for token, value in ((b"<skills>", os.fsencode(shown / "skills")),
                             (b"<base>", commit_id(plan.case_dir / "base").encode()),
                             (b"<head>", commit_id(plan.case_dir / "head").encode())):
            prompt = prompt.replace(token, value)
    elif args.workspace == "fixtures":
        prompt = plan.prompt.read_bytes()
    else:
        prompt = build_prompt(work, shown, plan, args)
    (work / "prompt.txt").write_bytes(prompt)


def check_output(case_dir: Path, dest: Path, names: list[str]) -> None:
    """Refuse, before the session, a path that write_output would refuse by its kind.

    Each directory below case_dir down to dest is absent or a directory, and
    each result is absent or a regular file with one name. A path of the right
    kind can still fail to be written after the session, such as a result the
    user may not write.
    """
    directory = case_dir
    for part in dest.relative_to(case_dir).parts:
        check_publication_name(part)
        directory = directory / part
        kind = file_kind(directory, require_single_link=True)
        if kind not in ("absent", "directory"):
            sys.exit(f"{directory} is a {kind}; the run writes its result under it, into a directory")
    for name in names:
        kind = file_kind(dest / name, require_single_link=True)
        if kind not in ("absent", "regular file"):
            sys.exit(
                f"{dest / name} is a {kind}; the run writes its result to that path,"
                " as a regular file with no other name"
            )


def check_result_destination(dest: Path, *, fresh: bool, writes_skill_tree: bool,
                             dir_fd: int | None = None, owns_claim: bool = False) -> None:
    def result_status(name: str) -> os.stat_result | None:
        try:
            return os.stat(dest / name if dir_fd is None else name, dir_fd=dir_fd, follow_symlinks=False)
        except FileNotFoundError:
            return None

    if dir_fd is not None and not owns_claim and result_status(PUBLICATION_CLAIM) is not None:
        raise Refusal(f"{dest} already holds a publication claim. Choose a new --run-name for this run.")
    if fresh:
        try:
            names = os.listdir(dest if dir_fd is None else dir_fd)
            occupied = any(name != PUBLICATION_CLAIM or not owns_claim for name in names)
        except FileNotFoundError:
            occupied = False
    else:
        occupied = result_status("run.txt") is not None
    if occupied:
        raise Refusal(f"{dest} already holds results. Choose a new --run-name for this run.")
    if fresh or writes_skill_tree or result_status(SKILL_TREE) is None:
        return
    raise Refusal(
        f"Found an existing skill-tree at {dest / SKILL_TREE}. "
        "Move the old run to another directory or choose a fresh --run-name."
    )


def file_kind(path: Path, *, require_single_link: bool = False) -> str:
    try:
        return kind_of(os.lstat(path), require_single_link=require_single_link)
    except FileNotFoundError:
        return "absent"


def kind_of(status: os.stat_result, *, require_single_link: bool = False) -> str:
    mode = status.st_mode
    if stat.S_ISLNK(mode):
        return "symbolic link"
    if stat.S_ISDIR(mode):
        return "directory"
    if stat.S_ISREG(mode):
        if require_single_link and status.st_nlink != 1:
            return "file with another hard link"
        return "regular file"
    return "special file"


def staged_files(out: Path) -> Iterator[Path]:
    if kind_of(out.lstat()) != "directory":
        raise Refusal(f"{out} must be a directory")
    for path in sorted(out.iterdir()):
        kind = file_kind(path)
        if kind == "regular file":
            yield path
        elif kind == "directory":
            yield from staged_files(path)
        else:
            raise Refusal(f"{path} must be a regular file or directory")


def write_output(case_dir: Path, dest: Path, out: Path, *, fresh: bool = False,
                 records_tree: bool = False) -> None:
    """Copy each file of out to dest, refusing to write anywhere else.

    The missing directories below case_dir are created, and each is opened
    relative to its parent with O_NOFOLLOW. Every existing result is opened
    the same way and checked before any result is written, so a link or a
    hard link made during the session is refused rather than written
    through, and a refused run leaves the results as they were. The session
    takes minutes, and the user's own work in the checkout meanwhile, such as
    a `git checkout` of a branch with a link or another file at a result
    path, can change what check_output saw. Absent results are created next,
    with O_EXCL, and only then is any result written; if a later step fails,
    each new result and nested directory is removed if its name still refers
    to it and the file system permits removal. A write failure can leave
    some existing results with the new content and others with the old. An
    existing result keeps its mode. Any other OSError names the affected path.

    With fresh=True, refuse a nonempty destination. An existing run.txt
    also requires a fresh destination. A run may replace
    a standalone skill-tree when records_tree identifies the staged
    replacement as the runner's pinned tree marker.

    Where the file system supports flock, an exclusive lock on dest is held
    from the checks to the end, so two runs that write to one dest at once
    take turns, and neither removes a result the other has created. A run
    that has to wait says so first, naming out, which holds its results.
    A writer claims dest before checking it for results. A flock-protected
    standalone run can replace result files in a read-only destination.
    """
    current = case_dir
    fd = None
    results: list[tuple[int | None, Path, int]] = []
    created: list[tuple[str, int, int]] = []
    parents: dict[Path, int] = {}
    created_dirs: list[tuple[str, os.stat_result, int]] = []
    claim_fd = None
    locked = True
    try:
        fd = os.open(case_dir, os.O_RDONLY | os.O_DIRECTORY)
        for part in dest.relative_to(case_dir).parts:
            check_publication_name(part)
            current = current / part
            with contextlib.suppress(FileExistsError):
                os.mkdir(part, dir_fd=fd)
            try:
                child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            except OSError:
                kind = file_kind(current, require_single_link=True)
                if kind in ("directory", "absent"):
                    raise
                sys.exit(f"{current} is a {kind}; the run writes its result under it, into a directory")
            os.close(fd)
            fd = child
        try:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                print(f"waiting for another run to finish writing to {dest}; the results to write are in {out}",
                      file=sys.stderr, flush=True)
                fcntl.flock(fd, fcntl.LOCK_EX)
        except OSError as error:
            if error.errno not in (errno.ENOLCK, errno.EOPNOTSUPP, errno.ENOTSUP):
                raise
            locked = False
        current = out
        staged = list(staged_files(out))
        current = dest
        try:
            claim_fd = os.open(PUBLICATION_CLAIM, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                               0o600, dir_fd=fd)
        except FileExistsError:
            raise Refusal(f"{dest} already holds a publication claim. Choose a new --run-name for this run.") from None
        except PermissionError:
            if fresh or not locked or not os.listdir(fd):
                raise
        check_result_destination(dest, fresh=fresh, writes_skill_tree=records_tree and out / SKILL_TREE in staged,
                                 dir_fd=fd, owns_claim=claim_fd is not None)
        for path in staged:
            relative = path.relative_to(out)
            check_publication_name(relative.parts[0])
            for directory in reversed(relative.parents):
                if directory == Path(".") or directory in parents:
                    continue
                current = dest / directory
                parent = parents.get(directory.parent, fd)
                try:
                    os.mkdir(directory.name, dir_fd=parent)
                except FileExistsError:
                    pass
                else:
                    status = os.stat(directory.name, dir_fd=parent, follow_symlinks=False)
                    created_dirs.append((directory.name, status, parent))
                parents[directory] = os.open(directory.name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                                             dir_fd=parent)
            parent = parents.get(relative.parent, fd)
            current = dest / relative
            if fresh:
                results.append((None, path, parent))
                continue
            try:
                # O_NONBLOCK fails the open of a FIFO that has no reader instead of waiting for one.
                result = os.open(path.name, os.O_WRONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
            except OSError:
                kind = file_kind(current, require_single_link=True)
                if kind == "absent":
                    results.append((None, path, parent))
                    continue
                if kind == "regular file":
                    raise
            else:
                results.append((result, path, parent))
                kind = kind_of(os.fstat(result), require_single_link=True)
            if kind != "regular file":
                sys.exit(
                    f"{current} is a {kind}; the run writes its result to that path,"
                    " as a regular file with no other name"
                )
        for index, (result, path, parent) in enumerate(results):
            if result is None:
                current = dest / path.relative_to(out)
                flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
                result = os.open(path.name, flags, 0o666, dir_fd=parent)
                results[index] = (result, path, parent)
                created.append((path.name, result, parent))
        for result, path, _ in results:
            current = path
            data = memoryview(path.read_bytes())
            current = dest / path.relative_to(out)
            os.ftruncate(result, 0)
            while data:
                data = data[os.write(result, data):]
        created.clear()
        created_dirs.clear()
    except OSError as error:
        raise OSError(error.errno, error.strerror, str(current)) from None
    finally:
        for name, result, parent in created:
            with contextlib.suppress(OSError):
                if os.path.samestat(os.fstat(result), os.stat(name, dir_fd=parent, follow_symlinks=False)):
                    os.unlink(name, dir_fd=parent)
        for result, _, _ in results:
            if result is not None:
                os.close(result)
        for name, status, parent in reversed(created_dirs):
            with contextlib.suppress(OSError):
                if os.path.samestat(status, os.stat(name, dir_fd=parent, follow_symlinks=False)):
                    os.rmdir(name, dir_fd=parent)
        for parent in parents.values():
            os.close(parent)
        if claim_fd is not None:
            with contextlib.suppress(OSError):
                if os.path.samestat(os.fstat(claim_fd), os.stat(PUBLICATION_CLAIM, dir_fd=fd, follow_symlinks=False)):
                    os.unlink(PUBLICATION_CLAIM, dir_fd=fd)
            os.close(claim_fd)
        if fd is not None:
            os.close(fd)


def kernel_path(path: str) -> Path:
    """Return path as an absolute path to the file the kernel opens for it.

    A `..` segment after a symbolic link leads to the parent of the link's
    target, so the part of path up to its last `..` is resolved through the
    file system. The rest, which has no `..`, is joined to it as written, so a
    link in the last component is kept for the caller to see.
    """
    parts = path.split("/")
    if ".." not in parts:
        return Path(os.path.abspath(path))
    last = len(parts) - 1 - parts[::-1].index("..")
    head = "/".join(parts[: last + 1]) or "/"
    if not os.path.isdir(head):
        sys.exit(f"{path} cannot be traversed. Use a path through existing directories.")
    return Path(os.path.realpath(head), *(part for part in parts[last + 1 :] if part not in ("", ".")))


def portable_name(name: str) -> str:
    return unicodedata.normalize("NFD", unicodedata.normalize("NFD", name).casefold())


def check_publication_name(name: str) -> None:
    if portable_name(name) == PUBLICATION_CLAIM:
        raise Refusal(f"{name} uses the run's reserved publication path.")


def plan_artifacts(requested: list[tuple[str, str]], results: list[str]) -> dict[str, str]:
    main_result = results[0]
    names = {portable_name(name): name for name in results}
    artifacts = {}
    for name, source in requested:
        check_publication_name(name)
        key = portable_name(name)
        if key in names and (name != main_result or name in artifacts):
            other = names[key]
            if name == other:
                raise Refusal(f"--artifact result {name} has more than one producer. Choose a different suffix.")
            raise Refusal(
                f"--artifact names {name} and {other} can refer to the same output file. Choose a different suffix."
            )
        names[key] = name
        artifacts[name] = source
        if name != main_result:
            results.append(name)
    return artifacts


def make_plan(args: argparse.Namespace, repo: Repository) -> Plan:
    """Check the run and return its plan, creating nothing the user sees.

    What can be checked before anything is created is refused here; run()
    removes what a later refusal in stage() leaves.
    """
    case_dir = kernel_path(args.case_dir)
    if not (case_dir / "prompt.md").is_file():
        kind = file_kind(case_dir / "prompt.md")
        if kind == "absent":
            sys.exit(f"{case_dir}/prompt.md does not exist; pass a case directory")
        sys.exit(f"{case_dir}/prompt.md is a {kind}; a case needs prompt.md as a regular file")
    companion_origin = "the default companion" if args.default_companion else "--companion"
    args.skill = skill_path(args.skill, "--skill")
    args.companion = [skill_path(s, companion_origin) for s in args.companion]
    plan = Plan(args, case_dir)
    staged = args.companion + plan.read_skills
    measured = staged + ([args.skill] if plan.records_tree else [])
    # Each skill lands in skills/<basename>/. A file system may treat names
    # that differ in case or Unicode composition as one, so compare them as
    # the strictest one does.
    seen: dict[str, Skill] = {}
    for skill in staged:
        key = portable_name(skill.name)
        if key in seen:
            first = seen[key]
            if "the default companion" in (skill.origin, first.origin):
                remedy = "pass --no-companion, or --companion with other skills, to drop the default companion"
            else:
                remedy = "list each skill once, and no two with one directory name"
            if first.name == skill.name:
                where = f"are both copied to skills/{skill.name}/"
            else:
                # Names that differ in Unicode composition alone print alike, so their code points follow.
                spelled = ""
                if unicodedata.normalize("NFC", first.name) == unicodedata.normalize("NFC", skill.name):
                    spelled = f" (spelled {ascii(first.name)} and {ascii(skill.name)})"
                where = (
                    f"are copied to skills/{first.name}/ and skills/{skill.name}/{spelled}, which a"
                    " case-insensitive or normalizing file system treats as one directory"
                )
            sys.exit(f"{first} and {skill} {where}; {remedy}")
        seen[key] = skill
    if args.workspace == "fixtures":
        plan.results = ["run.txt"]
        if args.rev:
            plan.companion_trees = {f"skill-tree-{skill.name}": b"" for skill in args.companion}
            plan.results += list(plan.companion_trees)
    elif args.workspace == "repository":
        if len(plan.read_skills) != 1:
            raise Refusal("A repository workspace needs one skill for the <skill> path in prompt.md")
        required = ["repo", "base", "production-paths"]
        if not (case_dir / "tag").is_file():
            required += ["change.patch", "change-message.txt"]
        if args.gradle_tests is None:
            required.append("build.sh")
        for name in required:
            if not (case_dir / name).is_file():
                raise Refusal(f"{case_dir / name} is required for a repository workspace")
        plan.results = [f"{args.out_name}-note.md", "run.txt", f"{args.out_name}.diff",
                        f"{args.out_name}-build.txt"]
    elif args.workspace == "review":
        if not (case_dir / "repo").is_file():
            raise Refusal(f"{case_dir / 'repo'} is required for a review workspace")
        plan.results = [f"{args.out_name}.md", "run.txt"]
        if args.audit_tools:
            plan.results += ["tools.txt", "access.txt"]
    else:
        plan.results = [f"{args.out_name}.md", f"{args.out_name}.run.txt"]
    plan.results += [SKILL_TREE] if plan.records_tree else []
    args.artifact = plan_artifacts(args.artifact, plan.results)
    check_output(case_dir, plan.dest, plan.results)
    check_result_destination(plan.dest, fresh=plan.fresh_results, writes_skill_tree=plan.records_tree)
    if args.rev:
        plan.commit = repo.resolve_commit(args.rev)
        source = f"revision {args.rev}"
    else:
        if measured:
            repo.require_full_checkout()
        source = "the working copy"
    for skill in measured:
        skill_md = posixpath.join(skill.path, "SKILL.md")
        if plan.commit is not None:
            kind = repo.kind(plan.commit, skill.path)
            md_kind = repo.kind(plan.commit, skill_md)
        else:
            directory = repo.root / skill.path
            if directory.parent.resolve() != directory.parent:
                sys.exit(f"{skill} has a symbolic link in its parent path. Use a full checkout or pass --rev.")
            kind = file_kind(directory)
            md_kind = file_kind(repo.root / skill_md) if kind == "directory" else "absent"
        if kind != "directory":
            sys.exit(not_a_skill(str(skill), kind, source))
        if md_kind == "absent":
            sys.exit(f"{skill} has no SKILL.md in {source}; a skill needs SKILL.md as a regular file")
        if md_kind != "regular file":
            sys.exit(f"{skill.sub('SKILL.md')} in {source} is a {md_kind}; a skill needs SKILL.md as a regular file")
    if plan.records_tree and plan.commit is not None:
        if args.workspace == "review":
            plan.skill_tree = b"".join(
                repo.tree_id(plan.commit, skill.path, str(skill), source).rstrip(b"\n")
                + b" " + os.fsencode(skill.name) + b"\n"
                for skill in plan.read_skills + args.companion
            )
        else:
            plan.skill_tree = repo.tree_id(plan.commit, args.skill.path, str(args.skill), source)
    for skill in args.companion:
        name = f"skill-tree-{skill.name}"
        if name in plan.companion_trees:
            plan.companion_trees[name] = repo.tree_id(plan.commit, skill.path, str(skill), source)
    return plan


def write_results(session: dict, out: Path, results: list[str], args: argparse.Namespace) -> None:
    """Stage the answer unless an artifact supplies the main result.

    For runs without a workspace, also stage the session's metrics.
    """
    try:
        write_session(session, out, results, args)
    except (KeyError, TypeError, AttributeError) as error:
        sys.exit(f"claude printed JSON without the session fields the run reads ({type(error).__name__}: {error})")


def write_session(session: dict, out: Path, results: list[str], args: argparse.Namespace) -> None:
    validate_session(session, require_multiple_turns=args.require_multiple_turns)
    answer = session["result"].rstrip("\n") + "\n"
    turns = session["num_turns"]
    if args.workspace == "repository":
        (out / results[0]).write_text(answer, encoding="utf-8")
        return
    if results[0] not in args.artifact:
        (out / results[0]).write_text(answer, encoding="utf-8")
    usage = session["usage"]
    tokens = sum(
        usage.get(key, 0)
        for key in (
            "input_tokens",
            "cache_creation_input_tokens",
            "cache_read_input_tokens",
            "output_tokens",
        )
    )
    (out / results[1]).write_text(
        f"cost_usd: {session['total_cost_usd']:.4f}\ntokens: {tokens}\n"
        f"turns: {turns}\n"
        f"duration_s: {session['duration_ms'] // 1000}\n"
        f"effort: {args.effort or 'default'}\n",
        encoding="utf-8",
    )


class Terminated(BaseException):
    """Raised by the handler of SIGTERM or SIGHUP, so the run cleans up as it does on Ctrl-C.

    subprocess.run then kills claude with SIGKILL. claude, which runs in the
    runner's process group, gets the signal itself only where it was sent to the
    group, as when the terminal closes; after `kill <pid>` it gets SIGKILL alone.
    """

    def __init__(self, signum: int):
        super().__init__(signal.Signals(signum).name)
        self.signum = signum


def terminate(signum: int, frame) -> None:
    raise Terminated(signum)


def main(argv: list[str]) -> None:
    args = parse_args(argv)
    try:
        run(args, Repository(Path.cwd()))
    except Refusal as refusal:
        sys.exit(str(refusal))


def run(args: argparse.Namespace, repo: Repository) -> None:
    gradle = read_gradle_config(args.gradle_tests) if args.gradle_tests is not None else None
    plan = make_plan(args, repo)
    if args.dry_run is not None:
        work = kernel_path(args.dry_run)
        if plan.commit is None:
            output = work.parent.resolve() / work.name
            for skill in args.companion + plan.read_skills:
                if output.is_relative_to(repo.root / skill.path):
                    sys.exit(f"--dry-run directory {work} is inside {skill}. Choose a directory outside the skill.")
        not_empty = f"--dry-run directory {work} is not empty; pass a new or empty one"
        kind = file_kind(work, require_single_link=True)
        if kind == "directory" and any(work.iterdir()):
            sys.exit(not_empty)
        if kind not in ("absent", "directory"):
            sys.exit(f"--dry-run directory {work} is a {kind}; pass a new or empty directory")
        if kind == "directory" and os.path.samestat(os.stat(work), os.stat(os.curdir)):
            sys.exit(
                f"--dry-run directory {work} is the current directory; the run replaces the directory with a"
                " new one, which would leave the shell in a removed directory; pass another directory"
            )
        # Everything is written beside work and renamed onto it at the end: the
        # rename fails where another run has filled work meanwhile, and a
        # failure removes only what this run wrote, missing parents included.
        created: list[Path] = []
        build = None
        build_fd = None  # open from before work's mode is applied to build until the end
        try:
            missing = []
            parent = work.parent
            while not os.path.lexists(parent):
                missing.append(parent)
                parent = parent.parent
            for directory in reversed(missing):
                try:
                    directory.mkdir()
                except FileExistsError:
                    continue  # another run made it, and removes it if it can
                created.append(directory)
            # A short fixed prefix, so a work name of the longest length allowed still fits.
            build = Path(tempfile.mkdtemp(prefix=".run_skill_case-", dir=work.parent))
            if kind == "directory":
                mode = stat.S_IMODE(os.stat(work).st_mode)
            else:
                umask = os.umask(0)
                os.umask(umask)
                mode = 0o777 & ~umask
            prepare(args, repo, plan, build, work)
            # Bytes as the operating system passes them, whatever the locale.
            (build / "claude.argv").write_bytes(b"".join(os.fsencode(a) + b"\n" for a in claude_argv(args, work)))
            (build / "dest").write_bytes(os.fsencode(plan.dest) + b"\n")
            # mkdtemp made build 0700, so no other user can read it while it is filled.
            # work's mode is applied once the copy is full, since a mode without write
            # or search permission stops the copying; before the rename, so a failure
            # leaves work as it was; and through a descriptor opened with O_NOFOLLOW
            # while build is still 0700, so a link put at build's name is not
            # followed and a failure below can still reset the mode.
            build_fd = os.open(build, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            os.fchmod(build_fd, mode)
            try:
                os.rename(build, work)
            except OSError as error:
                with contextlib.suppress(OSError):
                    if any(work.iterdir()):
                        sys.exit(not_empty)
                sys.exit(f"--dry-run directory {work} cannot be replaced: {error.strerror}")
        except BaseException:
            if build_fd is not None:
                # build may carry work's mode, which can deny the owner the read,
                # write, or search permission rmtree needs.
                with contextlib.suppress(OSError):
                    os.fchmod(build_fd, 0o700)
            if build is not None:
                shutil.rmtree(build, ignore_errors=True)
            for directory in reversed(created):
                with contextlib.suppress(OSError):  # another run has filled it
                    directory.rmdir()
            raise
        finally:
            if build_fd is not None:
                os.close(build_fd)
        print(work)
        return
    temp_root = Path(tempfile.gettempdir()).resolve()
    if temp_root.is_relative_to(repo.root):
        sys.exit(f"Temporary directory {temp_root} is inside the checkout. Set TMPDIR to a directory outside it.")
    work = Path(tempfile.mkdtemp(prefix="run_skill_case-", dir=temp_root))
    try:
        prepare(args, repo, plan, work, work)
        # Opened before the session, so a file that cannot be created costs no session.
        capture = open(work / "session.json", "wb")
        stdin = open(work / "prompt.txt", "rb")
    except BaseException:
        shutil.rmtree(work)
        raise
    with stdin, capture:
        try:
            # On any exception, Terminated included, subprocess.run kills claude and waits for it.
            result = subprocess.run(claude_argv(args, work), cwd=work / "session", stdin=stdin, stdout=capture)
        except OSError as error:
            # claude did not start, so no session ran and work holds nothing to keep.
            shutil.rmtree(work, ignore_errors=True)
            sys.exit(f"cannot start claude: {error}; the run starts claude from PATH")
        except BaseException:
            print(f"the session's output is in {work}", file=sys.stderr)
            raise
    # A failure from here on keeps work, which holds the paid session's output, and names it.
    try:
        if result.returncode != 0:
            sys.exit(f"claude exited with {result.returncode}")
        if file_kind(work / "out") != "directory":
            raise Refusal(f"{work / 'out'} must be a directory")
        try:
            captured = (work / "session.json").read_bytes()
            if args.workspace == "fixtures":
                collect_fixtures(plan.case_dir, work, captured, require_multiple_turns=args.require_multiple_turns)
            elif args.workspace == "review":
                collect_review(work, captured, args.out_name, audit_tools=args.audit_tools,
                               require_multiple_turns=args.require_multiple_turns)
            else:
                session = json.loads(captured)
                write_results(session, work / "out", plan.results, args)
        except ValueError as error:
            sys.exit(f"claude printed no JSON: {error}")
        if args.workspace == "repository":
            collect_repository(plan.case_dir, work, session, args.out_name, gradle)
        session_dir = work / "session"
        for name, source in args.artifact.items():
            path = session_dir / source
            if not path.exists():
                raise Refusal(f"Claude did not write the required artifact {path}")
            data = regular_artifact(session_dir, path)
            (work / "out" / name).write_bytes(data.replace(os.fsencode(str(session_dir) + "/"), b""))
        write_output(plan.case_dir, plan.dest, work / "out", fresh=plan.fresh_results,
                     records_tree=plan.records_tree)
    except (Refusal, SystemExit) as refused:
        sys.exit(f"{refused}; the session's output is in {work}")
    except OSError as error:
        sys.exit(f"{error}; the session's output is in {work}")
    except BaseException:
        print(f"the session's output is in {work}", file=sys.stderr)
        raise
    print(plan.dest / plan.results[0])
    if args.keep_workspace:
        print(work)
        return
    try:
        shutil.rmtree(work)
    except OSError as error:
        print(f"the results are written; removing {work} failed: {error}", file=sys.stderr)


if __name__ == "__main__":
    for signum in (signal.SIGTERM, signal.SIGHUP):
        # A signal the run was started with ignored, as under nohup, stays ignored, for claude too.
        if signal.getsignal(signum) is not signal.SIG_IGN:
            signal.signal(signum, terminate)
    try:
        main(sys.argv[1:])
    except Terminated as terminated:
        # Ended by the signal's own default action, so the caller sees the signal, as without a handler.
        print(f"the run ended on {terminated}", file=sys.stderr, flush=True)
        signal.signal(terminated.signum, signal.SIG_DFL)
        os.kill(os.getpid(), terminated.signum)
    except subprocess.CalledProcessError as error:
        # The command has already printed its own error to stderr.
        sys.exit(f"{' '.join(map(str, error.cmd))} exited with {error.returncode}")
    except OSError as error:
        sys.exit(str(error))
