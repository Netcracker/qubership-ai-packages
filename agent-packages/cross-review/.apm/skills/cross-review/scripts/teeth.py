"""Shows that each fix's regression test fails when that fix is reverted.

A test written beside its fix can pass without checking anything, so every fix owes a run where the
fix is undone and the test is watched failing. This runs that check from a JSON file rather than a
throwaway script, and it refuses to turn a build that never ran into a verdict.

Usage:
    python3 teeth.py --config teeth.json [--only F-016 | --baseline-only]
    python3 teeth.py --dir <review_dir>/teeth --only F-013 --only F-017
    python3 teeth.py --dir <review_dir>/teeth --all

Use --repo to select the candidate directory (default: current directory). The baseline and each
revert run in separate temporary copies of its working files. A Git checkout contributes tracked
and nonignored untracked files, without Git metadata. Use relative paths for edits, restored files,
reports and project scripts. The suite must work in a copy and keep project writes there. The
optional timeout sets a deadline in seconds per command (default 1800).

In directory mode each revert is its own file, `<id>.json`, holding the same object the `reverts`
list holds, with the `command` and `results_glob` that verify it in a `_config.json` beside them. A
directory holds the reverts of one command for the whole run: a revert whose test another command
runs goes into a directory of its own, from the round it is cut until the last `--all`. One file per
revert is what makes a revert outlive the round that wrote it: a later round rewrites the code an
earlier fix landed, and `--all` then re-runs every tooth the run has accumulated to show which
earlier fixes still have one. A revert whose `find` text no longer occurs reports
`PATCH DID NOT APPLY` rather than passing quietly, which is the signal that the fix under it was
rewritten and its tooth needs re-cutting.

**The baseline runs once per call and is never carried between calls.** Every verdict below is a
comparison with it, so it has to describe the suite as it behaves right now. What a cache key could
cover — the commit, the diff, the untracked files — is only the part of the input that lives in the
repository. A suite that talks to a database, a container, a clock, or anything else outside the
checkout can change its answer with the tree byte-identical, and no key computed from git can see
that. So the cheap path is one call per round and directory with all its reverts, which pays for one
baseline and keeps it honest, rather than many calls sharing a stale one.

A failure counts only if the same test passed in the baseline. Use classname.name in expect, or
a short name unique across both runs. Omit expect to accept any new failure. Each report must
identify each test by its class and name or, where no class is present, a unique name.

The config names one command, one glob for the reports it writes, and the reverts to try:

    {
      "command": ["./gradlew", "--quiet", ":codec:test"],
      "results_glob": "codec/build/test-results/test/TEST-*.xml",
      "reverts": [
        {"id": "F-016",
         "expect": ["DecoderTest.acceptsUtf8"],
         "edits": [{"file": "codec/src/main/java/Decoder.java",
                    "find": "UTF_8",
                    "replace": "US_ASCII"}]},
        {"id": "F-021",
         "restore_from": "0d4c2f1",
         "paths": ["codec/src/main/java/Charsets.java"]}
      ]
    }

An `edits` revert rewrites text in place and requires `find` to occur exactly once. A line break
in `find` matches either ending, and a bare one in `replace` takes the ending it replaces. Edits
compose: each one matches the file as the edits before it left it, so a revert may take several
edits to one file, and an edit may follow a `restore_from` on the same path. A `restore_from`
revert takes each path back to the state it has in that git ref, and a file added since disappears
while a deleted one comes back. That is the fix undone, and nothing else, only where the paths
differ between the ref and the tree by that fix alone, as with the snapshot of the round that raised it,
and only while the ref still resolves; the original change or a later fix in the same file is
undone too. Otherwise write `edits`.

These rules keep a stale answer from reading as a real one, and they are the reason to run this
rather than a hand-written loop:

* the command's exit status is read, so a revert that fails to compile is reported as such, and a
  failing exit with no failed test in the reports is a broken run, never a green one;
* every report file is required to be newer than the run that should have written it, so the
  previous run's XML can never be mistaken for this one's;
* a command that starts with gradle or gradlew gets --no-watch-fs, because Gradle's file-system
  watching drops change events under load and then skips the compile task as up-to-date, which
  yields a green run over unmodified code;
* and with --rerun, because a revert restores the tree to a state the build has already seen, so an
  up-to-date or cached test task writes no report at all and the run has nothing to read. Gradle
  applies --rerun to the task named just before it, the last one, so a command names one test task,
  last, and a second test task gets a directory of its own; compilation stays incremental.
"""

import argparse
import json
import math
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET

GRADLE_FRESHNESS_ARGS = ["--no-watch-fs", "--console=plain", "--rerun"]


def qualified(test):
    classname, name = test
    return f"{classname}.{name}" if classname else name


def read_reports(work, results_glob, newer_than):
    """Keep skipped tests in the inventory so that shorthand names must still be unique."""
    outcomes = {}
    for path in work.glob(results_glob):
        try:
            if path.stat().st_mtime <= newer_than:
                continue
            root = ET.parse(path).getroot()
        except (OSError, ET.ParseError, LookupError, ValueError) as exc:
            return None, f"cannot read {path}: {exc}"
        if root.tag not in ("testsuite", "testsuites"):
            return None, f"invalid test report: {path}"
        for case in root.iter("testcase"):
            test = case.get("classname", ""), case.get("name")
            if not test[1] or test in outcomes:
                return None, f"missing or duplicate test identity in {path}: {test}"
            if case.find("skipped") is not None:
                outcomes[test] = "skipped"
            elif case.find("failure") is not None or case.find("error") is not None:
                outcomes[test] = "failed"
            else:
                outcomes[test] = "passed"
    if not outcomes:
        return None, "no report written with test cases"
    if all(result == "skipped" for result in outcomes.values()):
        return None, "all tests skipped"
    return outcomes, ""


def with_gradle_freshness(command):
    """Return the command with GRADLE_FRESHNESS_ARGS added where it starts with a Gradle launcher, the wrapper
    script or the installed executable."""
    command = list(command)
    if command and re.fullmatch(r"gradlew?(\.bat)?", os.path.basename(command[0])):
        command += [a for a in GRADLE_FRESHNESS_ARGS if a not in command]
    return command


def run_once(config, work):
    """Run the suite in its own copy and read only that attempt's reports."""
    command = with_gradle_freshness(config["command"])
    timeout = config.get("timeout", 1800)
    stamp = time.time()
    time.sleep(1.05)  # report mtimes have to land strictly after the stamp
    try:
        proc = subprocess.run(command, cwd=work, capture_output=True, text=True, errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, f"command timed out after {timeout} seconds"
    except OSError as exc:
        return None, str(exc)
    outcomes, reason = read_reports(work, config["results_glob"], stamp)
    # A failing exit is explained only by a failed test; without one, the build or the runner broke
    # and the reports it left say nothing about the code.
    if outcomes is None or (proc.returncode != 0 and "failed" not in outcomes.values()):
        note = "\n".join(
            line
            for line in (proc.stdout + proc.stderr).splitlines()
            if re.search(r"error:|FAILURE:|Execution failed|Compilation failed", line)
        )
        written = reason or "no failed test in the reports"
        return None, f"exit {proc.returncode}, {written}\n{note[:800]}"
    return outcomes, ""


class Stale(Exception):
    """A revert whose text no longer matches the code, usually because a later fix rewrote it."""


def git(repo, *args):
    proc = subprocess.run(["git", "-C", repo, *args], capture_output=True)
    if proc.returncode:
        raise SystemExit(proc.stderr.decode(errors="replace").strip())
    return proc.stdout


def copy_candidate(repo, candidate):
    """Freeze the working files once so that builds cannot change later attempts' inputs."""
    if not repo.is_dir() or repo in candidate.parents:
        raise SystemExit("choose an existing --repo and a temporary directory outside it")
    if not (repo / ".git").exists():
        shutil.copytree(repo, candidate, symlinks=True, ignore=shutil.ignore_patterns(".git"))
    else:
        candidate.mkdir()
        paths = git(repo, "ls-files", "--cached", "--others", "--exclude-standard", "-z")
        for name in set(paths.split(b"\0")) - {b""}:
            path = os.fsdecode(name)
            source = repo / path
            target = candidate / path
            if source.parent.resolve() != source.parent:
                continue
            if source.is_symlink() or source.is_file():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target, follow_symlinks=False)
    for directory, folders, files in os.walk(candidate):
        for name in folders + files:
            link = pathlib.Path(directory, name)
            if link.is_symlink() and (os.path.isabs(os.readlink(link)) or candidate not in link.resolve().parents):
                raise SystemExit(f"cannot isolate link outside the candidate: {link.relative_to(candidate)}")


def restore_file(repo, work, ref, path):
    entry = git(repo, "--literal-pathspecs", "ls-tree", "-z", ref, "--", path)
    target = work / path
    if target.is_symlink() or target.is_file():
        target.unlink()
    elif not entry:
        raise Stale(f"{path} is absent from both the candidate and {ref}")
    if not entry:
        return
    mode, kind, oid = entry.partition(b"\t")[0].split()
    if kind != b"blob" or mode not in (b"100644", b"100755"):
        raise Stale(f"{path} is not a regular file at {ref}")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(git(repo, "cat-file", "blob", oid))
    target.chmod(0o755 if mode == b"100755" else 0o644)


def apply_revert(revert, repo, work):
    for path in revert.get("paths", []):
        restore_file(repo, work, revert["restore_from"], path)
    for edit in revert.get("edits", []):
        target = work / edit["file"]
        if not target.is_file():
            raise Stale(f"missing file: {edit['file']}")
        text = target.read_bytes().decode("utf-8", "surrogateescape")
        matches = list(newline_pattern(edit["find"]).finditer(text))
        if len(matches) != 1:
            raise Stale(f"'find' matches {len(matches)} times in {edit['file']}, want 1")
        m = matches[0]
        new = with_endings(edit["replace"], m.groups() or (line_ending(text, m.end()),))
        target.write_bytes((text[: m.start()] + new + text[m.end():]).encode("utf-8", "surrogateescape"))


def newline_pattern(find):
    """Matches `find` with each of its line breaks standing for a break of either ending."""
    return re.compile(r"(\r?\n)".join(re.escape(part) for part in re.split(r"\r?\n", find)))


def with_endings(replace, endings):
    r"""Gives each bare \n of `replace` the ending of the matched break it stands for.

    The k-th break takes the k-th matched ending, and breaks past the last take that one. An
    explicit \r\n in `replace` is kept as written.
    """
    parts = re.split(r"(\r?\n)", replace)
    out, k = [], 0
    for i, part in enumerate(parts):
        if i % 2 == 0:
            out.append(part)
            continue
        out.append(part if part == "\r\n" else endings[min(k, len(endings) - 1)])
        k += 1
    return "".join(out)


def line_ending(text, pos):
    r"""Returns the ending of the line that holds `pos`, else of the line before it, else \n."""
    after = re.compile(r"\r?\n").search(text, pos)
    if after:
        return after.group()
    before = re.findall(r"\r?\n", text[:pos])
    return before[-1] if before else "\n"


def verdict_for(revert, outcomes, baseline):
    """Credit only failures of tests observed passing with the fix in place."""
    regressions = {test for test, status in outcomes.items()
                   if status == "failed" and baseline.get(test) == "passed"}
    if not regressions:
        return "NO TEETH", "nothing failed that passed with the fix in place"
    names = {}
    for test in baseline.keys() | outcomes.keys():
        for name in (test[1], qualified(test)):
            names.setdefault(name, set()).add(test)
    missing, already, ambiguous = [], [], []
    for name in revert.get("expect", []):
        matches = names.get(name, set())
        if len(matches) > 1:
            ambiguous.append(name)
        elif not matches.intersection(regressions):
            missing.append(name)
            if matches and baseline.get(next(iter(matches))) == "failed":
                already.append(name)
    detail = f"newly failing: {', '.join(sorted(map(qualified, regressions)))}"
    if ambiguous:
        detail += f"; ambiguous expectations: {', '.join(ambiguous)}"
    if missing:
        detail += f"; expected but not newly failing: {', '.join(missing)}"
    if already:
        detail += f" ({', '.join(already)} already fails with the fix in place)"
    return ("PARTIAL" if missing or ambiguous else "teeth"), detail


def check_fields(item, required, optional=()):
    if not isinstance(item, dict):
        raise SystemExit("expected a JSON object")
    missing = set(required).difference(item)
    unknown = set(item).difference(required, optional)
    if missing:
        raise SystemExit(f"missing fields: {sorted(missing)}")
    if unknown:
        raise SystemExit(f"unknown fields: {sorted(unknown)}")


def strings(values):
    return isinstance(values, list) and bool(values) and all(isinstance(v, str) and v for v in values)


def check_path(path):
    if not strings([path]) or pathlib.Path(path).is_absolute() or ".." in pathlib.Path(path).parts:
        raise SystemExit(f"expected a repository-relative path: {path}")


def selected_reverts(config, only, baseline_only):
    check_fields(config, ["command", "results_glob"], ["reverts", "timeout"])
    timeout = config.get("timeout", 1800)
    if type(timeout) not in (int, float) or not math.isfinite(timeout) or timeout <= 0:
        raise SystemExit("expected a positive timeout in seconds")
    check_path(config["results_glob"])
    if not strings(config["command"]):
        raise SystemExit("expected a command array")
    items = config.get("reverts", [])
    if not isinstance(items, list):
        raise SystemExit("reverts must be an array")
    ids = set()
    for item in items:
        check_fields(item, ["id"], ["edits", "expect", "restore_from", "paths"])
        if not strings([item["id"]]):
            raise SystemExit("expected a nonempty revert id")
        rid = item["id"]
        if rid in ids:
            raise SystemExit(f"duplicate revert id: {rid}")
        ids.add(rid)
        if "expect" in item and not strings(item["expect"]):
            raise SystemExit(f"{rid}: expect must list one or more test names")
        if "paths" in item or "restore_from" in item:
            if not strings(item.get("paths")) or not strings([item.get("restore_from")]):
                raise SystemExit(f"{rid}: restore_from requires a ref and a list of paths")
            for path in item["paths"]:
                check_path(path)
        edits = item.get("edits", [])
        if not isinstance(edits, list) or not (edits or "restore_from" in item):
            raise SystemExit(f"{rid}: provide edits or restore_from with paths")
        for edit in edits:
            check_fields(edit, ["file", "find", "replace"])
            check_path(edit["file"])
            if not strings([edit["find"]]) or not isinstance(edit["replace"], str):
                raise SystemExit(f"{rid}: expected a file, nonempty find text and a replacement string")

    unknown = set(only).difference(ids)
    if unknown:
        raise SystemExit(f"unknown revert ids: {sorted(unknown)}")
    if not items and not baseline_only:
        raise SystemExit("no reverts selected")
    return [item for item in items if not only or item["id"] in only]


def load_directory(dirpath):
    """Reads one revert per file, with the shared test command from _config.json beside them."""
    d = pathlib.Path(dirpath)
    shared_file = d / "_config.json"
    if not shared_file.exists():
        raise SystemExit(f"{dirpath}: no _config.json naming the command and results_glob")
    shared = json.loads(shared_file.read_text())
    check_fields(shared, ["command", "results_glob"], ["timeout"])
    reverts = []
    for f in sorted(d.glob("*.json")):
        if f.name.startswith("_") or f.name.startswith("."):
            continue
        item = json.loads(f.read_text())
        if not isinstance(item, dict):
            raise SystemExit(f"{f}: expected a revert object")
        item.setdefault("id", f.stem)
        reverts.append(item)
    return dict(shared, reverts=reverts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--config", help="one JSON file with command, results_glob and reverts")
    source.add_argument("--dir", help="directory holding one revert per file, plus _config.json")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--only", action="append", default=[], help="run only these revert ids")
    mode.add_argument("--all", action="store_true", help="run every revert in the directory")
    mode.add_argument("--baseline-only", action="store_true")
    parser.add_argument("--repo", default=".")
    args = parser.parse_args()

    if args.dir and not (args.only or args.all or args.baseline_only):
        raise SystemExit("--dir needs --only <id>, repeatable, or --all")
    config = load_directory(args.dir) if args.dir else json.loads(pathlib.Path(args.config).read_text())

    reverts = selected_reverts(config, args.only, args.baseline_only)
    repo = pathlib.Path(args.repo).resolve()
    with tempfile.TemporaryDirectory(prefix="teeth-") as tmp:
        candidate = pathlib.Path(tmp).resolve() / "candidate"
        copy_candidate(repo, candidate)
        return verify(config, repo, candidate, reverts, args.baseline_only)


def attempt(config, repo, candidate, revert=None):
    with tempfile.TemporaryDirectory(dir=candidate.parent) as tmp:
        work = shutil.copytree(candidate, pathlib.Path(tmp, "work"), symlinks=True)
        if revert is not None:
            apply_revert(revert, repo, work)
        return run_once(config, work)


def verify(config, repo, candidate, reverts, baseline_only):
    print("baseline: running the suite with every fix in place", flush=True)
    baseline, note = attempt(config, repo, candidate)
    if baseline is None:
        print(f"baseline: NO RESULT — {note}")
        return 2
    failures = sorted(qualified(test) for test, status in baseline.items() if status == "failed")
    if failures:
        print(f"baseline: {len(failures)} already failing, discounted from every verdict: {failures}")
    else:
        print("baseline: green")
    if baseline_only:
        return 0

    results = []
    for revert in reverts:
        try:
            outcomes, note = attempt(config, repo, candidate, revert)
        except Stale as exc:
            verdict, detail = "PATCH DID NOT APPLY", str(exc)
        else:
            verdict, detail = ("NO RESULT", note) if outcomes is None else verdict_for(revert, outcomes, baseline)
        results.append((revert["id"], verdict))
        print(f"{revert['id']}: {verdict} — {detail}", flush=True)

    print("\nsummary:")
    for rid, verdict in results:
        print(f"  {verdict:<9} {rid}")
    return 0 if all(v == "teeth" for _, v in results) else 1


if __name__ == "__main__":
    sys.exit(main())
