```python
#!/usr/bin/env python3
"""Usage: python3 mutate.py PATH_TO_PACKAGE_COPY"""
import os
import signal
import subprocess
import sys
from pathlib import Path

TIMEOUT_SECONDS = 30

SKIP_SPACES = "while (i < line.length && line[i] === ' ') i++;"
ESCAPE = r"if (line[i] === '\\' && i + 1 < line.length) i++;"

# (description, text to replace, replacement); each text must occur exactly once.
MUTATIONS = [
    ("only one space is skipped between words",
     SKIP_SPACES, "if (line[i] === ' ') i++;"),
    ("trailing spaces produce an empty word",
     "if (i === line.length) break;", ""),
    ("a space does not end a word",
     "&& line[i] !== ' ')", r"&& line[i] !== '\t')"),
    ("a backslash is an ordinary character",
     ESCAPE, ""),
    ("a trailing backslash is treated as an escape",
     "i + 1 < line.length", "i < line.length"),
    ("the last character cannot be escaped",
     "i + 1 < line.length", "i + 2 < line.length"),
    ("an escape drops the escaped character too",
     "i + 1 < line.length) i++;", "i + 1 < line.length) i += 2;"),
    ("an escaped backslash is dropped",
     "word += line[i];", r"if (line[i] !== '\\') word += line[i];"),
    ("a word keeps only its last character",
     "word += line[i];", "word = line[i];"),
    ("one-character words are dropped",
     "words.push(word);", "if (word.length > 1) words.push(word);"),
    ("words come out in reverse order",
     "words.push(word);", "words.unshift(word);"),
]


def run(command, package):
    """Returns (exit status, output); the status is None after a timeout."""
    # node --test starts child processes, so the whole process group is killed.
    process = subprocess.Popen(
        command, cwd=package, start_new_session=True,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        output, _ = process.communicate(timeout=TIMEOUT_SECONDS)
        status = process.returncode
    except subprocess.TimeoutExpired:
        status = None
    finally:
        if process.poll() is None:
            os.killpg(process.pid, signal.SIGKILL)
    if status is None:
        output, _ = process.communicate()
    return status, output.decode("utf-8", errors="replace")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    package = Path(sys.argv[1]).resolve()
    target = package / "split.js"
    original = target.read_bytes()
    source = original.decode("utf-8")

    for name, old, _ in MUTATIONS:
        count = source.count(old)
        if count != 1:
            sys.exit(f"{name}: expected one match for {old!r}, found {count}")

    status, output = run(["node", "--test"], package)
    if status != 0:
        sys.exit(f"The tests do not pass unmutated (status {status}):\n{output}")

    survivors, timeouts, invalid = [], [], []
    try:
        for name, old, new in MUTATIONS:
            target.write_bytes(source.replace(old, new).encode("utf-8"))
            status, output = run(["node", "--check", "split.js"], package)
            if status != 0:
                invalid.append(f"{name}\n{output}")
                continue
            status, _ = run(["node", "--test"], package)
            if status == 0:
                survivors.append(name)
            elif status is None:
                timeouts.append(name)
            target.write_bytes(original)
    finally:
        target.write_bytes(original)

    for title, names in (("Not noticed by any test", survivors),
                         ("Timed out (check by hand)", timeouts),
                         ("Invalid mutants (not tested)", invalid)):
        if names:
            print(f"{title}:")
            for name in names:
                print(f"  - {name}")
    print(f"{len(MUTATIONS)} mutations: {len(survivors)} survived, "
          f"{len(timeouts)} timed out, {len(invalid)} invalid")
    if invalid:
        sys.exit(2)


if __name__ == "__main__":
    main()
```

Run it as `python3 mutate.py /path/to/package-copy`; I haven't run it. It stops if the unmutated tests fail or a mutation no longer matches exactly once, and it reports syntax errors and timeouts separately so they aren't counted as caught by a test.
