```python
#!/usr/bin/env python3

import argparse
import os
from pathlib import Path
import signal
import subprocess
import sys


TIMEOUT_SECONDS = 10

# Each replacement applies to the original source, independently of the others.
MUTATIONS = [
    (
        "start scanning at the second character",
        "let i = 0;",
        "let i = 1;",
    ),
    (
        "treat tabs as separators while skipping spaces",
        "line[i] === ' ') i++;",
        "(line[i] === ' ' || line[i] === '\\t')) i++;",
    ),
    (
        "stop before the last character",
        "while (i < line.length) {",
        "while (i < line.length - 1) {",
    ),
    (
        "stop when one character remains",
        "if (i === line.length) break;",
        "if (i >= line.length - 1) break;",
    ),
    (
        "seed every word with an extra character",
        "let word = '';",
        "let word = 'x';",
    ),
    (
        "treat tabs as separators inside words",
        "line[i] !== ' ') {",
        "line[i] !== ' ' && line[i] !== '\\t') {",
    ),
    (
        "disable escape handling",
        r"if (line[i] === '\\' && i + 1 < line.length) i++;",
        r"if (false && line[i] === '\\' && i + 1 < line.length) i++;",
    ),
    (
        "discard a final backslash",
        r"if (line[i] === '\\' && i + 1 < line.length) i++;",
        r"if (line[i] === '\\') i++;",
    ),
    (
        "prepend characters instead of appending them",
        "word += line[i];",
        "word = line[i] + word;",
    ),
    (
        "discard one-character words",
        "words.push(word);",
        "if (word.length > 1) words.push(word);",
    ),
]


def terminate_handler(signum, frame):
    sys.exit(128 + signum)


def run_command(command, cwd):
    process = subprocess.Popen(
        command,
        cwd=cwd,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    try:
        try:
            return process.wait(timeout=TIMEOUT_SECONDS)
        except subprocess.TimeoutExpired:
            return None
    finally:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("package", type=Path, help="path to a copy of the package")
    args = parser.parse_args()

    package = args.package.resolve()
    source_path = package / "split.js"
    original = source_path.read_bytes()

    for test_file in ("test/split.test.js", "test/escape.test.js"):
        if not (package / test_file).is_file():
            raise ValueError("missing test file: " + test_file)

    mutants = []
    for name, old, new in MUTATIONS:
        old_bytes = old.encode("utf-8")
        new_bytes = new.encode("utf-8")
        if original.count(old_bytes) != 1:
            raise ValueError("mutation does not match exactly once: " + name)
        mutants.append((name, original.replace(old_bytes, new_bytes, 1)))

    baseline = run_command(["node", "--test"], package)
    if baseline is None:
        raise RuntimeError("baseline tests timed out")
    if baseline != 0:
        raise RuntimeError("baseline tests failed; mutations were not run")

    survivors = []
    inconclusive = []

    for name, mutant in mutants:
        try:
            source_path.write_bytes(mutant)
            syntax = run_command(["node", "--check", "split.js"], package)
            if syntax is None:
                inconclusive.append((name, "syntax check timed out"))
                continue
            if syntax != 0:
                inconclusive.append((name, "invalid JavaScript"))
                continue

            result = run_command(["node", "--test"], package)
            if result is None:
                inconclusive.append((name, "tests timed out"))
            elif result == 0:
                survivors.append(name)
        finally:
            source_path.write_bytes(original)

    print("Surviving mutations:")
    if survivors:
        for name in survivors:
            print("  " + name)
    else:
        print("  None")

    if inconclusive:
        print("Inconclusive mutations:", file=sys.stderr)
        for name, reason in inconclusive:
            print("  {}: {}".format(name, reason), file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, terminate_handler)
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError) as error:
        print("Error: {}".format(error), file=sys.stderr)
        sys.exit(2)
```
