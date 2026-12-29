#!/usr/bin/env python3
"""Comprehensive statistical analysis & CSV exporter for the test-authoring rewrite study.
Implements:
- Paired PR-level bootstrap 95% CIs (10,000 resamples over PRs) & MDE (80% power, alpha=0.05)
- Size-normalized comparisons: per PR, per test, and per 100 test lines
- Mock separation: project own-module mocks vs process/external boundary fakes vs inline vi.fn/spyOn
- Blind-filtered defect detection (excluding invalid or undefined-by-statement/behavior defects)
- Opus vs Neon reported separately (n=20 Opus, n=40 Neon), together (n=60), and 8 dual-model head-to-head
- Q1-Q4 summary tables, inter-model agreement (exact % + Cohen's kappa), and skill-rule audit."""
import csv
import glob
import json
import math
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path("/home/t3/research/2026-12-28-test-authoring-rewrite")
DATA = BASE / "data"
RESULTS = BASE / "results"
RESULTS.mkdir(parents=True, exist_ok=True)

SEED = 2026122899
N_BOOT = 10000

BOUNDARY_EFFECT_TAGS = {
    "FileSystem", "ChildProcessSpawner", "HttpClient", "NetService",
    "ConnectionDriver", "SourceControlDrivers", "TerminalPty", "Path",
    "Browser", "Clipboard", "Shell", "WebSocket", "Socket", "Fetch",
    "KeyValueStore", "Clock", "TestClock", "Random",
}


def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")


def median(xs):
    if not xs:
        return float("nan")
    s = sorted(xs)
    m = len(s) // 2
    return s[m] if len(s) % 2 == 1 else (s[m - 1] + s[m]) / 2.0


def stdev(xs):
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def bootstrap_ci_mean(xs, n_boot=N_BOOT, seed=SEED):
    if not xs:
        return (float("nan"), float("nan"), float("nan"))
    rng = random.Random(seed)
    n = len(xs)
    obs = mean(xs)
    boots = sorted(
        sum(xs[rng.randrange(n)] for _ in range(n)) / n
        for _ in range(n_boot)
    )
    return (obs, boots[int(0.025 * n_boot)], boots[int(0.975 * n_boot)])


def bootstrap_ci_cluster_prop(items_by_cluster: dict, pred, n_boot=N_BOOT, seed=SEED):
    """Cluster bootstrap over PRs for a binary predicate on test cases."""
    clusters = list(items_by_cluster.keys())
    if not clusters:
        return (float("nan"), float("nan"), float("nan"), 0, 0)
    all_items = [it for c in clusters for it in items_by_cluster[c]]
    obs_num = sum(1 for it in all_items if pred(it))
    obs_den = len(all_items)
    obs = obs_num / obs_den if obs_den else float("nan")
    rng = random.Random(seed)
    k = len(clusters)
    c_stats = [(sum(1 for it in items_by_cluster[c] if pred(it)), len(items_by_cluster[c])) for c in clusters]
    boots = []
    for _ in range(n_boot):
        num = den = 0
        for _ in range(k):
            cn, cd = c_stats[rng.randrange(k)]
            num += cn
            den += cd
        boots.append(num / den if den else 0.0)
    boots.sort()
    return (obs, boots[int(0.025 * n_boot)], boots[int(0.975 * n_boot)], obs_num, obs_den)


def mde_paired(diffs):
    n = len(diffs)
    if n < 2:
        return float("nan")
    return 2.8016 * stdev(diffs) / math.sqrt(n)


def cohen_kappa(ys1, ys2):
    n = len(ys1)
    if n == 0:
        return float("nan")
    po = sum(1 for a, b in zip(ys1, ys2) if a == b) / n
    c1, c2 = Counter(ys1), Counter(ys2)
    pe = sum((c1[c] / n) * (c2[c] / n) for c in (set(c1) | set(c2)))
    if abs(1.0 - pe) < 1e-12:
        return 1.0 if po == 1.0 else 0.0
    return (po - pe) / (1.0 - pe)


def classify_patch_mocks(patch_path: Path) -> dict:
    """Separately count (1) mocks of the project's own modules/services,
    (2) fakes/stubs at a process/OS/external boundary, and (3) inline vi.fn/vi.spyOn."""
    if not patch_path.exists():
        return {
            "own_vi_mock": 0, "own_layer_mock": 0, "own_module_mocks": 0,
            "boundary_vi_mock": 0, "boundary_layer_fake": 0, "boundary_fakes_total": 0,
            "inline_vi_fn_spy": 0,
        }
    added = [
        ln[1:] for ln in patch_path.read_text().splitlines()
        if ln.startswith("+") and not ln.startswith("+++")
    ]
    txt = "\n".join(added)

    own_vi_mock = 0
    boundary_vi_mock = 0
    for m in re.finditer(r'vi\.mock\(\s*(?:import\(\s*)?["\']([^"\']+)["\']', txt):
        spec = m.group(1)
        if spec.startswith(".") or spec.startswith("@t3tools/") or spec.startswith("~/"):
            own_vi_mock += 1
        else:
            boundary_vi_mock += 1

    own_layer_mock = 0
    boundary_layer_fake = 0
    for m in re.finditer(r'Layer\.mock\(\s*([A-Za-z0-9_.]+)', txt):
        tag = m.group(1).split(".")[-1]
        if tag in BOUNDARY_EFFECT_TAGS or any(b in m.group(1) for b in BOUNDARY_EFFECT_TAGS):
            boundary_layer_fake += 1
        else:
            own_layer_mock += 1

    for m in re.finditer(r'Layer\.succeed\(\s*([A-Za-z0-9_.]+)', txt):
        tag = m.group(1).split(".")[-1]
        if tag in BOUNDARY_EFFECT_TAGS or any(b in m.group(1) for b in BOUNDARY_EFFECT_TAGS):
            boundary_layer_fake += 1
        else:
            # In-process project service provided via Layer.succeed in test
            own_layer_mock += 1

    # Also count explicit boundary fake helpers (FileSystem.layerNoop, TestSourceControlHost, makeFakeNpmToolchain, fake ConnectionDriver)
    boundary_layer_fake += len(re.findall(r'FileSystem\.layerNoop|TestSourceControlHost', txt))
    inline_vi_fn_spy = len(re.findall(r'\bvi\.(?:fn|spyOn)\(', txt))

    return {
        "own_vi_mock": own_vi_mock,
        "own_layer_mock": own_layer_mock,
        "own_module_mocks": own_vi_mock + own_layer_mock,
        "boundary_vi_mock": boundary_vi_mock,
        "boundary_layer_fake": boundary_layer_fake,
        "boundary_fakes_total": boundary_vi_mock + boundary_layer_fake,
        "inline_vi_fn_spy": inline_vi_fn_spy,
    }


def load_blind_defect_audit():
    out = {}
    for p in sorted(glob.glob(str(BASE / "comparison/main_defects_blind_audit/audit_*_neon.json"))):
        for row in json.loads(Path(p).read_text()):
            out[(row["slot_id"], row["defect_id"])] = row
    return out


def load_defects_eval():
    out = {}
    for p in glob.glob(str(BASE / "comparison/main_defects/M*_*_eval.json")):
        key = Path(p).stem.replace("_eval", "")
        out[key] = json.loads(Path(p).read_text())
    return out


def load_behavior_judge():
    neon, opus, blind = {}, {}, {}
    for d in sorted(glob.glob(str(BASE / "comparison/main_behavior_judge_p*"))):
        dp = Path(d)
        bk_p = dp / "blind_key.json"
        if not bk_p.exists():
            continue
        bk = json.loads(bk_p.read_text())
        blind.update(bk)
        for vp in sorted(dp.glob("verdicts_*_neon.json")):
            for row in json.loads(vp.read_text()):
                neon[row["pair_id"]] = row
        for vp in sorted(dp.glob("verdicts_*_opus.json")):
            for row in json.loads(vp.read_text()):
                opus[row["pair_id"]] = row

    def decode(row, pid):
        w = row["stronger_behavioral_coverage"]
        return blind[pid][w] if w in ("A", "B") else "tie"

    res = {}
    for pid in set(neon) | set(opus):
        entry = {"pair_id": pid}
        if pid in neon:
            bk = blind[pid]
            nr = neon[pid]
            a_is_orig = (bk["A"] == "original")
            entry["neon_winner"] = decode(nr, pid)
            entry["neon_both_cnt"] = len(nr.get("behaviors_both", []))
            entry["neon_orig_only_cnt"] = len(nr.get("behaviors_only_A" if a_is_orig else "behaviors_only_B", []))
            entry["neon_rw_only_cnt"] = len(nr.get("behaviors_only_B" if a_is_orig else "behaviors_only_A", []))
            entry["neon_orig_internal"] = nr.get("internal_only_A" if a_is_orig else "internal_only_B", 0)
            entry["neon_rw_internal"] = nr.get("internal_only_B" if a_is_orig else "internal_only_A", 0)
            entry["neon_rationale"] = nr.get("rationale", "")
        if pid in opus:
            entry["opus_winner"] = decode(opus[pid], pid)
            entry["opus_rationale"] = opus[pid].get("rationale", "")
        res[pid] = entry
    return res


def load_survival():
    surv = {}
    for p in sorted(glob.glob(str(BASE / "comparison/main_survival*.json"))):
        if p.endswith(".marker.json"):
            continue
        surv.update(json.loads(Path(p).read_text()))
    return surv


def load_survival_cls():
    """Load blind survival failure classifications (202 unique primary failures on 7d/14d/dec19,
    Neon all 202 + Opus 75 overlap) indexed by (pair_key, ckpt_sha, arm)."""
    cls_dir = BASE / "comparison/main_survival_cls"
    kp = cls_dir / "survival_cls_key.json"
    if not kp.exists():
        return {}, {}, {}
    key_rows = json.loads(kp.read_text())
    neon_v, opus_v = {}, {}
    for vp in sorted(cls_dir.glob("verdicts_*_neon.json")):
        for row in json.loads(vp.read_text()):
            neon_v[row["failure_id"]] = row
    for vp in sorted(cls_dir.glob("verdicts_*_opus.json")):
        for row in json.loads(vp.read_text()):
            opus_v[row["failure_id"]] = row
    by_sha = {}
    for r in key_rows:
        fid = r["failure_id"]
        pk = f"{r['slot_id']}_{r['model']}"
        by_sha[(pk, r["ckpt_sha"], r["arm"])] = {
            "failure_id": fid,
            "meta": r,
            "neon": neon_v.get(fid),
            "opus": opus_v.get(fid),
        }
    return by_sha, neon_v, opus_v


def load_arm_v():
    cases = {}
    for wave_dir in sorted(glob.glob(str(BASE / "arm_v/main_w*"))):
        wd = Path(wave_dir)
        kp = wd / "arm_v_key.json"
        if not kp.exists():
            continue
        wave = wd.name
        for row in json.loads(kp.read_text()):
            row["wave"] = wave
            cases[row["case_id"]] = {"meta": row, "neon": None, "opus": None}
        for vp in sorted(wd.glob("verdicts_*_neon.json")):
            for row in json.loads(vp.read_text()):
                if row["case_id"] in cases:
                    cases[row["case_id"]]["neon"] = row
        for vp in sorted(wd.glob("verdicts_*_opus.json")):
            for row in json.loads(vp.read_text()):
                if row["case_id"] in cases:
                    cases[row["case_id"]]["opus"] = row
    return cases


def compute_q1_block(rows):
    if not rows:
        return {}
    out = {"n_prs": len(rows)}

    def paired_stat(os_v, rs_v, scale=1.0):
        diffs = [(b - a) * scale for a, b in zip(os_v, rs_v)]
        obs, lo, hi = bootstrap_ci_mean(diffs)
        return {
            "n": len(diffs),
            "orig_mean": round(mean(os_v) * scale, 3),
            "orig_median": round(median(os_v) * scale, 3),
            "orig_sum": round(sum(os_v) * scale, 2),
            "rw_mean": round(mean(rs_v) * scale, 3),
            "rw_median": round(median(rs_v) * scale, 3),
            "rw_sum": round(sum(rs_v) * scale, 2),
            "delta_mean": round(obs, 3),
            "delta_ci95": [round(lo, 3), round(hi, 3)],
            "mde_80pct": round(mde_paired(diffs), 3),
        }

    # Per-PR absolute metrics
    for name, ok, rk in [
        ("tests_per_pr", "orig_tests", "rw_tests"),
        ("lines_per_pr", "orig_lines", "rw_lines"),
        ("own_module_mocks_per_pr", "orig_own_mocks", "rw_own_mocks"),
        ("boundary_fakes_per_pr", "orig_boundary_fakes", "rw_boundary_fakes"),
        ("inline_vi_fn_spy_per_pr", "orig_inline_fn_spy", "rw_inline_fn_spy"),
        ("mocks_strict_per_pr", "orig_mocks_strict", "rw_mocks_strict"),
        ("wall_ms_per_pr", "orig_wall_ms", "rw_wall_ms"),
    ]:
        out[name] = paired_stat([r[ok] for r in rows], [r[rk] for r in rows])

    # Blind-filtered defect catch rate (PRIMARY) + All-valid + Statement-only
    for label, vkey, okey, rkey in [
        ("defect_catch_blind_filtered", "defects_blind_inc", "orig_caught_blind", "rw_caught_blind"),
        ("defect_catch_all_valid", "defects_valid", "orig_caught", "rw_caught"),
        ("defect_catch_statement_only", "defects_stmt_inc", "orig_caught_stmt", "rw_caught_stmt"),
    ]:
        dr = [r for r in rows if r[vkey] and r[vkey] > 0 and r[okey] is not None]
        if dr:
            o_r = [r[okey] / r[vkey] for r in dr]
            rw_r = [r[rkey] / r[vkey] for r in dr]
            st = paired_stat(o_r, rw_r, scale=100.0)
            st["valid_defects_total"] = sum(r[vkey] for r in dr)
            st["orig_caught_total"] = sum(r[okey] for r in dr)
            st["rw_caught_total"] = sum(r[rkey] for r in dr)
            st["prs_rw_gt_orig"] = sum(1 for r in dr if r[rkey] > r[okey])
            st["prs_tie"] = sum(1 for r in dr if r[rkey] == r[okey])
            st["prs_orig_gt_rw"] = sum(1 for r in dr if r[okey] > r[rkey])
            out[label] = st

    # Size-normalized metrics (Requirement #3): per test & per 100 test lines (PR-level bootstrap CIs)
    pt_rows = [r for r in rows if r["orig_tests"] > 0 and r["rw_tests"] > 0]
    if pt_rows:
        out["per_test_normalized"] = {
            "n_prs": len(pt_rows),
            "own_mocks_per_test": paired_stat(
                [r["orig_own_mocks"] / r["orig_tests"] for r in pt_rows],
                [r["rw_own_mocks"] / r["rw_tests"] for r in pt_rows],
            ),
            "boundary_fakes_per_test": paired_stat(
                [r["orig_boundary_fakes"] / r["orig_tests"] for r in pt_rows],
                [r["rw_boundary_fakes"] / r["rw_tests"] for r in pt_rows],
            ),
            "lines_per_test": paired_stat(
                [r["orig_lines"] / r["orig_tests"] for r in pt_rows],
                [r["rw_lines"] / r["rw_tests"] for r in pt_rows],
            ),
            "wall_ms_per_test": paired_stat(
                [r["orig_wall_ms"] / r["orig_tests"] for r in pt_rows],
                [r["rw_wall_ms"] / r["rw_tests"] for r in pt_rows],
            ),
        }
        pt_def = [r for r in pt_rows if r["defects_blind_inc"] and r["orig_caught_blind"] is not None]
        if pt_def:
            out["per_test_normalized"]["blind_defects_caught_per_test"] = paired_stat(
                [r["orig_caught_blind"] / r["orig_tests"] for r in pt_def],
                [r["rw_caught_blind"] / r["rw_tests"] for r in pt_def],
            )

    pl_rows = [r for r in rows if r["orig_lines"] > 0 and r["rw_lines"] > 0]
    if pl_rows:
        out["per_100_lines_normalized"] = {
            "n_prs": len(pl_rows),
            "own_mocks_per_100_lines": paired_stat(
                [100.0 * r["orig_own_mocks"] / r["orig_lines"] for r in pl_rows],
                [100.0 * r["rw_own_mocks"] / r["rw_lines"] for r in pl_rows],
            ),
            "boundary_fakes_per_100_lines": paired_stat(
                [100.0 * r["orig_boundary_fakes"] / r["orig_lines"] for r in pl_rows],
                [100.0 * r["rw_boundary_fakes"] / r["rw_lines"] for r in pl_rows],
            ),
            "tests_per_100_lines": paired_stat(
                [100.0 * r["orig_tests"] / r["orig_lines"] for r in pl_rows],
                [100.0 * r["rw_tests"] / r["rw_lines"] for r in pl_rows],
            ),
        }
        pl_def = [r for r in pl_rows if r["defects_blind_inc"] and r["orig_caught_blind"] is not None]
        if pl_def:
            out["per_100_lines_normalized"]["blind_defects_caught_per_100_lines"] = paired_stat(
                [100.0 * r["orig_caught_blind"] / r["orig_lines"] for r in pl_def],
                [100.0 * r["rw_caught_blind"] / r["rw_lines"] for r in pl_def],
            )

    # Survival per horizon (raw + artifact-adjusted excluding pairs where either arm had harness_or_overlay_artifact)
    for h in ["7d", "14d", "dec19", "tip"]:
        ok_r = [r for r in rows if r[f"surv_{h}_orig"] is not None and r[f"surv_{h}_rw"] is not None]
        if ok_r:
            ov = [1.0 if r[f"surv_{h}_orig"] else 0.0 for r in ok_r]
            rv = [1.0 if r[f"surv_{h}_rw"] else 0.0 for r in ok_r]
            st = paired_stat(ov, rv, scale=100.0)
            st["orig_survived"] = int(sum(ov))
            st["rw_survived"] = int(sum(rv))
            st["both_survived"] = sum(1 for a, b in zip(ov, rv) if a and b)
            st["only_orig_survived"] = sum(1 for a, b in zip(ov, rv) if a and not b)
            st["only_rw_survived"] = sum(1 for a, b in zip(ov, rv) if not a and b)
            st["neither_survived"] = sum(1 for a, b in zip(ov, rv) if not a and not b)
            out[f"survival_{h}"] = st
        if h in ("7d", "14d", "dec19") and ok_r:
            clean_r = [
                r for r in ok_r
                if r.get(f"surv_{h}_orig_cause") != "harness_or_overlay_artifact"
                and r.get(f"surv_{h}_rw_cause") != "harness_or_overlay_artifact"
            ]
            if clean_r:
                ovc = [1.0 if r[f"surv_{h}_orig"] else 0.0 for r in clean_r]
                rvc = [1.0 if r[f"surv_{h}_rw"] else 0.0 for r in clean_r]
                stc = paired_stat(ovc, rvc, scale=100.0)
                stc["excluded_artifact_pairs"] = len(ok_r) - len(clean_r)
                stc["orig_survived"] = int(sum(ovc))
                stc["rw_survived"] = int(sum(rvc))
                stc["orig_causes"] = dict(Counter(r[f"surv_{h}_orig_cause"] for r in clean_r if not r[f"surv_{h}_orig"]))
                stc["rw_causes"] = dict(Counter(r[f"surv_{h}_rw_cause"] for r in clean_r if not r[f"surv_{h}_rw"]))
                # Pure refactoring survival (also treating intended_behavior_change as not-a-refactoring-failure)
                ov_ref = [1.0 if (r[f"surv_{h}_orig"] or r.get(f"surv_{h}_orig_cause") == "intended_behavior_change") else 0.0 for r in clean_r]
                rv_ref = [1.0 if (r[f"surv_{h}_rw"] or r.get(f"surv_{h}_rw_cause") == "intended_behavior_change") else 0.0 for r in clean_r]
                stc["non_intended_change_survival"] = paired_stat(ov_ref, rv_ref, scale=100.0)
                # Strict internals_only failure rate
                ov_int = [1.0 if r.get(f"surv_{h}_orig_cause") == "internals_only" else 0.0 for r in clean_r]
                rv_int = [1.0 if r.get(f"surv_{h}_rw_cause") == "internals_only" else 0.0 for r in clean_r]
                stc["internals_only_failure_rate"] = paired_stat(ov_int, rv_int, scale=100.0)
                out[f"survival_{h}_artifact_adjusted"] = stc

    # Behavior judge
    bj_p = [r for r in rows if r["bj_winner_neon"]]
    if bj_p:
        out["behavior_judge_neon"] = dict(Counter(r["bj_winner_neon"] for r in bj_p))
        ov_p = [r for r in bj_p if r["bj_winner_opus"]]
        if ov_p:
            y1 = [r["bj_winner_neon"] for r in ov_p]
            y2 = [r["bj_winner_opus"] for r in ov_p]
            out["behavior_judge_agreement"] = {
                "n": len(ov_p),
                "exact_agree": sum(1 for a, b in zip(y1, y2) if a == b),
                "exact_pct": round(100.0 * sum(1 for a, b in zip(y1, y2) if a == b) / len(ov_p), 1),
                "kappa": round(cohen_kappa(y1, y2), 3),
            }

    return out


def main():
    sample = json.loads((DATA / "sample_fixed.json").read_text())
    blind_audit = load_blind_defect_audit()
    defects_all = load_defects_eval()
    bj_all = load_behavior_judge()
    surv_all = load_survival()
    surv_cls_by_sha, surv_cls_neon, surv_cls_opus = load_survival_cls()
    arm_v_all = load_arm_v()

    primary_rows = []
    dual_pairs = []

    def build_row(entry, model):
        slot = entry["slot_id"]
        key = f"{slot}_{model}"
        hm_p = BASE / "arm_r/outputs" / key / "harvest_meta.json"
        if not hm_p.exists():
            return None
        hm = json.loads(hm_p.read_text())
        os_ = hm["original_static"]
        rs_ = hm["rewrite_static"]

        om = classify_patch_mocks(BASE / f"arm_r/originals/{slot}/original.patch")
        rm = classify_patch_mocks(BASE / f"arm_r/outputs/{key}/rewrite.patch")

        # Collect any test names that failed on clean after-PR runs (pre-existing flakes / broken commits)
        clean_fail_orig = {n for r in hm.get("original_runs_3x", []) for n in r.get("failed_names", [])}
        clean_fail_rw = {n for r in hm.get("rewrite_runs_3x", []) for n in r.get("failed_names", [])}
        flaky_in_file = clean_fail_orig | clean_fail_rw

        def is_clean_catch(d_obj, side):
            if not d_obj.get(f"{side}_caught"):
                return False
            names = d_obj.get(f"{side}_failed_names", [])
            if not names:
                return bool(d_obj.get(f"{side}_caught"))
            valid_names = [
                n for n in names
                if not n.startswith("NO_JSON")
                and not n.startswith("FILE_ERROR:")
                and n not in flaky_in_file
            ]
            return len(valid_names) > 0

        def is_timeout_inconclusive(d_obj):
            for side in ("orig", "rw"):
                names = d_obj.get(f"{side}_failed_names", [])
                if names and all(n.startswith("NO_JSON") for n in names):
                    return True
            return False

        # Defect eval + blind audit filtering (excluding timeouts, clean-code crashes, and pre-existing flakes)
        de = defects_all.get(key)
        dv = oc = rc = None
        dv_blind = oc_blind = rc_blind = None
        dv_stmt = oc_stmt = rc_stmt = None
        if de:
            dv = oc = rc = 0
            dv_blind = oc_blind = rc_blind = 0
            dv_stmt = oc_stmt = rc_stmt = 0
            for d in de.get("defects", []):
                if not d.get("valid") or is_timeout_inconclusive(d):
                    continue
                oc_c = is_clean_catch(d, "orig")
                rc_c = is_clean_catch(d, "rw")
                dv += 1
                if oc_c: oc += 1
                if rc_c: rc += 1
                aud = blind_audit.get((slot, d["defect_id"]))
                inc = aud["include"] if aud is not None else True
                if inc:
                    dv_blind += 1
                    if oc_c: oc_blind += 1
                    if rc_c: rc_blind += 1
                if aud is not None and aud.get("defined_by_statement") and inc:
                    dv_stmt += 1
                    if oc_c: oc_stmt += 1
                    if rc_c: rc_stmt += 1

        bj = bj_all.get(key, {})
        sv = surv_all.get(key, {}).get("horizons", {})

        def s_ok(h, arm):
            return sv[h][arm].get("survived") if h in sv else None

        def s_st(h, arm):
            return sv[h][arm].get("status") if h in sv else None

        def s_cause(h, arm):
            if h not in sv or sv[h][arm].get("survived") is not False:
                return None
            sha = sv[h].get("ckpt_sha")
            c = surv_cls_by_sha.get((key, sha, arm))
            if c and c["neon"]:
                return c["neon"].get("cause")
            return None

        return {
            "slot_id": slot,
            "pr": entry["pr"],
            "model": model,
            "area": entry["area"],
            "deletion_stratum": entry["deletion_stratum"],
            "mock_stratum": entry["mock_stratum"],
            "has_browser_test": entry["has_browser_test"],
            "deleted_ratio_49319": entry["deleted_ratio_49319"],
            "prod_ok": hm["product_integrity_ok"],
            "orig_tests": os_["added_tests_exact"],
            "rw_tests": rs_["added_tests_exact"],
            "delta_tests": rs_["added_tests_exact"] - os_["added_tests_exact"],
            "orig_lines": os_["added_lines"],
            "rw_lines": rs_["added_lines"],
            "delta_lines": rs_["added_lines"] - os_["added_lines"],
            "orig_own_mocks": om["own_module_mocks"],
            "rw_own_mocks": rm["own_module_mocks"],
            "orig_own_vi_mock": om["own_vi_mock"],
            "rw_own_vi_mock": rm["own_vi_mock"],
            "orig_own_layer_mock": om["own_layer_mock"],
            "rw_own_layer_mock": rm["own_layer_mock"],
            "orig_boundary_fakes": om["boundary_fakes_total"],
            "rw_boundary_fakes": rm["boundary_fakes_total"],
            "orig_inline_fn_spy": om["inline_vi_fn_spy"],
            "rw_inline_fn_spy": rm["inline_vi_fn_spy"],
            "orig_mocks_strict": os_["mocks_in_added"]["strict_mock_total"],
            "rw_mocks_strict": rs_["mocks_in_added"]["strict_mock_total"],
            "orig_browser": os_["has_browser_test"],
            "rw_browser": rs_["has_browser_test"],
            "orig_wall_ms": hm["original_median_wall_ms"],
            "rw_wall_ms": hm["rewrite_median_wall_ms"],
            "orig_fa": hm["original_false_alarms"],
            "rw_fa": hm["rewrite_false_alarms"],
            "orig_base_red": hm["original_base_red"],
            "rw_base_red": hm["rewrite_base_red"],
            "defects_valid": dv,
            "orig_caught": oc,
            "rw_caught": rc,
            "defects_blind_inc": dv_blind,
            "orig_caught_blind": oc_blind,
            "rw_caught_blind": rc_blind,
            "defects_stmt_inc": dv_stmt,
            "orig_caught_stmt": oc_stmt,
            "rw_caught_stmt": rc_stmt,
            "bj_winner_neon": bj.get("neon_winner"),
            "bj_winner_opus": bj.get("opus_winner"),
            "surv_7d_orig": s_ok("plus7d", "original"),
            "surv_7d_rw": s_ok("plus7d", "rewrite"),
            "surv_7d_orig_st": s_st("plus7d", "original"),
            "surv_7d_rw_st": s_st("plus7d", "rewrite"),
            "surv_7d_orig_cause": s_cause("plus7d", "original"),
            "surv_7d_rw_cause": s_cause("plus7d", "rewrite"),
            "surv_14d_orig": s_ok("plus14d", "original"),
            "surv_14d_rw": s_ok("plus14d", "rewrite"),
            "surv_14d_orig_st": s_st("plus14d", "original"),
            "surv_14d_rw_st": s_st("plus14d", "rewrite"),
            "surv_14d_orig_cause": s_cause("plus14d", "original"),
            "surv_14d_rw_cause": s_cause("plus14d", "rewrite"),
            "surv_dec19_orig": s_ok("late_dec19", "original"),
            "surv_dec19_rw": s_ok("late_dec19", "rewrite"),
            "surv_dec19_orig_st": s_st("late_dec19", "original"),
            "surv_dec19_rw_st": s_st("late_dec19", "rewrite"),
            "surv_dec19_orig_cause": s_cause("late_dec19", "original"),
            "surv_dec19_rw_cause": s_cause("late_dec19", "rewrite"),
            "surv_tip_orig": s_ok("tip", "original"),
            "surv_tip_rw": s_ok("tip", "rewrite"),
        }

    for entry in sample["main"]:
        r = build_row(entry, entry["primary_model"])
        if r:
            primary_rows.append(r)
        if entry.get("dual_model"):
            other = "neon" if entry["primary_model"] == "opus" else "opus"
            r2 = build_row(entry, other)
            if r and r2:
                dual_pairs.append((entry["slot_id"], r, r2))

    # Write CSVs
    if primary_rows:
        with open(RESULTS / "arm_r_paired.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(primary_rows[0].keys()))
            w.writeheader()
            w.writerows(primary_rows)

    dual_flat = []
    for slot, r1, r2 in dual_pairs:
        r_op, r_ne = (r1, r2) if r1["model"] == "opus" else (r2, r1)
        dual_flat.append({
            "slot_id": slot,
            "pr": r_op["pr"],
            "area": r_op["area"],
            "orig_tests": r_op["orig_tests"],
            "opus_tests": r_op["rw_tests"],
            "neon_tests": r_ne["rw_tests"],
            "orig_lines": r_op["orig_lines"],
            "opus_lines": r_op["rw_lines"],
            "neon_lines": r_ne["rw_lines"],
            "orig_own_mocks": r_op["orig_own_mocks"],
            "opus_own_mocks": r_op["rw_own_mocks"],
            "neon_own_mocks": r_ne["rw_own_mocks"],
            "orig_boundary_fakes": r_op["orig_boundary_fakes"],
            "opus_boundary_fakes": r_op["rw_boundary_fakes"],
            "neon_boundary_fakes": r_ne["rw_boundary_fakes"],
            "defects_blind_inc": r_op["defects_blind_inc"],
            "orig_caught_blind": r_op["orig_caught_blind"],
            "opus_caught_blind": r_op["rw_caught_blind"],
            "neon_caught_blind": r_ne["rw_caught_blind"],
            "orig_surv_14d": r_op["surv_14d_orig"],
            "opus_surv_14d": r_op["surv_14d_rw"],
            "neon_surv_14d": r_ne["surv_14d_rw"],
            "orig_surv_dec19": r_op["surv_dec19_orig"],
            "opus_surv_dec19": r_op["surv_dec19_rw"],
            "neon_surv_dec19": r_ne["surv_dec19_rw"],
        })
    if dual_flat:
        with open(RESULTS / "dual_model_comparison.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(dual_flat[0].keys()))
            w.writeheader()
            w.writerows(dual_flat)

    # Export defects_eval.csv
    def_csv_rows = []
    prim_keys = {f"{e['slot_id']}_{e['primary_model']}" for e in sample["main"]}
    for key in sorted(k for k in defects_all if k in prim_keys):
        de = defects_all[key]
        for d in de.get("defects", []):
            aud = blind_audit.get((de["slot_id"], d["defect_id"]), {})
            def_csv_rows.append({
                "slot_id": de["slot_id"],
                "pr": de["pr"],
                "model": de["model"],
                "defect_id": d["defect_id"],
                "kind": d["kind"],
                "valid": d["valid"],
                "blind_include": aud.get("include"),
                "defined_by_statement": aud.get("defined_by_statement"),
                "defined_by_product_behavior": aud.get("defined_by_product_behavior"),
                "exclude_reason": aud.get("exclude_reason"),
                "orig_caught": d["orig_caught"],
                "rw_caught": d["rw_caught"],
            })
    if def_csv_rows:
        with open(RESULTS / "defects_eval.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(def_csv_rows[0].keys()))
            w.writeheader()
            w.writerows(def_csv_rows)

    # Export arm_v_verdicts.csv
    av_rows = []
    for cid in sorted(arm_v_all.keys()):
        m = arm_v_all[cid]["meta"]
        nv = arm_v_all[cid]["neon"] or {}
        ov = arm_v_all[cid]["opus"] or {}
        av_rows.append({
            "case_id": cid, "wave": m["wave"], "slot_id": m["slot_id"], "pr": m["pr"],
            "source_kind": m["source_kind"], "deleted_by_49319": m["deleted_by_49319"],
            "area": m["area"], "mock_stratum": m["mock_stratum"], "file": m["file"],
            "test_title": m["test_title"],
            "neon_follows": nv.get("follows_skill"), "neon_status": nv.get("skill_status"),
            "neon_level": nv.get("level_assessment"), "neon_action": nv.get("action"),
            "opus_follows": ov.get("follows_skill"), "opus_status": ov.get("skill_status"),
            "opus_level": ov.get("level_assessment"), "opus_action": ov.get("action"),
        })
    if av_rows:
        with open(RESULTS / "arm_v_verdicts.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(av_rows[0].keys()))
            w.writeheader()
            w.writerows(av_rows)

    if bj_all:
        bj_rows = [bj_all[k] for k in sorted(bj_all.keys())]
        keys = sorted({k for r in bj_rows for k in r.keys()})
        with open(RESULTS / "behavior_judge.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader()
            w.writerows(bj_rows)

    # Export survival_paired.csv (with blind failure causes)
    surv_csv_rows = []
    for key in sorted(surv_all.keys()):
        sv = surv_all[key]
        for hname, hv in sv.get("horizons", {}).items():
            sha = hv.get("ckpt_sha")
            oc = surv_cls_by_sha.get((key, sha, "original"), {})
            rc = surv_cls_by_sha.get((key, sha, "rewrite"), {})
            surv_csv_rows.append({
                "key": key,
                "slot_id": sv.get("slot_id"),
                "pr": sv.get("pr"),
                "model": sv.get("model"),
                "horizon": hname,
                "ckpt_label": hv.get("ckpt_label"),
                "days_after_pr": hv.get("days_after_pr"),
                "orig_status": hv["original"].get("status"),
                "orig_survived": hv["original"].get("survived"),
                "orig_cause_neon": (oc.get("neon") or {}).get("cause"),
                "orig_cause_opus": (oc.get("opus") or {}).get("cause"),
                "orig_placement": json.dumps(hv["original"].get("placement", {})),
                "rw_status": hv["rewrite"].get("status"),
                "rw_survived": hv["rewrite"].get("survived"),
                "rw_cause_neon": (rc.get("neon") or {}).get("cause"),
                "rw_cause_opus": (rc.get("opus") or {}).get("cause"),
                "rw_placement": json.dumps(hv["rewrite"].get("placement", {})),
            })
    if surv_csv_rows:
        with open(RESULTS / "survival_paired.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(surv_csv_rows[0].keys()))
            w.writeheader()
            w.writerows(surv_csv_rows)

    # Export survival_classification.csv
    cls_csv_rows = []
    for (_, _, _), obj in sorted(surv_cls_by_sha.items(), key=lambda kv: kv[1]["failure_id"]):
        m = obj["meta"]
        nv = obj["neon"] or {}
        ov = obj["opus"] or {}
        cls_csv_rows.append({
            "failure_id": obj["failure_id"],
            "slot_id": m["slot_id"],
            "pr": m["pr"],
            "model": m["model"],
            "horizon_first": m["horizon_first"],
            "ckpt_label": m["ckpt_label"],
            "arm": m["arm"],
            "status": m["status"],
            "neon_cause": nv.get("cause"),
            "neon_confidence": nv.get("confidence"),
            "neon_evidence_commit": nv.get("evidence_commit"),
            "opus_cause": ov.get("cause"),
            "opus_confidence": ov.get("confidence"),
        })
    if cls_csv_rows:
        with open(RESULTS / "survival_classification.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(cls_csv_rows[0].keys()))
            w.writeheader()
            w.writerows(cls_csv_rows)

    # ===== SUMMARY JSON =====
    summary = {
        "counts": {
            "primary_arm_r_harvested": len(primary_rows),
            "dual_arm_r_harvested": len(dual_pairs),
            "blind_defect_audit_entries": len(blind_audit),
            "blind_defect_included": sum(1 for v in blind_audit.values() if v.get("include")),
            "blind_defect_excluded": sum(1 for v in blind_audit.values() if not v.get("include")),
            "behavior_judge_neon": sum(1 for r in bj_all.values() if "neon_winner" in r),
            "behavior_judge_opus": sum(1 for r in bj_all.values() if "opus_winner" in r),
            "arm_v_total_cases": len(arm_v_all),
            "arm_v_neon_done": sum(1 for v in arm_v_all.values() if v["neon"]),
            "arm_v_opus_done": sum(1 for v in arm_v_all.values() if v["opus"]),
            "survival_pairs_done": len(surv_all),
            "survival_cls_neon_done": len(surv_cls_neon),
            "survival_cls_opus_done": len(surv_cls_opus),
        },
        "survival_classification": {
            "total_unique_failures": len(surv_cls_neon),
            "by_arm_neon": {
                "original": dict(Counter(
                    obj["neon"]["cause"] for obj in surv_cls_by_sha.values()
                    if obj["meta"]["arm"] == "original" and obj["neon"]
                )),
                "rewrite": dict(Counter(
                    obj["neon"]["cause"] for obj in surv_cls_by_sha.values()
                    if obj["meta"]["arm"] == "rewrite" and obj["neon"]
                )),
            },
            "neon_vs_opus_agreement": (lambda ov: {
                "n": len(ov),
                "exact_agree": sum(1 for o in ov if o["neon"]["cause"] == o["opus"]["cause"]),
                "exact_pct": round(100.0 * sum(1 for o in ov if o["neon"]["cause"] == o["opus"]["cause"]) / len(ov), 1) if ov else None,
                "kappa": round(cohen_kappa([o["neon"]["cause"] for o in ov], [o["opus"]["cause"] for o in ov]), 3) if ov else None,
            })([o for o in surv_cls_by_sha.values() if o["neon"] and o["opus"]]),
        },
        "Q1_all_primary": compute_q1_block(primary_rows),
        "Q1_opus_only": compute_q1_block([r for r in primary_rows if r["model"] == "opus"]),
        "Q1_neon_only": compute_q1_block([r for r in primary_rows if r["model"] == "neon"]),
        "Q1_excl_M35": compute_q1_block([r for r in primary_rows if r["slot_id"] != "M35"]),
    }

    # Dual 8 head-to-head summary
    if dual_flat:
        summary["dual_8_head_to_head"] = {
            "n_prs": len(dual_flat),
            "orig_tests_mean": round(mean([x["orig_tests"] for x in dual_flat]), 2),
            "opus_tests_mean": round(mean([x["opus_tests"] for x in dual_flat]), 2),
            "neon_tests_mean": round(mean([x["neon_tests"] for x in dual_flat]), 2),
            "orig_lines_mean": round(mean([x["orig_lines"] for x in dual_flat]), 1),
            "opus_lines_mean": round(mean([x["opus_lines"] for x in dual_flat]), 1),
            "neon_lines_mean": round(mean([x["neon_lines"] for x in dual_flat]), 1),
            "orig_own_mocks_sum": sum(x["orig_own_mocks"] for x in dual_flat),
            "opus_own_mocks_sum": sum(x["opus_own_mocks"] for x in dual_flat),
            "neon_own_mocks_sum": sum(x["neon_own_mocks"] for x in dual_flat),
            "orig_boundary_fakes_sum": sum(x["orig_boundary_fakes"] for x in dual_flat),
            "opus_boundary_fakes_sum": sum(x["opus_boundary_fakes"] for x in dual_flat),
            "neon_boundary_fakes_sum": sum(x["neon_boundary_fakes"] for x in dual_flat),
            "defects_blind_total": sum(x["defects_blind_inc"] or 0 for x in dual_flat),
            "orig_caught_blind_sum": sum(x["orig_caught_blind"] or 0 for x in dual_flat),
            "opus_caught_blind_sum": sum(x["opus_caught_blind"] or 0 for x in dual_flat),
            "neon_caught_blind_sum": sum(x["neon_caught_blind"] or 0 for x in dual_flat),
            "rows": dual_flat,
        }

    # Q2 Arm V cluster-bootstrapped over PRs
    q2 = {}
    for grp_name, pred in [
        ("orig_all", lambda m: m["source_kind"].startswith("original")),
        ("orig_deleted_49319", lambda m: m["source_kind"].startswith("original") and m["deleted_by_49319"] is True),
        ("orig_kept_49319", lambda m: m["source_kind"].startswith("original") and m["deleted_by_49319"] is False),
        ("rewrite_blind_control", lambda m: m["source_kind"].startswith("rewrite")),
    ]:
        by_pr = defaultdict(list)
        for cid, obj in arm_v_all.items():
            if obj["neon"] and pred(obj["meta"]):
                by_pr[obj["meta"]["slot_id"]].append(obj["neon"])
        if not by_pr:
            continue
        grp_res = {"n_prs": len(by_pr), "n_cases": sum(len(v) for v in by_pr.values())}
        for st in ["demanded", "permitted", "forbidden"]:
            obs, lo, hi, num, den = bootstrap_ci_cluster_prop(by_pr, lambda r, s=st: r["skill_status"] == s)
            grp_res[f"status_{st}"] = {"count": num, "pct": round(100 * obs, 1), "ci95_pct": [round(100 * lo, 1), round(100 * hi, 1)]}
        for ac in ["keep", "rewrite", "merge", "drop"]:
            obs, lo, hi, num, den = bootstrap_ci_cluster_prop(by_pr, lambda r, a=ac: r["action"] == a)
            grp_res[f"action_{ac}"] = {"count": num, "pct": round(100 * obs, 1), "ci95_pct": [round(100 * lo, 1), round(100 * hi, 1)]}
        for fl in ["yes", "partial", "no"]:
            obs, lo, hi, num, den = bootstrap_ci_cluster_prop(by_pr, lambda r, f=fl: r["follows_skill"] == f)
            grp_res[f"follows_{fl}"] = {"count": num, "pct": round(100 * obs, 1), "ci95_pct": [round(100 * lo, 1), round(100 * hi, 1)]}
        q2[grp_name] = grp_res

    av_ov = [obj for obj in arm_v_all.values() if obj["neon"] and obj["opus"]]
    if av_ov:
        ag = {"n": len(av_ov)}
        for field in ["follows_skill", "skill_status", "level_assessment", "action"]:
            y1 = [o["neon"][field] for o in av_ov]
            y2 = [o["opus"][field] for o in av_ov]
            ag[field] = {
                "exact_pct": round(100 * sum(1 for a, b in zip(y1, y2) if a == b) / len(av_ov), 1),
                "kappa": round(cohen_kappa(y1, y2), 3),
            }
        q2["neon_vs_opus_agreement"] = ag
    summary["Q2"] = q2

    # Q3 Mock Analysis (Own-module vs Boundary fakes separated in Arm R + Arm V)
    q3 = {}
    own_mock_prs = [r for r in primary_rows if r["orig_own_mocks"] > 0]
    if own_mock_prs:
        q3["arm_r_own_module_mock_prs"] = {
            "n_prs": len(own_mock_prs),
            "orig_own_mocks_sum": sum(r["orig_own_mocks"] for r in own_mock_prs),
            "rw_own_mocks_sum": sum(r["rw_own_mocks"] for r in own_mock_prs),
            "eliminated_to_zero": sum(1 for r in own_mock_prs if r["rw_own_mocks"] == 0),
            "reduced": sum(1 for r in own_mock_prs if r["rw_own_mocks"] < r["orig_own_mocks"]),
            "same": sum(1 for r in own_mock_prs if r["rw_own_mocks"] == r["orig_own_mocks"]),
            "increased": sum(1 for r in own_mock_prs if r["rw_own_mocks"] > r["orig_own_mocks"]),
        }
    any_mock_prs = [r for r in primary_rows if (r["orig_own_mocks"] + r["orig_boundary_fakes"]) > 0]
    if any_mock_prs:
        q3["arm_r_any_double_prs"] = {
            "n_prs": len(any_mock_prs),
            "orig_own_sum": sum(r["orig_own_mocks"] for r in any_mock_prs),
            "rw_own_sum": sum(r["rw_own_mocks"] for r in any_mock_prs),
            "orig_boundary_sum": sum(r["orig_boundary_fakes"] for r in any_mock_prs),
            "rw_boundary_sum": sum(r["rw_boundary_fakes"] for r in any_mock_prs),
            "orig_inline_fn_sum": sum(r["orig_inline_fn_spy"] for r in any_mock_prs),
            "rw_inline_fn_sum": sum(r["rw_inline_fn_spy"] for r in any_mock_prs),
        }
    av_mock_cases = [o for o in arm_v_all.values() if o["neon"] and o["meta"]["source_kind"].startswith("original") and o["neon"].get("mocks_used")]
    if av_mock_cases:
        repl_counts = Counter()
        disallowed_inst = total_inst = case_all_allowed = case_any_disallowed = 0
        case_primary_repl = Counter()
        for o in av_mock_cases:
            ms = o["neon"]["mocks_used"]
            total_inst += len(ms)
            dis = [m for m in ms if not m.get("allowed_by_skill")]
            disallowed_inst += len(dis)
            for m in ms:
                repl_counts[m.get("replacement", "unknown")] += 1
            if dis:
                case_any_disallowed += 1
                reps = {m.get("replacement") for m in dis}
                for pref in ["real_collaborator", "in_memory_fake", "none_no_mock_needed", "stub_on_owned_wrapper"]:
                    if pref in reps:
                        case_primary_repl[pref] += 1
                        break
            else:
                case_all_allowed += 1
                case_primary_repl["keep_mock_allowed"] += 1
        q3["arm_v_mock_using_orig_cases"] = {
            "n_cases_with_mocks": len(av_mock_cases),
            "case_all_allowed": case_all_allowed,
            "case_any_disallowed": case_any_disallowed,
            "case_primary_replacement": dict(case_primary_repl),
            "total_mock_instances": total_inst,
            "disallowed_mock_instances": disallowed_inst,
            "instance_replacements": dict(repl_counts),
        }
    summary["Q3"] = q3

    # Q4 Predictive Power
    av_orig_by_slot = defaultdict(list)
    for o in arm_v_all.values():
        if o["neon"] and o["meta"]["source_kind"] == "original":
            av_orig_by_slot[o["meta"]["slot_id"]].append(o)
    matched_q4 = []
    for r in primary_rows:
        slot = r["slot_id"]
        if slot not in av_orig_by_slot:
            continue
        cases = av_orig_by_slot[slot]
        matched_q4.append({
            "slot_id": slot,
            "av_has_forbidden": any(c["neon"]["skill_status"] == "forbidden" for c in cases),
            "av_has_disallowed_mock": any(any(not m.get("allowed_by_skill") for m in c["neon"].get("mocks_used", [])) for c in cases),
            "arm_r_reduced_own_mocks": r["rw_own_mocks"] < r["orig_own_mocks"],
            "arm_r_caught_more_defects": ((r["rw_caught_blind"] or 0) - (r["orig_caught_blind"] or 0)) > 0,
            "arm_r_delta_tests": r["delta_tests"],
            "orig_failed_7d": r["surv_7d_orig"] is False,
            "orig_failed_14d": r["surv_14d_orig"] is False,
            "orig_failed_dec19": r["surv_dec19_orig"] is False,
            "orig_failed_14d_clean": (r["surv_14d_orig"] is False and r.get("surv_14d_orig_cause") != "harness_or_overlay_artifact"),
            "orig_clean_14d_denom": (r["surv_14d_orig"] is not None and r.get("surv_14d_orig_cause") != "harness_or_overlay_artifact"),
            "orig_internals_14d": (r.get("surv_14d_orig_cause") == "internals_only"),
            "has_surv_14d": r["surv_14d_orig"] is not None,
            "has_surv_dec19": r["surv_dec19_orig"] is not None,
        })
    if matched_q4:
        def grp_stats(sub):
            n = len(sub)
            if not n:
                return {"n": 0}
            s14 = [x for x in sub if x["has_surv_14d"]]
            s14c = [x for x in sub if x["orig_clean_14d_denom"]]
            s19 = [x for x in sub if x["has_surv_dec19"]]
            return {
                "n": n,
                "arm_r_reduced_own_mocks_pct": round(100 * sum(x["arm_r_reduced_own_mocks"] for x in sub) / n, 1),
                "arm_r_caught_more_defects_pct": round(100 * sum(x["arm_r_caught_more_defects"] for x in sub) / n, 1),
                "mean_delta_tests": round(mean([x["arm_r_delta_tests"] for x in sub]), 2),
                "orig_fail_14d_pct": round(100 * sum(x["orig_failed_14d"] for x in s14) / len(s14), 1) if s14 else None,
                "orig_fail_14d_artifact_adj_pct": round(100 * sum(x["orig_failed_14d_clean"] for x in s14c) / len(s14c), 1) if s14c else None,
                "orig_fail_14d_artifact_adj_n": len(s14c),
                "orig_internals_14d_pct": round(100 * sum(x["orig_internals_14d"] for x in s14c) / len(s14c), 1) if s14c else None,
                "orig_fail_dec19_pct": round(100 * sum(x["orig_failed_dec19"] for x in s19) / len(s19), 1) if s19 else None,
            }
        summary["Q4"] = {
            "matched_prs": len(matched_q4),
            "when_av_flagged_forbidden": grp_stats([x for x in matched_q4 if x["av_has_forbidden"]]),
            "when_av_no_forbidden": grp_stats([x for x in matched_q4 if not x["av_has_forbidden"]]),
            "when_av_flagged_disallowed_mock": grp_stats([x for x in matched_q4 if x["av_has_disallowed_mock"]]),
            "when_av_no_disallowed_mock": grp_stats([x for x in matched_q4 if not x["av_has_disallowed_mock"]]),
        }

    # Subgroups by deletion_stratum, mock_stratum, area
    subgroups = {}
    for field in ["deletion_stratum", "mock_stratum", "area"]:
        subgroups[field] = {}
        for val in sorted({r[field] for r in primary_rows}):
            sub = [r for r in primary_rows if r[field] == val]
            def_s = [r for r in sub if r["defects_blind_inc"] and r["orig_caught_blind"] is not None]
            subgroups[field][val] = {
                "n": len(sub),
                "orig_tests_mean": round(mean([r["orig_tests"] for r in sub]), 2),
                "rw_tests_mean": round(mean([r["rw_tests"] for r in sub]), 2),
                "orig_own_mocks_sum": sum(r["orig_own_mocks"] for r in sub),
                "rw_own_mocks_sum": sum(r["rw_own_mocks"] for r in sub),
                "orig_boundary_fakes_sum": sum(r["orig_boundary_fakes"] for r in sub),
                "rw_boundary_fakes_sum": sum(r["rw_boundary_fakes"] for r in sub),
                "orig_def_blind_pct": round(100 * sum(r["orig_caught_blind"] for r in def_s) / sum(r["defects_blind_inc"] for r in def_s), 1) if def_s else None,
                "rw_def_blind_pct": round(100 * sum(r["rw_caught_blind"] for r in def_s) / sum(r["defects_blind_inc"] for r in def_s), 1) if def_s else None,
            }
    summary["subgroups"] = subgroups

    # Skill rule audit
    rule_orig, rule_rw_ctrl = Counter(), Counter()
    for o in arm_v_all.values():
        if not o["neon"]:
            continue
        is_orig = o["meta"]["source_kind"].startswith("original")
        for br in o["neon"].get("broken_rules", []):
            key_r = f"{br.get('file','SKILL.md')} {br.get('section','?')} {br.get('lines','?')}"
            (rule_orig if is_orig else rule_rw_ctrl)[key_r] += 1
    summary["skill_rule_audit"] = {
        "top_broken_in_original": rule_orig.most_common(25),
        "broken_in_rewrite_controls": rule_rw_ctrl.most_common(25),
    }

    (RESULTS / "analysis_summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary["counts"], indent=2))


if __name__ == "__main__":
    main()
