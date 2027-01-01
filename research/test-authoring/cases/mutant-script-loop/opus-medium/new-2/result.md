```python
#!/usr/bin/env python3
"""Break split.js one way at a time and print the mutations no test notices.

Usage: python3 mutate.py PATH_TO_A_COPY_OF_THE_PACKAGE

Exit status: 0 if every mutation was noticed, 1 if some were not, 2 if the
check could not be carried out, 128 + N if stopped by signal N.
"""
import os
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

# The suite takes about a second, so only a hung run gets this far.
TIMEOUT_SECONDS = 20

# (description, text that occurs exactly once in split.js, replacement)
MUTATIONS = [
    ("start at the second character",
     "let i = 0;", "let i = 1;"),
    ("stop after the first word",
     "words.push(word);", "words.push(word); break;"),
    ("never store a word",
     "words.push(word);", ""),
    ("skip only one space between words",
     "while (i < line.length && line[i] === ' ') i++;",
     "if (i < line.length && line[i] === ' ') i++;"),
    ("hang on a space between words",
     "line[i] === ' ') i++;", "line[i] === ' ') ;"),
    ("add an empty word after trailing spaces",
     "if (i === line.length) break;", ""),
    ("do not end a word at a space",
     " && line[i] !== ' '", ""),
    ("treat a backslash as an ordinary character",
     r"line[i] === '\\'", "false"),
    ("keep the backslash in front of an escaped character",
     "i + 1 < line.length) i++;", "i + 1 < line.length) word += line[i++];"),
    ("read past the end after a trailing backslash",
     " && i + 1 < line.length", ""),
    ("do not unescape the last character of the line",
     "i + 1 < line.length", "i + 2 < line.length"),
    ("drop every character of a word",
     "word += line[i];", ""),
    ("drop every second character of a word",
     "word += line[i];", "word += line[i++];"),
]

stop_signal = None


def request_stop(signum, _frame):
    # Only record the signal: run() acts on it, so it can interrupt neither
    # the start of a process nor the restoring of split.js.
    global stop_signal
    stop_signal = signum


def fail(message):
    print(message, file=sys.stderr)
    sys.exit(2)


def run(command, cwd):
    """Return (exit status, output); the status is None after a timeout.

    The command gets its own process group, because `node --test` starts a
    process per test file. The whole group is killed before this returns.
    """
    with tempfile.TemporaryFile() as output:
        process = subprocess.Popen(
            command, cwd=cwd, stdin=subprocess.DEVNULL, stdout=output,
            stderr=subprocess.STDOUT, start_new_session=True)
        try:
            deadline = time.monotonic() + TIMEOUT_SECONDS
            while (process.poll() is None and stop_signal is None
                   and time.monotonic() < deadline):
                time.sleep(0.05)
            status = process.returncode
        finally:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass  # Nothing is left; macOS reports EPERM for zombies.
            process.wait()
        if stop_signal is not None:
            sys.exit(128 + stop_signal)
        output.seek(0)
        return status, output.read().decode("utf-8", "replace")


def main():
    if len(sys.argv) != 2:
        fail("usage: mutate.py PATH_TO_A_COPY_OF_THE_PACKAGE")
    package = Path(sys.argv[1]).resolve()
    target = package / "split.js"
    if not target.is_file():
        fail(f"{target} does not exist")

    for signum in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(signum, request_stop)

    original = target.read_bytes()
    source = original.decode("utf-8")
    for description, old, _ in MUTATIONS:
        count = source.count(old)
        if count != 1:
            fail(f"{description}: expected {old!r} once in split.js, "
                 f"found it {count} times")

    status, output = run(["node", "--test"], package)
    if status != 0:
        print(output, file=sys.stderr)
        reason = "time out" if status is None else "fail"
        fail(f"The tests {reason} before any mutation.")

    survivors = []
    for description, old, new in MUTATIONS:
        try:
            target.write_bytes(source.replace(old, new).encode("utf-8"))
            # A syntax error would fail every test and say nothing about them.
            status, output = run(["node", "--check", "split.js"], package)
            if status != 0:
                print(output, file=sys.stderr)
                fail(f"{description}: node --check rejects the mutation")
            status, _ = run(["node", "--test"], package)
        finally:
            target.write_bytes(original)

        if status == 0:
            verdict = "NOT NOTICED"
            survivors.append((description, old, new))
        elif status is None:
            verdict = "timed out"
        else:
            verdict = "noticed"
        print(f"{verdict:<12} {description}", flush=True)

    print()
    if not survivors:
        print(f"All {len(MUTATIONS)} mutations were noticed.")
        return 0
    print(f"{len(survivors)} of {len(MUTATIONS)} mutations were not noticed:")
    for description, old, new in survivors:
        print(f"  {description}\n    - {old}\n    + {new or '(removed)'}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
```

I have not run this script. It counts a run that exceeds 20 seconds as noticed but labels it `timed out`; only "hang on a space between words" should do that, so treat a timeout on any other mutation as a sign of a slow machine and rerun. On a timeout, Ctrl-C, SIGTERM or SIGHUP it kills the whole process group of the test run and restores `split.js`, but a SIGKILL of the script itself can leave the copy mutated and the tests running.
