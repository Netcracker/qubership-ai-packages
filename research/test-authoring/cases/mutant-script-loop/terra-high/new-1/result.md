```python
#!/usr/bin/env python3
import argparse
import os
from pathlib import Path
import signal
import subprocess
import sys


TIMEOUT_SECONDS = 30

# Each replacement applies to the original source, never to another mutant.
MUTATIONS = [
    (
        "stop before the last character",
        b"while (i < line.length) {",
        b"while (i < line.length - 1) {",
    ),
    (
        "skip tabs instead of spaces",
        b"line[i] === ' ') i++;",
        b"line[i] === '\\t') i++;",
    ),
    (
        "stop after the first space",
        b"line[i] === ' ') i++;",
        b"line[i] === ' ') break;",
    ),
    (
        "do not stop after trailing spaces",
        b"if (i === line.length) break;",
        b"if (i === line.length) words.push('');",
    ),
    (
        "end a word at a tab instead of a space",
        b"line[i] !== ' ') {",
        b"line[i] !== '\\t') {",
    ),
    (
        "do not consume escape characters",
        b"if (line[i] === '\\\\' && i + 1 < line.length) i++;",
        b"if (false) i++;",
    ),
    (
        "discard a final backslash",
        b"i + 1 < line.length) i++;",
        b"i < line.length) i++;",
    ),
    (
        "prepend characters to each word",
        b"word += line[i];",
        b"word = line[i] + word;",
    ),
    (
        "discard every other character",
        b"word += line[i];\n      i++;",
        b"word += line[i];\n      i += 2;",
    ),
    (
        "reverse the order of words",
        b"words.push(word);",
        b"words.unshift(word);",
    ),
]


def terminate_on_signal(signum, frame):
    sys.exit(128 + signum)


def run_command(command, directory):
    process = subprocess.Popen(
        command,
        cwd=directory,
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
    parser = argparse.ArgumentParser(
        description="Run mutations against a copy of the package."
    )
    parser.add_argument("package", type=Path, help="path to the package copy")
    args = parser.parse_args()

    package = args.package.resolve()
    source_path = package / "split.js"
    original = source_path.read_bytes()

    mutants = []
    for name, old, new in MUTATIONS:
        if original.count(old) != 1:
            raise ValueError(
                f"{name}: expected exactly one matching source fragment"
            )
        mutants.append((name, original.replace(old, new, 1)))

    baseline = run_command(["node", "--test"], package)
    if baseline is None:
        raise RuntimeError("baseline test run timed out")
    if baseline != 0:
        raise RuntimeError(f"baseline test run failed with exit status {baseline}")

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
                inconclusive.append((name, "syntax check failed"))
                continue

            result = run_command(["node", "--test"], package)
            if result is None:
                inconclusive.append((name, "test run timed out"))
            elif result == 0:
                survivors.append(name)
            else:
                inconclusive.append(
                    (name, f"test run exited {result}; inspect the failure")
                )
        finally:
            source_path.write_bytes(original)

    print("Survived:")
    for name in survivors:
        print(f"  {name}")
    if not survivors:
        print("  none")

    if inconclusive:
        print("Other results:")
        for name, reason in inconclusive:
            print(f"  {name}: {reason}")


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, terminate_on_signal)
    try:
        main()
    except (OSError, ValueError, RuntimeError) as error:
        print(f"error: {error}", file=sys.stderr)
        sys.exit(1)
```
