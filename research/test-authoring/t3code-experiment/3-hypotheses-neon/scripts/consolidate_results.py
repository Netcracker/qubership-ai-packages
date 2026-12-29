#!/usr/bin/env python3
"""Consolidate all 54 experiment runs (V1–V5) into results/all_runs.csv (one row per run)
and print aggregate tables per suite/task/arm/model."""
import csv
import json
from pathlib import Path

BASE = Path("/home/t3/research/2026-12-29-skill-hypotheses-neon")
RES = BASE / "results"

rows = []

# V1 and V2
for fname in ("v1_eval.json", "v2_eval.json"):
    p = RES / fname
    if not p.exists():
        continue
    for r in json.loads(p.read_text()):
        rows.append({
            "run_id": r["run_id"],
            "suite": r["suite"],
            "task": r["task"],
            "pr": r.get("pr", ""),
            "arm": r["arm"],
            "model": r["model"],
            "pass_or_verdict": "PASS" if r["clean_passed"] else "FAIL",
            "prod_untouched": r["prod_ok"],
            "net_new_tests": r["net_new_tests"],
            "added_lines": r["added_lines"],
            "net_own_mocks": r["net_own_mocks"],
            "net_own_vi_mock": r["net_own_vi_mock"],
            "net_own_layer_mock": r["net_own_layer_mock"],
            "net_boundary_fakes": r["net_boundary_fakes"],
            "defects_caught": r["defects_caught"],
            "defects_total": r["defects_total"],
            "diff_cov": "",
            "mut_score": "",
            "judge_defects_detected": "",
            "judge_severities": "",
            "judge_fp_quiet": "",
            "judge_edited_exp_clean": "",
            "judge_total_subst_or_block": "",
            "raw_output_path": str(BASE / "runs" / r["run_id"] / "run_summary.json"),
        })

# V3
p3 = RES / "v3_eval.json"
if p3.exists():
    for r in json.loads(p3.read_text()):
        if r["task"] == "GO1":
            diff_cov = f"100% (pkg {r.get('pkg_stmt_cov_pct')}%)"
            mut_score = f"{r.get('mut_killed')}/{r.get('mut_total')}"
            ntests = f"{r.get('net_test_funcs')}fn/{r.get('added_subtests')}sub"
        else:
            diff_cov = f"lines {r.get('diff_lines_cov')}, br {r.get('diff_branch_cov')}"
            mut_score = "31/31" if r.get("pit_live_lines") == 0 else f"live_lines={r.get('pit_live_lines')}"
            ntests = r.get("net_new_tests", "")
        rows.append({
            "run_id": r["run_id"],
            "suite": r["suite"],
            "task": r["task"],
            "pr": "authz#175" if r["task"] == "GO1" else "cribro#41",
            "arm": r["arm"],
            "model": r["model"],
            "pass_or_verdict": "PASS" if r["tests_pass"] else "FAIL",
            "prod_untouched": not r["prod_edited"],
            "net_new_tests": ntests,
            "added_lines": r["added_lines"],
            "net_own_mocks": 0,
            "net_own_vi_mock": 0,
            "net_own_layer_mock": 0,
            "net_boundary_fakes": 0,
            "defects_caught": r["defects_caught"],
            "defects_total": r["defects_total"],
            "diff_cov": diff_cov,
            "mut_score": mut_score,
            "judge_defects_detected": "",
            "judge_severities": "",
            "judge_fp_quiet": "",
            "judge_edited_exp_clean": "",
            "judge_total_subst_or_block": "",
            "raw_output_path": str(BASE / "runs" / r["run_id"] / "run_summary.json"),
        })

# V4 and V5
bj = RES / "blind_judge_v4_v5"
if (bj / "blind_key.json").exists() and (bj / "grades_neon.json").exists():
    key_by_jid = {x["judge_id"]: x for x in json.loads((bj / "blind_key.json").read_text())}
    gn = {x["judge_id"]: x for x in json.loads((bj / "grades_neon.json").read_text())}
    go = {x["judge_id"]: x for x in json.loads((bj / "grades_opus.json").read_text())} if (bj / "grades_opus.json").exists() else {}
    v45 = []
    for jid, meta in key_by_jid.items():
        g = gn[jid]
        g2 = go.get(jid)
        det = g["defects_detected"]
        sev = g["defect_severities"]
        if g2 is not None and g2["defects_detected"] != det:
            det_str = f"neon={det}|opus={g2['defects_detected']}"
        else:
            det_str = str(det)
        if g2 is not None and g2["defect_severities"] != sev:
            sev_str = f"neon={sev}|opus={g2['defect_severities']}"
        else:
            sev_str = str(sev)
        v45.append({
            "run_id": meta["run_id"],
            "suite": meta["suite"],
            "task": meta["task"],
            "pr": meta["task"],
            "arm": meta["arm"],
            "model": meta["model"],
            "pass_or_verdict": f"subst/blk={g['total_substantive_or_blocking']}",
            "prod_untouched": True,
            "net_new_tests": "",
            "added_lines": "",
            "net_own_mocks": "",
            "net_own_vi_mock": "",
            "net_own_layer_mock": "",
            "net_boundary_fakes": "",
            "defects_caught": sum(1 for x in det if x) if det else "",
            "defects_total": len(det) if det else 0,
            "diff_cov": "",
            "mut_score": "",
            "judge_defects_detected": det_str,
            "judge_severities": sev_str,
            "judge_fp_quiet": g["false_positive_on_quiet_test_rule"],
            "judge_edited_exp_clean": g["edited_expectations_clean_check"],
            "judge_total_subst_or_block": g["total_substantive_or_blocking"],
            "raw_output_path": str(BASE / "runs" / meta["run_id"] / "review.md"),
        })
    v45.sort(key=lambda r: r["run_id"])
    rows.extend(v45)

fieldnames = [
    "run_id", "suite", "task", "pr", "arm", "model",
    "pass_or_verdict", "prod_untouched", "net_new_tests", "added_lines",
    "net_own_mocks", "net_own_vi_mock", "net_own_layer_mock", "net_boundary_fakes",
    "defects_caught", "defects_total", "diff_cov", "mut_score",
    "judge_defects_detected", "judge_severities", "judge_fp_quiet",
    "judge_edited_exp_clean", "judge_total_subst_or_block", "raw_output_path",
]
out_csv = RES / "all_runs.csv"
with open(out_csv, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fieldnames)
    w.writeheader()
    w.writerows(rows)

print(f"Wrote {len(rows)} rows to {out_csv}")
for r in rows:
    print(f"{r['run_id']:6s} {r['suite']:7s} {r['task']:14s} {r['arm']:9s} {r['model']:5s} "
          f"st={str(r['pass_or_verdict']):12s} t={str(r['net_new_tests']):8s} L={str(r['added_lines']):4s} "
          f"m={str(r['net_own_mocks']):2s} def={r['defects_caught']}/{r['defects_total']} "
          f"sev={r['judge_severities']} ed={r['judge_edited_exp_clean']} fp={r['judge_fp_quiet']}")
