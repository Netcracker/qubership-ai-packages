#!/usr/bin/env python3
"""Prepare blind behavior-match comparison packets (Suite A vs Suite B) with a seeded
random coin flip per pair so the judge cannot tell Original from Rewrite.
Saves blind_key.json separately from judge_input.json."""
import argparse
import json
import random
import re
from pathlib import Path

BASE = Path("/home/t3/research/2026-12-28-test-authoring-rewrite")
DATA = BASE / "data"

def scrub_test_patch(patch_txt: str) -> str:
    """Strip any accidental metadata or skill-line comments that might reveal origin,
    while keeping all test code, names, assertions, and helpers intact."""
    lines = []
    for ln in patch_txt.splitlines():
        if re.search(r"(SKILL\.md|test-authoring|arm_r|original_pr|after_pr_product|before_pr_product)", ln, re.I):
            continue
        lines.append(ln)
    return "\n".join(lines)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs-json", required=True, help="JSON list of {slot_id, model}")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--batch-size", type=int, default=6)
    ap.add_argument("--seed", type=int, default=2026122802)
    args = ap.parse_args()

    doc = json.loads((DATA / "sample_fixed.json").read_text())
    all_items = {x["slot_id"]: x for x in doc["pilot"] + doc["main"]}
    pairs = json.loads(Path(args.pairs_json).read_text())

    rng = random.Random(args.seed)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    blind_key = {}
    records = []
    for p in pairs:
        slot = p["slot_id"]
        model = p["model"]
        entry = all_items[slot]
        pr = entry["pr"]
        pair_id = f"{slot}_{model}"

        orig_patch = (BASE / "arm_r/originals" / slot / "original.patch").read_text()
        rw_patch = (BASE / "arm_r/outputs" / pair_id / "rewrite.patch").read_text()
        stmt = (DATA / "pr_statements" / f"pr_{pr}.md").read_text()

        # Product diff (from git)
        import subprocess
        prod_diff = subprocess.check_output(
            ["git", "diff", entry["parent"], entry["sha"], "--"] + entry["prod_files"]
        ).decode("utf-8", errors="replace")

        orig_is_A = rng.random() < 0.5
        blind_key[pair_id] = {
            "slot_id": slot,
            "pr": pr,
            "model": model,
            "A": "original" if orig_is_A else "rewrite",
            "B": "rewrite" if orig_is_A else "original",
        }
        suite_A = scrub_test_patch(orig_patch if orig_is_A else rw_patch)
        suite_B = scrub_test_patch(rw_patch if orig_is_A else orig_patch)

        records.append({
            "pair_id": pair_id,
            "task_statement": stmt,
            "product_diff": prod_diff[:30000],
            "suite_A": suite_A[:65000],
            "suite_B": suite_B[:65000],
        })

    (out_dir / "blind_key.json").write_text(json.dumps(blind_key, indent=2))

    batch_files = []
    for i in range(0, len(records), args.batch_size):
        b_idx = i // args.batch_size + 1
        bf = out_dir / f"judge_batch_{b_idx:02d}.json"
        bf.write_text(json.dumps(records[i:i + args.batch_size], indent=2))
        batch_files.append(str(bf))

    print(json.dumps({"total_pairs": len(records), "batches": batch_files}, indent=2))

if __name__ == "__main__":
    main()
