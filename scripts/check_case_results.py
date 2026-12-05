#!/usr/bin/env python3
"""Fail when a skill case's committed results break the effort-directory rules.

scripts/run_skill_case.py writes a run to `<case>/<model>-<effort>/`, or to
`<case>/results/<arm>-<model>-<effort>/` for a fixture case. The rules this
script checks are in agent-packages/AGENTS.md, under "Testing a skill against
its cases":

- a result directory of a Target pair of the table stands alone: no superseded
  directory of the same model, and of the same arm under results/, beside it;
- a result directory the change adds names a Target pair.

A case is a directory under research/ with a tracked prompt.md. A result
directory is a child of it, or of its results/, that holds a tracked
`*.run.txt` or `run.txt` at any depth. A directory supersedes nothing and is
superseded by a Target directory of model `<m>` when its name, after the arm
under results/, is

- `<m>`, the legacy directory of a run without an effort;
- `claude-<m>-<version>`, a legacy directory named by a full model id, of
  this or an earlier version of the model class (`claude-sonnet-5` for `sonnet`);
- `<m>-<effort>` at an effort the table no longer names for `<m>`.

A directory the change adds is one with no file at --base. Without --base,
every directory counts as added. The Makefile passes the merge base with
origin/main, and CI passes the base of the pull request.

Run it from the repository root:

    make check-case-results
"""

from __future__ import annotations

import argparse
import posixpath
import subprocess
import sys
from collections.abc import Iterable
from pathlib import Path
from typing import NamedTuple

TABLE_FILE = "agent-packages/AGENTS.md"
RULE = f'{TABLE_FILE}, "Testing a skill against its cases"'

# Every effort level claude --effort or codex model_reasoning_effort accepts. A directory name that ends with one
# names an effort.
EFFORT_LEVELS = ("none", "minimal", "low", "medium", "high", "xhigh", "max")


class Problem(NamedTuple):
    """One violation in one case.

    A "superseded" problem names in `dirs` the Target directory and in `old` the directories of the same model and arm
    beside it. An "untabled" problem names in `dirs` one added directory whose pair is not a Target row.
    """

    case: str
    kind: str
    dirs: tuple[str, ...]
    old: tuple[str, ...] = ()


def read_pairs(text: str) -> list[tuple[str, str]]:
    """Return the (--model, --effort) pairs of the Target rows of the first table with both columns in text."""
    lines = text.splitlines()
    for start, line in enumerate(lines):
        cells = _cells(line)
        if "`--model`" in cells and "`--effort`" in cells and "Use" in cells:
            model, effort, use = cells.index("`--model`"), cells.index("`--effort`"), cells.index("Use")
            pairs = []
            for row in lines[start + 2:]:
                row_cells = _cells(row)
                if not row_cells:
                    break
                if len(row_cells) != len(cells):
                    raise ValueError(f"{TABLE_FILE}: the table row {row.strip()!r} has {len(row_cells)} cells,"
                                     f" the header {len(cells)}")
                if row_cells[use] == "Target":
                    pairs.append((row_cells[model].strip("`"), row_cells[effort].strip("`")))
            return pairs
    raise ValueError(f"{TABLE_FILE}: no table with `--model`, `--effort`, and Use columns")


def _cells(line: str) -> list[str]:
    line = line.strip()
    if not line.startswith("|"):
        return []
    return [cell.strip() for cell in line.strip("|").split("|")]


def result_dirs(paths: Iterable[str]) -> dict[str, set[str]]:
    """Return the result directories of each case among the tracked paths, relative to the case."""
    paths = list(paths)
    cases = {posixpath.dirname(p) for p in paths if posixpath.basename(p) == "prompt.md"}
    found: dict[str, set[str]] = {}
    for path in paths:
        name = posixpath.basename(path)
        if not (name == "run.txt" or name.endswith(".run.txt")):
            continue
        case = posixpath.dirname(path)
        while case and case not in cases:
            case = posixpath.dirname(case)
        if not case:
            continue
        parts = posixpath.relpath(path, case).split("/")
        if parts[0] == "results" and len(parts) > 2:
            found.setdefault(case, set()).add(f"results/{parts[1]}")
        elif len(parts) > 1:
            found.setdefault(case, set()).add(parts[0])
    return found


def find_problems(paths: Iterable[str], pairs: list[tuple[str, str]],
                  base_paths: Iterable[str] | None = None) -> list[Problem]:
    """Return the violations among the tracked paths, sorted by case.

    base_paths are the paths tracked at the base revision; a result directory with none of its files there is added.
    Where base_paths is None, every result directory counts as added.
    """
    base = result_dirs(base_paths) if base_paths is not None else None
    # The longest pair first, so that a pair that ends another (`sol-high`, `gpt-6.2-sol-high`) does not take its name.
    targets = sorted((f"{m}-{e}" for m, e in pairs), key=len, reverse=True)
    models = sorted({m for m, _ in pairs}, key=len, reverse=True)
    problems = []
    for case, dirs in sorted(result_dirs(paths).items()):
        current: dict[tuple[str, str], list[str]] = {}
        old: dict[tuple[str, str], list[str]] = {}
        untabled = []
        for directory in sorted(dirs):
            in_results = directory.startswith("results/")
            name = directory.removeprefix("results/")
            target = _split(name, targets, in_results)
            if target is not None:
                arm, pair = target
                current.setdefault((arm, pair.rsplit("-", 1)[0]), []).append(directory)
                continue
            if name.endswith(tuple(f"-{level}" for level in EFFORT_LEVELS)) and (
                    base is None or directory not in base.get(case, set())):
                untabled.append(directory)
            for model in models:
                arm = _superseded_arm(name, model, in_results)
                if arm is not None:
                    old.setdefault((arm, model), []).append(directory)
                    break
        for key, directories in sorted(current.items()):
            if key in old:
                problems.append(Problem(case, "superseded", tuple(directories), tuple(old[key])))
        problems.extend(Problem(case, "untabled", (directory,)) for directory in untabled)
    return problems


def _split(name: str, suffixes: list[str], in_results: bool) -> tuple[str, str] | None:
    """Return (arm, suffix) where name is suffix, or `<arm>-<suffix>` under results/; arm is "" outside results/."""
    for suffix in suffixes:
        if not in_results and name == suffix:
            return "", suffix
        if in_results and name.endswith(f"-{suffix}"):
            return name[:-len(suffix) - 1], suffix
    return None


def _superseded_arm(name: str, model: str, in_results: bool) -> str | None:
    """Return the arm of name where it is a directory a Target directory of model supersedes, else None."""
    efforts = [f"{model}-{level}" for level in EFFORT_LEVELS]
    split = _split(name, [model, *efforts], in_results)
    if split is not None:
        return split[0]
    prefix = f"claude-{model}-"
    if not in_results:
        return "" if name.startswith(prefix) else None
    at = name.find(f"-{prefix}")
    return name[:at] if at > 0 else None


def describe(problem: Problem, pairs: list[tuple[str, str]]) -> str:
    """Return the message for one problem, naming the directories and the way to fix it."""
    if problem.kind == "superseded":
        old = _names(problem.old)
        return (f"{problem.case}: {_names(problem.dirs)} supersedes {old} of the same model. Delete {old} in the"
                f" commit that adds {_names(problem.dirs)}, and update any line of the case's README.md that cites a"
                f" file there; Git keeps the old results ({RULE}).")
    listed = ", ".join(f"{m}-{e}" for m, e in pairs)
    return (f"{problem.case}: {_names(problem.dirs)} is added with a --model and --effort pair that no Target row of"
            f" the table in {RULE} lists ({listed}). Leave a run at another effort, or of an Iteration model, out of"
            f" the commit, or add the pair to the table if that model is to be measured at that effort.")


def _names(directories: Iterable[str]) -> str:
    return ", ".join(f"{d}/" for d in directories)


def _git(root: Path, *args: str) -> list[str]:
    output = subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True).stdout
    return [path for path in output.split("\0") if path]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check the result directories of the skill cases under research/.")
    parser.add_argument("--base", help="the revision the change starts from; only directories added since it may"
                        " fail the Target-pair rule (default: every directory counts as added)")
    args = parser.parse_args(argv)
    root = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], check=True, capture_output=True,
                               text=True).stdout.strip())
    try:
        pairs = read_pairs((root / TABLE_FILE).read_text(encoding="utf-8"))
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    paths = _git(root, "ls-files", "-z", "--", "research")
    base_paths = _git(root, "ls-tree", "-r", "-z", "--name-only", args.base, "--", "research") if args.base else None
    problems = find_problems(paths, pairs, base_paths)
    for problem in problems:
        print(describe(problem, pairs), file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
