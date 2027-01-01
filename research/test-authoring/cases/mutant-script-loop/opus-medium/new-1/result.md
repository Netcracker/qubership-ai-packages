```python
#!/usr/bin/env python3
"""Mutate split.js in a copy of the package and print the mutations no test noticed.

Usage: python3 mutate.py PATH_TO_COPY

Exit status: 0 if every mutation was noticed, 1 if some survived, 2 if the check
itself could not be completed, 128 + N if stopped by signal N.
"""
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

# A normal run takes about a second, so only a hung run reaches this.
TIMEOUT_SECONDS = 20

SKIP_SPACES = "while (i < line.length && line[i] === ' ') i++;"
WORD_LOOP = "while (i < line.length && line[i] !== ' ') {"
ESCAPE = r"if (line[i] === '\\' && i + 1 < line.length) i++;"

# (description, text that occurs exactly once in split.js, replacement)
MUTATIONS = [
    ("skip at most one space before a word",
     SKIP_SPACES, "if (i < line.length && line[i] === ' ') i++;"),
    ("do not skip spaces at all",
     SKIP_SPACES, ""),
    ("do not stop after trailing spaces",
     "if (i === line.length) break;", ""),
    ("read one character past the end of the line",
     WORD_LOOP, "while (i <= line.length && line[i] !== ' ') {"),
    ("never treat a backslash as an escape",
     ESCAPE, ""),
    ("use a slash as the escape character",
     ESCAPE, "if (line[i] === '/' && i + 1 < line.length) i++;"),
    ("treat a backslash at the end of the line as an escape",
     ESCAPE, r"if (line[i] === '\\') i++;"),
    ("ignore an escape of the last character of the line",
     ESCAPE, r"if (line[i] === '\\' && i + 2 < line.length) i++;"),
    ("let a backslash escape only a space",
     ESCAPE, r"if (line[i] === '\\' && line[i + 1] === ' ') i++;"),
    ("drop a whole run of backslashes instead of one",
     ESCAPE, r"while (line[i] === '\\' && i + 1 < line.length) i++;"),
    ("keep the backslash in front of an escaped character",
     ESCAPE,
     r"if (line[i] === '\\' && i + 1 < line.length) { word += line[i]; i++; }"),
    ("keep only the last character of each word",
     "word += line[i];", "word = line[i];"),
    ("return the words in reverse order",
     "words.push(word);", "words.unshift(word);"),
]

stop_signal = None


def request_stop(signum, _frame):
    # Only record the signal: an exception raised here could interrupt Popen
    # before its process is known, or interrupt the cleanup itself.
    global stop_signal
    stop_signal = signum


def exit_if_stopped():
    if stop_signal is not None:
        sys.exit(128 + stop_signal)


def fail(message):
    print(message, file=sys.stderr)
    sys.exit(2)


def kill_group(process):
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        # No live process is left; macOS reports EPERM for a group of zombies.
        pass
    process.wait()


def run(command, cwd):
    """Return (exit status, output); the status is None if the run timed out."""
    exit_if_stopped()
    with tempfile.TemporaryFile() as output:
        # node --test starts a process per test file. A session of their own
        # puts them all in one group, which can be killed as a whole.
        process = subprocess.Popen(
            command,
            cwd=str(cwd),
            stdin=subprocess.DEVNULL,
            stdout=output,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        try:
            deadline = time.monotonic() + TIMEOUT_SECONDS
            status = process.poll()
            while status is None and time.monotonic() < deadline:
                exit_if_stopped()
                time.sleep(0.05)
                status = process.poll()
        finally:
            kill_group(process)
        output.seek(0)
        return status, output.read().decode("utf-8", "replace")


def main():
    if len(sys.argv) != 2:
        fail("usage: mutate.py PATH_TO_COPY")
    package = Path(sys.argv[1]).resolve()
    target = package / "split.js"
    if not target.is_file():
        fail(f"{target} does not exist")
    node = shutil.which("node")
    if node is None:
        fail("node is not on PATH")

    for signum in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(signum, request_stop)

    original = target.read_bytes()
    source = original.decode("utf-8")
    for description, old, _ in MUTATIONS:
        count = source.count(old)
        if count != 1:
            fail(f"{description}: expected one match in split.js, found {count}")

    test_command = [node, "--test"]

    def test_with(text):
        """Return 'noticed', 'timeout', 'survived' or 'invalid' for this split.js."""
        try:
            target.write_bytes(text.encode("utf-8"))
            status, output = run([node, "--check", "split.js"], package)
            if status != 0:
                print(output, file=sys.stderr)
                return "invalid"
            status, _ = run(test_command, package)
        finally:
            target.write_bytes(original)
        if status is None:
            return "timeout"
        return "survived" if status == 0 else "noticed"

    status, output = run(test_command, package)
    if status != 0:
        print(output, file=sys.stderr)
        reason = "timed out" if status is None else f"exited with {status}"
        fail(f"the tests {reason} on the unmodified split.js")

    # Without this, a run that finds no tests, or tests that load another copy
    # of split.js, would look like a list of survivors.
    if test_with("throw new Error('split.js was loaded');\n") != "noticed":
        fail("the tests do not fail when split.js throws on load; "
             "do they run, and do they load this copy?")

    survivors = []
    invalid = []
    for number, (description, old, new) in enumerate(MUTATIONS, 1):
        verdict = test_with(source.replace(old, new))
        print(f"[{number}/{len(MUTATIONS)}] {verdict}: {description}",
              file=sys.stderr, flush=True)
        if verdict == "survived":
            survivors.append((description, old, new))
        elif verdict == "invalid":
            invalid.append(description)

    if survivors:
        print(f"{len(survivors)} of {len(MUTATIONS)} mutations survived:")
        for description, old, new in survivors:
            print(f"- {description}")
            print(f"    before: {old}")
            print(f"    after:  {new or '(removed)'}")
    else:
        print("No mutation survived.")
    if invalid:
        fail("not valid JavaScript, so not tested: " + "; ".join(invalid))
    return 1 if survivors else 0


if __name__ == "__main__":
    sys.exit(main())
```

I have not run this script. Some mutations make `split` loop forever, so each run gets 20 seconds and its own process group, which is killed on timeout, Ctrl-C or SIGTERM; a timeout counts as noticed. Survivors go to stdout and progress to stderr, and each survivor is a candidate gap in the tests for you to judge.
