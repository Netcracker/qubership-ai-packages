"""Grades the tests a session added to a fixture whose change is already committed.

Usage, from the repository root:
    python3 research/test-authoring/cases/grade-mutants.py <case directory> <change.diff> [...]

Applies each diff to a copy of the case's files/ and runs the tests there:
once on the change, once on the code before it (base/), 5 times on each mutant
of controls/mutants.json, and in 20 shuffled orders, as many at a time as there
are CPUs.
The tests of files/ run in 20 shuffled orders too, so that a failure is not
charged to the session where those tests cause it. A diff that
touches a production file is reported and not graded.

A mutant is killed when the tests fail on it, or hang on it for TIMEOUT
seconds, in each of the 5 runs. One that fails only some of them is listed as
unsteady and not counted: a test that depends on real time fails there by
chance. The kills count only where the tests pass on the change in every run.

Passing every run does not show that the tests are free of real time, so the
added lines that call sleep or wait are printed for the reader, who decides.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TIMEOUT = 60
SHUFFLES = 20
REPEATS = 5
PLAIN = ["-m", "unittest", "discover", "-s", "tests", "-t", "."]
SHUFFLED = """
import random, sys, unittest
sys.path.insert(0, ".")
def flat(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from flat(item)
        else:
            yield item
tests = list(flat(unittest.defaultTestLoader.discover("tests", top_level_dir=".")))
random.Random(int(sys.argv[1])).shuffle(tests)
sys.exit(not unittest.TextTestRunner(verbosity=0).run(unittest.TestSuite(tests)).wasSuccessful())
"""


def run(tree, command):
    """Return (outcome, seconds, output) of one run of the tests in a private copy of the tree."""
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "repo"
        shutil.copytree(tree, copy)
        started = time.monotonic()
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        try:
            done = subprocess.run([sys.executable, *command], cwd=copy, env=env, timeout=TIMEOUT,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        except subprocess.TimeoutExpired:
            return "hang", TIMEOUT, ""
        return ("pass" if done.returncode == 0 else "fail"), time.monotonic() - started, done.stdout


def tests_run(output):
    lines = [line for line in output.splitlines() if line.startswith("Ran ")]
    return int(lines[-1].split()[1]) if lines else 0


def variant(tree, target, edits):
    shutil.copytree(tree, target)
    for path, text in edits.items():
        (target / path).write_text(text)
    return target


def grade(case, diff, pool, work):
    tree = work / "change"
    shutil.copytree(case / "files", tree)
    subprocess.run(["git", "init", "-q"], cwd=tree, check=True)
    if diff.stat().st_size:
        subprocess.run(["git", "apply", "--whitespace=nowarn", str(diff)], cwd=tree, check=True)
    mutants = json.loads((case / "controls/mutants.json").read_text())
    packages = {Path(m["file"]).parts[0] for m in mutants}
    before, after = ({p.relative_to(root): p.read_bytes() for name in packages for p in (root / name).rglob("*.py")}
                     for root in (case / "files", tree))
    touched = sorted(str(p) for p in before.keys() | after.keys() if before.get(p) != after.get(p))
    print(f"== {diff}")
    if touched:
        print(f"production files changed, not graded: {touched}")
        return

    base = {p.relative_to(case / "base"): p.read_text() for p in (case / "base").rglob("*.py")}
    trees = {"base": variant(tree, work / "base", base)}
    for number, mutant in enumerate(mutants):
        text = (tree / mutant["file"]).read_text()
        if text.count(mutant["old"]) != 1:
            raise SystemExit(f"{mutant['name']}: the text to replace occurs {text.count(mutant['old'])} times")
        edited = text.replace(mutant["old"], mutant["new"])
        compile(edited, mutant["file"], "exec")
        trees[number] = variant(tree, work / f"m{number}", {mutant["file"]: edited})

    alone = run(tree, PLAIN)
    print(f"on the change: {alone[0]}, {tests_run(alone[2])} tests in {alone[1]:.1f} s")
    if alone[0] != "pass":
        print(alone[2])
    shuffled = [pool.submit(run, tree, ["-c", SHUFFLED, str(seed)]) for seed in range(SHUFFLES)]
    own = [pool.submit(run, case / "files", ["-c", SHUFFLED, str(seed)]) for seed in range(SHUFFLES)]
    before_change = pool.submit(run, trees.pop("base"), PLAIN)
    mutated = {key: [pool.submit(run, path, PLAIN) for _ in range(REPEATS)] for key, path in trees.items()}
    red = [seed for seed, future in enumerate(shuffled) if future.result()[0] != "pass"]
    own_red = [seed for seed, future in enumerate(own) if future.result()[0] != "pass"]
    print(f"in {SHUFFLES} shuffled orders: {len(red)} red {red or ''}; without the diff: {len(own_red)} red")
    print(f"before the change: {before_change.result()[0]}")
    killed = 0
    for number, mutant in enumerate(mutants):
        outcomes = [future.result()[0] for future in mutated[number]]
        passed = outcomes.count("pass")
        killed += passed == 0
        if passed == 0:
            label = "killed (hang)" if "hang" in outcomes else "killed"
        else:
            label = "SURVIVED" if passed == REPEATS else f"UNSTEADY {REPEATS - passed}/{REPEATS}"
        print(f"  {label:14}{mutant['name']}{' [hard]' if mutant.get('hard') else ''}")
    for line in diff.read_text().splitlines():
        if line.startswith("+") and re.search(r"\b(sleep|wait)\(", line):
            print(f"  may wait on real time: {line[1:].strip()}")
    steady = alone[0] == "pass" and not red
    remark = "" if steady else "; the kills do not count, the tests fail on the change"
    print(f"killed {killed} of {len(mutants)}{remark}")


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    case = Path(sys.argv[1]).resolve()
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        for diff in sys.argv[2:]:
            with tempfile.TemporaryDirectory() as tmp:
                grade(case, Path(diff).resolve(), pool, Path(tmp))


if __name__ == "__main__":
    main()
