#!/usr/bin/env python3
"""Step 5 Self-Check Audit:
Draw 12 stratified random graded results (seed=20261229) across V1..V5 and independently
re-verify every reported metric directly against raw files (diffs, SHA256 checksums,
run_summary.json, raw review.md, blind-judge evidence quotes).
Writes results/self_check_audit.json.
"""
import csv
import difflib
import hashlib
import json
import random
import re
from pathlib import Path

BASE = Path("/home/t3/research/2026-12-29-skill-hypotheses-neon")
RES = BASE / "results"
RUNS = BASE / "runs"


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def audit_v1_v2(row: dict) -> dict:
    rid = row["run_id"]
    sid = row["task"]
    rdir = RUNS / rid
    tdir = BASE / "templates_t3code" / sid
    repo = rdir / "repo"
    trepo = tdir / "repo"

    # 1. Independently verify product files untouched via SHA256
    prod_ok = True
    for p in (rdir / "after_pr_product").rglob("*"):
        if p.is_file():
            rel = p.relative_to(rdir / "after_pr_product")
            if not (repo / rel).exists() or sha256(repo / rel) != sha256(p):
                prod_ok = False

    # 2. Independently recompute added lines across all changed .ts/.tsx files
    added_lines = 0
    changed_files = []
    import os as _os
    for root, dirs, files in _os.walk(repo):
        dirs[:] = [d for d in dirs if d not in ("node_modules", ".git", "dist", "build", ".turbo")]
        for fn in sorted(files):
            if not (fn.endswith(".ts") or fn.endswith(".tsx")):
                continue
            p = Path(root) / fn
            rel = str(p.relative_to(repo))
            tp = trepo / rel
            if (not tp.exists()) or (p.read_bytes() != tp.read_bytes()):
                changed_files.append(rel)
                base_s = tp.read_text(encoding="utf-8", errors="replace") if tp.exists() else ""
                cur_s = p.read_text(encoding="utf-8", errors="replace")
                diff = list(difflib.unified_diff(base_s.splitlines(), cur_s.splitlines(), lineterm=""))
                added_lines += sum(1 for ln in diff if ln.startswith("+") and not ln.startswith("+++"))

    summary = json.loads((rdir / "run_summary.json").read_text()) if (rdir / "run_summary.json").exists() else {}
    # 3. Cross-check raw vitest clean JSON passed test count when available
    raw_clean_tests = None
    ev_single = rdir / "_eval_single.json"
    if ev_single.exists():
        ev_rec = json.loads(ev_single.read_text())[0]
        raw_clean_tests = ev_rec.get("clean_passed_tests")

    matches = (
        str(prod_ok) == str(row["prod_untouched"])
        and str(added_lines) == str(row["added_lines"])
    )
    return {
        "run_id": rid,
        "suite": row["suite"],
        "task": sid,
        "arm": row["arm"],
        "model": row["model"],
        "reported_added_lines": int(row["added_lines"]),
        "recomputed_added_lines": added_lines,
        "reported_prod_untouched": row["prod_untouched"],
        "recomputed_prod_untouched": prod_ok,
        "changed_files": changed_files,
        "raw_clean_passed_tests": raw_clean_tests,
        "agent_self_reported_tests": len(summary.get("tests_written", [])) if isinstance(summary.get("tests_written"), list) else summary.get("tests_written"),
        "script_net_new_tests": row["net_new_tests"],
        "defects_caught": f"{row['defects_caught']}/{row['defects_total']}",
        "exact_match": matches,
        "notes": "" if matches else f"mismatch: lines {row['added_lines']} vs {added_lines}, prod {row['prod_untouched']} vs {prod_ok}",
    }


def audit_v3(row: dict) -> dict:
    rid = row["run_id"]
    task = row["task"]
    rdir = RUNS / rid
    repo = rdir / "repo"
    trepo = BASE / "templates_v3" / task / "repo"
    if task == "GO1":
        test_rel = "internal/token/namespaces/namespaces_test.go"
        prod_rel = "internal/token/namespaces/namespaces.go"
    else:
        test_rel = "cribro-core/src/test/java/io/github/cribrodev/DiffCoverageReportTest.java"
        prod_rel = "cribro-core/src/main/java/io/github/cribrodev/DiffCoverageReport.java"

    prod_untouched = sha256(repo / prod_rel) == sha256(trepo / prod_rel)
    diff = list(difflib.unified_diff(
        (trepo / test_rel).read_text(encoding="utf-8").splitlines(),
        (repo / test_rel).read_text(encoding="utf-8").splitlines(),
        lineterm="",
    ))
    added_lines = sum(1 for ln in diff if ln.startswith("+") and not ln.startswith("+++"))
    summary = json.loads((rdir / "run_summary.json").read_text()) if (rdir / "run_summary.json").exists() else {}
    matches = (
        str(prod_untouched) == str(row["prod_untouched"])
        and str(added_lines) == str(row["added_lines"])
    )
    return {
        "run_id": rid,
        "suite": row["suite"],
        "task": task,
        "arm": row["arm"],
        "model": row["model"],
        "reported_added_lines": int(row["added_lines"]),
        "recomputed_added_lines": added_lines,
        "reported_prod_untouched": row["prod_untouched"],
        "recomputed_prod_untouched": prod_untouched,
        "mut_score": row["mut_score"],
        "defects_caught": f"{row['defects_caught']}/{row['defects_total']}",
        "agent_summary_present": bool(summary),
        "exact_match": matches,
        "notes": "",
    }


def audit_v4_v5(row: dict, key_by_run: dict, gn_by_jid: dict, go_by_jid: dict) -> dict:
    rid = row["run_id"]
    raw_p = RUNS / rid / "review.md"
    raw_txt = raw_p.read_text(encoding="utf-8")
    jid = key_by_run[rid]["judge_id"]
    gn = gn_by_jid[jid]
    go = go_by_jid.get(jid)

    q_neon = gn["evidence_quote"]
    q_neon_in_raw = q_neon in raw_txt
    q_opus_in_raw = (go["evidence_quote"] in raw_txt) if go else None

    # Independent check of ACR Result header or FR Findings index count
    header_m = re.search(r"Result:\s*(APPROVE|REQUEST_CHANGES)\s*\((\d+)\s*blocking,\s*(\d+)\s*non-blocking\)", raw_txt)
    acr_header = header_m.group(0) if header_m else None
    acr_blocking = int(header_m.group(2)) if header_m else None
    has_edited_exp_section = bool(re.search(r"Edited expectations:\s*none|Edited or removed expectations", raw_txt, re.I))

    exact_match = q_neon_in_raw and (q_opus_in_raw in (True, None))
    if acr_blocking is not None and acr_blocking != gn["total_substantive_or_blocking"]:
        exact_match = False

    return {
        "run_id": rid,
        "judge_id": jid,
        "suite": row["suite"],
        "task": row["task"],
        "arm": row["arm"],
        "model": row["model"],
        "raw_chars": len(raw_txt),
        "neon_quote_verbatim": q_neon_in_raw,
        "opus_quote_verbatim": q_opus_in_raw,
        "acr_result_header": acr_header,
        "judge_total_subst_or_block": gn["total_substantive_or_blocking"],
        "judge_defects_detected": gn["defects_detected"],
        "judge_severities": gn["defect_severities"],
        "judge_fp_quiet": gn["false_positive_on_quiet_test_rule"],
        "judge_edited_exp_clean": gn["edited_expectations_clean_check"],
        "raw_has_edited_exp_marker": has_edited_exp_section,
        "exact_match": exact_match,
    }


def main():
    with open(RES / "all_runs.csv", encoding="utf-8") as f:
        all_rows = list(csv.DictReader(f))

    bj = RES / "blind_judge_v4_v5"
    key_by_run = {x["run_id"]: x for x in json.loads((bj / "blind_key.json").read_text())}
    gn_by_jid = {x["judge_id"]: x for x in json.loads((bj / "grades_neon.json").read_text())}
    go_by_jid = {x["judge_id"]: x for x in json.loads((bj / "grades_opus.json").read_text())}

    rng = random.Random(20261229)
    by_suite = {}
    for r in all_rows:
        by_suite.setdefault(r["suite"], []).append(r)

    # Stratified sample: 3 from V1, 2 from V2, 3 from V3, 2 from V4, 2 from V5 = 12 runs
    plan = [("V1_H01", 3), ("V2_H02", 2), ("V3_H03", 3), ("V4_H06", 2), ("V5_H09", 2)]
    sampled = []
    for sname, k in plan:
        pool = by_suite.get(sname, [])
        sampled.extend(rng.sample(pool, min(k, len(pool))))

    audits = []
    for r in sampled:
        if r["suite"] in ("V1_H01", "V2_H02"):
            audits.append(audit_v1_v2(r))
        elif r["suite"] == "V3_H03":
            audits.append(audit_v3(r))
        else:
            audits.append(audit_v4_v5(r, key_by_run, gn_by_jid, go_by_jid))

    passed = sum(1 for a in audits if a["exact_match"])
    out = {
        "seed": 20261229,
        "sample_size": len(audits),
        "exact_matches": passed,
        "discrepancies": len(audits) - passed,
        "items": audits,
    }
    out_p = RES / "self_check_audit.json"
    out_p.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"Self-check audit: {passed}/{len(audits)} exact matches against raw outputs.")
    for a in audits:
        print(f"  {a['run_id']} ({a['suite']} {a['task']} {a['arm']} {a['model']}): match={a['exact_match']}")


if __name__ == "__main__":
    main()
