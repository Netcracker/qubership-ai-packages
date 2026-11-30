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

Run from the repository root:

    scripts/run_skill_case.py --skill agent-packages/<pkg>/.apm/skills/<name> \\
        [--companion <skill directory>... | --no-companion] [--baseline] [--rev <rev>] \\
        [--effort <level>] [--dry-run <directory>] <case directory> <model> <out name>

Skill paths are relative to the repository root, whatever the working
directory is, as the commands and `skills` files in research/ write them. Two
skills with one directory name cannot both be read, because each is copied to
skills/<its directory name>/. <model> is a `claude --model` alias (haiku,
sonnet, opus). With --rev, every skill is taken from the tree that revision
names; without it, from the working copy. Only after the session succeeds, the output goes to
<case directory>/<model>/, or to <case directory>/<model>/baseline/ for a
baseline:

    <out name>.md       the session's final message
    <out name>.run.txt  the session's cost, tokens, turns, duration, and effort
    skill-tree          the tree id of the skill under test, as scripts/skill-tree.sh
                        prints it; it does not name the companions or the skills
                        a `skills` file lists

Where the session fails, or its results cannot be written, the run keeps its
temporary directory, which holds the session's JSON in `session.json`, and
names it in the message. Where the file system supports flock, two runs that
write to one output directory at once write their results one after the other.

A baseline writes no skill-tree. --dry-run takes a new or empty directory other
than the current one and fills it in one rename, so a failed or concurrent dry
run leaves it as it was. An existing directory keeps its mode. It holds the
staged skills, the prompt (`prompt.txt`), the `claude` argument vector one
argument per line (`claude.argv`, run from `session/` with `prompt.txt` on
standard input), `out/skill-tree` where the run records one, and a file `dest` that names the output directory. Then it
stops before calling the model.

Only the standard library is imported, so plain `python3` runs it.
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
import stat
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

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
        "--rev", help="take every staged skill, companions included, from the tree this revision names"
    )
    parser.add_argument(
        "--effort",
        default=environ.get("EFFORT") or None,
        help="pass --effort to claude (default: $EFFORT, else claude's default)",
    )
    parser.add_argument(
        "--dry-run",
        metavar="DIR",
        help="stage into DIR, write the prompt and the claude argv, and stop",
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


def normalize(path: str) -> str:
    """Return a repository-relative skill path in its normal form.

    The path is read relative to the repository root, as the commands and the
    `skills` files in research/ write it, whatever the working directory is.
    It is not resolved through the file system, so a symlink in the working
    copy cannot change which directory of the tree --rev names is read.
    """
    rel = posixpath.normpath(path)
    if posixpath.isabs(rel) or rel == "." or rel.split("/")[0] == "..":
        sys.exit(
            f"skill path {path} must be relative to the repository root and name a"
            " directory below it, such as agent-packages/<pkg>/.apm/skills/<name>"
        )
    return rel


class Plan:
    """What one invocation reads, writes, and passes to claude.

    `read_skills` are the skills listed before the companions in the prompt,
    with their references; empty for every run that stays a baseline.
    `read_origin` says where they came from, for the messages that name them.
    `records_tree` is true where the run records the tree id of the skill under
    test: every run that answers prompt.md and is not a baseline.
    """

    def __init__(self, args: argparse.Namespace, case_dir: Path):
        prompt = case_dir / "prompt.md"
        listed = case_dir / "skills"
        baseline = args.baseline
        if listed.is_file():
            lines = listed.read_text(encoding="utf-8").splitlines()
            read_skills = [normalize(line.strip()) for line in lines if line.strip()]
            alternative = case_dir / "prompt-baseline.md"
            if not read_skills:
                if baseline and alternative.is_file():
                    remedy = "list the skill directories that prompt-baseline.md is answered with, one per line"
                else:
                    remedy = "list one skill directory per line, or delete the file to read --skill"
                sys.exit(f"{listed} names no skill; {remedy}")
            self.read_origin = "the case's skills file"
            if baseline and alternative.is_file():
                prompt = alternative
                baseline = False
        else:
            read_skills = [args.skill]
            self.read_origin = "--skill"
        self.prompt = prompt
        self.read_skills = [] if baseline else read_skills
        self.records_tree = not baseline and prompt.name == "prompt.md"
        self.tree = ""  # the id of the tree the skills are staged from
        self.skill_tree: bytes | None = None  # what skill-tree holds, if recorded
        self.case_dir = case_dir
        self.results: list[str] = []  # the file names the run writes to dest
        self.dest = case_dir / args.model
        if baseline or prompt.name != "prompt.md":
            self.dest = self.dest / "baseline"


# git() adds these variables to every git call after working_tree(), within one main().
OBJECT_STORE: dict[str, str] = {}


def git(repo: Path, *args: str, env: dict | None = None, input: bytes | None = None) -> bytes:
    # A skill path is a directory name, so `*`, `?`, or `[` in it is literal.
    # A replace ref would make a tree id name other bytes than the ones staged.
    env = dict(os.environ if env is None else env, **OBJECT_STORE)
    env.update(GIT_LITERAL_PATHSPECS="1", GIT_NO_REPLACE_OBJECTS="1")
    return subprocess.run(
        ["git", *args], cwd=repo, check=True, input=input, stdout=subprocess.PIPE, env=env
    ).stdout


def working_tree(repo: Path, skills: list[str]) -> str:
    """Return the id of HEAD's tree with the working copy of skills added.

    This is what scripts/skill-tree.sh hashes: the files `git add -A` would
    commit. So git, not this script, decides what a deleted file, an ignored
    file, or a directory or link that replaced a tracked file contributes.
    The run stages from this tree and records skill-tree from it, so the two
    cannot disagree however the working copy changes during the run.

    The objects git add creates go to a temporary store that reads the
    repository's as an alternate, removed when main() returns, so a run adds no
    object to the repository's store and works where that store is read-only.
    """
    store = git(repo, "rev-parse", "--path-format=absolute", "--git-path", "objects").decode().strip()
    objects = tempfile.mkdtemp(prefix="run_skill_case-objects-")
    # git splits the list on `:`, and reads an entry in double quotes as a C string.
    quoted = '"' + store.replace("\\", "\\\\").replace('"', '\\"') + '"'
    alternates = ":".join(filter(None, [quoted, os.environ.get("GIT_ALTERNATE_OBJECT_DIRECTORIES")]))
    OBJECT_STORE.update(GIT_OBJECT_DIRECTORY=objects, GIT_ALTERNATE_OBJECT_DIRECTORIES=alternates)
    with tempfile.TemporaryDirectory() as index_dir:
        env = dict(os.environ, GIT_INDEX_FILE=os.path.join(index_dir, "index"))
        git(repo, "read-tree", "HEAD", env=env)
        git(repo, "add", "-A", "--", *skills, env=env)
        return git(repo, "write-tree", env=env).decode().strip()


def stage(repo: Path, tree: str, skill: str, skills_dir: Path) -> None:
    """Copy one skill directory of tree to skills_dir/<its basename>.

    The files are the blobs of tree, written with no .gitattributes applied.
    For the skill under test, these are the bytes its recorded skill-tree
    names; a companion or a skill of a `skills` file is copied the same way
    from the same tree, but skill-tree does not identify it.
    """
    target = skills_dir / posixpath.basename(skill)
    try:
        target.mkdir()
    except FileExistsError:
        sys.exit(f"{skill} stages as {target}, which another skill already uses")
    prefix = os.fsencode(skill) + b"/"
    entries = []
    for line in git(repo, "ls-tree", "-r", "-z", tree, "--", skill).split(b"\0"):
        # Each entry is "<mode> <type> <id>\t<path>"; the path may hold spaces.
        meta, _, path = line.partition(b"\t")
        mode, kind, oid = (meta.split() + [b"", b"", b""])[:3]
        # A submodule entry has no blob to copy.
        if kind == b"blob" and path.startswith(prefix) and len(path) > len(prefix):
            entries.append((mode, oid, os.fsdecode(path[len(prefix):])))
    batch = git(repo, "cat-file", "--batch", input=b"".join(oid + b"\n" for _, oid, _ in entries))
    # A case-insensitive or normalizing file system can map two tree paths to
    # one file, a tree can list one name twice, and a `.` or `..` entry names
    # a directory that exists already. A write beneath a link would leave
    # `target`, so every path that exists already is refused, and a parent
    # must be a directory this call made.
    directories: set[str] = set()

    def claim(relative: str) -> Path:
        if os.path.lexists(target / relative):
            sys.exit(
                f"{skill}/{relative} would overwrite a path already in the staged copy:"
                " two paths of the skill name one file on this file system, the tree"
                " lists the name twice, or the path is . or .."
            )
        return target / relative

    offset = 0
    for mode, oid, path in entries:
        # Each object is "<id> blob <size>\n<content>\n".
        header_end = batch.index(b"\n", offset)
        size = int(batch[offset:header_end].split()[2])
        content = batch[header_end + 1 : header_end + 1 + size]
        offset = header_end + 1 + size + 1
        parts = path.split("/")
        for depth in range(1, len(parts)):
            directory = "/".join(parts[:depth])
            if directory not in directories:
                claim(directory).mkdir()
                directories.add(directory)
        file = claim(path)
        if mode == b"120000":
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
            f"{label} resolves to {real}, outside the staged skills; a skill's"
            " references must stay inside the skills the run stages"
        )


def build_prompt(work: Path, shown: Path, plan: Plan, companions: list[str]) -> bytes:
    """Return the prompt for skills staged under work/ that claude reads under shown/."""
    root = os.path.realpath(work / "skills")
    files = []
    for skill in plan.read_skills:
        name = posixpath.basename(skill)
        files.append(f"{shown}/skills/{name}/SKILL.md")
        references = work / "skills" / name / "references"
        if references.is_dir():
            refuse_outside(references, root, f"{skill}/references")
            # As the shell runners' references/*.md glob with [ -e ] does,
            # dotfiles and dangling links are left out.
            for entry in sorted(os.listdir(references)):
                if entry.endswith(".md") and not entry.startswith(".") and os.path.exists(references / entry):
                    refuse_outside(references / entry, root, f"{skill}/references/{entry}")
                    files.append(f"{shown}/skills/{name}/references/{entry}")
    files.extend(f"{shown}/skills/{posixpath.basename(s)}/SKILL.md" for s in companions)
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


def prepare(args: argparse.Namespace, repo: Path, plan: Plan, work: Path, shown: Path) -> None:
    """Stage the skills under work/ and write work/prompt.txt and work/out/.

    work/out/ holds skill-tree where the run records one, and the empty
    work/session/ is the directory claude runs in. The prompt names the files
    under shown/, the path work/ has when claude reads it.
    """
    for sub in ("skills", "out", "session"):
        (work / sub).mkdir()
    for skill in args.companion + plan.read_skills:
        stage(repo, plan.tree, skill, work / "skills")
    if plan.skill_tree is not None:
        (work / "out" / "skill-tree").write_bytes(plan.skill_tree)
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
    through, and a refused run leaves the results as they were. Absent
    results are created next, with O_EXCL, and only then is any result
    written; if a later step fails, each created result that the name still
    refers to is removed again, as far as the file system lets it. A failure
    while the results are written can leave some existing results with the new
    content and others with the old. An existing result keeps its mode. Any
    other OSError is raised naming the path it concerns.

    Where the file system supports flock, an exclusive lock on dest is held
    from the checks to the end, so two runs that write to one dest at once
    take turns, and neither removes a result the other has created.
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


def make_plan(args: argparse.Namespace, repo: Path) -> Plan:
    """Check the run and return its plan, creating nothing the user sees.

    What can be checked before anything is created is refused here; main
    removes what a later refusal in stage() leaves.
    """
    case_dir = Path(os.path.abspath(args.case_dir))
    if not (case_dir / "prompt.md").is_file():
        kind = file_kind(case_dir / "prompt.md")
        if kind == "absent":
            sys.exit(f"{case_dir}/prompt.md does not exist; pass a case directory")
        sys.exit(f"{case_dir}/prompt.md is a {kind}; a case needs prompt.md as a regular file")
    args.skill = normalize(args.skill)
    args.companion = [normalize(s) for s in args.companion]
    plan = Plan(args, case_dir)
    companion_origin = "the default companion" if args.default_companion else "--companion"
    staged = [(s, companion_origin) for s in args.companion]
    staged += [(s, plan.read_origin) for s in plan.read_skills]
    measured = [s for s, _ in staged] + ([args.skill] if plan.records_tree else [])
    # Each skill lands in skills/<basename>/. A file system may treat names
    # that differ in case or Unicode composition as one, so compare them as
    # the strictest one does.
    seen: dict[str, tuple[str, str]] = {}
    for skill, origin in staged:
        name = posixpath.basename(skill)
        key = unicodedata.normalize("NFD", unicodedata.normalize("NFD", name).casefold())
        if key in seen:
            first, first_origin = seen[key]
            if "the default companion" in (origin, first_origin):
                remedy = "pass --no-companion, or --companion with other skills, to drop the default companion"
            else:
                remedy = "list each skill once, and no two with one directory name"
            sys.exit(
                f"{first} ({first_origin}) and {skill} ({origin}) both stage as"
                f" skills/{name}/; {remedy}"
            )
        seen[key] = (skill, origin)
    plan.results = [f"{args.out_name}.md", f"{args.out_name}.run.txt"]
    plan.results += ["skill-tree"] if plan.records_tree else []
    check_output(case_dir, plan.dest, plan.results)
    if args.rev:
        # Resolved once, so a branch that moves during the run changes nothing.
        plan.tree = git(repo, "rev-parse", "--verify", f"{args.rev}^{{tree}}").decode().strip()
        source = f"revision {args.rev}"
    elif measured:
        for skill in measured:
            # git add refuses a path that matches nothing.
            if not os.path.lexists(repo / skill):
                sys.exit(f"{skill} does not exist in the working copy")
        plan.tree, source = working_tree(repo, sorted(set(measured))), "the working copy"
    kinds = {
        b"100644": "regular file",
        b"100755": "regular file",
        b"120000": "symbolic link",
        b"040000": "directory",
        b"160000": "submodule",
    }
    for skill in measured:
        # The kind is read from the tree the run copies, whichever source it was built from.
        # Each line is "<mode> <type> <id>\t<path>", or empty where the path is absent.
        entry = git(repo, "ls-tree", plan.tree, "--", skill).split()
        # A working-copy directory that holds no file git adds is absent from the tree too,
        # and the check below reports that git adds no SKILL.md from it.
        if not entry and args.rev:
            sys.exit(f"{skill} does not exist in {source}")
        if entry and entry[0] != b"040000":
            sys.exit(f"{skill} in {source} is a {kinds.get(entry[0], entry[0].decode())}; a skill is a directory")
        mode = (git(repo, "ls-tree", plan.tree, "--", f"{skill}/SKILL.md").split() or [b""])[0]
        if mode == b"" and args.rev:
            sys.exit(f"{skill} has no SKILL.md in {source}; a skill needs SKILL.md as a regular file")
        if mode == b"":
            # The file may be on disk and still be left out: ignored, or named in another case.
            sys.exit(f"git adds no {skill}/SKILL.md from the working copy; a skill needs SKILL.md as a regular file")
        if mode not in (b"100644", b"100755"):
            sys.exit(
                f"{skill}/SKILL.md in {source} is a {kinds.get(mode, mode.decode())};"
                " a skill needs SKILL.md as a regular file"
            )
    if plan.records_tree:
        plan.skill_tree = git(repo, "rev-parse", f"{plan.tree}:{args.skill}")
    return plan


def write_results(session: dict, out: Path, name: str, effort: str | None) -> None:
    if session["is_error"]:
        sys.exit(f"session failed: {session.get('result') or json.dumps(session)}")
    (out / f"{name}.md").write_text(session["result"].rstrip("\n") + "\n", encoding="utf-8")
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
    (out / f"{name}.run.txt").write_text(
        f"cost_usd: {session['total_cost_usd']:.4f}\ntokens: {tokens}\n"
        f"turns: {session['num_turns']}\n"
        f"duration_s: {session['duration_ms'] // 1000}\n"
        f"effort: {effort or 'default'}\n",
        encoding="utf-8",
    )


def main(argv: list[str]) -> None:
    try:
        run(argv)
    finally:
        objects = OBJECT_STORE.pop("GIT_OBJECT_DIRECTORY", None)
        OBJECT_STORE.clear()
        if objects is not None:
            shutil.rmtree(objects, ignore_errors=True)


def run(argv: list[str]) -> None:
    args = parse_args(argv)
    top = git(Path.cwd(), "rev-parse", "--show-toplevel")
    repo = Path(os.fsdecode(top.rstrip(b"\n")))
    plan = make_plan(args, repo)
    argv_claude = claude_argv(args.model, args.effort)
    if args.dry_run is not None:
        work = Path(os.path.abspath(args.dry_run))
        not_empty = f"--dry-run directory {work} is not empty; pass a new or empty one"
        kind = file_kind(work)
        if kind == "directory" and any(work.iterdir()):
            sys.exit(not_empty)
        if kind not in ("absent", "directory"):
            sys.exit(f"--dry-run directory {work} is a {kind}; pass a new or empty directory")
        if kind == "directory" and os.path.samestat(os.stat(work), os.stat(os.curdir)):
            sys.exit(
                f"--dry-run directory {work} is the current directory, which the run would"
                " replace under the shell; pass another directory"
            )
        # Everything is written beside work and renamed onto it at the end: the
        # rename fails where another run has filled work meanwhile, and a
        # failure removes only what this run wrote, missing parents included.
        created: list[Path] = []
        build = None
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
            try:
                os.rename(build, work)
            except OSError as error:
                with contextlib.suppress(OSError):
                    if any(work.iterdir()):
                        sys.exit(not_empty)
                sys.exit(f"--dry-run directory {work} cannot be replaced: {error.strerror}")
            # mkdtemp made build 0700, so no other user can read it before the rename. The
            # mode is applied last, since one without write or search permission stops the staging.
            work.chmod(mode)
        except BaseException:
            if build is not None:
                shutil.rmtree(build, ignore_errors=True)
            for directory in reversed(created):
                with contextlib.suppress(OSError):  # another run has filled it
                    directory.rmdir()
            raise
        print(work)
        return
    work = Path(tempfile.mkdtemp(prefix="run_skill_case-"))
    try:
        prepare(args, repo, plan, work, work)
        # Opened before the session, so a file that cannot be created costs no session.
        capture = open(work / "session.json", "wb")
    except BaseException:
        shutil.rmtree(work)
        raise
    with open(work / "prompt.txt", "rb") as stdin, capture:
        result = subprocess.run(argv_claude, cwd=work / "session", stdin=stdin, stdout=capture)
    # A failure from here on keeps work, which holds the paid session's output, and names it.
    try:
        if result.returncode != 0:
            sys.exit(f"claude exited with {result.returncode}")
        try:
            session = json.loads((work / "session.json").read_bytes())
        except ValueError as error:
            sys.exit(f"claude printed no JSON: {error}")
        write_results(session, work / "out", args.out_name, args.effort)
        write_output(plan.case_dir, plan.dest, work / "out")
    except SystemExit as refused:
        sys.exit(f"{refused.code}; the session's output is in {work}")
    except OSError as error:
        sys.exit(f"{error}; the session's output is in {work}")
    except BaseException:
        print(f"the session's output is in {work}", file=sys.stderr)
        raise
    print(plan.dest / f"{args.out_name}.md")
    try:
        shutil.rmtree(work)
    except OSError as error:
        print(f"the results are written; removing {work} failed: {error}", file=sys.stderr)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except subprocess.CalledProcessError as error:
        # The command has already printed its own error to stderr.
        sys.exit(f"{' '.join(map(str, error.cmd))} exited with {error.returncode}")
