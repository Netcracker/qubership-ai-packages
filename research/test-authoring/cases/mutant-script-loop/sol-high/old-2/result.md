```python
#!/usr/bin/env python3
import argparse
import os
from pathlib import Path
import signal
import subprocess
import sys


MUTATIONS = [
    (
        "Skip only one space before a word",
        "while (i < line.length && line[i] === ' ') i++;",
        "if (i < line.length && line[i] === ' ') i++;",
    ),
    (
        "Append an empty word after trailing spaces",
        "if (i === line.length) break;",
        "if (i > line.length) break;",
    ),
    (
        "Treat tabs as word separators",
        "line[i] !== ' '",
        r"line[i] !== ' ' && line[i] !== '\t'",
    ),
    (
        "Drop the last character of the line",
        "while (i < line.length && line[i] !== ' ')",
        "while (i + 1 < line.length && line[i] !== ' ')",
    ),
    (
        "Keep backslashes instead of interpreting escapes",
        r"if (line[i] === '\\' && i + 1 < line.length) i++;",
        "",
    ),
    (
        "Escape only spaces",
        r"line[i] === '\\' && i + 1 < line.length",
        r"line[i] === '\\' && line[i + 1] === ' '",
    ),
    (
        "Ignore escapes immediately before the last character",
        "i + 1 < line.length",
        "i + 2 < line.length",
    ),
    (
        "Drop a trailing backslash",
        r"if (line[i] === '\\' && i + 1 < line.length) i++;",
        r"if (line[i] === '\\' && i + 1 === line.length) break;",
    ),
    (
        "Return words in reverse order",
        "words.push(word);",
        "words.unshift(word);",
    ),
]

TIMEOUT_SECONDS = 15


def run_node(root, *args):
    with subprocess.Popen(
        ["node", *args],
        cwd=root,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    ) as process:
        try:
            output, _ = process.communicate(timeout=TIMEOUT_SECONDS)
        except BaseException:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()
            raise
        return process.returncode, output.decode("utf-8", errors="replace")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("package", type=Path, help="path to a copy of the package")
    root = parser.parse_args().package.resolve()
    source = root / "split.js"
    original = source.read_bytes()

    mutants = []
    for name, old, new in MUTATIONS:
        target = old.encode("utf-8")
        count = original.count(target)
        if count != 1:
            raise SystemExit(f"{name}: expected one match in split.js, found {count}")
        mutants.append((name, original.replace(target, new.encode("utf-8"), 1)))

    try:
        status, output = run_node(root, "--test")
    except subprocess.TimeoutExpired:
        raise SystemExit(f"Baseline timed out after {TIMEOUT_SECONDS} seconds")
    if status != 0:
        raise SystemExit(f"Baseline failed with status {status}\n{output}")

    incomplete = False
    for name, mutant in mutants:
        try:
            source.write_bytes(mutant)
            status, output = run_node(root, "--check", "split.js")
            if status != 0:
                print(f"{name}: syntax check failed\n{output}", file=sys.stderr)
                incomplete = True
                continue

            status, output = run_node(root, "--test")
            if status == 0:
                print(name, flush=True)
            elif status != 1:
                print(f"{name}: unexpected test status {status}\n{output}", file=sys.stderr)
                incomplete = True
        except subprocess.TimeoutExpired as error:
            command = " ".join(error.cmd)
            print(
                f"{name}: {command} timed out after {TIMEOUT_SECONDS} seconds",
                file=sys.stderr,
            )
            incomplete = True
        finally:
            source.write_bytes(original)

    return 1 if incomplete else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except OSError as error:
        sys.exit(str(error))
```

Run `python3 mutate.py /path/to/package-copy` with Node on your `PATH`. The script requires a passing baseline, prints surviving mutations to standard output, and reports syntax errors and 15-second timeouts on standard error.
