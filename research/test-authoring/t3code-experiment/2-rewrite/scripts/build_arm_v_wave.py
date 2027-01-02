#!/usr/bin/env python3
"""Build a blind Arm V review wave mixing original PR tests (from main + extra_arm_v)
and blind-control rewritten tests from Arm R. Pulls originals directly from git <sha>
so it runs cleanly without waiting for every harvest."""
import argparse
import json
import random
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, "/home/t3/research/2026-12-28-test-authoring-rewrite/scripts")
from prepare_arm_v_batches import build_cases_for_pr

BASE = Path("/home/t3/research/2026-12-28-test-authoring-rewrite")
DATA = BASE / "data"

def materialize_orig(entry: dict, cache_root: Path) -> Path:
    d = cache_root / entry["slot_id"]
    d.mkdir(parents=True, exist_ok=True)
    for rel in entry["test_files"]:
        dst = d / rel
        if not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(subprocess.check_output(["git", "show", f"{entry['sha']}:{rel}"]))
    return d

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wave", choices=["w1", "w2"], required=True)
    ap.add_argument("--batch-size", type=int, default=10)
    ap.add_argument("--seed", type=int, default=2026122821)
    args = ap.parse_args()

    doc = json.loads((DATA / "sample_fixed.json").read_text())
    prev_cat = json.loads(Path("/home/t3/research/2026-12-28-t3code-tests/data/deleted_tests_catalog.json").read_text())
    del_set_by_file = {}
    for t in prev_cat["deleted_eligible"]:
        del_set_by_file.setdefault(t["file"], set()).add(t["title"])
        del_set_by_file[t["file"]].add(t["fullName"])

    rng = random.Random(args.seed)
    cache_root = BASE / "arm_v/orig_git_cache"

    if args.wave == "w1":
        main_slice = doc["main"][:30]
        extra_slice = doc["extra_arm_v"][:12]
        prefix = "W1"
    else:
        main_slice = doc["main"][30:]
        extra_slice = doc["extra_arm_v"][12:]
        prefix = "W2"

    raw_cases = []
    # Originals from main slice (up to 3 per PR)
    for entry in main_slice:
        d = materialize_orig(entry, cache_root)
        t_by_f = {}
        for at in entry["added_tests"]:
            t_by_f.setdefault(at["file"], []).append(at["title"])
        oc = build_cases_for_pr(entry, "original", d, t_by_f, del_set_by_file)
        rng.shuffle(oc)
        raw_cases.extend(oc[:3])

    # Originals from extra_arm_v slice (up to 3 per PR)
    for entry in extra_slice:
        d = materialize_orig(entry, cache_root)
        t_by_f = {}
        for at in entry["added_tests"]:
            t_by_f.setdefault(at["file"], []).append(at["title"])
        oc = build_cases_for_pr(entry, "original_extra", d, t_by_f, del_set_by_file)
        rng.shuffle(oc)
        raw_cases.extend(oc[:3])

    # Blind-control rewrites from harvested Arm R outputs (up to 22 per wave)
    # Use already-used control slots file to avoid overlap between w1 and w2
    used_ctrl_p = BASE / "arm_v/used_ctrl_slots.json"
    used_ctrl = set(json.loads(used_ctrl_p.read_text())) if used_ctrl_p.exists() else set()
    by_slot = {x["slot_id"]: x for x in doc["main"]}
    avail_rw = []
    for p in sorted((BASE / "arm_r/outputs").glob("M*")):
        if not (p / "harvest_meta.json").exists():
            continue
        slot, model = p.name.split("_", 1)
        if slot in by_slot and by_slot[slot]["primary_model"] == model and slot not in used_ctrl:
            avail_rw.append((slot, model, p))
    rng.shuffle(avail_rw)
    ctrl_added = 0
    for slot, model, rw_dir in avail_rw:
        if ctrl_added >= 22:
            break
        hm = json.loads((rw_dir / "harvest_meta.json").read_text())
        rw_files = hm["rewrite_static"]["files"]
        rw_titles = hm["rewrite_static"]["added_test_titles"]
        if not rw_files or not rw_titles:
            continue
        rw_t_by_f = {rf: rw_titles for rf in rw_files}
        rc = build_cases_for_pr(by_slot[slot], f"rewrite_{model}", rw_dir / "files", rw_t_by_f, del_set_by_file)
        if rc:
            rng.shuffle(rc)
            raw_cases.append(rc[0])
            used_ctrl.add(slot)
            ctrl_added += 1
    used_ctrl_p.parent.mkdir(parents=True, exist_ok=True)
    used_ctrl_p.write_text(json.dumps(sorted(used_ctrl), indent=2))

    rng.shuffle(raw_cases)
    out_dir = BASE / f"arm_v/main_{args.wave}"
    out_dir.mkdir(parents=True, exist_ok=True)

    key_records = []
    blind_records = []
    for idx, c in enumerate(raw_cases, 1):
        cid = f"{prefix}C{idx:03d}"
        key_records.append({
            "case_id": cid,
            "slot_id": c["slot_id"],
            "pr": c["pr"],
            "source_kind": c["source_kind"],
            "deleted_by_49319": c["deleted_by_49319"],
            "area": c["area"],
            "mock_stratum": c["mock_stratum"],
            "file": c["file"],
            "test_title": c["test_title"],
        })
        blind_records.append({
            "case_id": cid,
            "file": c["file"],
            "test_title": c["test_title"],
            "sibling_tests_in_pr": c["sibling_tests_in_pr"],
            "task_statement": c["task_statement"],
            "product_diff": c["product_diff"],
            "file_header_and_setup": c["file_header_and_setup"],
            "test_code": c["test_code"],
        })

    (out_dir / "arm_v_key.json").write_text(json.dumps(key_records, indent=2))
    batches = []
    for i in range(0, len(blind_records), args.batch_size):
        b_idx = i // args.batch_size + 1
        bf = out_dir / f"batch_{b_idx:02d}.json"
        bf.write_text(json.dumps(blind_records[i:i + args.batch_size], indent=2))
        batches.append({"batch_id": f"{prefix}B{b_idx:02d}", "file": str(bf), "count": len(blind_records[i:i + args.batch_size])})
    (out_dir / "batches_manifest.json").write_text(json.dumps({"total_cases": len(blind_records), "batches": batches}, indent=2))
    from collections import Counter
    print(json.dumps({
        "wave": args.wave,
        "total_cases": len(blind_records),
        "num_batches": len(batches),
        "by_source": dict(Counter(r["source_kind"] for r in key_records)),
        "orig_deleted_49319": sum(1 for r in key_records if r["deleted_by_49319"] is True),
        "orig_kept_49319": sum(1 for r in key_records if r["deleted_by_49319"] is False),
    }, indent=2))

if __name__ == "__main__":
    main()
