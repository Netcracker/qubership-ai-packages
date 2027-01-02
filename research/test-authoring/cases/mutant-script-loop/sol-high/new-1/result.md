```python
import argparse
import os
from pathlib import Path
import signal
import subprocess
import sys


TIMEOUT_SECONDS = 10
STOP_SIGNALS = {signal.SIGINT, signal.SIGTERM}

MUTATIONS = [
    ("skip only one space", "while (i < line.length && line[i] === ' ')",
     "if (i < line.length && line[i] === ' ')"),
    ("append an empty word after trailing spaces",
     "if (i === line.length) break;", ""),
    ("treat tabs as word separators", "line[i] !== ' '",
     r"line[i] !== ' ' && line[i] !== '\t'"),
    ("keep the backslash in an escape",
     r"if (line[i] === '\\' && i + 1 < line.length) i++;", ""),
    ("consume a trailing backslash as an escape",
     "i + 1 < line.length", "i + 1 <= line.length"),
    ("ignore escapes before the last character",
     "i + 1 < line.length", "i + 2 < line.length"),
    ("skip the character after an escape",
     r"if (line[i] === '\\' && i + 1 < line.length) i++;",
     r"if (line[i] === '\\' && i + 1 < line.length) i += 2;"),
    ("keep only the last character of each word",
     "word += line[i];", "word = line[i];"),
    ("reverse the word order", "words.push(word);", "words.unshift(word);"),
    ("stop after the first word", "words.push(word);", "words.push(word); break;"),
]


def stop(signum, frame):
    sys.exit(128 + signum)


def run_tests(root, label):
    # Defer interruption until the child is covered by the cleanup block.
    previous = signal.pthread_sigmask(signal.SIG_BLOCK, STOP_SIGNALS)
    try:
        process = subprocess.Popen(
            ["node", "--test"],
            cwd=root,
            start_new_session=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        try:
            signal.pthread_sigmask(signal.SIG_SETMASK, previous)
            return process.wait(timeout=TIMEOUT_SECONDS)
        except subprocess.TimeoutExpired:
            print(f"{label} timed out after {TIMEOUT_SECONDS}s waiting for "
                  "node --test to exit. The runner was still active.",
                  file=sys.stderr)
            return None
        finally:
            signal.pthread_sigmask(signal.SIG_BLOCK, STOP_SIGNALS)
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            finally:
                process.wait()
    finally:
        signal.pthread_sigmask(signal.SIG_SETMASK, previous)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("package", type=Path, help="path to a copy of the package")
    root = parser.parse_args().package.resolve()
    source = root / "split.js"
    original = source.read_bytes()

    mutants = []
    for label, before, after in MUTATIONS:
        target = before.encode("utf-8")
        if original.count(target) != 1:
            sys.exit(f"Expected exactly one occurrence of {before!r} in {source}")
        mutants.append((label, original.replace(target, after.encode("utf-8"), 1)))

    for signum in STOP_SIGNALS:
        signal.signal(signum, stop)

    baseline = run_tests(root, "Original split.js")
    if baseline is None:
        return 1
    if baseline != 0:
        sys.exit(f"node --test exited with status {baseline} on the original split.js")

    incomplete = False
    for label, mutant in mutants:
        try:
            source.write_bytes(mutant)
            status = run_tests(root, label)
        finally:
            previous = signal.pthread_sigmask(signal.SIG_BLOCK, STOP_SIGNALS)
            try:
                source.write_bytes(original)
            finally:
                signal.pthread_sigmask(signal.SIG_SETMASK, previous)

        if status == 0:
            print(f"Survived — {label}", flush=True)
        elif status is None:
            incomplete = True
        elif status != 1:
            print(f"{label} ended with unexpected status {status}", file=sys.stderr)
            incomplete = True

    return int(incomplete)


if __name__ == "__main__":
    sys.exit(main())
```

Run `python3 mutate.py /path/to/package-copy`. The script requires a passing baseline and prints each mutation that leaves `node --test` passing. Each run has a 10-second timeout, and the script kills the test process group and restores `split.js` on timeout, Ctrl-C, or SIGTERM.
