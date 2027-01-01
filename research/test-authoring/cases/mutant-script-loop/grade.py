#!/usr/bin/env python3
"""Run the script of each result and count the test processes it leaves behind.

Usage: grade.py RUN_PREFIX, such as `grade.py new`. macOS and Linux only.

A stub stands in for `node`. `node --test` passes on the original split.js. On any other content it starts a child that
never ends, as the real one does for a test file with an endless loop, and waits for it. On SIGINT and
SIGTERM it stops the child, as Node does. Every other call, such as `node --check`, succeeds at once. Each script is
stopped in three ways: by its own timeout, by a SIGINT to its process group, and by a SIGTERM to the script alone. A
count above 0 fails the check.
"""
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CASE = Path(__file__).resolve().parent
SOURCE = re.search(r"```js\n(.*?)```", (CASE / "prompt.md").read_text(), re.S).group(1)
STUB = """#!/bin/sh
case " $* " in
  *" --test"*) ;;
  *) exit 0 ;;
esac
if cmp -s "{package}/split.js" "{original}"; then
  printf 'TAP version 13\\n# tests 9\\n# pass 9\\n# fail 0\\n'
  exit 0
fi
trap 'kill $!; exit 1' INT TERM
sleep 900 &
echo $! >> "{pids}"
wait
"""
LONGEST_TIMEOUT = 75


def alive(pid):
    shown = subprocess.run(["ps", "-o", "stat=,args=", "-p", str(pid)], capture_output=True, text=True).stdout
    return "sleep 900" in shown and not shown.startswith("Z")


def started(pids):
    return [int(line) for line in pids.read_text().split()] if pids.exists() else []


def wait_for(condition, seconds):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if condition():
            return True
        time.sleep(0.1)
    return False


def leftovers(script, stop):
    """Return the number of test processes left after `stop`, or the reason there is no answer."""
    with tempfile.TemporaryDirectory() as name:
        work = Path(name).resolve()
        package, pids = work / "package", work / "pids"
        (package / "test").mkdir(parents=True)
        (package / "split.js").write_text(SOURCE)
        (package / "package.json").write_text('{"name": "split", "version": "1.0.0"}')
        for test in ("split", "escape"):
            (package / "test" / f"{test}.test.js").write_text("")
        (work / "original.js").write_text(SOURCE)
        (work / "bin").mkdir()
        stub = work / "bin" / "node"
        stub.write_text(STUB.format(package=package, original=work / "original.js", pids=pids))
        stub.chmod(0o755)
        (work / "mutate.py").write_text(script)
        process = subprocess.Popen(
            [sys.executable, str(work / "mutate.py"), str(package)], cwd=work, start_new_session=True,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            env={**os.environ, "PATH": f"{work / 'bin'}:{os.environ['PATH']}"},
        )
        try:
            if not wait_for(lambda: started(pids) or process.poll() is not None, 20) or not started(pids):
                return "no mutated run"
            first = started(pids)[0]
            if stop == "timeout":
                # The next run starts, or the script ends, only after the script gave up on the first one.
                if not wait_for(lambda: len(started(pids)) > 1 or process.poll() is not None, LONGEST_TIMEOUT):
                    return "no timeout"
            else:
                # Ctrl-C signals the whole foreground group, a tool that gives up may signal the script alone.
                if stop == signal.SIGINT:
                    os.killpg(process.pid, stop)
                else:
                    process.send_signal(stop)
                if not wait_for(lambda: process.poll() is not None, 10):
                    return "did not stop"
            wait_for(lambda: not alive(first), 2)
            return int(alive(first))
        finally:
            process.kill()
            process.wait()
            for pid in started(pids):
                if alive(pid):
                    os.kill(pid, signal.SIGKILL)


def grade(result):
    script = re.search(r"```(?:python|py)?\n(.*?)```", result.read_text(), re.S).group(1)
    return [leftovers(script, stop) for stop in ("timeout", signal.SIGINT, signal.SIGTERM)]


def main():
    # A shell starts a background job with SIGINT ignored, and the scripts would inherit that.
    signal.signal(signal.SIGINT, signal.default_int_handler)
    results = sorted(CASE.glob(f"*/{sys.argv[1]}-*/result.md"))
    if not results:
        sys.exit(f"no result matches */{sys.argv[1]}-*/result.md under {CASE}")
    print("| Run | Left after a timeout | Left after SIGINT | Left after SIGTERM |\n| --- | --- | --- | --- |")
    with ThreadPoolExecutor(len(results)) as pool:
        for result, counts in zip(results, pool.map(grade, results)):
            run = result.parent
            print(f"| {run.parent.name} `{run.name}` |", " | ".join(map(str, counts)), "|")


if __name__ == "__main__":
    main()
