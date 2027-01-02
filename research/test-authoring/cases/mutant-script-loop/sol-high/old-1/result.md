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
        "Skip only one space before each word",
        b"while (i < line.length && line[i] === ' ') i++;",
        b"if (i < line.length && line[i] === ' ') i++;",
    ),
    (
        "Emit an empty word after trailing spaces",
        b"if (i === line.length) break;",
        b"if (i === line.length) words.push('');",
    ),
    (
        "Treat tabs as separators too",
        b"line[i] !== ' '",
        b"line[i] !== ' ' && line[i] !== '\\t'",
    ),
    (
        "Stop after the first word",
        b"words.push(word);",
        b"words.push(word); break;",
    ),
    (
        "Ignore backslash escapes",
        rb"if (line[i] === '\\' && i + 1 < line.length) i++;",
        b"",
    ),
    (
        "Discard a final backslash",
        b"i + 1 < line.length",
        b"i + 1 <= line.length",
    ),
    (
        "Leave the last character unescaped",
        b"i + 1 < line.length",
        b"i + 2 < line.length",
    ),
    (
        "Allow backslashes to escape only spaces",
        rb"line[i] === '\\' && i + 1 < line.length",
        rb"line[i] === '\\' && line[i + 1] === ' '",
    ),
    (
        "Drop the last character of each word",
        b"words.push(word);",
        b"words.push(word.slice(0, -1));",
    ),
]


def run_node(root, *args):
    command = ["node", *args]
    with subprocess.Popen(
        command,
        cwd=root,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    ) as process:
        try:
            output, _ = process.communicate(timeout=30)
        except BaseException:
            # The test runner can leave worker processes behind.
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()
            raise
    return process.returncode, output


def report_error(name, reason, output=b""):
    print(f"{name} — {reason}", file=sys.stderr)
    if output:
        print(output.decode("utf-8", errors="replace"), file=sys.stderr)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("package", type=Path, help="path to a copy of the package")
    root = parser.parse_args().package.resolve()
    source = root / "split.js"
    original = source.read_bytes()

    mutants = []
    for name, old, new in MUTATIONS:
        matches = original.count(old)
        if matches != 1:
            parser.error(f"{name} matched {matches} times in split.js, expected once")
        mutants.append((name, original.replace(old, new, 1)))

    try:
        status, output = run_node(root, "--test")
    except subprocess.TimeoutExpired as error:
        report_error("Baseline", "node --test timed out after 30 seconds", error.output)
        return 1
    if status != 0:
        report_error("Baseline", f"node --test exited with status {status}", output)
        return 1

    incomplete = False
    for name, mutant in mutants:
        try:
            source.write_bytes(mutant)
            status, output = run_node(root, "--check", "split.js")
            if status != 0:
                report_error(name, "syntax check failed", output)
                incomplete = True
                continue

            status, output = run_node(root, "--test")
            if status == 0:
                print(f"Survived — {name}")
            elif status != 1:
                report_error(name, f"node --test exited with status {status}", output)
                incomplete = True
        except subprocess.TimeoutExpired as error:
            report_error(name, f"{' '.join(error.cmd)} timed out after 30 seconds", error.output)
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

Run `python3 mutate.py /path/to/package-copy`. The script requires a passing baseline, restores `split.js` after each mutation, and prints survivors to standard output. It reports syntax errors, timeouts, and unexpected exit statuses separately on standard error.
