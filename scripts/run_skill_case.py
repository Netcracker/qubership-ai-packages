#!/usr/bin/env python3
"""Run one regression case of a skill the way a consumer of the skill would.

The skill under test and its companion skills are copied out of the checkout
into a temporary directory, and `claude -p` runs there in safe mode with only
the Read tool. No installed copy of a skill, no user CLAUDE.md or rule, and
none of this repository's AGENTS.md files reach the session. The session reads
the copied skill files, then answers the case's prompt.md.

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
        [--effort <level>] [--dry-run <directory>] <case directory> <model> <out name>

Skill paths are relative to the root of the repository that git finds from
the working directory, as the commands and `skills` files in research/ write
them, whichever directory of that repository the run starts in; a run started
in another checkout reads that checkout's skills, and GIT_DIR and
GIT_WORK_TREE apply as they do to git. Two skills with one directory name cannot both be read,
because each is copied to skills/<its directory name>/. <model> is a
`claude --model` alias (haiku, sonnet, opus). With --rev, every skill is taken
from the tree that revision names; without it, from the working copy. Only
after the session succeeds, the output goes to <case directory>/<model>/, or
to <case directory>/<model>/baseline/ for a baseline:

    <out name>.md       the session's final message
    <out name>.run.txt  the session's cost, tokens, turns, duration, and effort
    skill-tree          the tree id of the skill under test, as scripts/skill-tree.sh
                        prints it for the same path and revision; it does not name
                        the companions or the skills a `skills` file lists

Where `claude` cannot be started, the run removes its temporary directory.
Where the session fails, is interrupted (by Ctrl-C, SIGTERM, or SIGHUP), or
its results cannot be written, the run keeps its temporary directory, which
holds what `claude` printed on standard output, unparsed, in `session.json`,
and names it in the message. Where the file system supports
flock, two runs that write to one output directory at once write their results
one after the other.

A baseline writes no skill-tree. --dry-run takes a new or empty directory other
than the current one and fills it in one rename, so a failed or concurrent dry
run leaves it as it was, and an existing directory keeps its mode. The
directory holds the copied skills, the prompt (`prompt.txt`), the `claude`
argument vector one argument per line (`claude.argv`, run from `session/` with
`prompt.txt` on standard input), `out/skill-tree` where the run records one,
and a file `dest` that names the output directory. The dry run then stops
before calling the model.

Only the standard library and scripts/skill_tree.py, which sits beside this
file, are imported, so plain `python3` runs it.
"""

from __future__ import annotations

import argparse
import contextlib
import errno
import fcntl
import json
import os
import posixpath
import shlex
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path
from typing import NamedTuple

from skill_tree import KINDS, Refusal, Repository, normalize, not_a_skill

# The result that holds the tree id of the skill under test.
SKILL_TREE = "skill-tree"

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
        help="run without the skill under test, and write under <model>/baseline/;"
        " a case with `skills` and `prompt-baseline.md` answers prompt-baseline.md"
        " with the same skills instead",
    )
    parser.add_argument(
        "--rev", help="copy every skill, companions included, from the tree this revision names"
    )
    parser.add_argument(
        "--effort",
        default=environ.get("EFFORT") or None,
        help="pass --effort to claude (default: $EFFORT, else claude's default)",
    )
    parser.add_argument(
        "--dry-run",
        metavar="DIR",
        help="copy the skills into DIR, write the prompt and the claude argv, and stop",
    )
    parser.add_argument("case_dir", help="the case directory, holding prompt.md")
    parser.add_argument("model", help="a claude --model alias")
    parser.add_argument("out_name", help="the base name of the result files")
    args = parser.parse_args(argv)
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
    with their references. A baseline of a case with a skills file and
    prompt-baseline.md keeps the skills that file lists; any other baseline
    reads the companions alone and leaves it empty.
    `records_tree` is true where the run records the tree id of the skill under
    test: every run that answers prompt.md and is not a baseline.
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
                else:
                    remedy = "list one skill directory per line, or delete the file to read --skill"
                    if baseline:
                        remedy += "; a baseline without prompt-baseline.md reads the companion skills alone either way"
                sys.exit(f"{listed} names no skill; {remedy}")
            if baseline and alternative.is_file():
                prompt = alternative
                baseline = False
        else:
            read_skills = [args.skill]
        self.prompt = prompt
        self.read_skills = [] if baseline else read_skills
        self.records_tree = not baseline and prompt.name == "prompt.md"
        self.tree = ""  # the id of the tree the skills are copied from
        self.skill_tree: bytes | None = None  # what skill-tree holds, if recorded
        self.case_dir = case_dir
        self.results: list[str] = []  # the file names the run writes to dest
        self.dest = case_dir / args.model
        if baseline or prompt.name != "prompt.md":
            self.dest = self.dest / "baseline"


def skill_path(path: str, origin: str) -> Skill:
    """Return path in its normal form, named by origin; a refusal names origin too."""
    return Skill(normalize(path, origin), origin)


def stage(repo: Repository, tree: str, skill: Skill, skills_dir: Path) -> None:
    """Copy one skill directory of tree to skills_dir/<its basename>.

    The files are the blobs of tree, written with no .gitattributes applied.
    For the skill under test, these are the bytes its recorded skill-tree
    names; a companion or a skill of a `skills` file is copied the same way
    from the same tree, but skill-tree does not identify it.
    """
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

    for mode, path, content in repo.files(tree, skill.path):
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


def refuse_outside(path: Path, root: str, label: str) -> None:
    """Refuse path where a link in it resolves outside root."""
    real = os.path.realpath(path)
    if os.path.commonpath([real, root]) != root:
        sys.exit(
            f"{label} resolves to {real}, outside the copied skills; a skill's"
            " references must stay inside the skills the run copies"
        )


def build_prompt(work: Path, shown: Path, plan: Plan, companions: list[Skill]) -> bytes:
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
                    files.append(f"{shown}/skills/{name}/references/{entry}")
    files.extend(f"{shown}/skills/{s.name}/SKILL.md" for s in companions)
    lines = []
    if files:
        lines += [
            "Before you write anything, read each of these files in full with the Read"
            " tool, and follow them:",
            "",
        ]
        lines += [f"- {f}" for f in files]
        lines.append("")
    lines += [
        "There is no repository checkout and no network: everything you know about"
        " the change is below. Your final",
        "message is the deliverable: give the requested text only, with no preamble"
        " and no notes about your process.",
        "",
    ]
    preamble = "\n".join(lines) + "\n"
    return preamble.encode("utf-8", "surrogateescape") + plan.prompt.read_bytes()


def claude_argv(model: str, effort: str | None) -> list[str]:
    argv = ["claude", "-p", "--safe-mode", "--settings", '{"language":"English"}']
    argv += ["--model", model]
    if effort:
        argv += ["--effort", effort]
    argv += ["--tools", "Read", "--output-format", "json"]
    argv += ["--permission-mode", "bypassPermissions", "--no-session-persistence"]
    return argv


def prepare(args: argparse.Namespace, repo: Repository, plan: Plan, work: Path, shown: Path) -> None:
    """Copy the skills under work/ and write work/prompt.txt and work/out/.

    work/out/ holds skill-tree where the run records one, and the empty
    work/session/ is the directory claude runs in. The prompt names the files
    under shown/, the path work/ has when claude reads it.
    """
    for sub in ("skills", "out", "session"):
        (work / sub).mkdir()
    for skill in args.companion + plan.read_skills:
        stage(repo, plan.tree, skill, work / "skills")
    if plan.skill_tree is not None:
        (work / "out" / SKILL_TREE).write_bytes(plan.skill_tree)
    (work / "prompt.txt").write_bytes(build_prompt(work, shown, plan, args.companion))


def check_output(case_dir: Path, dest: Path, names: list[str]) -> None:
    """Refuse, before the session, a path that write_output would refuse by its kind.

    Each directory below case_dir down to dest is absent or a directory, and
    each result is absent or a regular file with one name. A path of the right
    kind can still fail to be written after the session, such as a result the
    user may not write.
    """
    directory = case_dir
    for part in dest.relative_to(case_dir).parts:
        directory = directory / part
        kind = file_kind(directory)
        if kind not in ("absent", "directory"):
            sys.exit(f"{directory} is a {kind}; the run writes its result under it, into a directory")
    for name in names:
        kind = file_kind(dest / name)
        if kind not in ("absent", "regular file"):
            sys.exit(
                f"{dest / name} is a {kind}; the run writes its result to that path,"
                " as a regular file with no other name"
            )


def file_kind(path: Path) -> str:
    try:
        return kind_of(os.lstat(path))
    except FileNotFoundError:
        return "absent"


def kind_of(status: os.stat_result) -> str:
    mode = status.st_mode
    if stat.S_ISLNK(mode):
        return "symbolic link"
    if stat.S_ISDIR(mode):
        return "directory"
    if stat.S_ISREG(mode):
        # Writing to a file with another name changes that file as well.
        return "regular file" if status.st_nlink == 1 else "file with another hard link"
    return "special file"


def write_output(case_dir: Path, dest: Path, out: Path) -> None:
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
    each created result that the name still refers to is removed again, as far
    as the file system lets it. A failure
    while the results are written can leave some existing results with the new
    content and others with the old. An existing result keeps its mode. Any
    other OSError is raised naming the path it concerns.

    Where the file system supports flock, an exclusive lock on dest is held
    from the checks to the end, so two runs that write to one dest at once
    take turns, and neither removes a result the other has created. A run
    that has to wait says so first, naming out, which holds its results.
    """
    current = case_dir
    fd = None
    results: list[tuple[int | None, Path]] = []
    created: list[tuple[str, int]] = []
    try:
        fd = os.open(case_dir, os.O_RDONLY | os.O_DIRECTORY)
        for part in dest.relative_to(case_dir).parts:
            current = current / part
            with contextlib.suppress(FileExistsError):
                os.mkdir(part, dir_fd=fd)
            try:
                child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            except OSError:
                kind = file_kind(current)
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
            # Some network file systems have no flock; the run then writes unlocked, as one run alone does.
            if error.errno not in (errno.ENOLCK, errno.EOPNOTSUPP, errno.ENOTSUP):
                raise
        current = out
        for path in sorted(out.iterdir()):
            current = dest / path.name
            try:
                # O_NONBLOCK fails the open of a FIFO that has no reader instead of waiting for one.
                result = os.open(path.name, os.O_WRONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
            except OSError:
                kind = file_kind(current)
                if kind == "absent":
                    results.append((None, path))
                    continue
                if kind == "regular file":
                    raise
            else:
                results.append((result, path))
                kind = kind_of(os.fstat(result))
            if kind != "regular file":
                sys.exit(
                    f"{current} is a {kind}; the run writes its result to that path,"
                    " as a regular file with no other name"
                )
        for index, (result, path) in enumerate(results):
            if result is None:
                current = dest / path.name
                flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
                result = os.open(path.name, flags, 0o666, dir_fd=fd)
                results[index] = (result, path)
                created.append((path.name, result))
        for result, path in results:
            current = path
            data = memoryview(path.read_bytes())
            current = dest / path.name
            os.ftruncate(result, 0)
            while data:
                data = data[os.write(result, data):]
        created.clear()
    except OSError as error:
        raise OSError(error.errno, error.strerror, str(current)) from None
    finally:
        for name, result in created:
            with contextlib.suppress(OSError):
                if os.path.samestat(os.fstat(result), os.stat(name, dir_fd=fd, follow_symlinks=False)):
                    os.unlink(name, dir_fd=fd)
        for result, _ in results:
            if result is not None:
                os.close(result)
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
    return Path(os.path.realpath(head), *(part for part in parts[last + 1 :] if part not in ("", ".")))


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
        key = unicodedata.normalize("NFD", unicodedata.normalize("NFD", skill.name).casefold())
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
    plan.results = [f"{args.out_name}.md", f"{args.out_name}.run.txt"]
    plan.results += [SKILL_TREE] if plan.records_tree else []
    check_output(case_dir, plan.dest, plan.results)
    if args.rev:
        # Resolved once, so a branch that moves during the run changes nothing.
        plan.tree, source = repo.resolve_tree(args.rev), f"revision {args.rev}"
    elif measured:
        plan.tree = repo.working_copy_tree([(s.path, str(s)) for s in measured])
        source = "the working copy"
    for skill in measured:
        # The kind is read from the tree the run copies, whichever source it was built from.
        kind = repo.kind(plan.tree, skill.path)
        # A working-copy directory that holds no file git adds is absent from the tree too,
        # and the check below reports that it has no SKILL.md.
        if kind != "directory" and (kind != "absent" or args.rev):
            sys.exit(not_a_skill(str(skill), kind, source))
        skill_md = posixpath.join(skill.path, "SKILL.md")
        kind = repo.kind(plan.tree, skill_md)
        if kind == "absent" and not args.rev and os.path.isfile(repo.root / skill_md):
            # git add -A skips the file: an ignore rule matches it, or the file on disk
            # has another letter case, such as skill.md, which a case-insensitive file
            # system opens as SKILL.md.
            # The command names the repository the run read, so it reads the same one
            # whatever directory and environment it is run from.
            check_ignore = (
                f"GIT_DIR={shlex.quote(os.fsdecode(repo.git_dir))} GIT_WORK_TREE={shlex.quote(os.fsdecode(repo.root))} "
                + shlex.join(["git", "-C", os.fsdecode(repo.root), "check-ignore", "-v", "--", skill_md])
            )
            sys.exit(
                f"git adds no {skill.sub('SKILL.md')} from the working copy, though the file exists:"
                f" it is ignored ({check_ignore} prints the rule), or its name"
                " differs from SKILL.md in letter case; a skill needs SKILL.md as a regular file that git adds"
            )
        if kind == "absent":
            sys.exit(f"{skill} has no SKILL.md in {source}; a skill needs SKILL.md as a regular file")
        if kind != "regular file":
            sys.exit(f"{skill.sub('SKILL.md')} in {source} is a {kind}; a skill needs SKILL.md as a regular file")
    if plan.records_tree:
        plan.skill_tree = repo.tree_id(plan.tree, args.skill.path, str(args.skill), source)
    return plan


def write_results(session: dict, out: Path, results: list[str], effort: str | None) -> None:
    """Write the answer and the session's figures to out under the names results[:2]."""
    try:
        write_session(session, out, results, effort)
    except (KeyError, TypeError, AttributeError) as error:
        sys.exit(f"claude printed JSON without the session fields the run reads ({type(error).__name__}: {error})")


def write_session(session: dict, out: Path, results: list[str], effort: str | None) -> None:
    if session["is_error"]:
        sys.exit(f"session failed: {session.get('result') or json.dumps(session)}")
    (out / results[0]).write_text(session["result"].rstrip("\n") + "\n", encoding="utf-8")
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
        f"turns: {session['num_turns']}\n"
        f"duration_s: {session['duration_ms'] // 1000}\n"
        f"effort: {effort or 'default'}\n",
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
        # Open until the run ends, so the objects of a working-copy snapshot exist while the skills are copied.
        with Repository(Path.cwd()) as repo:
            run(args, repo)
    except Refusal as refusal:
        sys.exit(str(refusal))


def run(args: argparse.Namespace, repo: Repository) -> None:
    plan = make_plan(args, repo)
    argv_claude = claude_argv(args.model, args.effort)
    if args.dry_run is not None:
        work = kernel_path(args.dry_run)
        not_empty = f"--dry-run directory {work} is not empty; pass a new or empty one"
        kind = file_kind(work)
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
            (build / "claude.argv").write_bytes(b"".join(os.fsencode(a) + b"\n" for a in argv_claude))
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
    work = Path(tempfile.mkdtemp(prefix="run_skill_case-"))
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
            result = subprocess.run(argv_claude, cwd=work / "session", stdin=stdin, stdout=capture)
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
        try:
            session = json.loads((work / "session.json").read_bytes())
        except ValueError as error:
            sys.exit(f"claude printed no JSON: {error}")
        write_results(session, work / "out", plan.results, args.effort)
        write_output(plan.case_dir, plan.dest, work / "out")
    except SystemExit as refused:
        sys.exit(f"{refused.code}; the session's output is in {work}")
    except OSError as error:
        sys.exit(f"{error}; the session's output is in {work}")
    except BaseException:
        print(f"the session's output is in {work}", file=sys.stderr)
        raise
    print(plan.dest / plan.results[0])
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
