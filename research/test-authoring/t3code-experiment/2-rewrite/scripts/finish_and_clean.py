#!/usr/bin/env python3
"""Harvest a completed Main Arm R slot, evaluate its seeded defects, and delete its
temporary workspace directory (preserving all saved files, patches, and JSONs in research dir)."""
import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, "/home/t3/research/2026-12-28-test-authoring-rewrite/scripts")
from harvest_arm_r import harvest_slot
from eval_defects import eval_slot_defects

BASE = Path("/home/t3/research/2026-12-28-test-authoring-rewrite")
DATA = BASE / "data"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slot", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--keep-dir", action="store_true")
    args = ap.parse_args()

    doc = json.loads((DATA / "sample_fixed.json").read_text())
    all_items = {x["slot_id"]: x for x in doc["pilot"] + doc["main"]}
    entry = all_items[args.slot]
    run_dir = Path(args.run_dir)

    hmeta = harvest_slot(entry, run_dir, args.model, BASE, repeat_runs=3)
    defects_json = BASE / "comparison/main_defects" / f"{args.slot}_defects.json"
    d_summary = None
    if defects_json.exists():
        out_eval = BASE / "comparison/main_defects" / f"{args.slot}_{args.model}_eval.json"
        d_summary = eval_slot_defects(entry, args.model, run_dir, defects_json, out_eval)

    if not args.keep_dir and run_dir.exists():
        shutil.rmtree(run_dir)

    print(json.dumps({
        "slot": args.slot,
        "pr": entry["pr"],
        "model": args.model,
        "prod_ok": hmeta["product_integrity_ok"],
        "orig_tests": hmeta["original_static"]["added_tests_exact"],
        "rw_tests": hmeta["rewrite_static"]["added_tests_exact"],
        "orig_lines": hmeta["original_static"]["added_lines"],
        "rw_lines": hmeta["rewrite_static"]["added_lines"],
        "orig_mocks": hmeta["original_static"]["mocks_in_added"]["strict_mock_total"],
        "rw_mocks": hmeta["rewrite_static"]["mocks_in_added"]["strict_mock_total"],
        "orig_fa": hmeta["original_false_alarms"],
        "rw_fa": hmeta["rewrite_false_alarms"],
        "orig_base_red": hmeta["original_base_red"],
        "rw_base_red": hmeta["rewrite_base_red"],
        "defects_valid": d_summary["valid_defects"] if d_summary else None,
        "orig_caught": d_summary["orig_caught_count"] if d_summary else None,
        "rw_caught": d_summary["rw_caught_count"] if d_summary else None,
        "cleaned": not args.keep_dir,
    }, indent=2))

if __name__ == "__main__":
    main()
