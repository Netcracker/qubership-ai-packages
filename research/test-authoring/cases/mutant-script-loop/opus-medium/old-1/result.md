```python
#!/usr/bin/env python3
"""Mutate split.js in a copy of the package and print the mutations no test noticed.

Usage: python3 mutate.py PATH_TO_COPY

Exit status: 0 if every mutation was noticed, 1 if some survived,
2 if the run or any single mutation gave no usable verdict.
"""
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SKIP_SPACES = "while (i < line.length && line[i] === ' ') i++;"
END_CHECK = "if (i === line.length) break;"
ESCAPE = r"if (line[i] === '\\' && i + 1 < line.length) i++;"
PUSH = "words.push(word);"

# (description, original text, replacement). The original text must occur
# exactly once in split.js. Every mutant here terminates on every input.
MUTATIONS = [
    ("start at the second character",
     "let i = 0;", "let i = 1;"),
    ("skip only one space between words",
     SKIP_SPACES, "if (i < line.length && line[i] === ' ') i++;"),
    ("do not stop after trailing spaces",
     END_CHECK, ""),
    ("do not treat a backslash as an escape",
     ESCAPE, ""),
    ("escape even when the backslash is the last character",
     ESCAPE, r"if (line[i] === '\\') i++;"),
    ("do not escape the last character of the line",
     ESCAPE, r"if (line[i] === '\\' && i + 2 < line.length) i++;"),
    ("escape only a space",
     ESCAPE, r"if (line[i] === '\\' && line[i + 1] === ' ') i++;"),
    ("swallow a run of backslashes as one escape",
     ESCAPE, r"while (line[i] === '\\' && i + 1 < line.length) i++;"),
    ("keep the backslash in the word",
     ESCAPE, r"if (line[i] === '\\' && i + 1 < line.length) word += line[i++];"),
    ("return the words in reverse order",
     PUSH, "words.unshift(word);"),
    ("stop after the first word",
     PUSH, "words.push(word); break;"),
]

PASSED, FAILED, TIMED_OUT, UNCLEAR = "passed", "failed", "timed out", "unclear"


def run(command, cwd, timeout):
    """Return (exit status or None on timeout, combined output)."""
    env = dict(os.environ, NO_COLOR="1")
    env.pop("FORCE_COLOR", None)
    # With this variable inherited, a nested `node --test` may run no tests.
    env.pop("NODE_TEST_CONTEXT", None)
    # A file, not a pipe: a surviving grandchild cannot block the read.
    with tempfile.TemporaryFile() as output:
        # `node --test` starts a process per test file. A session of its own
        # lets a timeout or Ctrl-C kill all of them.
        process = subprocess.Popen(
            command, cwd=str(cwd), env=env, stdin=subprocess.DEVNULL,
            stdout=output, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            status = process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            status = None
        finally:
            if process.poll() is None:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except (ProcessLookupError, PermissionError):
                    process.kill()
                process.wait()
        output.seek(0)
        return status, output.read().decode("utf-8", "replace")


def summary_count(output, label):
    """Read a count such as `# fail 1` from the runner's closing summary."""
    found = re.findall(r"^\S+ " + label + r" (\d+)\s*$", output, re.MULTILINE)
    return int(found[-1]) if found else 0


def run_tests(package, timeout):
    status, output = run(["node", "--test"], package, timeout)
    if status is None:
        return TIMED_OUT, output
    if status == 0 and summary_count(output, "tests") > 0:
        return PASSED, output
    # A non-zero exit alone may mean that the runner itself broke.
    if status != 0 and summary_count(output, "fail") > 0:
        return FAILED, output
    return UNCLEAR, output


def stop(message, output=""):
    if output:
        print(output, file=sys.stderr)
    print("mutate.py: " + message, file=sys.stderr)
    sys.exit(2)


def on_signal(signum, _frame):
    # Raise, so that the `finally` blocks kill the tests and restore the file.
    sys.exit(128 + signum)


def main():
    if len(sys.argv) != 2:
        stop("usage: python3 mutate.py PATH_TO_COPY")
    package = Path(sys.argv[1]).resolve()
    target = package / "split.js"
    if not target.is_file():
        stop("no such file: {}".format(target))
    if shutil.which("node") is None:
        stop("node is not on PATH")
    signal.signal(signal.SIGTERM, on_signal)
    signal.signal(signal.SIGHUP, on_signal)

    original = target.read_bytes()
    source = original.decode("utf-8")
    for name, old, _new in MUTATIONS:
        if source.count(old) != 1:
            stop("{!r}: expected its text once in split.js, found {} times: {}"
                 .format(name, source.count(old), old))

    started = time.monotonic()
    verdict, output = run_tests(package, 120)
    if verdict != PASSED:
        stop("the tests must pass on the unchanged split.js; verdict: "
             + verdict, output)
    timeout = max(30.0, 10 * (time.monotonic() - started))

    survivors = []
    no_verdict = []
    try:
        # If the tests pass on this, they load some other copy of split.js, and
        # every mutation below would look like a survivor.
        target.write_bytes(b"throw new Error('mutate.py: broken on purpose');\n")
        verdict, output = run_tests(package, timeout)
        if verdict != FAILED:
            stop("the tests do not fail when {} throws on load; verdict: {}"
                 .format(target, verdict), output)

        for name, old, new in MUTATIONS:
            target.write_bytes(source.replace(old, new).encode("utf-8"))
            try:
                # A mutant that does not load fails every test and proves nothing.
                status, output = run(
                    ["node", "-e", "require('./split.js')"], package, timeout)
                if status != 0:
                    verdict = "does not load"
                else:
                    verdict, output = run_tests(package, timeout)
            finally:
                target.write_bytes(original)
            print("{:<14} {}".format(
                "SURVIVED" if verdict == PASSED else verdict, name), flush=True)
            if verdict == PASSED:
                survivors.append((name, old, new))
            elif verdict != FAILED:
                no_verdict.append((name, verdict, output))
    finally:
        target.write_bytes(original)

    print("\n{} mutations: {} noticed, {} survived, {} without a verdict".format(
        len(MUTATIONS), len(MUTATIONS) - len(survivors) - len(no_verdict),
        len(survivors), len(no_verdict)))
    if survivors:
        print("\nNo test noticed:")
        for name, old, new in survivors:
            print("  {}\n    - {}\n    + {}".format(name, old, new or "(removed)"))
    if no_verdict:
        print("\nNo verdict (neither noticed nor survived):")
        for name, verdict, output in no_verdict:
            print("  {}: {}".format(name, verdict))
            for line in output.splitlines()[-20:]:
                print("    | " + line)
        sys.exit(2)
    sys.exit(1 if survivors else 0)


if __name__ == "__main__":
    main()
```

I have not run this script. It first checks that the tests pass on the unchanged `split.js` and fail when that file throws on load, and it lists a mutant that doesn't load, times out or breaks the runner as having no verdict, not as noticed. All eleven mutations change the result for some input, so a survivor points to a missing or weak test, unless you consider that input's behavior unspecified.
