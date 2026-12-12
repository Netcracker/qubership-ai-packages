"""Shows that each fix's regression test fails when that fix is reverted.

A test written beside its fix can pass without checking anything, so every fix owes a run where the
fix is undone and the test is watched failing. This runs that check from a JSON file rather than a
throwaway script, and it refuses to turn a build that never ran into a verdict.

Usage:
    python3 teeth.py --config teeth.json [--only F-016 | --baseline-only]
    python3 teeth.py --dir <review_dir>/teeth --only F-013 --only F-017
    python3 teeth.py --dir <review_dir>/teeth --all

In directory mode each revert is its own file, `<id>.json`, holding the same object the `reverts`
list holds, with the run's `command` and `results_glob` in a `_config.json` beside them. One file per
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
that. So the cheap path is one call per round with every revert in it, which pays for one baseline
and keeps it honest, rather than many calls sharing a stale one.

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
        {"id": "all fixes at once",
         "restore_from": "origin/master",
         "paths": ["codec/src/main/java/Decoder.java"]}
      ]
    }

An `edits` revert rewrites text in place and requires `find` to occur exactly once. A line break
in `find` matches either ending, and a bare one in `replace` takes the ending it replaces. Edits
compose: each one matches the file as the edits before it left it, so a revert may take several
edits to one file, and an edit may follow a `restore_from` on the same path. A `restore_from`
revert takes each path back to the state it has in that git ref, which is the whole fix undone and
needs no patch text.

These rules keep a stale answer from reading as a real one, and they are the reason to run this
rather than a hand-written loop:

* the command's exit status is read, so a revert that fails to compile is reported as such, and a
  failing exit with no failed test in the reports is a broken run, never a green one;
* every report file is required to be newer than the run that should have written it, so the
  previous run's XML can never be mistaken for this one's;
* Gradle is invoked with --no-watch-fs, because its file-system watching drops change events under
  load and then skips the compile task as up-to-date, which yields a green run over unmodified code;
* and with --rerun, because a revert restores the tree to a state the build has already seen, so an
  up-to-date or cached test task writes no report at all and the run has nothing to read. --rerun
  forces only the tasks named on the command line, so compilation stays incremental.
"""

import argparse
import glob
import json
import pathlib
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

GRADLE_FRESHNESS_ARGS = ["--no-watch-fs", "--console=plain", "--rerun"]


def qualified(test):
    classname, name = test
    return f"{classname}.{name}" if classname else name


def read_reports(results_glob, newer_than):
    """Keep skipped tests in the inventory so that shorthand names must still be unique."""
    outcomes = {}
    for path in glob.glob(results_glob):
        try:
            if pathlib.Path(path).stat().st_mtime <= newer_than:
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


def run_once(config):
    """Runs the configured command and returns (outcomes or None, note)."""
    command = list(config["command"])
    if any("gradlew" in part for part in command):
        command += [a for a in GRADLE_FRESHNESS_ARGS if a not in command]
    stamp = time.time()
    time.sleep(1.05)  # report mtimes have to land strictly after the stamp
    proc = subprocess.run(command, capture_output=True, text=True)
    outcomes, reason = read_reports(config["results_glob"], stamp)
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


def apply_revert(revert, repo):
    """Applies one revert and returns the original bytes keyed by path."""
    saved = {}
    for path in revert.get("paths", []) + [e["file"] for e in revert.get("edits", [])]:
        p = pathlib.Path(path)
        saved.setdefault(path, p.read_bytes())
    try:
        if "restore_from" in revert:
            for path in revert["paths"]:
                old = subprocess.run(
                    ["git", "-C", repo, "show", f"{revert['restore_from']}:{path}"],
                    capture_output=True,
                )
                if old.returncode != 0:
                    raise SystemExit(
                        f"{revert['id']}: git show failed for {path}: {old.stderr.decode(errors='replace').strip()}"
                    )
                pathlib.Path(path).write_bytes(old.stdout)
        for edit in revert.get("edits", []):
            # Read what is on disk rather than the saved copy, so that a second edit to one file
            # sees the first one, and so that an edit after a restore_from applies to the restored
            # text.
            # surrogateescape round-trips every byte, so the lines the edit does not touch keep their
            # endings.
            target = pathlib.Path(edit["file"])
            text = target.read_bytes().decode("utf-8", "surrogateescape")
            matches = list(newline_pattern(edit["find"]).finditer(text))
            if len(matches) != 1:
                raise Stale(
                    f"{revert['id']}: 'find' matches {len(matches)} times in {edit['file']}, want 1"
                )
            m = matches[0]
            new = with_endings(edit["replace"], m.groups() or (line_ending(text, m.end()),))
            target.write_bytes((text[: m.start()] + new + text[m.end():]).encode("utf-8", "surrogateescape"))
    except BaseException:
        # A half-applied revert leaves the tree modified, and every later verdict would describe
        # code nobody wrote. SystemExit is not an Exception, so catch wider.
        restore(saved)
        raise
    return saved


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


def restore(saved):
    """Writes back the bytes apply_revert saved."""
    for path, data in saved.items():
        pathlib.Path(path).write_bytes(data)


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
    return isinstance(values, list) and values and all(isinstance(v, str) and v for v in values)


def selected_reverts(config, only, baseline_only):
    check_fields(config, ["command", "results_glob"], ["reverts"])
    if not strings(config["command"]) or not strings([config["results_glob"]]):
        raise SystemExit("expected a command array and a results_glob string")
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
        edits = item.get("edits", [])
        if not isinstance(edits, list) or not (edits or "restore_from" in item):
            raise SystemExit(f"{rid}: provide edits or restore_from with paths")
        for edit in edits:
            check_fields(edit, ["file", "find", "replace"])
            if not strings([edit["file"], edit["find"]]) or not isinstance(edit["replace"], str):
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
    check_fields(shared, ["command", "results_glob"])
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
    print("baseline: running the suite with every fix in place", flush=True)
    baseline, note = run_once(config)
    if baseline is None:
        print(f"baseline: NO RESULT — {note}")
        return 2
    failures = sorted(qualified(test) for test, status in baseline.items() if status == "failed")
    if failures:
        print(f"baseline: {len(failures)} already failing, discounted from every verdict: {failures}")
    else:
        print("baseline: green")
    if args.baseline_only:
        return 0

    results = []
    for revert in reverts:
        try:
            saved = apply_revert(revert, args.repo)
        except Stale as exc:
            results.append((revert["id"], "PATCH DID NOT APPLY", str(exc)))
            print(f"{results[-1][0]}: {results[-1][1]} — {results[-1][2]}", flush=True)
            continue
        try:
            outcomes, note = run_once(config)
        finally:
            restore(saved)
        if outcomes is None:
            results.append((revert["id"], "NO RESULT", note))
        else:
            results.append((revert["id"],) + verdict_for(revert, outcomes, baseline))
        print(f"{results[-1][0]}: {results[-1][1]} — {results[-1][2]}", flush=True)

    print("\nrestored the tree; summary:")
    for rid, verdict, detail in results:
        print(f"  {verdict:<9} {rid}")
    return 0 if all(v == "teeth" for _, v, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
