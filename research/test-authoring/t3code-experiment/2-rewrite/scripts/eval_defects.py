#!/usr/bin/env python3
"""Evaluate both Original and Rewritten test sets against each seeded defect (and any
real later fix reverted on the PR's product files) inside an existing run_dir/repo."""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, "/home/t3/research/2026-12-28-test-authoring-rewrite/scripts")
from harvest_arm_r import run_vitest_json

BASE = Path("/home/t3/research/2026-12-28-test-authoring-rewrite")
DATA = BASE / "data"

def apply_edits(repo: Path, edits: list[dict]) -> tuple[bool, str, dict]:
    backups = {}
    try:
        for e in edits:
            rel = e["file"]
            p = repo / rel
            if not p.exists():
                return False, f"File not found: {rel}", backups
            if rel not in backups:
                backups[rel] = p.read_bytes()
            txt = p.read_text(encoding="utf-8", errors="replace")
            cnt = txt.count(e["old_str"])
            if cnt != 1:
                return False, f"old_str count={cnt} in {rel}", backups
            p.write_text(txt.replace(e["old_str"], e["new_str"], 1))
        return True, "ok", backups
    except Exception as ex:
        return False, str(ex), backups

def restore_backups(repo: Path, backups: dict):
    for rel, raw in backups.items():
        (repo / rel).write_bytes(raw)

def eval_slot_defects(pr_entry: dict, model: str, run_dir: Path, defects_json: Path, out_json: Path):
    slot = pr_entry["slot_id"]
    pr = pr_entry["pr"]
    parent = pr_entry["parent"]
    repo = run_dir / "repo"

    parent_tree = set(
        subprocess.check_output(["git", "ls-tree", "-r", "--name-only", parent]).decode("utf-8", errors="replace").splitlines()
    )

    rw_dir = BASE / "arm_r" / "outputs" / f"{slot}_{model}"
    orig_dir = BASE / "arm_r" / "originals" / slot
    rw_meta = json.loads((rw_dir / "harvest_meta.json").read_text())
    rw_files = rw_meta["rewrite_static"]["files"]
    orig_files = rw_meta["original_static"]["files"]

    def set_test_suite(which: str):
        # Reset both sets to parent first
        for rel in set(rw_files) | set(orig_files):
            fp = repo / rel
            if rel in parent_tree:
                fp.write_bytes(subprocess.check_output(["git", "show", f"{parent}:{rel}"]))
            elif fp.exists():
                fp.unlink()
        src_root = rw_dir / "files" if which == "rewrite" else orig_dir / "files"
        files = rw_files if which == "rewrite" else orig_files
        for rel in files:
            dst = repo / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_root / rel, dst)

    d_doc = json.loads(defects_json.read_text())
    defects = d_doc.get("defects", [])
    results = []

    tmp_j = run_dir / "_defect_eval_tmp.json"
    for d in defects:
        did = d["defect_id"]
        ok, msg, backups = apply_edits(repo, d["edits"])
        if not ok:
            restore_backups(repo, backups)
            results.append({
                "defect_id": did, "kind": d.get("kind"), "description": d.get("description"),
                "valid": False, "error": msg,
            })
            continue
        try:
            set_test_suite("original")
            orig_r = run_vitest_json(repo, orig_files, tmp_j, f"def-orig-{slot}-{did}")
            set_test_suite("rewrite")
            rw_r = run_vitest_json(repo, rw_files, tmp_j, f"def-rw-{slot}-{did}") if rw_files else {"all_passed": True, "failed_tests": 0, "failed_names": []}
        finally:
            restore_backups(repo, backups)

        # Check whether failure was a syntax/compile error (invalid defect) vs behavioral failure
        def is_compile_err(r):
            return any(fn.startswith(("FILE_ERROR:", "NO_JSON")) and ("SyntaxError" in fn or "Transform failed" in fn or "Unexpected token" in fn) for fn in r.get("failed_names", []))

        compile_broken = is_compile_err(orig_r) or is_compile_err(rw_r)
        results.append({
            "defect_id": did,
            "kind": d.get("kind"),
            "description": d.get("description"),
            "valid": not compile_broken,
            "compile_broken": compile_broken,
            "orig_caught": (not orig_r["all_passed"]) and (not compile_broken),
            "orig_failed_tests": orig_r["failed_tests"],
            "orig_failed_names": orig_r["failed_names"][:5],
            "rw_caught": (not rw_r["all_passed"]) and (not compile_broken),
            "rw_failed_tests": rw_r["failed_tests"],
            "rw_failed_names": rw_r["failed_names"][:5],
        })

    # Restore rewrite files cleanly
    set_test_suite("rewrite")

    valid_defs = [r for r in results if r["valid"]]
    summary = {
        "slot_id": slot,
        "pr": pr,
        "model": model,
        "total_defects": len(results),
        "valid_defects": len(valid_defs),
        "orig_caught_count": sum(1 for r in valid_defs if r["orig_caught"]),
        "rw_caught_count": sum(1 for r in valid_defs if r["rw_caught"]),
        "both_caught": sum(1 for r in valid_defs if r["orig_caught"] and r["rw_caught"]),
        "only_orig_caught": sum(1 for r in valid_defs if r["orig_caught"] and not r["rw_caught"]),
        "only_rw_caught": sum(1 for r in valid_defs if r["rw_caught"] and not r["orig_caught"]),
        "neither_caught": sum(1 for r in valid_defs if not r["orig_caught"] and not r["rw_caught"]),
        "defects": results,
    }
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(summary, indent=2))
    return summary

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slot", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--defects-json", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    doc = json.loads((DATA / "sample_fixed.json").read_text())
    all_items = {x["slot_id"]: x for x in doc["pilot"] + doc["main"]}
    s = eval_slot_defects(all_items[args.slot], args.model, Path(args.run_dir), Path(args.defects_json), Path(args.out_json))
    print(json.dumps({k: v for k, v in s.items() if k != "defects"}, indent=2))

if __name__ == "__main__":
    main()
