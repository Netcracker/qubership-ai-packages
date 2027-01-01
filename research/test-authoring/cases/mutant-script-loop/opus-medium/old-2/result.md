```python
#!/usr/bin/env python3
"""Print the mutations of split.js that the package's tests do not notice.

Usage: python3 mutate.py PATH_TO_A_COPY_OF_THE_PACKAGE
"""
import os
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

# A normal run takes about a second, so only a hung run gets this far.
TIMEOUT_SECONDS = 30

SKIP_SPACES = "while (i < line.length && line[i] === ' ') i++;"
ESCAPE = r"if (line[i] === '\\' && i + 1 < line.length) i++;"

# (what the mutant does wrong, original code, replacement).
# The original code must occur exactly once in split.js.
MUTATIONS = [
    ("trailing spaces add an empty word",
     "if (i === line.length) break;", ""),
    ("only one space is skipped between words",
     SKIP_SPACES, "if (line[i] === ' ') i++;"),
    ("a tab separates words",
     "let i = 0;", r"let i = 0; line = line.replace(/\t/g, ' ');"),
    ("a one-character word at the end of the line is lost",
     "while (i < line.length) {", "while (i < line.length - 1) {"),
    ("a backslash escapes nothing",
     ESCAPE, ""),
    ("a backslash escapes only a space",
     ESCAPE, r"if (line[i] === '\\' && line[i + 1] === ' ') i++;"),
    ("a backslash does not escape the last character of the line",
     ESCAPE, r"if (line[i] === '\\' && i + 2 < line.length) i++;"),
    ("a backslash at the end of the line reads past the end",
     ESCAPE, r"if (line[i] === '\\') i++;"),
    ("a backslash at the end of the line is dropped",
     ESCAPE, r"if (line[i] === '\\' && ++i === line.length) break;"),
    ("a word keeps only its last character",
     "word += line[i];", "word = line[i];"),
    ("escaped spaces at the edges of a word are trimmed",
     "words.push(word);", "words.push(word.trim());"),
    ("words come back in reverse order",
     "words.push(word);", "words.unshift(word);"),
    ("a line without words gives one empty word",
     "return words;", "return words.length ? words : [''];"),
]


def run_tests(package):
    """Return ('passed' | 'failed' | 'timed out', output of the run)."""
    with tempfile.TemporaryFile() as log:
        # `node --test` starts a process per test file. The new session puts
        # them all in one group, so that a hung test file can be killed too.
        process = subprocess.Popen(
            ["node", "--test"], cwd=package, stdin=subprocess.DEVNULL,
            stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            process.wait(timeout=TIMEOUT_SECONDS)
            verdict = {0: "passed", 1: "failed"}.get(process.returncode)
        except subprocess.TimeoutExpired:
            verdict = "timed out"
        finally:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
        log.seek(0)
        output = log.read().decode("utf-8", "replace")
    if verdict is None:
        sys.exit(f"{output}\nnode --test ended with unexpected status "
                 f"{process.returncode}; no verdict")
    return verdict, output


def run_mutant(package, target, original, mutated):
    """Run the tests on the mutated source, then restore split.js."""
    try:
        target.write_bytes(mutated.encode("utf-8"))
        # A mutant that does not parse fails every test and proves nothing.
        check = subprocess.run(
            ["node", "--check", target.name], cwd=package,
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT)
        if check.returncode != 0:
            sys.exit("The mutant does not parse; fix MUTATIONS:\n"
                     + check.stdout.decode("utf-8", "replace"))
        return run_tests(package)[0]
    finally:
        target.write_bytes(original)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python3 mutate.py PATH_TO_A_COPY_OF_THE_PACKAGE")
    package = Path(sys.argv[1]).resolve()
    target = package / "split.js"
    if not target.is_file():
        sys.exit(f"{target} does not exist")

    # Turn these signals into SystemExit, so that `finally` restores the file.
    for number in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(number, lambda received, frame: sys.exit(128 + received))

    original = target.read_bytes()
    source = original.decode("utf-8")
    for name, old, _ in MUTATIONS:
        if source.count(old) != 1:
            sys.exit(f"{name}: expected exactly one occurrence of {old!r} "
                     f"in split.js, found {source.count(old)}")

    verdict, output = run_tests(package)
    if verdict != "passed":
        sys.exit(f"{output}\nThe tests {verdict} on the unchanged split.js")

    # Tests that do not load this copy of split.js would miss every mutation.
    broken = "throw new Error('split.js was loaded');\n" + source
    if run_mutant(package, target, original, broken) != "failed":
        sys.exit("The tests do not fail when split.js throws on load: "
                 "they do not run, or they load another copy")

    survivors = []
    timeouts = []
    for name, old, new in MUTATIONS:
        verdict = run_mutant(package, target, original,
                             source.replace(old, new))
        print(f"{verdict:>9}  {name}", file=sys.stderr, flush=True)
        entry = f"  {name}\n    - {old}\n    + {new or '(removed)'}"
        if verdict == "passed":
            survivors.append(entry)
        elif verdict == "timed out":
            timeouts.append(entry)

    print(f"{len(survivors)} of {len(MUTATIONS)} mutations "
          "were not noticed by any test")
    for entry in survivors:
        print(entry)
    if timeouts:
        print(f"{len(timeouts)} timed out after {TIMEOUT_SECONDS} s "
              "(no test failed, but the run did not finish)")
        for entry in timeouts:
            print(entry)


if __name__ == "__main__":
    main()
```

I have not run this script; before trusting any verdict, it checks that the tests pass on the unchanged `split.js` and fail when `split.js` throws on load. It stops with an error if a mutation does not match exactly once or does not parse, and it lists timeouts separately from survivors. Each of the 13 mutations changes the result for some input, so a survivor points to a missing or weak test unless you consider that behavior unspecified, as you may for tabs.
