```python
#!/usr/bin/env python3
import argparse
import os
from pathlib import Path
import signal
import subprocess
import sys


TIMEOUT_SECONDS = 10

MUTATIONS = [
    (
        "Skip only one space before each word",
        b"while (i < line.length && line[i] === ' ') i++;",
        b"if (i < line.length && line[i] === ' ') i++;",
    ),
    (
        "Emit an empty word after trailing spaces",
        b"if (i === line.length) break;",
        b"",
    ),
    (
        "Treat tabs as word separators",
        b"line[i] !== ' '",
        b"line[i] !== ' ' && line[i] !== '\\t'",
    ),
    (
        "Keep unescaped spaces inside words",
        b"while (i < line.length && line[i] !== ' ')",
        b"while (i < line.length)",
    ),
    (
        "Ignore backslash escapes",
        rb"if (line[i] === '\\' && i + 1 < line.length) i++;",
        b"",
    ),
    (
        "Escape only spaces",
        b"i + 1 < line.length) i++;",
        b"i + 1 < line.length && line[i + 1] === ' ') i++;",
    ),
    (
        "Consume a trailing backslash as an escape",
        b"i + 1 < line.length) i++;",
        b"i + 1 <= line.length) i++;",
    ),
    (
        "Skip the escaped character",
        rb"if (line[i] === '\\' && i + 1 < line.length) i++;",
        rb"if (line[i] === '\\' && i + 1 < line.length) { i += 2; continue; }",
    ),
    (
        "Drop the last character of the line",
        b"while (i < line.length && line[i] !== ' ')",
        b"while (i + 1 < line.length && line[i] !== ' ')",
    ),
    (
        "Return words in reverse order",
        b"words.push(word);",
        b"words.unshift(word);",
    ),
]


def terminate(signum, frame):
    sys.exit(128 + signum)


def run_tests(root, label):
    process = subprocess.Popen(
        ["node", "--test"],
        cwd=root,
        start_new_session=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        try:
            return process.wait(timeout=TIMEOUT_SECONDS)
        except subprocess.TimeoutExpired:
            print(
                f"Timed out after {TIMEOUT_SECONDS}s waiting for node --test "
                f"with {label}. The runner was still active.",
                file=sys.stderr,
            )
            return None
    finally:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        finally:
            process.wait()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("package", type=Path, help="path to a copy of the package")
    root = parser.parse_args().package.resolve()
    source = root / "split.js"
    original = source.read_bytes()

    for label, before, _ in MUTATIONS:
        if original.count(before) != 1:
            sys.exit(f"Expected exactly one match in split.js for {label}")

    signal.signal(signal.SIGTERM, terminate)
    if run_tests(root, "the original split.js") != 0:
        sys.exit("The original split.js must pass node --test before mutation.")

    survivors = []
    for label, before, after in MUTATIONS:
        try:
            source.write_bytes(original.replace(before, after, 1))
            status = run_tests(root, label)
        finally:
            source.write_bytes(original)

        if status == 0:
            survivors.append(label)
        elif status is not None and status < 0:
            print(f"Runner stopped by signal {-status} with {label}", file=sys.stderr)

    if survivors:
        for label in survivors:
            print(f"Survived — {label}")
    else:
        print("No mutations survived.")


if __name__ == "__main__":
    main()
```

Run `python3 mutate.py /path/to/package-copy`. The script checks the original suite first, then reports mutations that pass `node --test` and sends timeouts to stderr.
