```python
#!/usr/bin/env python3
"""Mutate split.js in a copy of the package and print the mutations no test notices.

Usage: python3 mutate.py PATH_TO_PACKAGE_COPY
"""

import os
import signal
import subprocess
import sys
from pathlib import Path

TIMEOUT_SECONDS = 30  # the suite takes about a second
SIGNALS = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)

# (description, text that occurs exactly once in split.js, replacement)
MUTATIONS = [
    ("the first character of the line is skipped",
     "let i = 0;", "let i = 1;"),
    ("only one space is skipped before a word",
     "while (i < line.length && line[i] === ' ') i++;",
     "if (i < line.length && line[i] === ' ') i++;"),
    ("trailing spaces produce an empty word",
     "if (i === line.length) break;", ""),
    ("a space does not end a word",
     "line[i] !== ' '", "true"),
    ("a backslash escapes nothing",
     r"line[i] === '\\' && ", "false && "),
    ("a trailing backslash is treated as an escape",
     " && i + 1 < line.length", ""),
    ("the last character cannot be escaped",
     "i + 1 < line.length", "i + 2 < line.length"),
    ("consecutive backslashes are all skipped",
     r"if (line[i] === '\\' && i + 1 < line.length) i++;",
     r"while (line[i] === '\\' && i + 1 < line.length) i++;"),
    ("no backslash is ever kept in a word",
     "word += line[i];", r"word += line[i] === '\\' ? '' : line[i];"),
    ("words come out in reverse order",
     "words.push(word);", "words.unshift(word);"),
    ("the last word is dropped",
     "return words;", "return words.slice(0, -1);"),
]


def stop(signum, frame):
    # Ignore repeated signals so that they cannot interrupt the cleanup.
    for s in SIGNALS:
        signal.signal(s, signal.SIG_IGN)
    sys.exit(128 + signum)


def run_tests(root):
    """Return 'passed', 'failed' or 'timed out'."""
    proc = subprocess.Popen(
        ["node", "--test"],
        cwd=root,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    try:
        return "passed" if proc.wait(timeout=TIMEOUT_SECONDS) == 0 else "failed"
    except subprocess.TimeoutExpired:
        return "timed out"
    finally:
        # Kill the whole group: node --test starts a process for each test file.
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass  # nothing left to kill
        proc.wait()


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: mutate.py PATH_TO_PACKAGE_COPY")
    root = Path(sys.argv[1]).resolve()
    target = root / "split.js"
    original = target.read_bytes()
    source = original.decode("utf-8")

    for name, old, _ in MUTATIONS:
        count = source.count(old)
        if count != 1:
            sys.exit(f"mutation '{name}': expected one match for {old!r}, found {count}")

    for s in SIGNALS:
        signal.signal(s, stop)

    baseline = run_tests(root)
    if baseline != "passed":
        sys.exit(f"the tests {baseline} before any mutation; run node --test in {root}")

    survivors = []
    try:
        for name, old, new in MUTATIONS:
            target.write_bytes(source.replace(old, new).encode("utf-8"))
            outcome = run_tests(root)
            target.write_bytes(original)
            print(f"{name}: tests {outcome}", file=sys.stderr, flush=True)
            if outcome == "passed":
                survivors.append(f"{name}: {old!r} -> {new!r}")
    finally:
        target.write_bytes(original)

    print(f"{len(survivors)} of {len(MUTATIONS)} mutations went unnoticed")
    for survivor in survivors:
        print(f"  {survivor}")
    sys.exit(1 if survivors else 0)


if __name__ == "__main__":
    main()
```

I have not run the script; it first checks that the unmodified tests pass, then applies eleven mutations, printing each outcome to stderr and the survivors to stdout. Each test run has its own process group, which is killed after the run, on timeout, or when the script gets Ctrl-C, SIGTERM or SIGHUP, and `split.js` is restored (nothing can do that after a SIGKILL of the script, so use it only on a copy). A timed-out mutation counts as noticed, so check any `timed out` line if the machine was heavily loaded.
