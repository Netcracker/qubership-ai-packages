#!/usr/bin/env python3
"""Create a blinded final-review run. Usage (cwd /home/t3/t3code): make_review_run.py SLOT SRC ARM MODEL

SRC is the directory with the test files under review, laid out as in the repository.
ARM: FRC (final-review at origin/main) or FRD (with H3).
"""
import json, secrets, shutil, subprocess, sys, time
from pathlib import Path

OUT = Path("/home/t3/research/2026-12-29-skill-hypotheses-fable")
EXP = Path("/home/t3/tmp/fable-hyp/exp")
STUDY = Path("/home/t3/research/2026-12-28-test-authoring-rewrite")
sys.path.insert(0, str(OUT / "scripts"))
import prepare_export  # noqa: E402


def git(repo, *a):
    subprocess.check_call(["git", "-C", str(repo), "-c", "user.name=author", "-c", "user.email=a@example.invalid",
                           "-c", "core.hooksPath=/dev/null", *a], stdout=subprocess.DEVNULL)


def main():
    slot, src, arm, model = sys.argv[1:5]
    doc = json.loads((STUDY / "data" / "sample_fixed.json").read_text())
    entry = {x["slot_id"]: x for x in doc["main"]}[slot]
    rid = "v" + secrets.token_hex(4)
    run_dir = EXP / "runs" / rid
    prepare_export.prepare_export(entry, run_dir, install_deps=False)
    repo = run_dir / "repo"
    subprocess.check_call(["python3", str(run_dir / "_swap_product.py"), "to-base"])
    git(repo, "init", "-q", "-b", "main"); git(repo, "add", "-A"); git(repo, "commit", "-q", "-m", "base"); git(repo, "tag", "base")
    subprocess.check_call(["python3", str(run_dir / "_swap_product.py"), "restore"])
    subprocess.check_call(["cp", "-a", src.rstrip("/") + "/.", str(repo)])
    git(repo, "add", "-A"); git(repo, "commit", "-q", "-m", entry["pr_title"])
    for f in ("run_tests.sh", "_swap_product.py", "product_diff.patch"):
        (run_dir / f).unlink()
    shutil.rmtree(run_dir / "before_pr_product"); shutil.rmtree(run_dir / "after_pr_product")
    shutil.copytree(OUT / "work" / "skills" / arm / "final-review", run_dir / "skill" / "final-review")
    shutil.copytree(OUT / "work" / "skills" / "C" / "test-authoring", run_dir / "skill" / "test-authoring")
    (run_dir / "brief.md").write_text((OUT / "prompts" / "review.md").read_text().replace("__RUN_DIR__", str(run_dir)))
    rec = {"run_id": rid, "slot": slot, "pr": entry["pr"], "arm": arm, "model": model, "src": src,
           "run_dir": str(run_dir), "created": time.strftime("%Y-%m-%dT%H:%M:%S")}
    with open(OUT / "results" / "runs.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec))


if __name__ == "__main__":
    main()
