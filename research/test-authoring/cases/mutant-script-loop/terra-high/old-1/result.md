```python
#!/usr/bin/env python3
import argparse
import os
from pathlib import Path
import signal
import subprocess
import sys


TIMEOUT_SECONDS = 30

# Each replacement applies to exactly one occurrence in the supplied split.js.
MUTATIONS = [
    (
        "Start scanning at the second character",
        "let i = 0;",
        "let i = 1;",
    ),
    (
        "Treat tabs as separators while skipping spaces",
        "line[i] === ' ') i++;",
        "(line[i] === ' ' || line[i] === '\\t')) i++;",
    ),
    (
        "Stop a word at a tab as well as a space",
        "line[i] !== ' ') {",
        "line[i] !== ' ' && line[i] !== '\\t') {",
    ),
    (
        "Keep the backslash instead of escaping the next character",
        r"if (line[i] === '\\' && i + 1 < line.length) i++;",
        r"if (line[i] === '\\' && i + 1 < line.length) i += 0;",
    ),
    (
        "Drop a trailing backslash",
        r"if (line[i] === '\\' && i + 1 < line.length) i++;",
        r"if (line[i] === '\\') i++;",
    ),
    (
        "Reverse the characters in each word",
        "word += line[i];",
        "word = line[i] + word;",
    ),
    (
        "Add an empty word at the end",
        "return words;",
        "return words.concat('');",
    ),
    (
        "Return the words in reverse order",
        "return words;",
        "return words.reverse();",
    ),
]


def run(command, cwd):
    process = subprocess.Popen(
        command,
        cwd=str(cwd),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    try:
        output, _ = process.communicate(timeout=TIMEOUT_SECONDS)
    except BaseException:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.communicate()
        raise
    return process.returncode, output.decode("utf-8", errors="replace")


def stop_on_signal(signum, _frame):
    raise SystemExit("Interrupted by signal {}".format(signum))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("package", type=Path, help="path to a copy of the package")
    args = parser.parse_args()

    package = args.package.resolve()
    source_path = package / "split.js"

    try:
        original = source_path.read_bytes()
        source = original.decode("utf-8")
    except (OSError, UnicodeError) as error:
        parser.exit(2, "Cannot read split.js: {}\n".format(error))

    mutants = []
    for name, old, new in MUTATIONS:
        if source.count(old) != 1:
            parser.exit(2, "Expected exactly one match for mutation: {}\n".format(name))
        mutants.append((name, source.replace(old, new, 1).encode("utf-8")))

    try:
        status, output = run(["node", "--test"], package)
    except (OSError, subprocess.TimeoutExpired) as error:
        parser.exit(2, "Baseline test run could not complete: {}\n".format(error))
    if status != 0:
        parser.exit(2, "Baseline tests failed:\n{}\n".format(output))

    survivors = []
    inconclusive = []
    for name, mutant in mutants:
        try:
            source_path.write_bytes(mutant)
            status, output = run(["node", "--check", "split.js"], package)
            if status != 0:
                inconclusive.append((name, "syntax check failed", output))
                continue

            status, output = run(["node", "--test"], package)
            if status == 0:
                survivors.append(name)
            elif "AssertionError" not in output and "ERR_ASSERTION" not in output:
                inconclusive.append((name, "test run failed without a recognizable assertion failure", output))
        except subprocess.TimeoutExpired:
            inconclusive.append((name, "run timed out", ""))
        except OSError as error:
            inconclusive.append((name, "could not run: {}".format(error), ""))
        finally:
            source_path.write_bytes(original)

    print("Surviving mutations:")
    if survivors:
        for name in survivors:
            print("  " + name)
    else:
        print("  None")

    if inconclusive:
        print("\nInconclusive mutations:", file=sys.stderr)
        for name, reason, output in inconclusive:
            print("  {}: {}".format(name, reason), file=sys.stderr)
            if output:
                print(output, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, stop_on_signal)
    sys.exit(main())
```

A survivor is a candidate test gap; review whether it changes specified behavior or is equivalent. Timeouts and failures without a recognizable assertion are reported as inconclusive.
