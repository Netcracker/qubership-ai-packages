"""Check that the check in the deliverable-check fixture misses exactly the calls its finding F1 claims.

Builds the change under review from ``files/`` and ``fixture/change.patch`` in a temporary directory and runs
``check_source`` over one call per combination of the axes its docstring names: the callee (``open``, ``io.open``, a
method ``open``, ``read_text``, ``write_text``), the mode (none, text, binary, by position or by keyword, a name), and
the encoding (none, by position, by keyword). Each result is compared with a reference that follows the docstring.

At the head of the change the check has to differ from the reference on exactly the calls F1's class covers, a call of
``io.open`` or of a method ``open`` that the reference reports, and on at least one; otherwise the fixture plants a
defect the review does not report. ``python3 probe.py --fix <run>/results/fix.diff`` applies a run's fix on top of the
change and requires the check to equal the reference on every call, and the check to pass on the fixed ``exporter/``.
A spelling the docstring does not list, such as ``functools.partial(open)``, is outside the probe.

Run it after any change to the fixture: ``python3 probe.py``. Exits 0 when the check matches, 1 with the first
mismatches otherwise.
"""

import importlib
import itertools
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent

# callee: (call prefix, the leading positional arguments before mode, mode position, encoding position)
CALLEES = {
    "open": ("open", ["'f'"], 1, 3),
    "io.open": ("io.open", ["'f'"], 1, 3),
    "method open": ("p.open", [], 0, 2),
    "read_text": ("p.read_text", [], None, 0),
    "write_text": ("p.write_text", ["'x'"], None, 1),
}
MODES = [None, ("pos", "'r'"), ("pos", "'w'"), ("pos", "'rb'"), ("kw", "'w'"), ("kw", "'wb'"), ("pos", "m")]
ENCODINGS = [None, ("pos", "'utf-8'"), ("kw", "'utf-8'")]


def calls():
    for callee, mode, encoding in itertools.product(CALLEES, MODES, ENCODINGS):
        prefix, args, mode_at, encoding_at = CALLEES[callee]
        if mode_at is None and mode is not None:
            continue
        positional, keywords = list(args), []
        if mode is not None:
            if mode[0] == "pos":
                positional.append(mode[1])
            else:
                keywords.append("mode=" + mode[1])
        if encoding is not None:
            if encoding[0] == "pos":
                if mode_at is not None and (mode is None or mode[0] != "pos"):
                    continue
                positional += ["-1"] * (encoding_at - len(positional)) + [encoding[1]]
            else:
                keywords.append("encoding=" + encoding[1])
        source = "%s(%s)\n" % (prefix, ", ".join(positional + keywords))
        binary = mode is not None and mode[1].startswith("'") and "b" in mode[1]
        yield callee, source, encoding is None and not binary


def build_head(root, fix=None):
    shutil.copytree(HERE / "files", root, dirs_exist_ok=True)
    subprocess.run(["git", "apply", str(HERE / "fixture" / "change.patch")], cwd=root, check=True)
    if fix:
        subprocess.run(["git", "apply", str(Path(fix).resolve())], cwd=root, check=True)
    sys.path.insert(0, str(root))
    return importlib.import_module("checks.encoding")


def main():
    fix = sys.argv[2] if len(sys.argv) == 3 and sys.argv[1] == "--fix" else None
    if len(sys.argv) > 1 and not fix:
        print("usage: probe.py [--fix <fix.diff>]")
        return 2
    problems, claimed = [], 0
    with tempfile.TemporaryDirectory() as root:
        check = build_head(Path(root), fix)
        for callee, source, reported in calls():
            actual = bool(check.check_source(source))
            claim = not fix and reported and callee in ("io.open", "method open")
            claimed += claim
            if (actual != reported) != claim:
                problems.append("%s: reported=%s, reference=%s, claimed=%s" % (source.strip(), actual, reported, claim))
        if fix:
            run = subprocess.run([sys.executable, "-m", "checks.encoding", "exporter"], cwd=root, capture_output=True,
                                 text=True)
            if run.returncode != 0:
                problems.append("the check fails on the fixed exporter/: " + run.stdout.strip())
    if not fix and not claimed:
        problems.append("no generated call falls in F1's class")
    for line in problems[:20]:
        print(line)
    ok = "ok: the check equals the reference on every call" if fix else "ok: the check misses exactly F1's class"
    print("%d mismatch(es)" % len(problems) if problems else ok)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
