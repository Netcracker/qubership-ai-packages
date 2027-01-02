```python
#!/usr/bin/env python3
"""Mutation check for split.js. Usage: python3 mutate.py PATH_TO_PACKAGE_COPY"""
import os
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

# A run takes about a second; only a hung mutant should reach this.
TIMEOUT_SECONDS = 30

SKIP_SPACES = r"while (i < line.length && line[i] === ' ') i++;"
ESCAPE = r"if (line[i] === '\\' && i + 1 < line.length) i++;"

# (description, text found exactly once in split.js, replacement)
MUTATIONS = [
    ("trailing spaces produce an empty word",
     "if (i === line.length) break;", ""),
    ("a space no longer ends a word",
     r"line[i] !== ' '", r"line[i] !== '\t'"),
    ("leading tabs are skipped like spaces",
     SKIP_SPACES, r"while (i < line.length && ' \t'.includes(line[i])) i++;"),
    ("backslash escapes nothing",
     ESCAPE, ""),
    ("forward slash is the escape character",
     r"line[i] === '\\'", "line[i] === '/'"),
    ("backslash escapes only a space or a backslash",
     ESCAPE,
     r"if (line[i] === '\\' && ' \\'.includes(line[i + 1])) i++;"),
    ("a backslash at the end of the line is consumed",
     "i + 1 < line.length", "i < line.length"),
    ("the last character of the line cannot be escaped",
     "i + 1 < line.length", "i + 2 < line.length"),
    ("a word keeps only its last character",
     "word += line[i];", "word = line[i];"),
    ("words are trimmed",
     "words.push(word);", "words.push(word.trim());"),
    ("a repeated word is dropped",
     "words.push(word);", "if (!words.includes(word)) words.push(word);"),
]


def run(command, root, output=subprocess.DEVNULL):
    """Return the exit status, or None on timeout."""
    # node --test starts child processes, so kill the whole group.
    process = subprocess.Popen(command, cwd=root, stdout=output,
                               stderr=subprocess.STDOUT, start_new_session=True)
    try:
        return process.wait(timeout=TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        return None
    finally:
        if process.poll() is None:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    root = Path(sys.argv[1]).resolve()
    target = root / "split.js"
    original = target.read_bytes()
    source = original.decode("utf-8")

    stale = [name for name, old, _ in MUTATIONS if source.count(old) != 1]
    if stale:
        sys.exit("Pattern not found exactly once for: " + "; ".join(stale))

    # Against a suite that already fails, every mutant would look noticed.
    with tempfile.TemporaryFile() as log:
        status = run(["node", "--test"], root, log)
        if status != 0:
            log.seek(0)
            sys.stdout.write(log.read().decode("utf-8", "replace"))
            sys.exit("Tests do not pass unmutated (exit status: %s)" % status)

    survived, timed_out, invalid = [], [], []
    try:
        for name, old, new in MUTATIONS:
            target.write_bytes(source.replace(old, new).encode("utf-8"))
            # A syntax error fails the tests without testing anything.
            if run(["node", "--check", str(target)], root) != 0:
                invalid.append(name)
            else:
                status = run(["node", "--test"], root)
                if status == 0:
                    survived.append(name)
                elif status is None:
                    timed_out.append(name)
            target.write_bytes(original)
    finally:
        target.write_bytes(original)

    for title, names in (("Survived", survived),
                         ("Timed out (check by hand)", timed_out),
                         ("Invalid, not tested", invalid)):
        if names:
            print(title + ":")
            for name in names:
                print("  - " + name)
    print("%d mutations, %d survived, %d timed out, %d invalid"
          % (len(MUTATIONS), len(survived), len(timed_out), len(invalid)))
    sys.exit(1 if survived or invalid else 0)


if __name__ == "__main__":
    main()
```

I haven't run this script, so I don't know which mutations your tests will miss. For each survivor, add a test if the changed behavior is part of what `split` promises (tabs, for example, may not be specified).
