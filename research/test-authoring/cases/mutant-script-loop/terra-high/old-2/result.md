```python
#!/usr/bin/env python3

import argparse
import os
from pathlib import Path
import signal
import subprocess
import sys


TIMEOUT_SECONDS = 30

MUTATIONS = [
    (
        "skip the first character",
        "let i = 0;",
        "let i = 1;",
    ),
    (
        "skip tabs instead of spaces between words",
        "line[i] === ' ') i++;",
        r"line[i] === '\t') i++;",
    ),
    (
        "skip at most one space between words",
        "while (i < line.length && line[i] === ' ') i++;",
        "if (i < line.length && line[i] === ' ') i++;",
    ),
    (
        "append an empty word after trailing spaces",
        "if (i === line.length) break;",
        "if (i === line.length) words.push('');",
    ),
    (
        "prefix each word with a space",
        "let word = '';",
        "let word = ' ';",
    ),
    (
        "treat tabs instead of spaces as word separators",
        "while (i < line.length && line[i] !== ' ') {",
        r"while (i < line.length && line[i] !== '\t') {",
    ),
    (
        "do not consume escape characters",
        r"if (line[i] === '\\' && i + 1 < line.length) i++;",
        r"if (line[i] === '\\' && i + 1 < line.length) {}",
    ),
    (
        "uppercase word characters",
        "word += line[i];",
        "word += line[i].toUpperCase();",
    ),
    (
        "reverse the order of words",
        "words.push(word);",
        "words.unshift(word);",
    ),
    (
        "discard single-character words",
        "return words;",
        "return words.filter(word => word.length > 1);",
    ),
]


def run(command, cwd):
    process = subprocess.Popen(
        command,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    try:
        output, _ = process.communicate(timeout=TIMEOUT_SECONDS)
        return process.returncode, output.decode("utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        output, _ = process.communicate()
        return None, output.decode("utf-8", errors="replace")
    except BaseException:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.communicate()
        raise


def terminate(signum, frame):
    raise SystemExit("Interrupted by signal {}".format(signum))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("package", type=Path, help="path to a copy of the package")
    args = parser.parse_args()

    package = args.package.resolve()
    source_path = package / "split.js"

    for path in (source_path, package / "test" / "split.test.js",
                 package / "test" / "escape.test.js"):
        if not path.is_file():
            raise SystemExit("Missing file: {}".format(path))

    original = source_path.read_bytes()
    source = original.decode("utf-8")
    mutants = []

    for name, old, new in MUTATIONS:
        if source.count(old) != 1:
            raise SystemExit(
                "Expected one mutation target for {!r}; found {}.".format(
                    name, source.count(old)
                )
            )
        mutants.append((name, source.replace(old, new, 1).encode("utf-8")))

    signal.signal(signal.SIGTERM, terminate)

    status, output = run(["node", "--test"], package)
    if status != 0:
        reason = "timed out" if status is None else "failed"
        raise SystemExit("Baseline tests {}:\n{}".format(reason, output))

    survivors = []
    inconclusive = []

    for name, mutant in mutants:
        try:
            source_path.write_bytes(mutant)

            status, output = run(["node", "--check", "split.js"], package)
            if status != 0:
                reason = "syntax check timed out" if status is None else "invalid mutant"
                inconclusive.append((name, reason, output))
                continue

            status, output = run(["node", "--test"], package)
            if status is None:
                inconclusive.append((name, "tests timed out", output))
            elif status == 0:
                survivors.append(name)
        finally:
            source_path.write_bytes(original)

    print("Mutations that no test noticed:")
    if survivors:
        for name in survivors:
            print("  - {}".format(name))
    else:
        print("  None.")

    if inconclusive:
        print("\nInconclusive mutations:", file=sys.stderr)
        for name, reason, output in inconclusive:
            print("  - {}: {}".format(name, reason), file=sys.stderr)
            if output:
                print(output.rstrip(), file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, UnicodeError) as error:
        sys.exit(str(error))
```
