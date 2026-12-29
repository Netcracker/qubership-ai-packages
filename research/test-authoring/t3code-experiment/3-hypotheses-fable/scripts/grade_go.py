#!/usr/bin/env python3
"""Grade one writer run on the Go task. Usage: grade_go.py RUN_ID  (or: grade_go.py --dir REPO LABEL)

Computed by script: product files changed; leaf tests of the changed package and how many pass; lines added to and
deleted from _test.go files; mutants on the changed lines (make mutation-diff) and in the whole package (mutago
without --git-diff-lines), killed and survived. The session's own mutation artifacts are removed first.
"""
import json, os, re, shutil, subprocess, sys
from pathlib import Path

OUT = Path("/home/t3/research/2026-12-29-skill-hypotheses-fable")
PKG = "./internal/token/namespaces"
os.environ["TMPDIR"] = "/home/t3/tmp/fable-hyp"


def sh(cmd, cwd, timeout=900):
    return subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True, timeout=timeout)


def grade(repo: Path, raw: Path):
    raw.mkdir(parents=True, exist_ok=True)
    for junk in ("mutago-agentic.json", "mutago-summary.json", "test/artifacts", "coverage.out", "cover.out", "c.out"):
        p = repo / junk
        if p.is_dir():
            shutil.rmtree(p)
        elif p.exists():
            p.unlink()
    status = sh("git status --porcelain", repo).stdout.splitlines()
    changed = [l[3:] for l in status]
    product = [f for f in changed if not f.endswith("_test.go") and not f.endswith("/") or (f.endswith("/") and "test" not in f)]
    (raw / "tests.diff").write_text(sh("git add -N . && git diff HEAD -- '*_test.go'", repo).stdout)
    num = sh("git diff --numstat HEAD -- '*_test.go'", repo).stdout.split()
    added = sum(int(num[i]) for i in range(0, len(num), 3)); deleted = sum(int(num[i]) for i in range(1, len(num), 3))
    tj = sh(f"go test -json -count=1 {PKG}", repo)
    names = {}
    for l in tj.stdout.splitlines():
        try:
            e = json.loads(l)
        except ValueError:
            continue
        if e.get("Test") and e["Action"] in ("pass", "fail", "skip"):
            names[e["Test"]] = e["Action"]
    leaf = {n: a for n, a in names.items() if not any(m.startswith(n + "/") for m in names)}
    md = sh(f"python3 {OUT}/scripts/machine-run --label fable-go-mut -- make mutation-diff MUTATION_BASE=base", repo)
    (raw / "mutation-diff.txt").write_text(md.stdout + md.stderr)
    m = re.search(r"(\d+) mutants: (\d+) killed, (\d+) survived, (\d+) errored", md.stdout)
    diff_mut = dict(zip(("total", "killed", "survived", "errored"), map(int, m.groups()))) if m else None
    if (repo / "test/artifacts/mutation/report.txt").exists():
        shutil.copy2(repo / "test/artifacts/mutation/report.txt", raw / "mutation-report.txt")
    full = sh("mutago=$(cd tools/mutago && GOWORK=off go tool -n mutago) && "
              f"python3 {OUT}/scripts/machine-run --label fable-go-mutfull -- $mutago --config=.mutago.yml "
              "--baseline=\"$(mktemp -u)\" --timeout-coefficient=5 --no-diffs --output-statuses=e "
              f"--logger-summary-json --logger-agentic-json {PKG}", repo)
    (raw / "mutago-full.txt").write_text(full.stdout + full.stderr)
    fs = json.loads((repo / "mutago-summary.json").read_text()) if (repo / "mutago-summary.json").exists() else None
    if (repo / "mutago-agentic.json").exists():
        shutil.copy2(repo / "mutago-agentic.json", raw / "mutago-agentic-full.json")
    return {"changed": changed, "product_changed": [f for f in product if f],
            "test_lines_added": added, "test_lines_deleted": deleted,
            "leaf_tests": len(leaf), "leaf_failed": sorted(n for n, a in leaf.items() if a == "fail"),
            "diff_mutants": diff_mut,
            "pkg_mutants": {"total": fs["totalMutantsCount"], "killed": fs["killedCount"], "escaped": fs["escapedCount"],
                            "not_covered": fs["notCoveredCount"]} if fs else None}


def main():
    if sys.argv[1] == "--dir":
        repo, label = Path(sys.argv[2]), sys.argv[3]
        rec = {"run_id": label, "slot": "GO1", "arm": label, "model": "reference"}
    else:
        rid = sys.argv[1]
        rec = [json.loads(l) for l in open(OUT / "results" / "runs.jsonl") if json.loads(l)["run_id"] == rid][-1]
        repo = Path(rec["run_dir"]) / "repo"
        label = rid
        s = Path(rec["run_dir"]) / "summary.json"
        if s.exists():
            (OUT / "results" / "raw" / label).mkdir(parents=True, exist_ok=True)
            shutil.copy2(s, OUT / "results" / "raw" / label / "summary.json")
    out = {**rec, **grade(repo, OUT / "results" / "raw" / label)}
    (OUT / "results" / "go").mkdir(parents=True, exist_ok=True)
    (OUT / "results" / "go" / f"{label}.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    main()
