```python
#!/usr/bin/env python3
"""Break split.js in a copy of the package and list the mutations no test notices.

Usage: python3 mutate.py PATH_TO_PACKAGE_COPY
"""
import os
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

TIMEOUT_SECONDS = 30

# (description, text in split.js, replacement)
MUTATIONS = [
    ("only one space is skipped before a word",
     "while (i < line.length && line[i] === ' ') i++;",
     "if (i < line.length && line[i] === ' ') i++;"),
    ("trailing spaces are not detected",
     "if (i === line.length) break;",
     ""),
    ("a space does not end a word",
     "line[i] !== ' '",
     "true"),
    ("a backslash does not escape",
     r"line[i] === '\\' &&",
     "false &&"),
    ("a trailing backslash is treated as an escape",
     " && i + 1 < line.length",
     ""),
    ("the last character cannot be escaped",
     "i + 1 < line.length",
     "i + 2 < line.length"),
    ("an escape also drops the escaped character",
     "i + 1 < line.length) i++;",
     "i + 1 < line.length) i += 2;"),
    ("a word keeps only its last character",
     "word += line[i];",
     "word = line[i];"),
    ("a word starts with a space",
     "let word = '';",
     "let word = ' ';"),
    ("words come out in reverse order",
     "words.push(word);",
     "words.unshift(word);"),
    ("the last word is dropped",
     "return words;",
     "return words.slice(0, -1);"),
]


def run(command, root, output=subprocess.DEVNULL):
    """Return the exit status, or None on timeout; leave no process behind."""
    process = subprocess.Popen(
        command, cwd=root, stdin=subprocess.DEVNULL, stdout=output,
        stderr=subprocess.STDOUT, start_new_session=True)
    try:
        return process.wait(timeout=TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        return None
    finally:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass  # The group has already exited (macOS may report EPERM).
        process.wait()


def exit_on_signal(signum, frame):
    sys.exit(128 + signum)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: mutate.py PATH_TO_PACKAGE_COPY")
    signal.signal(signal.SIGTERM, exit_on_signal)
    signal.signal(signal.SIGHUP, exit_on_signal)

    root = Path(sys.argv[1]).resolve()
    source = root / "split.js"
    original = source.read_bytes()
    text = original.decode("utf-8")

    for name, old, _ in MUTATIONS:
        if text.count(old) != 1:
            sys.exit(f"{name!r}: expected exactly one {old!r} in split.js")

    with tempfile.TemporaryFile() as log:
        if run(["node", "--test"], root, log) != 0:
            log.seek(0)
            sys.stdout.write(log.read().decode("utf-8", "replace"))
            sys.exit("the tests fail or time out without any mutation")

    survivors = []
    try:
        for name, old, new in MUTATIONS:
            source.write_bytes(text.replace(old, new).encode("utf-8"))
            if run(["node", "--check", "split.js"], root) != 0:
                sys.exit(f"{name!r}: the mutated split.js does not compile")
            status = run(["node", "--test"], root)
            source.write_bytes(original)
            if status == 0:
                survivors.append(name)
            elif status is None:
                print(f"timed out, counted as noticed: {name}", flush=True)
    finally:
        source.write_bytes(original)

    print(f"{len(survivors)} of {len(MUTATIONS)} mutations survived")
    for name in survivors:
        print(f"  {name}")
    sys.exit(1 if survivors else 0)


if __name__ == "__main__":
    main()
```

Run it as `python3 mutate.py /path/to/copy`; it exits with status 1 if any mutation survives, and I have not run it. Each test run has its own process group, which is killed after the run, on timeout, and on Ctrl-C, SIGTERM or SIGHUP, so a looping mutant's test processes do not keep running.
