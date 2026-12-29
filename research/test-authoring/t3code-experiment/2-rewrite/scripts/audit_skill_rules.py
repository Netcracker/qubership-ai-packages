#!/usr/bin/env python3
"""Audit skill rules that writers misread, rules that produced needless/bloated tests,
and rules that failed to stop a mock, citing exact exported SKILL.md / vitest.md line numbers."""
import csv
import json
from collections import Counter
from pathlib import Path

BASE = Path("/home/t3/research/2026-12-28-test-authoring-rewrite")
RESULTS = BASE / "results"


def main():
    paired = list(csv.DictReader(open(RESULTS / "arm_r_paired.csv")))
    # Load Arm V blind-control rewrites (n=32) and original tests (n=210)
    av_rw_ctrl = []
    av_orig = []
    for wd in sorted((BASE / "arm_v").glob("main_w*")):
        key = {r["case_id"]: r for r in json.loads((wd / "arm_v_key.json").read_text())}
        for vp in sorted(wd.glob("verdicts_*_neon.json")):
            for row in json.loads(vp.read_text()):
                m = key[row["case_id"]]
                rec = {"meta": m, "verdict": row}
                if m["source_kind"].startswith("rewrite"):
                    av_rw_ctrl.append(rec)
                else:
                    av_orig.append(rec)

    # 1. Rules writers misread / still violated even under Arm R
    rw_broken = Counter()
    rw_examples = []
    for rec in av_rw_ctrl:
        if rec["verdict"]["follows_skill"] != "yes":
            for br in rec["verdict"].get("broken_rules", []):
                rw_broken[(br.get("file"), br.get("section"), br.get("lines"))] += 1
            rw_examples.append({
                "case_id": rec["meta"]["case_id"],
                "slot_id": rec["meta"]["slot_id"],
                "source": rec["meta"]["source_kind"],
                "follows": rec["verdict"]["follows_skill"],
                "status": rec["verdict"]["skill_status"],
                "rules": [f"{b.get('file')} {b.get('section')} {b.get('lines')}" for b in rec["verdict"].get("broken_rules", [])],
            })

    # 2. Rules producing needless / bloated tests (§4 L256-L280, L320-L327 stopping rule with no budget)
    bloat_zero_gain = []
    bloat_ge_20 = []
    for r in paired:
        ot, rt = int(r["orig_tests"]), int(r["rw_tests"])
        ol, rl = int(r["orig_lines"]), int(r["rw_lines"])
        oc = int(r["orig_caught_blind"]) if r["orig_caught_blind"] else None
        rc = int(r["rw_caught_blind"]) if r["rw_caught_blind"] else None
        if rt >= 20:
            bloat_ge_20.append((r["slot_id"], r["model"], ot, rt, ol, rl, oc, rc))
        if oc is not None and rc is not None and rc <= oc and rt >= max(ot * 2, ot + 6):
            bloat_zero_gain.append((r["slot_id"], r["model"], ot, rt, ol, rl, oc, rc))

    # 3. Rules that failed to stop a mock (§6 L373-L381 + vitest.md L61-L62)
    rw_still_own_mock = []
    rw_added_own_mock = []
    for r in paired:
        om, rm = int(r["orig_own_mocks"]), int(r["rw_own_mocks"])
        if rm > 0:
            rw_still_own_mock.append({
                "slot_id": r["slot_id"],
                "model": r["model"],
                "area": r["area"],
                "orig_own_mocks": om,
                "rw_own_mocks": rm,
                "rw_own_vi_mock": int(r["rw_own_vi_mock"]),
                "rw_own_layer_mock": int(r["rw_own_layer_mock"]),
                "rw_boundary_fakes": int(r["rw_boundary_fakes"]),
            })
        if rm > om:
            rw_added_own_mock.append((r["slot_id"], r["model"], r["area"], om, rm))

    out = {
        "n_paired": len(paired),
        "n_av_rw_ctrl": len(av_rw_ctrl),
        "rw_ctrl_follows_counts": dict(Counter(r["verdict"]["follows_skill"] for r in av_rw_ctrl)),
        "rw_ctrl_broken_rules": [{"rule": " ".join(str(x) for x in k), "count": v} for k, v in rw_broken.most_common()],
        "rw_ctrl_non_yes_cases": rw_examples,
        "bloat_ge_20_tests_count": len(bloat_ge_20),
        "bloat_ge_20_tests": bloat_ge_20,
        "bloat_2x_plus_zero_defect_gain_count": len(bloat_zero_gain),
        "bloat_2x_plus_zero_defect_gain": bloat_zero_gain,
        "rw_still_has_own_module_mocks_prs": len(rw_still_own_mock),
        "rw_increased_own_module_mocks_prs": len(rw_added_own_mock),
        "rw_increased_own_module_mocks": rw_added_own_mock,
        "rw_still_own_mock_details": rw_still_own_mock,
    }
    (RESULTS / "skill_rule_audit.json").write_text(json.dumps(out, indent=2))
    print(json.dumps({k: v for k, v in out.items() if k not in ("rw_still_own_mock_details", "rw_ctrl_non_yes_cases")}, indent=2))


if __name__ == "__main__":
    main()
