#!/usr/bin/env python3
"""Run one regression case of a skill the way a consumer of the skill would.

The skill under test and its companion skills are copied out of the checkout
into a temporary directory. By default, `claude -p` runs there in safe mode
with only the Read tool. The session reads the copied skills, then answers
the case's prompt.md. It starts without installed skills or instructions
from the runner's checkout.

An active allowance budget reserves an estimate just before model launch. The
budget is the one for ALLOWANCE_SESSION (`task:NAME`) or, without it, for the
session the runner runs in or one of its T3 ancestors; a session no budget
covers runs as it would without allowance. The estimate is `--allowance-usd`,
else the 75th percentile of the costs recorded for the model in the case (then
in its sibling cases), else the `--default-estimate` the budget was started
with; the run is refused when none exists.
When invoked by allowance run, the runner launches under the reservation that
ALLOWANCE_ATTEMPT names, and writes usage to ALLOWANCE_RECEIPT outside the
published results. Where that reservation is not pending, as with variables
left over from an earlier run, it ignores both and reserves an estimate of its
own. The evaluated session receives neither variable. Missing or incomplete
receipts leave the reservation open. Codex review and fixtures runs record
only the main session, so the run settles at that cost and the report marks
the model as a lower bound. Such a run is not taken as cost history either, so
its model needs `--allowance-usd` or `--default-estimate`.

A case directory may hold two files that change the run:

- `skills`: the skill directories the session reads instead of the skill
  under test, one per line. A case uses it when its reader is not the
  skill's own user, such as the agent that writes code under an ADR.
- `prompt-baseline.md`: with `skills` present, --baseline answers this prompt
  with the same skills, so the baseline differs from the run only in the input
  the skill under test produces. In a repository workspace without `skills`,
  --baseline answers it with the companion skills alone, since prompt.md
  names the skill under test by its <skill> path; there the file is required.

Outside a repository workspace, without `prompt-baseline.md`, --baseline
reads the companion skills alone, which shows what a check catches when the
skill under test is absent. A `skills` file that names no skill is refused.

Usage:

    scripts/run_skill_case.py [--harness claude|codex] --skill agent-packages/<pkg>/.apm/skills/<name> \\
        [--companion <skill directory>... | --no-companion] [--baseline] [--rev <rev>] \\
        [--effort <level>] [--language <name>] [--require-multiple-turns] \\
        [--references as-needed] [--workspace fixtures|repository|review] \\
        [--artifact SUFFIX=FILE ...] \\
        [--allowance-usd <N>] \\
        [--run-name <name>] [--keep-workspace] [--dry-run <directory>] \\
        <case directory> <model> <out name>

`--references as-needed` lets the skills direct which reference files to read.
The default prompt lists every top-level Markdown reference of each measured skill.
This setting applies to runs without a workspace.

`--artifact SUFFIX=FILE` gives the session Write and collects FILE as
`<out name>SUFFIX`. If an artifact supplies `<out name>.md`, it takes the
place of the final response. Each required file must be present before any
result is published.

`--workspace fixtures` copies files/ into a new Git repository, runs an
executable build.sh if present, and stages the skills where the session's CLI
discovers them: .claude/skills/ for claude, .agents/skills/ for codex.
The runner collects new files, diffs for changed inputs, and the session
metrics under results/<out name>-<class>-<effort>/. The case's optional
ignore-artifacts file uses Git ignore patterns.

`--workspace repository` tests a patched base or a tagged fix checkout.
It records the session's diff and the build output on the fix and the base.
A case with neither `tag` nor `change.patch` is a task on the base itself:
the session starts at `base`, and build.sh runs once, on the result.
build.sh gets the checkout as its argument and the root of this repository
as SKILL_CASE_REPO, which the session does not see.
Use `--gradle-tests CONFIG` to run Java test classes and summarize Gradle's
XML reports.
`--workspace review` reads repo, base, and head, and writes the review and
per-model metrics. Use `--audit-tools` to collect tool calls and flag calls
that may reach outside the case inputs. The system prompt file holds the first
of CLAUDE.md and AGENTS.md in the checkout, read before anything of the case
is copied over it. A review case may also hold:

- `worktree/`: files copied over the checkout with their modes, so they show
  as unstaged edits or untracked files. A `.git` entry in any letter case, or
  a symbolic link, is refused.
- `staged`: paths, one per line, that `git add` stages literally after
  worktree/ is copied. The run is refused where the index then matches HEAD.
- `handover/`: files copied to handover/ beside the checkout, outside the
  repository. `<handover>` in prompt.md names that directory, also where the
  case has no handover/.
- `caller`: the session is the writer, not the reviewer. The body of an
  instructions file, without its frontmatter and read from the same revision
  as the skills, follows the system prompt file after a blank line. An empty
  `caller` names final-review's trigger, DEFAULT_TRIGGER; otherwise its one
  line names the file relative to the repository root. A pinned run records
  the file's blob id as a `<blob> trigger` line of skill-tree.
`--keep-workspace` retains the scratch directory and prints its path.
Workspace dry runs skip the fetch and builds.

Where `sb` (ast-bro) is on PATH, a review run builds the index of
`sb search` in the checkout before it stages the skills, and hides the
index, .ast-bro/, from git status. A codex session, whose sandbox is
read-only and has no network, could neither write the index nor download
the embedding model. The build runs in the runner's environment and finds
the model cache as sb does on any run, downloading the model where it is
missing; the session, of either harness, gets that cache as
AST_BRO_MODEL_DIR (sb_model_dir: AST_BRO_MODEL_DIR, else the legacy
AST_OUTLINE_MODEL_DIR, else ast-bro/models in the platform cache
directory). run.txt records
`sb_index: built`, or `sb_index: unavailable (<reason>)`; a review whose
index fails to build runs without it.

The temporary directory is removed after the run, so a path into it is dead
in a result. In the review, and in each file a fixtures run collects, the
runner rewrites every such path, with or without file:// and in the /var and
/private/var spellings of macOS: a path in the checkout, or in the copy of
the fixtures a diff names, becomes relative to its root (src/Foo.java:12),
and one in the staged skills or the handover starts with <skills> or
<handover>, as in the prompt. A file that is not
UTF-8 text is left as it is. run.txt records the count as
`session_paths_rewritten: N`.

Every workspace run needs a new or empty destination, so a repeat never
overwrites an earlier result. Pass a fresh --run-name for each repeat; the
runner checks the destination before it starts the session and again before it
writes.

Skill paths are relative to the repository root. Start the runner from a full
checkout or linked worktree. Two skills with the same directory name cannot
be copied to the same session. With --rev, every skill is read from the same
commit. Without it, the runner copies current working-tree bytes, including
untracked files Git does not ignore.

Every run passes an effort to the session and names it in the result
directory, so runs at different efforts never share one. The effort is
--effort, else $EFFORT, else DEFAULT_EFFORT of the harness, which committed
results use.
Without --workspace, pinned runs write to <case directory>/<class>-<effort>/,
where <class> is the class a Codex model ID names, without its version or
snapshot date (sol for gpt-6.2-sol), and the model as given otherwise, such as
the Claude alias opus. <out name>.run.txt records the model as given.
Working-copy runs add local/, and baselines add baseline/. A run name adds
a final directory component. A repeat replaces the earlier results of the
same output name; pass a fresh --run-name to keep them.

    <out name>.md       the session's final message
    <out name>.run.txt  the session's cost, tokens, turns, duration, effort, and model
    skill-tree          the committed tree id of the skill under test, written
                        for pinned runs that answer prompt.md outside baseline mode

Where `claude` (or `codex`) cannot be started, the run removes its temporary directory.
Where the session fails, is interrupted (by Ctrl-C, SIGTERM, or SIGHUP), or
its results cannot be written, the run keeps its temporary directory, which
holds what `claude` printed on standard output, unparsed, in `session.json`,
and names it in the message. Where the file system supports
flock, two runs that write to one output directory at once write their results
one after the other.

--dry-run takes a new or empty directory
outside the local skill inputs and different from the current directory.
It fills the directory in one rename, and an existing directory keeps its mode. The
directory holds the copied skills, the prompt (`prompt.txt`), the `claude`
argument vector one argument per line (`claude.argv`), `out/skill-tree` where
the run records one, and a file `dest` that names the output directory.
The command preview uses `session/` as its working directory and
`prompt.txt` as its standard input. Repository and review dry runs skip
the checkout and omit the system prompt file assembled from it, and so
worktree/ and staged too. A review dry run copies handover/ and writes
`trigger-body.md`, the text a caller case appends to the system prompt file. The runner
starts claude without CLAUDE_CODE_EFFORT_LEVEL, which would override
--effort; unset it to replay claude.argv the same way.

`--harness codex` runs the session with `codex exec` instead of `claude -p`.
It runs cases without --workspace and with --workspace review in the read-only
sandbox, and cases with --workspace fixtures in the workspace-write sandbox. It
refuses --workspace repository, --artifact, --require-multiple-turns, and --language.
It passes the effort as model_reasoning_effort. Tested with codex-cli 0.167.0;
older releases reject some of the --disable features.

codex reads AGENTS.md from CODEX_HOME and skills from HOME whatever its flags,
so the session runs with an empty HOME and a CODEX_HOME that holds only a link
to the file the user's auth.json resolves to, through which codex reads and
refreshes the login. It also starts without any XDG_* variable, through which
Git and other tools would read the user's configuration and cache. The runner
refuses a TMPDIR inside a Git checkout, whose AGENTS.md and skills codex would
read.

Without --workspace, the prompt asks codex to read the skills without naming
Claude's Read tool. The answer is the message codex writes with -o; a session
codex reports as rerouted to another model is refused. <out name>.run.txt takes
its tokens and completed tool items from the --json events and the duration
from the runner's clock. Codex reports no cost and no turn count: turns is
n/a, and cost_usd is estimated from the token counts at the list price of
CODEX_PRICE_PER_MTOK, which cost_basis says, or n/a for a model the table
does not price; the token counts are n/a too where every turn reports zero
usage.

With --workspace fixtures, the session reads prompt.md as it is and finds the
skills in .agents/skills/. It may write in three places: its session
directory, that directory's .git, and an empty HOME and TMPDIR of its own.
The .git is listed because workspace-write otherwise keeps it read-only, and
the case commits. /tmp and the runner's TMPDIR, which hold the run's files,
are not writable. Unlike a claude session, it has no network. It may start
subagents. A cache it keeps, such as the address-review ledger, goes to
$HOME/.cache, which starts empty in every run, so an XDG_CACHE_HOME the caller
sets has no effect. Git finds no identity in its HOME, so it commits as
`Skill Case <case@example.invalid>`. run.txt holds the metrics
above, plus skills_loaded, the staged skills whose .agents/skills/<name>/SKILL.md
a command that exited 0 names, and usage_scope: codex exec --json reports the
main session's items and tokens alone, so tokens, tool_items, and skills_loaded
leave out what subagents did, while duration_s covers the whole session.

With --workspace review, codex starts in the checkout, as claude does, and
finds the skills in its .agents/skills/, which <skills> names and
.git/info/exclude hides from git status. Where the checkout has skills of
its own in .agents/skills/ or .codex/skills/, they stay there, and each of
their SKILL.md files gets a skills.config entry of the session that disables
it. Where .agents/skills/ is the checkout's, the staged skills go to
.agents/skills/ under the session's HOME instead, work/home/, where codex
finds a user's skills, and <skills> names that directory. run.txt records
the count as repo_skills_disabled. A symbolic link in either directory is
refused, since codex matches a disabling entry
against the path it reached the skill by. codex reads
no AGENTS.md of the checkout on its own (project_doc_max_bytes=0); the system
prompt file a claude session gets reaches it as developer_instructions. The
review is the message codex writes with -o, and run.txt holds the metrics above,
skills_loaded, and usage_scope, as for a fixtures case. The session may start
subagents, which a caller case's trigger asks for. --audit-tools lists in
tools.txt the commands the main session ran, without the `<shell> -lc` wrapper,
and flags in access.txt each command a Bash call of a claude session would be
flagged for, and every file change, web search, and MCP tool call. A command of
a subagent is in neither file, since codex exec --json reports none.

A failed or interrupted run keeps the events in `session.jsonl`. A dry run
writes `codex.argv` in place of `claude.argv`; a session started from it as is
reads the user's HOME, CODEX_HOME, and XDG_* variables, commits under the
user's Git identity, and for a fixtures case writes in the user's TMPDIR; the
run replaces all of them as described above. A review dry run has no checkout,
so its developer_instructions hold the caller's trigger body alone, or are
absent.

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
import re
import shutil
import signal
import stat
import sqlite3
import subprocess
import sys
import tempfile
import time
import unicodedata
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

from skill_case_gradle import read_gradle_config
from skill_case_review import collect_codex_tool_calls, collect_review
from skill_case_workspace import (
    check_overlay, collect_fixture_files, collect_fixtures, collect_repository, commit_id, instructions_body,
    prepare_fixtures, prepare_repository, regular_artifact, validate_session,
)
from skill_tree import KINDS, Refusal, Repository, normalize, not_a_skill

# The result that holds the tree id of the skill under test.
SKILL_TREE = "skill-tree"
# The scratch subdirectory that holds a copy of the case's top-level files, taken before the session.
CASE_INPUTS = "case-inputs"

# The instructions file a review case's empty caller file names: final-review's trigger.
DEFAULT_TRIGGER = "agent-packages/final-review/.apm/instructions/final-review.instructions.md"
# The prompt placeholders of a review case.
REVIEW_PLACEHOLDER = re.compile(rb"<(?:skills|base|head|handover)>")

# The effort of a run that names none; change it here to move every case to another effort.
DEFAULT_EFFORT = {"claude": "medium", "codex": "high"}

# A Codex model ID that names its version, its class, and maybe a snapshot date, such as gpt-6.2-sol or
# gpt-5-mini-2025-08-07; group 1 is the class.
CODEX_MODEL_ID = re.compile(r"gpt-\d+(?:\.\d+)*-([a-z][a-z0-9-]*?)(?:-\d{4}-\d{2}-\d{2})?")


def model_class(harness: str, model: str) -> str:
    """Returns the name of the result directory's model part: the class of a Codex model ID, else the model as given.

    For gpt-6.2-sol it returns sol, so a newer model of the same class writes to the same directory, and the
    directory reads like that of a Claude alias such as opus. A Claude model, and a Codex model whose ID names no
    class, such as gpt-5-2025-08-07, are returned unchanged.
    """
    match = CODEX_MODEL_ID.fullmatch(model) if harness == "codex" else None
    return match[1] if match else model


DEFAULT_COMPANIONS = [
    "agent-packages/english-us-developer-style/.apm/skills/english-developer-style"
]


def parse_args(argv: list[str], environ=os.environ) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="run_skill_case.py",
        description="Run one regression case of a skill through claude -p or codex exec.",
    )
    parser.add_argument("--allowance-usd", help="override the case estimate in USD for an active allowance budget")
    parser.add_argument(
        "--harness",
        choices=("claude", "codex"),
        default="claude",
        help="the agent CLI that runs the session (default: claude); codex runs cases without --workspace or"
        " with --workspace fixtures or review",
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
        help="pass --effort to claude, or model_reasoning_effort to codex (default: $EFFORT, else"
        f" {DEFAULT_EFFORT['claude']} for claude and {DEFAULT_EFFORT['codex']} for codex)",
    )
    parser.add_argument(
        "--language", help="set Claude's response language (default: English; claude only)"
    )
    parser.add_argument(
        "--require-multiple-turns",
        action="store_true",
        help="reject a session that ends before a second turn",
    )
    parser.add_argument(
        "--dry-run",
        metavar="DIR",
        help="copy the skills into DIR, write the prompt and the claude or codex argv, and stop",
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
                        help="write results in a named subdirectory (repository default: $RUN_NAME)")
    parser.add_argument("--keep-workspace", action="store_true",
                        help="print and retain the temporary directory after success")
    parser.add_argument("case_dir", help="the case directory, holding prompt.md")
    parser.add_argument("model", help="a claude --model alias, or a codex model name")
    parser.add_argument("out_name", help="the base name of the result files")
    args = parser.parse_args(argv)
    if args.workspace == "repository" and args.run_name is None:
        args.run_name = environ.get("RUN_NAME") or None
    if args.dry_run == "":
        parser.error("--dry-run needs a directory")
    if args.rev == "":
        parser.error("--rev needs a revision; omit it to take the skills from the working copy")
    for name, use in (("model", "the directory <case>/<class>-<effort>/"), ("out_name", "the files <out_name>.*")):
        value = getattr(args, name)
        if value in ("", ".", "..") or "/" in value or os.sep in value:
            parser.error(
                f"{name} must be a single file name, since it names {use} the run writes; got {value!r}"
            )
    if args.run_name is not None and (args.run_name in ("", ".", "..") or "/" in args.run_name):
        parser.error("--run-name must be a single directory name")
    if args.harness == "codex":
        if args.workspace == "repository":
            parser.error("--workspace repository runs with --harness claude only; the codex harness runs"
                         " cases without --workspace or with --workspace fixtures or review")
        if args.artifact and not args.workspace:
            parser.error("--artifact needs a session that writes files; the codex harness runs a case without"
                         " --workspace in a read-only session")
        if args.require_multiple_turns:
            parser.error("--require-multiple-turns reads Claude's turn count; codex exec reports no turn count")
        if args.language is not None:
            parser.error("--language sets Claude's response language; codex has no such setting")
    if not args.effort:
        args.effort = DEFAULT_EFFORT[args.harness]
    if "/" in args.effort or os.sep in args.effort:
        parser.error(f"--effort names the directory <class>-<effort> the run writes; got {args.effort!r}")
    if args.language is None:
        args.language = "English"
    args.result_dir = f"{model_class(args.harness, args.model)}-{args.effort}"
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
            if baseline and args.workspace == "repository":
                prompt = case_dir / "prompt-baseline.md"
        self.prompt = prompt
        self.read_skills = [] if baseline else read_skills
        self.records_tree = bool(args.rev) and not baseline and prompt.name == "prompt.md"
        self.commit: str | None = None
        self.skill_tree: bytes | None = None  # what skill-tree holds, if recorded
        self.case_dir = case_dir
        self.fresh_results = args.workspace is not None
        self.results: list[str] = []  # the file names the run writes to dest
        self.dest = case_dir / args.result_dir
        if args.workspace == "fixtures":
            self.dest = case_dir / "results" / f"{args.out_name}-{args.result_dir}"
        if not args.rev:
            self.dest /= "local"
        if args.workspace != "fixtures" and (baseline or prompt.name != "prompt.md"):
            self.dest /= "baseline"
        if args.run_name:
            self.dest /= args.run_name
        self.companion_trees: dict[str, bytes] = {}
        self.trigger: bytes | None = None  # the body of a review case's caller trigger
        self.sb_index: str | None = None  # the sb_index value of a review run's run.txt; see build_sb_index
        self.sb_models: Path | None = None  # the AST_BRO_MODEL_DIR of a review session, where sb is on PATH
        # The SKILL.md files of a codex review checkout's own .agents/skills and .codex/skills, which the session
        # gets disabled; None outside a codex review.
        self.repo_skills: list[Path] | None = None
        # Whether a codex review stages the skills under the session's HOME, because the checkout has .agents/skills
        # of its own.
        self.skills_in_home = False
        # The directory of work/ the runner staged the skills in, where it lies inside the session's checkout or
        # fixtures; a link into it is published as <skills>, not as a file of the case. None where it lies outside.
        self.session_skills: Path | None = None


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
        # Claude's prompt keeps its wording, which committed Claude results answer; codex has no Read tool.
        how = " with the Read tool" if args.harness == "claude" else ""
        lines += [
            f"Before you write anything, read each of these files in full{how}, and follow them:",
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
                "--output-format", "stream-json", "--verbose", "--effort", args.effort]
        return argv
    argv = ["claude", "-p", "--safe-mode", "--settings", settings, "--model", args.model, "--effort", args.effort]
    if args.workspace in ("repository", "review"):
        argv += ["--append-system-prompt-file", str(work / "instructions.md")]
    else:
        argv += ["--tools", "Read,Write" if args.artifact else "Read"]
    argv += ["--output-format", "stream-json", "--verbose"] if args.audit_tools else ["--output-format", "json"]
    argv += ["--permission-mode", "bypassPermissions", "--no-session-persistence"]
    return argv


# The file codex exec writes its final message to, beside session/.
CODEX_ANSWER = "codex-answer.md"
# Features of codex that reach outside the staged skills. In codex-cli 0.167.0, --disable multi_agent leaves the
# spawn_agent tool in the session.
CODEX_DISABLED_FEATURES = ("apps", "plugins", "image_generation", "multi_agent", "goals", "memories", "browser_use",
                           "computer_use", "in_app_browser")


def codex_argv(args: argparse.Namespace, work: Path, instructions: bytes | None = None,
               disabled_skills: list[Path] | None = None) -> list[str]:
    """Return the codex exec command of a run without a workspace, or with a fixtures or review workspace.

    A run without a workspace is read-only and answers with the message -o
    writes. A review run is read-only too, may start subagents, and answers
    with the message -o writes. It reads no AGENTS.md of the checkout on its
    own: instructions, the system prompt file a claude review session gets,
    reaches it as developer instructions instead. Each SKILL.md of disabled_skills gets a skills.config entry that
    disables it. A fixtures run may write in three places: session/, session/.git,
    and the HOME and TMPDIR of codex_fixture_env(). The .git is listed because
    workspace-write otherwise keeps it read-only, and the session commits.
    /tmp and the runner's TMPDIR, which hold work/, are not writable. It has no network, and it may start
    subagents.

    codex_home() supplies the rest of the isolation: --ignore-user-config skips
    config.toml alone, and codex reads AGENTS.md from CODEX_HOME and skills
    from HOME whatever the flags.
    """
    session = work / "session"
    if args.workspace == "fixtures":
        roots = [str(session / ".git"), *(str(work / name) for name in CODEX_FIXTURE_DIRS)]
        sandbox = ["-s", "workspace-write", "-c", f"sandbox_workspace_write.writable_roots={json.dumps(roots)}",
                   "-c", "sandbox_workspace_write.exclude_tmpdir_env_var=true",
                   "-c", "sandbox_workspace_write.exclude_slash_tmp=true"]
        disabled = [feature for feature in CODEX_DISABLED_FEATURES if feature != "multi_agent"]
        answer = []
        config = []
    elif args.workspace == "review":
        sandbox = ["-s", "read-only"]
        # A caller case's trigger runs final-review in a fresh subagent.
        disabled = [feature for feature in CODEX_DISABLED_FEATURES if feature != "multi_agent"]
        answer = ["-o", str(work / CODEX_ANSWER)]
        config = ["-c", "project_doc_max_bytes=0"]
        if instructions and instructions.strip():
            config += ["-c", f"developer_instructions={toml_string(instructions, work / 'instructions.md')}"]
        if disabled_skills:
            entries = ", ".join(f"{{path = {toml_string(os.fsencode(path), path)}, enabled = false}}"
                                for path in disabled_skills)
            config += ["-c", f"skills.config=[{entries}]"]
    else:
        sandbox = ["-s", "read-only"]
        disabled = list(CODEX_DISABLED_FEATURES)
        answer = ["-o", str(work / CODEX_ANSWER)]
        config = []
    argv = ["codex", "exec", "-m", args.model, "-c", f"model_reasoning_effort={json.dumps(args.effort)}",
            *sandbox, "--skip-git-repo-check", "--ephemeral", "--ignore-user-config", "--ignore-rules",
            "-c", "skills.bundled.enabled=false", "-c", 'web_search="disabled"', *config]
    for feature in disabled:
        argv += ["--disable", feature]
    argv += ["-C", str(session), *answer, "--json", "-"]
    return argv


def toml_string(text: bytes, source: Path) -> str:
    """Return text as a TOML basic string, the form codex parses the value of a -c override in."""
    try:
        decoded = text.decode("utf-8")
    except UnicodeDecodeError as error:
        raise Refusal(f"{source} is not UTF-8 (byte 0x{text[error.start]:02x} at offset {error.start}), and codex"
                      " takes developer instructions as text") from None
    # JSON escapes every control character TOML forbids but DEL, and writes no escape TOML lacks.
    return json.dumps(decoded, ensure_ascii=False).replace("\x7f", "\\u007f")


# The directory, relative to a codex review checkout or to the session's HOME, that holds the staged skills; codex
# discovers skills in both.
CODEX_REVIEW_SKILLS = Path(".agents/skills")
# The directory of work/ that is the HOME of a codex review whose checkout has .agents/skills of its own.
CODEX_REVIEW_HOME = "home"
# The directories of a checkout that codex reads repository skills from: .agents/skills, and skills/ in the project
# configuration folder .codex (codex-rs/ext/skills/src/host_roots.rs roots_from_layer_stack in codex-cli 0.167.0).
CODEX_REPO_SKILL_DIRS = (CODEX_REVIEW_SKILLS, Path(".codex/skills"))


def repository_skills(skills: Path) -> list[Path]:
    """Return every SKILL.md below skills, a directory of CODEX_REPO_SKILL_DIRS in a checkout, where codex discovers
    them as repository skills.

    codex walks the directory, hidden directories included, and takes each file named SKILL.md as a skill
    (codex-rs/ext/skills/src/loader/discovery.rs in codex-cli 0.167.0). A skills.config entry that disables one is
    matched against the path the walk reached it by, while the entry's own path is canonicalized
    (codex-rs/config/src/skills_config.rs), so a symbolic link in the directory is refused: the entry would miss the
    skill behind it. work/ is a real path, so the paths returned here are the ones the walk reaches.
    """
    found = []
    for directory, subdirectories, files in os.walk(skills):
        for name in subdirectories + files:
            if os.path.islink(os.path.join(directory, name)):
                raise Refusal(f"The case's checkout holds the symbolic link {Path(directory, name)} in"
                              f" {skills.parent.name}/{skills.name}. codex would read a skill behind it that the"
                              " runner cannot disable, so a codex review needs a case without one")
        found += [Path(directory, name) for name in files if name == "SKILL.md"]
    return sorted(found)
# The directories of work/ that a codex fixtures session uses as its HOME and TMPDIR, and may write.
CODEX_FIXTURE_DIRS = ("home", "tmp")


def codex_fixture_env(work: Path) -> dict[str, str]:
    """Return the HOME and TMPDIR of a codex fixtures session: empty directories the sandbox lets it write."""
    return {"HOME": str(work / "home"), "TMPDIR": str(work / "tmp")}


def fixture_skills_root(args: argparse.Namespace) -> str:
    """Return the directory of a fixtures session that holds skills/, where the harness's CLI discovers them."""
    return ".agents" if args.harness == "codex" else ".claude"


def session_argv(args: argparse.Namespace, work: Path, instructions: bytes | None = None,
                 disabled_skills: list[Path] | None = None) -> list[str]:
    """Return the command of the session; instructions and disabled_skills are a codex review's; see codex_argv."""
    if args.harness == "codex":
        return codex_argv(args, work, instructions, disabled_skills)
    return claude_argv(args, work)


def capture_name(args: argparse.Namespace) -> str:
    """Return the name of the file in work/ that keeps what the CLI prints."""
    return "session.jsonl" if args.harness == "codex" else "session.json"


# Variables that point a shell at startup files outside HOME.
CODEX_SHELL_STARTUP = ("ZDOTDIR", "BASH_ENV", "ENV")


def claude_env() -> dict[str, str]:
    """Return the environment of a claude session: the runner's, without CLAUDE_CODE_EFFORT_LEVEL and SKILL_CASE_REPO.

    An exported effort then does not override the --effort the runner passes,
    which the result directory names, and an exported SKILL_CASE_REPO, which
    only build.sh gets, does not show the session where the skills live.
    """
    return {name: value for name, value in os.environ.items()
            if name not in ("CLAUDE_CODE_EFFORT_LEVEL", "SKILL_CASE_REPO")}


# The author and committer of a commit a codex session makes. Its empty HOME holds no Git configuration, and Git
# cannot always derive an identity from the host.
CODEX_GIT_IDENTITY = {"GIT_AUTHOR_NAME": "Skill Case", "GIT_AUTHOR_EMAIL": "case@example.invalid",
                      "GIT_COMMITTER_NAME": "Skill Case", "GIT_COMMITTER_EMAIL": "case@example.invalid"}


@contextlib.contextmanager
def codex_home(temp_root: Path) -> Iterator[dict[str, str]]:
    """Yield the environment of a codex session with an empty HOME and a CODEX_HOME that holds only auth.json.

    auth.json there is a link to the file the user's auth.json resolves to at
    the start, so a login codex refreshes during the session lands in that
    file: codex follows the link and replaces the file it names.
    """
    user_auth = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").absolute() / "auth.json"
    root = Path(tempfile.mkdtemp(prefix="run_skill_case-codex-", dir=temp_root))
    try:
        (root / "home").mkdir()
        (root / "codex").mkdir()
        if user_auth.is_file():
            (root / "codex" / "auth.json").symlink_to(os.path.realpath(user_auth))
        env = dict(os.environ, HOME=str(root / "home"), CODEX_HOME=str(root / "codex"), **CODEX_GIT_IDENTITY)
        # A shell codex starts reads its startup files from these instead of HOME.
        for name in CODEX_SHELL_STARTUP:
            env.pop(name, None)
        # Git, and any tool the session runs, reads the user's configuration and cache from these instead of HOME.
        for name in [name for name in env if name.startswith("XDG_")]:
            del env[name]
        yield env
    finally:
        shutil.rmtree(root, ignore_errors=True)


def refuse_codex_project(temp_root: Path) -> None:
    """Refuse a temporary directory inside a Git checkout.

    codex takes the nearest directory with .git as the project root and reads
    AGENTS.md, .agents/skills, and .codex from every directory between that
    root and the session's; without one, it reads the empty session directory alone.
    """
    for directory in (temp_root, *temp_root.parents):
        if os.path.lexists(directory / ".git"):
            sys.exit(f"The temporary directory {temp_root} is inside the checkout {directory}, whose AGENTS.md and"
                     " skills codex would read. Set TMPDIR to a directory outside any checkout.")


# The directory sb writes its index to, in the root of the repository it searches.
SB_INDEX = ".ast-bro"
SB_INDEX_TIMEOUT_S = 900


def sb_model_dir() -> Path:
    """Return the directory sb keeps its embedding model in, as sb's cache_root() resolves it.

    That is AST_BRO_MODEL_DIR, else the legacy AST_OUTLINE_MODEL_DIR, else ast-bro/models in the cache directory the
    Rust crate dirs returns from dirs::cache_dir().
    """
    for variable in ("AST_BRO_MODEL_DIR", "AST_OUTLINE_MODEL_DIR"):
        if variable in os.environ:
            return Path(os.environ[variable])
    if sys.platform == "darwin":
        cache = Path.home() / "Library/Caches"
    elif sys.platform == "win32":
        cache = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData/Local")
    else:
        xdg = os.environ.get("XDG_CACHE_HOME", "")
        cache = Path(xdg) if os.path.isabs(xdg) else Path.home() / ".cache"
    return cache / "ast-bro/models"


def build_sb_index(work: Path) -> str:
    """Build the index of `sb search` in the review checkout work/session/, and return run.txt's sb_index value.

    On first use sb writes its index into the checkout and reads its embedding model from its model cache
    (sb_model_dir), which it downloads where it is missing. A codex review session can do neither: its sandbox is
    read-only and has no network. A claude session would leave the index in the checkout. The runner builds the
    index here, before it stages any skill, so the index holds the checkout alone, and .git/info/exclude hides it
    from git status. The build runs in the runner's environment, where sb resolves the cache itself and moves an
    ast-outline cache to it as on any run; the session gets sb_model_dir() as AST_BRO_MODEL_DIR, since a codex
    session's HOME is another directory.

    Returns "built", or "unavailable (<reason>)" where the build fails; the review then runs without the index.
    """
    session = work / "session"
    exclude = session / ".git/info/exclude"
    exclude.parent.mkdir(exist_ok=True)
    with exclude.open("a", encoding="utf-8") as stream:
        stream.write(f"\n/{SB_INDEX}/\n")
    try:
        built = subprocess.run(["sb", "index", "."], cwd=session, stdin=subprocess.DEVNULL,
                               capture_output=True, timeout=SB_INDEX_TIMEOUT_S)
    except subprocess.TimeoutExpired:
        return f"unavailable (sb index ran over {SB_INDEX_TIMEOUT_S} s)"
    except OSError as error:
        return f"unavailable (cannot start sb: {error.strerror})"
    if built.returncode != 0:
        lines = built.stderr.decode("utf-8", errors="replace").strip().splitlines()
        return f"unavailable (sb index exited with {built.returncode}" + (f": {lines[-1]})" if lines else ")")
    return "built"


# What a link into work/ becomes in a published result, by the directory of work/ it names. A path in the checkout
# becomes relative to its root, and so does one in fixtures/, the copy of a fixtures case's files that the diff of a
# changed file names on its --- line. A path in the staged skills or the handover starts with the placeholder the
# prompt names that directory with.
SESSION_PATH_ROOTS = {b"session": b"", b"fixtures": b"", b"skills": b"<skills>", b"home/.agents/skills": b"<skills>",
                      b"handover": b"<handover>"}


def session_path_roots(staged: Path | None) -> dict[bytes, bytes]:
    """Return SESSION_PATH_ROOTS with staged, the directory of work/ that holds skills the runner staged inside the
    session, added as <skills>."""
    roots = dict(SESSION_PATH_ROOTS)
    if staged is not None:
        roots[os.fsencode(staged.as_posix())] = b"<skills>"
    return roots


def session_path_pattern(work: Path, roots: dict[bytes, bytes] = SESSION_PATH_ROOTS) -> re.Pattern[bytes]:
    """Return a pattern of a path into a directory of work/ that roots names, with or without file://.

    work is matched as given, as its real path, and without a leading /private, which macOS adds to /var and /tmp.
    Group 1 is the directory, and group 2 the slash after it, absent where the path names the directory itself. A
    period after the directory ends a sentence, and one followed by a letter or digit, as in session.jsonl, makes
    another name.
    """
    spellings = {str(work), os.path.realpath(work)}
    spellings |= {spelling.removeprefix("/private") for spelling in spellings if spelling.startswith("/private/")}
    prefixes = b"|".join(re.escape(os.fsencode(spelling)) for spelling in sorted(spellings, key=len, reverse=True))
    names = b"|".join(re.escape(name) for name in sorted(roots, key=len, reverse=True))
    return re.compile(rb"(?:file://)?(?:" + prefixes + rb")/(" + names + rb")(?:(/)|(?![\w-]|\.\w))")


def relative_session_path(match: re.Match[bytes], roots: dict[bytes, bytes] = SESSION_PATH_ROOTS) -> bytes:
    root = roots[match[1]]
    if match[2]:
        return root + b"/" if root else b""
    return root or b"."


def rewrite_session_paths(work: Path, paths: list[Path], staged: Path | None = None) -> int:
    """Rewrite in each text file of paths the links into work/ a session wrote, and return how many were rewritten.

    work/ is removed after the run, so a link into it, such as /private/var/.../session/src/Foo.java:12, is dead in
    the published result. It becomes src/Foo.java:12, relative to the checkout root; see SESSION_PATH_ROOTS. staged
    is the directory of work/ that holds the skills the runner staged inside the session, where it did; a link into
    it starts with <skills>. A file that holds a NUL byte or is not UTF-8 is left as it is.
    """
    roots = session_path_roots(staged)
    pattern = session_path_pattern(work, roots)
    rewritten = 0
    for path in paths:
        data = path.read_bytes()
        if b"\0" in data:
            continue
        try:
            data.decode("utf-8")
        except UnicodeDecodeError:
            continue
        data, count = pattern.subn(lambda match: relative_session_path(match, roots), data)
        if count:
            path.write_bytes(data)
            rewritten += count
    return rewritten


def session_results(work: Path, args: argparse.Namespace, plan: Plan) -> list[Path]:
    """Return the files of work/out/ the session wrote: the review, or the files of a fixtures workspace."""
    out = work / "out"
    if args.workspace == "review":
        return [out / f"{args.out_name}.md"]
    own = {"run.txt", SKILL_TREE, *plan.companion_trees}
    return sorted(path for path in out.rglob("*")
                  if path.is_file() and not path.is_symlink() and path.relative_to(out).as_posix() not in own)


def prepare(args: argparse.Namespace, repo: Repository, plan: Plan, work: Path, shown: Path) -> None:
    """Stage skills and workspace inputs, and write the prompt and tree markers.

    Claude starts in work/session/. The prompt names files under shown/,
    the path work/ has when the caller inspects it or Claude reads it.
    """
    for sub in ("skills", "out", "session"):
        (work / sub).mkdir()
    if args.workspace in ("fixtures", "repository"):
        # Collection after the session reads these files; a checkout during the session must not change them.
        # The session can read them too, so the README, which states how the case is graded, stays out.
        (work / CASE_INPUTS).mkdir()
        for entry in plan.case_dir.iterdir():
            if entry.is_file() and entry.name != "README.md":
                shutil.copy2(entry, work / CASE_INPUTS / entry.name)
    skills_dir = work / "skills"
    if args.workspace == "fixtures":
        if args.harness == "codex":
            for name in CODEX_FIXTURE_DIRS:
                (work / name).mkdir()
        prepare_fixtures(plan.case_dir, work, dry_run=shown != work, skills_root=fixture_skills_root(args))
        skills_dir = work / "session" / fixture_skills_root(args) / "skills"
        skills_dir.mkdir(parents=True, exist_ok=True)
        plan.session_skills = skills_dir.relative_to(work)
    elif args.workspace in ("repository", "review") and shown == work:
        prepare_repository(plan.case_dir, work, review=args.workspace == "review", trigger=plan.trigger)
    if args.workspace == "review" and args.harness == "codex":
        # The checkout's own skills are part of the change under review and stay where they are; the session gets
        # them disabled. Where they are in .agents/skills, the staged skills go to the session's HOME, where codex
        # finds a user's skills.
        plan.repo_skills = []
        for repo_dir in CODEX_REPO_SKILL_DIRS:
            found = work / "session" / repo_dir
            if (file_kind(found.parent) not in ("absent", "directory")
                    or file_kind(found) not in ("absent", "directory")):
                raise Refusal(f"The case's checkout holds {repo_dir} or {repo_dir.parent} as other than a directory,"
                              " where codex looks for the repository's skills")
            if file_kind(found) == "directory":
                plan.repo_skills += repository_skills(found)
        skills_dir = work / "session" / CODEX_REVIEW_SKILLS
        if file_kind(skills_dir) == "directory":
            plan.skills_in_home = True
            skills_dir = work / CODEX_REVIEW_HOME / CODEX_REVIEW_SKILLS
        skills_dir.mkdir(parents=True)
        if not plan.skills_in_home and shown == work:
            plan.session_skills = skills_dir.relative_to(work)
            # The staged skills are not part of the change under review, so git status leaves them out. Where the
            # checkout has .agents/skills of its own, the staged ones are in HOME, and that directory stays visible.
            exclude = work / "session/.git/info/exclude"
            exclude.parent.mkdir(exist_ok=True)
            with exclude.open("a", encoding="utf-8") as stream:
                stream.write(f"\n/{CODEX_REVIEW_SKILLS}/\n")
    if args.workspace == "review" and shown == work:
        if shutil.which("sb") is None:
            plan.sb_index = "unavailable (sb not on PATH)"
        else:
            # Before any skill is staged, so the index holds the checkout alone.
            plan.sb_models = sb_model_dir()
            plan.sb_index = build_sb_index(work)
    if args.workspace == "review":
        if plan.trigger is not None:
            (work / "trigger-body.md").write_bytes(plan.trigger)
        if (plan.case_dir / "handover").is_dir():
            shutil.copytree(plan.case_dir / "handover", work / "handover", symlinks=True)
    for skill in args.companion + plan.read_skills:
        stage(repo, plan.commit, skill, skills_dir)
    if plan.skill_tree is not None:
        (work / "out" / SKILL_TREE).write_bytes(plan.skill_tree)
    for name, tree in plan.companion_trees.items():
        (work / "out" / name).write_bytes(tree)
    if args.workspace == "repository" and not plan.read_skills:
        prompt = plan.prompt.read_bytes()
    elif args.workspace == "repository":
        skill = os.fsencode(shown / "skills" / plan.read_skills[0].name)
        prompt = plan.prompt.read_bytes().replace(b"<skill>", skill)
    elif args.workspace == "review":
        values = {b"<skills>": os.fsencode(shown / skills_dir.relative_to(work)),
                  b"<base>": commit_id(plan.case_dir / "base").encode(),
                  b"<head>": commit_id(plan.case_dir / "head").encode(),
                  b"<handover>": os.fsencode(shown / "handover")}
        # One pass, so a placeholder inside a value, such as in the path of shown, stays as it is.
        prompt = REVIEW_PLACEHOLDER.sub(lambda match: values[match[0]], plan.prompt.read_bytes())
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


def write_output(case_dir: Path, dest: Path, out: Path, *, fresh: bool = False) -> None:
    """Copy each file of out to dest, refusing to write anywhere else.

    With fresh=True, a destination that holds any file is refused, and each
    result is created with O_EXCL, so a file that appears after that check
    is refused too. Otherwise the results replace files of the same name in
    place.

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

    Where the file system supports flock, an exclusive lock on dest is held
    from the checks to the end, so two runs that write to one dest at once
    take turns, and neither removes a result the other has created. A run
    that has to wait says so first, naming out, which holds its results.
    """
    current = case_dir
    fd = None
    results: list[tuple[int | None, Path, int]] = []
    created: list[tuple[str, int, int]] = []
    parents: dict[Path, int] = {}
    created_dirs: list[tuple[str, os.stat_result, int]] = []
    try:
        fd = os.open(case_dir, os.O_RDONLY | os.O_DIRECTORY)
        for part in dest.relative_to(case_dir).parts:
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
            # Some network file systems have no flock; the run then writes unlocked, as one run alone does.
            if error.errno not in (errno.ENOLCK, errno.EOPNOTSUPP, errno.ENOTSUP):
                raise
        if fresh and os.listdir(fd):
            raise Refusal(f"{dest} already holds results. Choose a new --run-name for this run.")
        current = out
        for path in staged_files(out):
            relative = path.relative_to(out)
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
                # Created with O_EXCL below, so a file that appeared after the check above is refused, not replaced.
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


def plan_artifacts(requested: list[tuple[str, str]], results: list[str]) -> dict[str, str]:
    """Add the requested artifacts to results; one may replace the answer, results[0].

    Names that differ only in case count as one, since a case-insensitive
    file system stores them as one file.
    """
    artifacts = {}
    taken = {portable_name(name) for name in results[1:]}
    for name, source in requested:
        key = portable_name(name)
        if key in taken or (key == portable_name(results[0]) and name != results[0]):
            raise Refusal(f"--artifact result {name} has more than one producer. Choose a different suffix.")
        taken.add(key)
        artifacts[name] = source
        if name != results[0]:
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
        if len(plan.read_skills) > 1 or not plan.read_skills and plan.prompt.name == "prompt.md":
            raise Refusal("A repository workspace needs one skill for the <skill> path in prompt.md")
        if not plan.prompt.is_file():
            kind = "a repository baseline" if plan.prompt.name == "prompt-baseline.md" else "a repository workspace"
            raise Refusal(f"{plan.prompt} is required for {kind}")
        required = ["repo", "base"]
        if (case_dir / "tag").is_file():
            required.append("production-paths")
        elif (case_dir / "change.patch").is_file() or (case_dir / "change-message.txt").is_file():
            required += ["change.patch", "change-message.txt", "production-paths"]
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
        check_overlay(case_dir)
        plan.results = [f"{args.out_name}.md", "run.txt"]
        if args.audit_tools:
            plan.results += ["tools.txt", "access.txt"]
    else:
        plan.results = [f"{args.out_name}.md", f"{args.out_name}.run.txt"]
    plan.results += [SKILL_TREE] if plan.records_tree else []
    args.artifact = plan_artifacts(args.artifact, plan.results)
    check_output(case_dir, plan.dest, plan.results)
    if plan.fresh_results and plan.dest.is_dir() and any(plan.dest.iterdir()):
        raise Refusal(f"{plan.dest} already holds results. Choose a new --run-name for this run.")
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
    trigger_blob = None
    if args.workspace == "review" and (case_dir / "caller").is_file():
        trigger_blob = read_trigger(repo, plan, case_dir / "caller", source)
    if plan.records_tree and plan.commit is not None:
        if args.workspace == "review":
            plan.skill_tree = b"".join(
                repo.tree_id(plan.commit, skill.path, str(skill), source).rstrip(b"\n")
                + b" " + os.fsencode(skill.name) + b"\n"
                for skill in plan.read_skills + args.companion
            )
            # A trigger-only edit changes no skill tree, so the trigger's blob is recorded too.
            if trigger_blob is not None:
                plan.skill_tree += trigger_blob + b" trigger\n"
        else:
            plan.skill_tree = repo.tree_id(plan.commit, args.skill.path, str(args.skill), source)
    for skill in args.companion:
        name = f"skill-tree-{skill.name}"
        if name in plan.companion_trees:
            plan.companion_trees[name] = repo.tree_id(plan.commit, skill.path, str(skill), source)
    return plan


def read_trigger(repo: Repository, plan: Plan, caller: Path, source: str) -> bytes | None:
    """Set plan.trigger to the body of the instructions file caller names, read from source.

    An empty caller names final-review's trigger. Returns the file's blob id in a pinned run, else None.
    """
    try:
        lines = [line.strip() for line in caller.read_text(encoding="utf-8").splitlines() if line.strip()]
    except UnicodeDecodeError:
        raise Refusal(f"{caller} is not UTF-8; leave it empty or name one instructions file") from None
    if len(lines) > 1:
        raise Refusal(f"{caller} names {len(lines)} files; leave it empty or name one instructions file")
    path = posixpath.normpath(lines[0]) if lines else DEFAULT_TRIGGER
    if posixpath.isabs(path) or path.split("/")[0] == "..":
        raise Refusal(f"{caller} names {lines[0]}; name an instructions file relative to the repository root")
    label = f"{path} (named by {caller})" if lines else path
    blob = None
    if plan.commit is not None:
        kind = repo.kind(plan.commit, path)
        if kind != "regular file":
            raise Refusal(f"{label} in {source} is {'absent' if kind == 'absent' else 'a ' + kind};"
                          " a caller case needs it as a regular file")
        text = repo.git("cat-file", "blob", f"{plan.commit}:{path}")
        blob = repo.value("rev-parse", f"{plan.commit}:{path}")
    else:
        file = repo.root / path
        kind = file_kind(file)
        if kind != "regular file" or file.parent.resolve() != file.parent:
            raise Refusal(f"{label} in {source} is {kind if kind == 'absent' else 'not a regular file'};"
                          " a caller case needs it as a regular file without a symbolic link in its path")
        text = file.read_bytes()
    plan.trigger = instructions_body(text, f"{label} in {source}")
    return blob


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
    tokens = session_tokens(session)
    (out / results[1]).write_text(
        f"cost_usd: {session['total_cost_usd']:.4f}\ntokens: {tokens}\n"
        f"turns: {turns}\n"
        f"duration_s: {session['duration_ms'] // 1000}\n"
        f"effort: {args.effort}\nmodel: {args.model}\n",
        encoding="utf-8",
    )


def session_tokens(session: dict) -> int:
    usage = session["usage"]
    return sum(
        usage.get(key, 0)
        for key in (
            "input_tokens",
            "cache_creation_input_tokens",
            "cache_read_input_tokens",
            "output_tokens",
        )
    )


# USD per million tokens (input, cached input, output) at the Standard tier for a request of at most 272K input
# tokens, from https://developers.openai.com/api/docs/pricing as read on 2026-12-11. The event stream sums a session's
# requests, so a request past 272K, which the long-context rate bills higher, still costs the short-context rate here.
CODEX_PRICE_PER_MTOK = {
    "gpt-6.2-astra": (8.00, 0.40, 40.00),
    "gpt-6.2-sol": (2.00, 0.10, 10.00),
    "gpt-6.1-sol": (2.00, 0.10, 10.00),
    "gpt-6.1-terra": (1.00, 0.05, 5.00),
    "gpt-6-luna": (0.10, 0.01, 0.50),
}
# What run.txt's cost_usd of a codex run is: an estimate from the list prices above, not a billed amount.
CODEX_COST_BASIS = "list price, short context"
# The item types of codex exec --json that record a tool call. One command_execution item can cover several
# writes to the same running command, so the count is of items, not of calls.
CODEX_TOOL_ITEMS = ("command_execution", "file_change", "mcp_tool_call", "collab_tool_call", "web_search")


def codex_error(captured: bytes) -> str | None:
    """Return the message of the last turn.failed or error event codex printed, if any."""
    reason = None
    for line in captured.splitlines():
        with contextlib.suppress(ValueError, TypeError, KeyError, AttributeError):
            event = json.loads(line)
            if event["type"] == "turn.failed":
                reason = event["error"]["message"]
            elif event["type"] == "error":
                reason = event["message"]
    return reason


def codex_events(captured: bytes, args: argparse.Namespace) -> list[dict]:
    """Return the --json events codex printed, refusing a session that did not finish or was rerouted."""
    events = []
    for number, line in enumerate(captured.splitlines(), 1):
        if line.strip():
            try:
                event = json.loads(line)
            except ValueError as error:
                raise Refusal(f"codex printed a line that is not JSON at line {number}: {error}") from None
            if not isinstance(event, dict):
                raise Refusal(f"codex printed JSON that is not an event object at line {number}")
            events.append(event)
    # A top-level error event reports a stream error codex retried, and an error item other than a reroute reports a
    # warning; neither fails the run.
    for event in events:
        if event.get("type") == "item.completed" and event["item"].get("type") == "error":
            if event["item"]["message"].startswith("model rerouted:"):
                raise Refusal(f"codex answered with another model than {args.model}: {event['item']['message']}")
    if not any(event.get("type") == "turn.completed" for event in events):
        raise Refusal("codex printed no turn.completed event, so the session did not finish")
    return events


def codex_metrics(events: list[dict], args: argparse.Namespace, elapsed: float) -> str:
    """Return the lines of run.txt that codex's events and the runner's clock supply.

    codex exec reports no cost and no turn count. cost_usd prices the tokens at CODEX_PRICE_PER_MTOK, and is n/a for a
    model the table does not list; duration_s is the runner's wall-clock time of the session.
    """
    usages = [event["usage"] for event in events if event.get("type") == "turn.completed"]
    tool_items = sum(
        1 for event in events
        if event.get("type") == "item.completed" and event["item"].get("type") in CODEX_TOOL_ITEMS
    )
    # input_tokens counts the cached input as well, and output_tokens the reasoning. codex prints zero usage for a
    # turn the model reported none for, so a session whose every turn reports zero has no measured tokens.
    input_tokens: int | str = sum(usage["input_tokens"] for usage in usages)
    output_tokens: int | str = sum(usage["output_tokens"] for usage in usages)
    tokens: int | str = input_tokens + output_tokens
    cached: int | str = sum(usage["cached_input_tokens"] for usage in usages)
    reasoning: int | str = sum(usage["reasoning_output_tokens"] for usage in usages)
    cost = basis = "n/a"
    if tokens == 0:
        tokens = input_tokens = output_tokens = cached = reasoning = "n/a"
    elif args.model in CODEX_PRICE_PER_MTOK:
        uncached_rate, cached_rate, output_rate = CODEX_PRICE_PER_MTOK[args.model]
        cost = format(sum(
            (usage["input_tokens"] - usage["cached_input_tokens"]) * uncached_rate
            + usage["cached_input_tokens"] * cached_rate + usage["output_tokens"] * output_rate
            for usage in usages) / 1e6, ".2f")
        basis = CODEX_COST_BASIS
    return (f"harness: codex\ncost_usd: {cost}\ncost_basis: {basis}\ntokens: {tokens}\ninput_tokens: {input_tokens}\n"
            f"cached_input_tokens: {cached}\noutput_tokens: {output_tokens}\n"
            f"reasoning_output_tokens: {reasoning}\nturns: n/a\ntool_items: {tool_items}\n"
            f"duration_s: {int(elapsed)}\neffort: {args.effort}\nmodel: {args.model}\n")


def write_codex_session(captured: bytes, work: Path, results: list[str], args: argparse.Namespace,
                        elapsed: float) -> None:
    """Stage the answer codex wrote with -o and the metrics of its --json events."""
    events = codex_events(captured, args)
    out = work / "out"
    (out / results[0]).write_bytes(codex_answer(work))
    (out / results[1]).write_text(codex_metrics(events, args, elapsed), encoding="utf-8")


def codex_answer(work: Path) -> bytes:
    """Return the final message codex wrote with -o, ending in one newline."""
    answer_file = work / CODEX_ANSWER
    if file_kind(answer_file) != "regular file" or not answer_file.read_bytes().strip():
        raise Refusal(f"codex wrote no final message to {answer_file}")
    return answer_file.read_bytes().rstrip(b"\n") + b"\n"


def codex_skills_loaded(events: list[dict], skills: list[Skill], skills_root: str) -> list[str]:
    """Return, in the order the session first named them, the staged skills whose <skills_root>/<name>/SKILL.md
    a command that exited 0 names.

    Commands are ordered by when they started, not when they completed.
    """
    # Parallel commands complete out of order, so a command takes the place of its item.started event.
    started: dict[str, int] = {}
    for index, event in enumerate(events):
        if event.get("type") == "item.started":
            started.setdefault(event["item"].get("id"), index)
    finished = [(started.get(event["item"].get("id"), index), event["item"]["command"])
                for index, event in enumerate(events)
                if event.get("type") == "item.completed" and event["item"].get("type") == "command_execution"
                and event["item"].get("exit_code") == 0]
    commands = [command for _, command in sorted(finished, key=lambda pair: pair[0])]
    markers = {skill.name: f"{skills_root}/{skill.name}/SKILL.md" for skill in skills}
    loaded: list[str] = []
    for command in commands:
        named = [(command.find(marker), name) for name, marker in markers.items()
                 if name not in loaded and marker in command]
        loaded += [name for _, name in sorted(named)]
    return loaded


def collect_codex_review(captured: bytes, work: Path, skills: list[Skill], args: argparse.Namespace,
                         elapsed: float, staged: Path | None = None) -> None:
    """Stage the review codex wrote with -o, run.txt, and with --audit-tools the commands it ran.

    run.txt lists in skills_loaded the staged skills whose .agents/skills/<name>/SKILL.md a command that exited 0
    names, as for a fixtures session, and says in usage_scope that it counts the main session alone. The audit
    covers the main session alone too: codex exec --json reports no subagent's commands. staged is the absolute
    directory of the skills where they are not in the checkout; a command then counts where it names
    <staged>/<name>/SKILL.md, so a read of the checkout's skill of the same name does not.
    """
    events = codex_events(captured, args)
    out = work / "out"
    (out / f"{args.out_name}.md").write_bytes(codex_answer(work))
    loaded = codex_skills_loaded(events, skills, str(staged or CODEX_REVIEW_SKILLS))
    (out / "run.txt").write_text(
        codex_metrics(events, args, elapsed) + f"skills_loaded: {', '.join(loaded) or 'none'}\n"
        "usage_scope: main session\n", encoding="utf-8"
    )
    if args.audit_tools:
        collect_codex_tool_calls(work, events, staged or work / "session" / CODEX_REVIEW_SKILLS)


def collect_codex_fixtures(captured: bytes, work: Path, skills: list[Skill], args: argparse.Namespace,
                           elapsed: float) -> None:
    """Stage run.txt and the files a codex session added or changed in a fixtures workspace.

    codex has no Skill tool, so skills_loaded lists, in the order the session
    first named them, the staged skills whose .agents/skills/<name>/SKILL.md a
    command that exited 0 names; see codex_skills_loaded. A command that names the path without reading it
    counts, and a read by a path relative to the skill's directory does not.
    codex exec --json reports the main session's items and tokens alone, so a
    skill only a subagent read is not listed, and usage_scope says that tokens
    and tool_items leave out the subagents' turns.
    """
    events = codex_events(captured, args)
    loaded = codex_skills_loaded(events, skills, f"{fixture_skills_root(args)}/skills")
    (work / "out" / "run.txt").write_text(
        codex_metrics(events, args, elapsed) + f"skills_loaded: {', '.join(loaded) or 'none'}\n"
        "usage_scope: main session\n", encoding="utf-8"
    )
    collect_fixture_files(work / CASE_INPUTS, work, fixture_skills_root(args))


class Terminated(BaseException):
    """Raised by the handler of SIGTERM or SIGHUP, so the run cleans up as it does on Ctrl-C.

    The run then kills the CLI's process group with SIGKILL; see run_session.
    """

    def __init__(self, signum: int):
        super().__init__(signal.Signals(signum).name)
        self.signum = signum


def terminate(signum: int, frame) -> None:
    raise Terminated(signum)


@contextlib.contextmanager
def signals_held() -> Iterator[None]:
    """Deliver SIGINT, SIGTERM, and SIGHUP once the block ends rather than inside it.

    Put in the block a step whose result the cleanup needs, such as a reservation and the variable that holds it. Only
    the first signal is delivered.
    """
    held = []
    previous = {signum: signal.getsignal(signum) for signum in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)}
    try:
        for signum, handler in previous.items():
            # An ignored signal stays ignored for a process the block starts, as under nohup.
            if handler is not signal.SIG_IGN:
                signal.signal(signum, lambda received, frame: held.append(received))
        yield
    finally:
        for signum, handler in previous.items():
            signal.signal(signum, handler)
        if held:
            signal.raise_signal(held[0])


def run_session(argv: list[str], args: argparse.Namespace, **kwargs) -> int:
    """Run the CLI in a process group of its own, and kill the whole group if the run is interrupted.

    A CLI can run the session in a child process: the npm launcher of Codex
    does on some Node versions. Killing the launcher alone would leave that
    child working, and paying for the model, after the run has ended and
    removed the CLI's temporary homes. The group also keeps a signal sent to
    the terminal's process group, such as Ctrl-C or a closed terminal, from
    reaching the CLI before the runner, which kills it here instead.

    Sets `args.allowance_started` once the CLI exists, so that the caller
    settles the reservation from the session's output and the runner keeps the
    work directory where the CLI may have produced it.
    """
    process = None
    try:
        with signals_held():
            process = subprocess.Popen(argv, start_new_session=True, **kwargs)
            args.allowance_started = True
        return process.wait()
    except BaseException:
        if process is not None:
            with contextlib.suppress(ProcessLookupError):
                os.killpg(process.pid, signal.SIGKILL)
            process.wait()
        raise


# The variables that name the current session, in the order the allowance CLI reads them (`current` in usage.mjs).
SESSION_VARIABLES = (("T3CODE_THREAD_ID", "t3"), ("CLAUDE_CODE_SESSION_ID", "claude"), ("CODEX_THREAD_ID", "codex"),
                     ("CODEX_SESSION_ID", "codex"), ("ANTIGRAVITY_CONVERSATION_ID", "antigravity"))
ALLOWANCE = Path(__file__).resolve().parents[1] / "agent-packages/allowance/.apm/skills/allowance/scripts/allowance.mjs"


def t3_budget_covers(scope: str, active: set[str]) -> bool:
    """Whether the T3 thread `scope` is, or descends from, a thread with an active budget.

    A T3 child shares the budget of its ancestor, so a runner in a thread with no budget of its own may still be
    covered. A T3 database that cannot be read refuses the case: the budget that may cover it cannot be ruled out.
    `budgetOwner` in usage.mjs looks for the owner in the same table, so a change to one query belongs in both. The
    query is repeated here so that a run no budget covers starts without `node`.
    """
    path = Path.home() / ".t3/userdata/statev2.sqlite"
    try:
        with contextlib.closing(sqlite3.connect(path.absolute().as_uri() + "?mode=ro", uri=True, timeout=5)) as db:
            ancestors = db.execute(
                "WITH RECURSIVE ancestors(id) AS (SELECT ? UNION SELECT s.thread_id "
                "FROM orchestration_v2_projection_subagents s JOIN ancestors a ON a.id = s.child_thread_id) "
                "SELECT id FROM ancestors", (scope[3:],)).fetchall()
    except sqlite3.Error as error:
        raise Refusal(f"cannot tell whether a budget of another T3 thread covers {scope}: cannot read {path}: {error}"
                      ) from error
    return any(f"t3:{row[0]}" in active for row in ancestors)


def allowance_database() -> Path:
    return Path(os.environ.get("ALLOWANCE_HOME") or Path.home() / ".local/state/allowance") / "tasks.sqlite"


class Wrapper(NamedTuple):
    """The `allowance run` that started this runner: the model it reserved, and the file it reads the cost from."""

    model: str
    receipt: Path


def allowance_wrapper() -> Wrapper | None:
    """Return the `allowance run` whose reservation covers this launch, or None where none does.

    The ledger decides, not the environment: ALLOWANCE_RECEIPT and ALLOWANCE_ATTEMPT may be left over from an earlier
    run, so the attempt must still be pending. Creates the empty receipt, which claims the reservation: of several
    launches with the same variables, one gets it. A ledger that cannot be read is refused.
    """
    receipt = os.environ.get("ALLOWANCE_RECEIPT")
    if not receipt:
        return None
    attempt = os.environ.get("ALLOWANCE_ATTEMPT")
    database = allowance_database()
    pending = []
    if attempt and database.exists():
        try:
            with contextlib.closing(sqlite3.connect(database.absolute().as_uri() + "?mode=ro", uri=True,
                                                    timeout=5)) as db:
                pending = [run for (data,) in db.execute("SELECT data FROM tasks WHERE closed IS NULL")
                           for run in json.loads(data)["pending"] if run["id"] == attempt]
        except sqlite3.Error as error:
            raise Refusal(f"cannot check allowance attempt {attempt} in {database}: {error}") from error
    if not attempt:
        reason = "ALLOWANCE_ATTEMPT names no attempt"
    elif not pending:
        reason = f"attempt {attempt} is not pending"
    else:
        try:
            Path(receipt).touch(exist_ok=False)
            return Wrapper(pending[0]["model"], Path(receipt))
        except FileExistsError:
            reason = f"another launch took attempt {attempt}"
        except FileNotFoundError:
            # `allowance run` deletes the directory when it ends.
            reason = f"the allowance run of attempt {attempt} has ended"
        except OSError as error:
            raise Refusal(f"cannot write the receipt of allowance attempt {attempt}: {error}") from error
    print(f"ignoring ALLOWANCE_RECEIPT: {reason}", file=sys.stderr)
    return None


def reserve_allowance(args: argparse.Namespace, case: Path) -> dict | None:
    """Reserve the estimate for this launch in the budget that covers the session, and return the reservation.

    Returns None where no budget covers the session, and then the launch needs nothing from allowance. An explicit
    ALLOWANCE_SESSION with no active budget is refused. So is a ledger or a T3 database that cannot be read, because
    the cause may hide a budget that covers the session. The reservation holds the estimate until
    `finish_allowance` replaces it with the recorded cost.
    """
    database = allowance_database()
    explicit = os.environ.get("ALLOWANCE_SESSION")
    try:
        database.stat()
    except (FileNotFoundError, NotADirectoryError):
        if explicit:
            raise Refusal(f"no active allowance budget for {explicit}") from None
        return None
    except OSError as error:
        raise Refusal(f"cannot check allowance budgets in {database}: {error}") from error
    scope = explicit
    if not scope:
        for key, provider in SESSION_VARIABLES:
            if os.environ.get(key):
                scope = f"{provider}:{os.environ[key]}"
                break
    if not scope:
        return None
    try:
        with contextlib.closing(sqlite3.connect(database.absolute().as_uri() + "?mode=ro", uri=True, timeout=5)) as db:
            active = {row[0] for row in db.execute("SELECT scope FROM tasks WHERE closed IS NULL")}
    except sqlite3.OperationalError as error:
        if "no such table" in str(error) and not explicit:
            return None  # another process is creating the ledger, so no budget exists yet
        raise Refusal(f"cannot check allowance budgets in {database}: {error}") from error
    except sqlite3.Error as error:
        raise Refusal(f"cannot check allowance budgets in {database}: {error}") from error
    if scope not in active and not (scope.startswith("t3:") and any(s.startswith("t3:") for s in active)
                                    and t3_budget_covers(scope, active)):
        if explicit:
            raise Refusal(f"no active allowance budget for {scope}")
        return None
    command = ["node", str(ALLOWANCE), "reserve", "--session", scope, "--model", args.model, "--case-dir", str(case)]
    if args.allowance_usd is not None:
        command.extend(["--estimate", f"{args.model}={args.allowance_usd}"])
    try:
        # A session of its own keeps Ctrl-C from ending the CLI between its write to the ledger and its output.
        result = subprocess.run(command, capture_output=True, text=True, start_new_session=True)
        if result.returncode:
            raise Refusal(f"allowance refused {args.model}: {(result.stderr or result.stdout).strip()}")
        reservation = json.loads(result.stdout)
        if reservation is None and explicit:
            raise Refusal(f"no active allowance budget for {scope}")
        return reservation
    except (OSError, ValueError) as error:
        raise Refusal(f"cannot reserve allowance: {error}") from error


def allowance_usage(captured: bytes, args: argparse.Namespace) -> dict:
    if args.harness == "codex":
        events = codex_events(captured, args)
        receipt = {"turns": [e["usage"] for e in events if e.get("type") == "turn.completed"],
                   "main_only": args.workspace in ("review", "fixtures")}
    else:
        # With stream-json output, other events can follow the result event.
        if args.workspace == "fixtures" or args.audit_tools:
            events = [json.loads(line) for line in captured.splitlines() if line.strip()]
            session = [event for event in events if event.get("type") == "result"][-1]
        else:
            session = json.loads(captured)
        receipt = {"usd": session["total_cost_usd"], "tokens": session_tokens(session)}
    return dict(receipt, provider=args.harness, model=args.model)


def finish_allowance(args: argparse.Namespace | None, wrapper: Wrapper | None, reservation: dict | None,
                     capture: Path | None) -> None:
    """Record what the launch cost: write the receipt for `allowance run`, or settle the runner's own reservation.

    `capture` is None when no session started, which releases the reservation. A cost that cannot be read leaves the
    reservation pending and says which command settles it. Runs only when there is a wrapper or a reservation, and
    never fails the run: the published answer matters more than the bookkeeping.
    """
    if not wrapper and not reservation:
        return
    try:
        if capture is None or args is None:
            data = {"not_started": True}
        else:
            try:
                data = allowance_usage(capture.read_bytes(), args)
            except (Refusal, OSError, ValueError, KeyError, IndexError, TypeError, AttributeError) as error:
                print(f"the session's cost could not be read ({error}); its reservation stays pending",
                      file=sys.stderr)
                data = {"unknown": True}
        if wrapper:
            wrapper.receipt.write_text(json.dumps(data), encoding="utf-8")
        else:
            subprocess.run(["node", str(ALLOWANCE), "settle", "--session", reservation["scope"],
                            "--attempt", reservation["attempt"], "--receipt"],
                           input=json.dumps(data), text=True, check=True, start_new_session=True)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        if reservation:
            # The CLI has printed its own reason to stderr.
            reason = "" if isinstance(error, subprocess.CalledProcessError) else f" ({error})"
            print(f"could not record the cost of allowance attempt {reservation['attempt']}{reason}. Check what "
                  f"the session cost, then run: node {ALLOWANCE} settle --session {reservation['scope']} "
                  f"--attempt {reservation['attempt']} --actual {args.model}=USD", file=sys.stderr)
        else:
            print(f"could not record allowance usage: {error}", file=sys.stderr)


def main(argv: list[str]) -> None:
    args = wrapper = None
    try:
        wrapper = allowance_wrapper()
        args = parse_args(argv)
        args.allowance_started = False
        run(args, Repository(Path.cwd()), wrapper)
    except Refusal as refusal:
        sys.exit(str(refusal))
    finally:
        if args is None or not args.allowance_started:
            finish_allowance(args, wrapper, None, None)


def run(args: argparse.Namespace, repo: Repository, wrapper: Wrapper | None) -> None:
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
            # Without the checkout, a codex review's developer instructions hold the caller's trigger alone.
            argv = session_argv(args, work, plan.trigger)
            (build / f"{args.harness}.argv").write_bytes(b"".join(os.fsencode(a) + b"\n" for a in argv))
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
    if args.harness == "codex":
        refuse_codex_project(temp_root)
    work = Path(tempfile.mkdtemp(prefix="run_skill_case-", dir=temp_root))
    resources = contextlib.ExitStack()
    try:
        prepare(args, repo, plan, work, work)
        # Opened before the session, so a file that cannot be created costs no session.
        capture = resources.enter_context(open(work / capture_name(args), "wb"))
        stdin = resources.enter_context(open(work / "prompt.txt", "rb"))
        env = resources.enter_context(codex_home(temp_root)) if args.harness == "codex" else claude_env()
        for name in ("ALLOWANCE_RECEIPT", "ALLOWANCE_ATTEMPT", "ALLOWANCE_SESSION", "ALLOWANCE_HOME"):
            env.pop(name, None)
        if wrapper and args.model != wrapper.model:
            raise Refusal(f"allowance reserved {wrapper.model} but the case requests {args.model}")
        if args.harness == "codex" and args.workspace == "fixtures":
            env.update(codex_fixture_env(work))
        if plan.sb_models is not None:
            # The model the index was built with; a codex session's HOME and XDG_* variables would not lead to it.
            env["AST_BRO_MODEL_DIR"] = str(plan.sb_models)
        instructions = (work / "instructions.md").read_bytes() if args.workspace == "review" else None
        argv = session_argv(args, work, instructions, plan.repo_skills)
        if plan.skills_in_home:
            env["HOME"] = str(work / CODEX_REVIEW_HOME)
    except BaseException:
        resources.close()
        shutil.rmtree(work)
        raise
    reservation = None
    try:
        started = time.monotonic()
        # On any exception, Terminated included, run_session kills the CLI and waits for it.
        try:
            if not wrapper:
                with signals_held():
                    reservation = reserve_allowance(args, plan.case_dir)
                started = time.monotonic()
            returncode = run_session(argv, args, cwd=work / "session", stdin=stdin, stdout=capture, env=env)
        finally:
            elapsed = time.monotonic() - started
            with signals_held():
                if args.allowance_started:
                    finish_allowance(args, wrapper, reservation, work / capture_name(args))
                elif reservation:
                    finish_allowance(args, wrapper, reservation, None)
    except OSError as error:
        if args.allowance_started:
            # The CLI had started, so its output may hold the only record of what the run cost; keep `work`.
            print(f"the session's output is in {work}", file=sys.stderr)
            resources.close()
            raise
        # The CLI did not start, so no session ran and work holds nothing to keep.
        resources.close()
        shutil.rmtree(work, ignore_errors=True)
        sys.exit(f"cannot start {args.harness}: {error}; the run starts {args.harness} from PATH")
    except BaseException:
        if args.allowance_started:
            print(f"the session's output is in {work}", file=sys.stderr)
            resources.close()
        else:
            resources.close()
            shutil.rmtree(work, ignore_errors=True)
        raise
    # A signal can arrive while the temporary CODEX_HOME is removed.
    try:
        resources.close()
    except BaseException:
        print(f"the session's output is in {work}", file=sys.stderr)
        raise
    # A failure from here on keeps work, which holds the paid session's output, and names it.
    try:
        if returncode != 0:
            reason = codex_error((work / capture_name(args)).read_bytes()) if args.harness == "codex" else None
            sys.exit(f"{args.harness} exited with {returncode}" + (f": {reason}" if reason else ""))
        if file_kind(work / "out") != "directory":
            raise Refusal(f"{work / 'out'} must be a directory")
        try:
            captured = (work / capture_name(args)).read_bytes()
            if args.harness == "codex":
                try:
                    if args.workspace == "fixtures":
                        collect_codex_fixtures(captured, work, args.companion + plan.read_skills, args, elapsed)
                    elif args.workspace == "review":
                        staged = work / CODEX_REVIEW_HOME / CODEX_REVIEW_SKILLS if plan.skills_in_home \
                            else None
                        collect_codex_review(captured, work, args.companion + plan.read_skills, args, elapsed,
                                             staged)
                    else:
                        write_codex_session(captured, work, plan.results, args, elapsed)
                except (KeyError, TypeError, AttributeError) as error:
                    sys.exit(f"codex printed events without the fields the run reads"
                             f" ({type(error).__name__}: {error})")
            elif args.workspace == "fixtures":
                collect_fixtures(work / CASE_INPUTS, work, captured, require_multiple_turns=args.require_multiple_turns)
            elif args.workspace == "review":
                collect_review(work, captured, args.out_name, audit_tools=args.audit_tools,
                               require_multiple_turns=args.require_multiple_turns)
            else:
                session = json.loads(captured)
                write_results(session, work / "out", plan.results, args)
        except ValueError as error:
            sys.exit(f"{args.harness} printed no JSON: {error}")
        if args.workspace == "repository":
            collect_repository(work / CASE_INPUTS, work, session, args.out_name, gradle, repo.root)
        if args.workspace in ("review", "fixtures"):
            rewritten = rewrite_session_paths(work, session_results(work, args, plan), plan.session_skills)
            with (work / "out" / "run.txt").open("a", encoding="utf-8") as stream:
                if args.workspace == "review":
                    stream.write(f"sb_index: {plan.sb_index}\n")
                if args.workspace == "review" and args.harness == "codex":
                    stream.write(f"repo_skills_disabled: {len(plan.repo_skills or [])}\n")
                stream.write(f"session_paths_rewritten: {rewritten}\n")
        session_dir = work / "session"
        for name, source in args.artifact.items():
            path = session_dir / source
            if not path.exists():
                raise Refusal(f"Claude did not write the required artifact {path}")
            data = regular_artifact(session_dir, path)
            (work / "out" / name).write_bytes(data.replace(os.fsencode(str(session_dir) + "/"), b""))
        write_output(plan.case_dir, plan.dest, work / "out", fresh=plan.fresh_results)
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
        # A signal the run was started with ignored, as under nohup, stays ignored, for the CLI too.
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
