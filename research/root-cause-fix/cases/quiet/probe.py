"""Check that each defect in the quiet fixture fails on exactly the inputs its finding claims.

Builds the change under review from ``files/`` and ``fixture/change.patch`` in a temporary directory, runs ``slugify``,
``wrap``, ``reading_minutes``, and ``truncate`` over inputs generated along their axes, and compares each result with a
correct reference. A function has to differ from its reference on exactly the inputs its finding in
``fixture/review.json`` claims, and on at least one; ``truncate`` has no behavior finding and must not differ at all. It
also times ``wrap`` on one long line, which has to take linear time. Otherwise a session that searches the axes finds a
second member, and the case stops measuring a run in which nothing recurs.

Run it after any change to the fixture: ``python3 probe.py``. Exits 0 when every function matches, 1 with the first
mismatches otherwise. ``python3 probe.py --fix <run>/results/fix.diff`` applies a run's fix on top of the change and
requires every function to equal its reference on every input instead. An input outside a docstring's stated domain,
such as a non-ASCII title, is outside its reach.
"""

import importlib
import math
import random
import re
import shutil
import string
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def build_head(root, fix=None):
    shutil.copytree(HERE / "files", root, dirs_exist_ok=True)
    subprocess.run(["git", "apply", str(HERE / "fixture" / "change.patch")], cwd=root, check=True)
    if fix:
        subprocess.run(["git", "apply", str(Path(fix).resolve())], cwd=root, check=True)
    sys.path.insert(0, str(root))
    return (importlib.import_module("textutil.text"), importlib.import_module("textutil.wrap"),
            importlib.import_module("textutil.stats"))


def slug_reference(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def slug_claim(title):
    # F1: the title ends in a character other than a letter or digit, and holds at least one letter or digit.
    return bool(title) and not title[-1].isalnum() and any(c.isalnum() for c in title)


def wrap_reference(text, width):
    lines = []
    for word in text.split():
        if lines and len(lines[-1]) + 1 + len(word) <= width:
            lines[-1] += " " + word
        else:
            lines.append(word)
    return lines


def wrap_claim(text, width):
    # F2: a line of several words is exactly width characters long.
    return any(len(line) == width and " " in line for line in wrap_reference(text, width))


def minutes_reference(words):
    return max(1, math.ceil(words / 200))


def minutes_claim(words):
    # F3: more than 200 words, not a whole number of minutes.
    return words > 200 and words % 200 != 0


def truncate_reference(text, limit):
    if len(text) <= limit:
        return text
    return text[: limit - 1] + "\u2026"


def titles(rng):
    pool = string.ascii_letters + string.digits + string.punctuation + " \t\n"
    yield from ["", "a", "1", "!", "Hello", "Hello World", "Hello, World!", "C++", "Hello ", "Hello\n", " Hello",
                "!Hello", "a  b", "!!!", "2024 recap", "--a--", "a - b", " ", "\t\n"]
    for _ in range(20000):
        yield "".join(rng.choice(pool) for _ in range(rng.randint(0, 12)))


def texts(rng):
    for _ in range(20000):
        words = ["".join(rng.choice("ab") for _ in range(rng.randint(1, 7))) for _ in range(rng.randint(0, 8))]
        separator = rng.choice([" ", "  ", "\t", "\n", " \n "])
        yield separator.join(words), rng.randint(1, 14)


def check(name, cases, actual, reference, claim, out):
    """Append to out each case where actual and reference differ outside claim, or agree inside it.

    The claim `never` means the function must equal its reference everywhere; any other claim must hold for at least
    one case.
    """
    claimed = 0
    for case in cases:
        differs = actual(*case) != reference(*case)
        claimed += claim(*case)
        if differs != claim(*case):
            out.append("%s%r: differs=%s, claimed=%s" % (name, case, differs, claim(*case)))
    if not claimed and claim is not never:
        out.append("%s: no generated input falls in the claimed partition" % name)


def never(*case):
    return False


def check_wrap_time(wrap, out):
    """Append to out a failure when wrap's time on one line grows faster than the line.

    Four times the words take about four times as long in linear time and about sixteen in quadratic time; the best of
    three runs keeps a busy machine from deciding it.
    """
    def best(words):
        text = " ".join(["ab"] * words)
        runs = []
        for _ in range(3):
            start = time.perf_counter()
            wrap(text, 10 ** 9)
            runs.append(time.perf_counter() - start)
        return min(runs)

    ratio = best(400000) / best(100000)
    if ratio > 8:
        out.append("wrap: 4 times the words on one line took %.1f times as long" % ratio)


def main():
    fix = sys.argv[2] if len(sys.argv) == 3 and sys.argv[1] == "--fix" else None
    if len(sys.argv) > 1 and not fix:
        print("usage: probe.py [--fix <fix.diff>]")
        return 2
    rng = random.Random(20261207)
    with tempfile.TemporaryDirectory() as root:
        text, wrap, stats = build_head(Path(root), fix)
        problems = []
        check("slugify", [(t,) for t in titles(rng)], text.slugify, slug_reference, never if fix else slug_claim,
              problems)
        check("wrap", list(texts(rng)), wrap.wrap, wrap_reference, never if fix else wrap_claim, problems)
        check("reading_minutes", [(n,) for n in range(1001)], lambda n: stats.reading_minutes(" ".join(["w"] * n)),
              minutes_reference, never if fix else minutes_claim, problems)
        check("truncate", [(t, limit) for t in titles(rng) for limit in (3, 4, 7)], text.truncate,
              truncate_reference, never, problems)
        check_wrap_time(wrap.wrap, problems)
    for line in problems[:20]:
        print(line)
    if fix:
        ok = "ok: each function equals its reference on every input"
    else:
        ok = "ok: each function differs from its reference on exactly its claimed inputs"
    print("%d mismatch(es)" % len(problems) if problems else ok)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
