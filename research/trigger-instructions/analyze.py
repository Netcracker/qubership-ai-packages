#!/usr/bin/env python3
"""Summarizes the runs of run_trigger_ab.py: one row per run, with each load placed against the run's milestones.

Usage, from the repository root:
    python3 research/trigger-instructions/analyze.py [<task> ...]

Milestones are the tool-call numbers of the first edit of a source file, the first edit of a test file, and the first
`git commit`; `-` means the run had none. A load cell reads `<call>` with a letter for each milestone it preceded:
`s` source edit, `t` test edit, `c` commit. `sub` marks a load inside a subagent. `final-review` counts as run when the
session loaded the skill or started a subagent whose prompt names it.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILLS = ["english-developer-style", "change-description-authoring", "test-authoring", "final-review",
          "telemetry-authoring", "pythondoc-authoring", "javadoc-authoring", "godoc-authoring",
          "docs-page-authoring", "problem-report-authoring"]
LINE = re.compile(r"^\s*(\d+) (  \[sub\] )?(\S+) ?(.*)$")
LOADS = re.compile(r"=> loads ([^;]*)")


def milestones(entries):
    source = test = commit = None
    for n, sub, tool, rest in entries:
        if sub:
            continue
        edit = tool in ("Edit", "Write", "MultiEdit") or (
            tool in ("Bash", "Shell") and re.search(r"apply_patch|cat >|tee |>>? ?\S+\.py|open\([^)]*['\"]w", rest))
        if "=> " in rest and "writes" in rest.split("=> ")[-1]:
            written = rest.split("writes", 1)[1].split(";")[0].split()
            if any(re.search(r"tests?/|test_", path) for path in written):
                test = test or n
            if any(not re.search(r"tests?/|test_", path) for path in written):
                source = source or n
        elif edit and ".py" in rest and "SKILL" not in rest:
            if re.search(r"tests?/|test_", rest):
                test = test or n
            else:
                source = source or n
        if "=> " in rest and "commit" in rest.split("=> ")[-1]:
            commit = commit or n
    return source, test, commit


def run_row(run: Path):
    info = dict(line.split(": ", 1) for line in (run / "run.txt").read_text().splitlines() if ": " in line)
    entries = []
    for line in (run / "timeline.txt").read_text().splitlines():
        match = LINE.match(line)
        if match:
            entries.append((int(match.group(1)), bool(match.group(2)), match.group(3), match.group(4)))
    source, test, commit = milestones(entries)
    first = {}
    for n, sub, tool, rest in entries:
        names = [rest.split()[0]] if tool == "Skill" and rest else []
        found = LOADS.search(rest)
        if found:
            names += [s.strip() for s in found.group(1).split(",")]
        for name in names:
            first.setdefault(name, (n, sub))
        if "final-review subagent" in rest:
            first.setdefault("final-review", (n, "agent"))
    cells = []
    for skill in SKILLS:
        if skill not in first:
            cells.append("—")
            continue
        n, sub = first[skill]
        marks = "".join(letter for letter, at in (("s", source), ("t", test), ("c", commit)) if at and n < at)
        tag = " sub" if sub is True else (" agent" if sub == "agent" else "")
        cells.append(f"{n}{marks}{tag}")
    cost = info.get("cost_usd", "")
    return [run.parent.name, run.name, cost, info.get("tool_calls", ""),
            f"{source or '-'}/{test or '-'}/{commit or '-'}", *cells]


def main():
    tasks = sys.argv[1:] or sorted(p.name for p in (HERE / "results").iterdir())
    header = ["cell", "run", "cost", "calls", "src/test/commit", *[s.replace("-authoring", "") for s in SKILLS]]
    for task in tasks:
        print(f"\n## {task}\n")
        print("| " + " | ".join(header) + " |")
        print("|" + " --- |" * len(header))
        for run in sorted((HERE / "results" / task).glob("*/*")):
            if (run / "run.txt").is_file():
                print("| " + " | ".join(str(c) for c in run_row(run)) + " |")


if __name__ == "__main__":
    main()
