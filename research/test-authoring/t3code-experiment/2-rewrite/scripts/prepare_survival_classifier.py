#!/usr/bin/env python3
"""Prepare blind survival-failure classification batches from comparison/main_survival.json.
Blinds Original vs Rewrite into anonymous F001..FNNN items (saving survival_cls_key.json
separately) across +7d, +14d, and late_dec19 (pre-#64051). Also tags obvious placement/
export/rename artifacts so they are analyzed separately from true survival failures."""
import argparse
import json
import random
from pathlib import Path

BASE = Path("/home/t3/research/2026-12-28-test-authoring-rewrite")
DATA = BASE / "data"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--surv-json", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--batch-size", type=int, default=15)
    ap.add_argument("--seed", type=int, default=2026122855)
    args = ap.parse_args()

    surv = json.loads(Path(args.surv_json).read_text())
    sample = {r["slot_id"]: r for r in json.loads((DATA / "sample_fixed.json").read_text())["main"]}
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Deduplicate (slot, ckpt_sha, arm) so identical ckpt across horizons or dual models isn't classified twice
    items = []
    seen = set()
    for key in sorted(surv.keys()):
        sv = surv[key]
        slot = sv["slot_id"]
        entry = sample.get(slot)
        if not entry:
            continue
        # Only primary model pairs for main survival classification (+ note dual separately)
        if sv["model"] != entry["primary_model"]:
            continue
        stmt = (DATA / f"pr_statements/pr_{entry['pr']}.md").read_text()
        for hname in ["plus7d", "plus14d", "late_dec19"]:
            hv = sv.get("horizons", {}).get(hname)
            if not hv:
                continue
            csha = hv["ckpt_sha"]
            for arm in ["original", "rewrite"]:
                res = hv[arm]
                if res.get("survived"):
                    continue
                dedup_key = (slot, csha, arm)
                if dedup_key in seen:
                    continue
                seen.add(dedup_key)
                items.append({
                    "slot_id": slot,
                    "pr": entry["pr"],
                    "model": sv["model"],
                    "horizon_first": hname,
                    "ckpt_label": hv["ckpt_label"],
                    "ckpt_sha": csha,
                    "arm": arm,
                    "pr_subject": entry["subject"],
                    "task_statement": stmt[:4000],
                    "later_prod_commits": hv.get("later_prod_commits", []),
                    "placement": res.get("placement", {}),
                    "status": res.get("status"),
                    "matched_passed": res.get("matched_passed", 0),
                    "matched_failed": res.get("matched_failed", 0),
                    "file_errors": res.get("file_errors", [])[:4],
                    "failed_details": res.get("failed_details", [])[:5],
                })

    rng = random.Random(args.seed)
    rng.shuffle(items)

    key_rows = []
    blind_rows = []
    for idx, it in enumerate(items, 1):
        fid = f"F{idx:03d}"
        key_rows.append({
            "failure_id": fid,
            "slot_id": it["slot_id"],
            "pr": it["pr"],
            "model": it["model"],
            "horizon_first": it["horizon_first"],
            "ckpt_label": it["ckpt_label"],
            "ckpt_sha": it["ckpt_sha"],
            "arm": it["arm"],
            "status": it["status"],
            "placement": it["placement"],
        })
        blind_rows.append({
            "failure_id": fid,
            "pr_subject": it["pr_subject"],
            "task_statement": it["task_statement"],
            "ckpt_label": it["ckpt_label"],
            "later_prod_commits": it["later_prod_commits"],
            "placement": it["placement"],
            "status": it["status"],
            "matched_passed": it["matched_passed"],
            "matched_failed": it["matched_failed"],
            "file_errors": it["file_errors"],
            "failed_details": it["failed_details"],
        })

    (out_dir / "survival_cls_key.json").write_text(json.dumps(key_rows, indent=2))
    batches = []
    for i in range(0, len(blind_rows), args.batch_size):
        bi = i // args.batch_size + 1
        bf = out_dir / f"batch_{bi:02d}.json"
        bf.write_text(json.dumps(blind_rows[i:i + args.batch_size], indent=2))
        batches.append({"batch_id": f"SB{bi:02d}", "file": str(bf), "count": len(blind_rows[i:i + args.batch_size])})
    (out_dir / "batches_manifest.json").write_text(json.dumps({"total_failures": len(blind_rows), "batches": batches}, indent=2))
    print(json.dumps({"total_unique_failures": len(blind_rows), "num_batches": len(batches)}, indent=2))


if __name__ == "__main__":
    main()
