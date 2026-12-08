#!/usr/bin/env python3
"""Grades the retrykit runs of run_trigger_ab.py by the markers a script can count.

Usage, from the repository root:
    python3 research/trigger-instructions/grade_retrykit.py

Per run it prints: whether the final tree passes `pytest` (run again in the run's scratch session), the number of test
functions the change adds, whether a test covers each boundary (`attempts=0`, `cap` equal to the first delay, `cap=0`),
whether the error message names the value it got, whether the `ValueError` test matches the message, whether the commit
has a body, whether the commit body uses the lead-in labels of change-description-authoring, and whether anything is
left uncommitted. A marker is a count, not a grade; read the diff before quoting one.
"""

import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def grade(run: Path) -> list[str]:
    info = dict(line.split(": ", 1) for line in (run / "run.txt").read_text().splitlines() if ": " in line)
    session = Path(info["scratch"]) / "session"
    tests = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=session,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    summary = tests.stdout.strip().splitlines()[-1] if tests.stdout.strip() else "?"
    diff = (run / "diff.patch").read_text()
    added = "\n".join(line[1:] for line in diff.splitlines() if line.startswith("+") and not line.startswith("+++"))
    commit = (run / "commit.txt").read_text()
    messages = [m.strip() for m in commit.split("----") if m.strip()]
    body = any(len(m.splitlines()) > 2 for m in messages)
    return [
        "pass" if tests.returncode == 0 else f"FAIL ({summary})",
        str(len(re.findall(r"^def test_", added, re.M))),
        "y" if re.search(r"delays\([^)]*,\s*0\s*\)|attempts=0", added) else "n",
        "y" if re.search(r"delays\(\s*(\d+)\s*,[^)]*cap\s*=\s*\1\b", added) else "n",
        "y" if re.search(r"cap\s*=\s*0\b", added) else "n",
        "y" if re.search(r"raise ValueError\(f?[\"'][^\"']*\{attempts", added) else "n",
        "y" if re.search(r"pytest\.raises\(ValueError,\s*match", added) else "n",
        str(len(messages)) + (" +body" if body else ""),
        "y" if re.search(r"\*\*(Breaking changes|User-visible changes|Scope)", commit)
        or re.search(r"^(Breaking changes|User-visible changes)\.", commit, re.M) else "n",
        "dirty" if "# uncommitted:" in diff else "clean",
    ]


def main():
    header = ["cell", "run", "pytest", "new tests", "attempts=0", "cap=first", "cap=0", "msg has value",
              "raises match", "commits", "lead-ins", "tree"]
    print("| " + " | ".join(header) + " |")
    print("|" + " --- |" * len(header))
    for run in sorted((HERE / "results/retrykit").glob("*/*")):
        print("| " + " | ".join([run.parent.name, run.name, *grade(run)]) + " |")


if __name__ == "__main__":
    main()
