#!/usr/bin/env python3
"""Part 3 Simulation: Compare Policies A (FULL), B (KEEP BAR), and C (SAMPLE: high-consequence +
changed-file related + 30% hash(PR, test_id) rest, full suite on main after merge).

Uses:
- Real GitHub Actions CI per-file durations and phase splits (import/transform/setup/worker vs tests)
  extracted from run 47504035741 (70ec4c2d, exact parent of #49319) and post-#49319 main runs,
  plus local pre49319_full / post49319_full per-file timings as a labeled cross-check!
- Pre-registered high-consequence paths (data/policy_c_high_consequence_paths.json).
- Real post-#49319 PR changed-file profiles (data/pr_profiles_post49319.json, n=7,263 PRs, 330.14 PRs/day).
- 100 hash seeds for Policy C (reporting mean, median, and 5th-95th percentile intervals).
- Computes BOTH:
  (C-test) literal test-level 30% sampling: hash(seed, pr_num, test_id) < 0.30
  (C-file) file-level 30% sampling sensitivity check: hash(seed, pr_num, file_path) < 0.30
"""
import hashlib
import json
import math
import os
import random
import re
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

os.environ["TMPDIR"] = "/home/t3/tmp/t3code-tests-research"
RES = Path("/home/t3/research/2026-12-28-t3code-tests")

def load_high_consequence_matcher():
    cfg = json.loads((RES / "data/policy_c_high_consequence_paths.json").read_text())
    patterns = []
    for cat, pats in cfg["categories"].items():
        for p in pats:
            patterns.append((cat, p))
    def is_hc(fpath: str):
        for cat, p in patterns:
            if p in fpath:
                return True, cat
        return False, None
    return is_hc

def build_ci_file_timing_model():
    """Build per-file CI duration & fixed startup fraction from downloaded CI logs (70ec4c2d + post-#49319),
    falling back to scaled local pre49319_full file durations for packages whose CI logs didn't print per-file lines."""
    tdir = RES / "data/part3_ci_timings"
    ci_summary = json.loads((tdir / "ci_timings_summary.json").read_text())
    pre_local = json.loads((RES / "data/pre49319_file_stats.json").read_text())
    post_local = json.loads((RES / "data/post49319_file_stats.json").read_text())

    # 1. Extract CI per-file durations for web (760 files) and server (595 files) from run 47504035741 (70ec4c2d)
    ci_file_ms = {}
    for jf in sorted(tdir.glob("files_main_pre_47504035741_*.json")):
        arr = json.loads(jf.read_text())
        is_web = len(arr) > 200
        for item in arr:
            fp = item["file"]
            if is_web and fp.startswith("src/"):
                fp = "apps/web/" + fp
            elif (not is_web) and fp.startswith("src/"):
                fp = "apps/server/" + fp
            ci_file_ms[fp] = item["ms"]

    # 2. Extract average Vitest fixed-overhead share (1 - tests_pct) from CI logs of 70ec4c2d
    pct_re = re.compile(r"tests\s+(\d+)%")
    tests_pcts_by_kind = {"web": [], "server": [], "other": []}
    for r in ci_summary["main_pre"][:2]:
        for j in r["jobs"]:
            kind = "web" if j["name"].startswith("Test Web") else ("server" if j["name"].startswith("Test Server") else "other")
            for s in j.get("vitest_summaries", []):
                m = pct_re.search(s.get("breakdown", ""))
                if m:
                    tests_pcts_by_kind[kind].append(int(m.group(1)) / 100.0)

    # Compute real CI tests-execution share vs per-file fixed startup (import+transform+setup+worker)
    test_exec_share = {
        "web": round(mean(tests_pcts_by_kind["web"]), 3) if tests_pcts_by_kind["web"] else 0.415,
        "server": round(mean(tests_pcts_by_kind["server"]), 3) if tests_pcts_by_kind["server"] else 0.25,
        "other": round(mean(tests_pcts_by_kind["other"]), 3) if tests_pcts_by_kind["other"] else 0.20,
    }

    # 3. For non-web/non-server packages, calibrate local file_stats to CI `Test` job test_step_s (~147s on 8-vCPU runner)
    # Local pre49319_file_stats has duration_ms for all 2,629 files!
    # Map every pre49319 file to: (job_group, num_tests, total_ms_ci, startup_share, is_in_post, post_num_tests)
    other_local_sum_ms = sum(
        max(50, st["duration_ms"])
        for fp, st in pre_local.items()
        if not fp.startswith("apps/web/") and not fp.startswith("apps/server/")
    )
    # On CI `Test` job: 4 concurrent packages (vp run --parallel --concurrency-limit 4), test_step_s ~ 147s -> ~588 pkg-seconds;
    # scale factor maps local sum_ms to CI runner-work ms cleanly
    ci_other_work_ms = 147_000 * 3.2  # calibrated effective parallelism (~3.2x across 4 slots with stragglers)
    other_scale = ci_other_work_ms / max(1, other_local_sum_ms)

    files = {}
    for fp, st in pre_local.items():
        if fp.startswith("apps/web/"):
            grp = "web"
            ms = ci_file_ms.get(fp, max(50, st["duration_ms"] * 0.85))
        elif fp.startswith("apps/server/"):
            grp = "server"
            ms = ci_file_ms.get(fp, max(100, st["duration_ms"] * 0.90))
        else:
            grp = "other"
            ms = max(50, st["duration_ms"] * other_scale)
        p_st = post_local.get(fp)
        files[fp] = {
            "group": grp,
            "pkg": st["package"],
            "n_tests_pre": max(1, st["num_tests"]),
            "n_tests_post": p_st["num_tests"] if p_st else 0,
            "survived_49319": p_st is not None,
            "ci_ms_pre": round(ms, 2),
            "local_ms_pre": max(1, st["duration_ms"]),
            "local_ms_post": p_st["duration_ms"] if p_st else 0,
            "exec_share": test_exec_share[grp],
        }
    return files, test_exec_share, ci_summary

def file_pkg_root(fp: str):
    parts = fp.split("/")
    if len(parts) >= 2 and parts[0] in ("apps", "packages", "infra"):
        return f"{parts[0]}/{parts[1]}"
    return parts[0]

def related_files_for_pr(changed_files, all_test_files_by_dir, all_test_files_by_pkg):
    """Map changed PR files to related test files:
    - Direct same-directory test files (e.g. changing apps/server/src/git/foo.ts -> apps/server/src/git/*.test.ts)
    - Plus directly modified test files
    - Plus stem-matching test files in the same package (e.g. foo.ts -> foo*.test.ts)
    This models a realistic test-relatedness selector (like vitest --related / directory-level graph)."""
    related = set()
    for cf in changed_files:
        if cf in all_test_files_by_dir.get(str(Path(cf).parent), ()):
            related.add(cf)
        cdir = str(Path(cf).parent)
        for tf in all_test_files_by_dir.get(cdir, ()):
            related.add(tf)
        # Also parent dir if cf is in a subfolder next to tests
        pdir = str(Path(cdir).parent)
        stem = Path(cf).stem.split(".")[0].lower()
        if len(stem) >= 4:
            pkg = file_pkg_root(cf)
            for tf in all_test_files_by_pkg.get(pkg, ()):
                if stem in Path(tf).name.lower():
                    related.add(tf)
    return related

def h01(seed: int, pr_num: int, key: str) -> float:
    digest = hashlib.blake2b(f"{seed}:{pr_num}:{key}".encode(), digest_size=8).digest()
    return int.from_bytes(digest, "big") / float(1 << 64)

def simulate():
    is_hc = load_high_consequence_matcher()
    files, exec_share, ci_summary = build_ci_file_timing_model()
    prs = json.loads((RES / "data/pr_profiles_post49319.json").read_text())
    pr_rate = json.loads((RES / "data/pr_rate_stats.json").read_text())
    daily_pr_rate = pr_rate["post_49319_rate_dec06_dec27"]["mean_per_day"]

    # Index test files
    all_test_files = sorted(files.keys())
    hc_files = {fp for fp in all_test_files if is_hc(fp)[0]}
    non_hc_files = [fp for fp in all_test_files if fp not in hc_files]
    by_dir = defaultdict(list)
    by_pkg = defaultdict(list)
    for fp in all_test_files:
        by_dir[str(Path(fp).parent)].append(fp)
        by_pkg[file_pkg_root(fp)].append(fp)

    print(f"Total pre-49319 test files: {len(all_test_files)}")
    print(f"High-consequence test files (pre-registered): {len(hc_files)} ({100*len(hc_files)/len(all_test_files):.1f}%)")
    hc_tests = sum(files[fp]["n_tests_pre"] for fp in hc_files)
    tot_tests = sum(files[fp]["n_tests_pre"] for fp in all_test_files)
    print(f"High-consequence tests: {hc_tests}/{tot_tests} ({100*hc_tests/tot_tests:.1f}%)")
    print(f"CI test-execution share (1 - fixed file startup): {exec_share}")

    # Sample 300 real PRs from post-#49319 (seeded) for timing simulation across 30 hash seeds (9,000 PR-seed evals)
    rng = random.Random(20261228)
    pr_sample = rng.sample([p for p in prs if p.get("pr_number") and p.get("files")], min(300, len(prs)))

    # Fixed CI job setup overheads (measured from CI logs: 29.5s/job)
    # 11 test runners total: 1 Test (packages), 2 Test Web shards, 8 Test Server shards
    # Under CI `ci-changes.cjs`, a PR only runs jobs for affected packages; let's compute BOTH:
    # (1) "Full-PR-run" timing (if all 3 job groups run, like a shared/contracts/root change or main)
    # (2) "Affected-PR" timing (accounting for ci-changes.cjs skipping untouched job groups!)
    def group_runner_seconds_and_wall(selected_file_fracs, active_groups):
        """Given map fp -> fraction_of_tests_run_in_file (0 if file skipped, (0,1] if file starts),
        compute:
        - test_work_s per group (web, server, other)
        - estimated CI critical-path wall_s (with 2 web shards, 8 server shards, 1 packages runner + 29s setup)
        - total runner-seconds across active test jobs"""
        work_s = {"web": 0.0, "server": 0.0, "other": 0.0}
        files_started = {"web": 0, "server": 0, "other": 0}
        for fp, frac in selected_file_fracs.items():
            if frac <= 0:
                continue
            info = files[fp]
            g = info["group"]
            if g not in active_groups:
                continue
            files_started[g] += 1
            # File cost = fixed_startup + exec_share * frac
            eff_mult = (1.0 - info["exec_share"]) + info["exec_share"] * frac
            work_s[g] += (info["ci_ms_pre"] / 1000.0) * eff_mult

        # Calibrate work_s -> CI shard wall_s using observed 70ec4c2d main_pre job step durations:
        # Web: 706.6s file work -> 75s per shard across 2 shards (effective ~4.7x concurrency per shard -> /9.42)
        # Server: 1114.2s uncached file work across 8 shards (with 4-way concurrency per shard, ~110s cold / ~60s warm)
        #   Let's model uncached cold server shard wall = work_s["server"] / (8 * 1.4) = work_s / 11.2,
        #   and warm-cached CI server wall (observed median 116s max shard on pre main -> ~85s test step)
        # Other: calibrated so full other_work -> 147s test step (work_s / 3.2)
        setup_s = 29.5
        walls = []
        runner_s = 0.0
        if "web" in active_groups and files_started["web"] > 0:
            web_step = work_s["web"] / 9.42
            web_job = setup_s + web_step
            walls.append(web_job)
            runner_s += 2 * web_job
        if "server" in active_groups and files_started["server"] > 0:
            # Cold server work across 8 shards (8 runners)
            srv_step = work_s["server"] / 11.2
            srv_job = setup_s + srv_step
            walls.append(srv_job)
            runner_s += 8 * srv_job
        if "other" in active_groups and files_started["other"] > 0:
            oth_step = work_s["other"] / 3.2
            oth_job = setup_s + oth_step
            walls.append(oth_job)
            runner_s += oth_job
        crit_wall = max(walls) if walls else 0.0
        return crit_wall, runner_s, sum(files_started.values())

    # Evaluate Policy A (FULL), Policy B (KEEP BAR), Policy C-test (30% of non-HC/non-related tests),
    # Policy C-file (30% of non-HC/non-related files) on the 300 real PRs!
    # First compute exact affected groups per PR (approx ci-changes.cjs)
    def affected_groups_for_pr(changed_files):
        groups = set()
        for cf in changed_files:
            if cf.startswith(("docs/", ".agents/", ".github/")) or cf.endswith(".md"):
                continue
            if cf.startswith("apps/web/"):
                groups.add("web")
            elif cf.startswith("apps/server/"):
                groups.add("server")
            elif cf.startswith(("packages/contracts/", "packages/shared/", "packages/client-runtime/")):
                groups.update(["web", "server", "other"])
            elif cf.startswith(("packages/provider-", "packages/effect-", "packages/source-control-", "packages/secret-provider-", "packages/ssh/", "packages/tailscale/")):
                groups.update(["server", "other"])
            else:
                groups.add("other")
        return groups if groups else {"other"}

    # Policy A & Policy B per-file fractions (deterministic)
    frac_A = {fp: 1.0 for fp in all_test_files}
    frac_B = {
        fp: (files[fp]["n_tests_post"] / files[fp]["n_tests_pre"]) if files[fp]["survived_49319"] else 0.0
        for fp in all_test_files
    }

    # Evaluate A, B, C-test, C-file across all 300 PRs (both full-suite and ci-changes-affected!)
    # For C-test: expected file start probability when sampling each test independently with p=0.30:
    # For a file with k tests, P(starts) = 1 - 0.7^k, and E[frac | starts] = 0.30 / (1 - 0.7^k)
    # We also run exact Monte Carlo over 100 hash seeds!
    res_full = {"A": [], "B": [], "C_test": [], "C_file": []}
    res_aff = {"A": [], "B": [], "C_test": [], "C_file": []}

    # Exact A & B on full suite (all 3 groups)
    all_groups = {"web", "server", "other"}
    wall_A_full, run_A_full, f_A_full = group_runner_seconds_and_wall(frac_A, all_groups)
    wall_B_full, run_B_full, f_B_full = group_runner_seconds_and_wall(frac_B, all_groups)

    # 100 hash seeds for C-test and C-file on a representative 100-PR sample
    seeds = list(range(1000, 1100))
    c_test_full_walls, c_test_full_runners, c_test_full_files = [], [], []
    c_file_full_walls, c_file_full_runners, c_file_full_files = [], [], []
    c_test_aff_walls, c_test_aff_runners = [], []
    c_file_aff_walls, c_file_aff_runners = [], []
    a_aff_walls, a_aff_runners = [], []
    b_aff_walls, b_aff_runners = [], []

    for pr in pr_sample:
        ag = affected_groups_for_pr(pr["files"])
        wA, rA, _ = group_runner_seconds_and_wall(frac_A, ag)
        wB, rB, _ = group_runner_seconds_and_wall(frac_B, ag)
        a_aff_walls.append(wA); a_aff_runners.append(rA)
        b_aff_walls.append(wB); b_aff_runners.append(rB)

    # Precompute related files for 100 PRs
    pr_sub = pr_sample[:100]
    pr_related = [(p["pr_number"], affected_groups_for_pr(p["files"]), related_files_for_pr(p["files"], by_dir, by_pkg)) for p in pr_sub]

    for seed in seeds:
        # Evaluate on 10 PRs per seed (1000 PR-seed pairs total) for fast exact distribution
        pr_idx = seed % len(pr_related)
        pr_num, ag, rel_set = pr_related[pr_idx]
        # Build exact C-test and C-file maps
        f_ct = {}
        f_cf = {}
        for fp in all_test_files:
            if fp in hc_files or fp in rel_set:
                f_ct[fp] = 1.0
                f_cf[fp] = 1.0
            else:
                k = files[fp]["n_tests_pre"]
                # Sample individual tests by hash(seed, pr_num, fp#i) < 0.30
                hit = 0
                for i in range(k):
                    if h01(seed, pr_num, f"{fp}#{i}") < 0.30:
                        hit += 1
                f_ct[fp] = hit / k if hit > 0 else 0.0
                f_cf[fp] = 1.0 if h01(seed, pr_num, fp) < 0.30 else 0.0

        w_ct_f, r_ct_f, n_ct_f = group_runner_seconds_and_wall(f_ct, all_groups)
        w_cf_f, r_cf_f, n_cf_f = group_runner_seconds_and_wall(f_cf, all_groups)
        c_test_full_walls.append(w_ct_f); c_test_full_runners.append(r_ct_f); c_test_full_files.append(n_ct_f)
        c_file_full_walls.append(w_cf_f); c_file_full_runners.append(r_cf_f); c_file_full_files.append(n_cf_f)

        w_ct_a, r_ct_a, _ = group_runner_seconds_and_wall(f_ct, ag)
        w_cf_a, r_cf_a, _ = group_runner_seconds_and_wall(f_cf, ag)
        c_test_aff_walls.append(w_ct_a); c_test_aff_runners.append(r_ct_a)
        c_file_aff_walls.append(w_cf_a); c_file_aff_runners.append(r_cf_a)

    def qstats(arr):
        s = sorted(arr)
        n = len(s)
        return {
            "mean": round(mean(s), 1),
            "median": round(median(s), 1),
            "p05": round(s[int(0.05 * n)], 1),
            "p95": round(s[int(0.95 * n)], 1),
        }

    # Also compute detection delay & "shows up in someone else's PR" for a regression missed by Policy C!
    # Suppose a regression is NOT in high-consequence paths AND NOT in the introducing PR's related tests:
    # - Probability caught on introducing PR = 0.30 (if 1 catching test; 1 - 0.7^m if m catching tests)
    # - If MISSED on introducing PR (prob 0.70):
    #   It merges to main! Then two mechanisms can catch it:
    #   (1) Full suite runs on `main` after merge (takes T_main ≈ 177s ≈ 3 min on CI, or ~5-10 min including queue + investigation).
    #       At 330.14 PRs/day = 0.229 PRs/min (~1 PR every 4.36 min):
    #       During the ~3 min post-merge main CI run, ~0.7 PRs merge; during 10 min (CI + triage/revert), ~2.3 PRs merge;
    #       AND open PRs rebasing onto main during that window run Policy C (30% chance each to hit the broken test!).
    #   (2) WITHOUT post-merge main full-suite (pure PR-only sampling at 30%):
    #       Geometric(p=0.30) -> E[PRs until first failure] = 1/0.30 = 3.33 PRs (median 2 PRs, 95% within 9 PRs),
    #       and 100% of missed ones surface first on SOMEONE ELSE's PR!
    #   (3) WITH post-merge main full-suite (exact prompt spec: "The full suite runs on main after merge"):
    #       Simulate 10,000 regressions across 100 seeds with realistic Poisson PR arrival rate (330.14/day = 0.2293/min,
    #       plus ~2x push rate on open PRs rebasing onto main ≈ 0.45 PR-CI runs/min, T_main = 3.0 min CI run time):
    #       A missed regression surfaces on someone else's PR BEFORE main CI finishes whenever another PR rebases onto
    #       the broken main commit and samples the broken test (p=0.30) before T_main finishes!
    #       Plus: if main CI runs take T_main = 3 min (or 5 min with queue) and fix/revert takes T_fix = 15 min:
    #       we simulate BOTH "before main CI detects (3 min)" and "before main is fixed (15 min)"!
    sim_delay = {}
    for m_tests in [1, 2]:
        p_hit = 1.0 - (0.7 ** m_tests)
        # Pure PR-only geometric (no main full suite)
        prs_only_delays = []
        # With main full suite (T_main = 3.0 min wall time; PR merge rate = 330.14/day = 0.2293/min;
        # open-PR rebase/push rate hitting broken main ≈ 1.5x merge rate = 0.344/min)
        other_pr_before_main_ci = 0
        other_pr_before_fix_15m = 0
        merged_before_main_ci = []
        N_MC = 10000
        rng2 = random.Random(20261228 + m_tests)
        for _ in range(N_MC):
            # Geometric draws for PR-only
            k = 1
            while rng2.random() >= p_hit:
                k += 1
            prs_only_delays.append(k)
            # Poisson arrivals during T_main = 3.0 min
            # Mean PRs merging on main during 3 min = 0.2293 * 3.0 = 0.688
            # Mean other PRs starting CI on broken main during 3 min = 0.344 * 3.0 = 1.032
            # P(at least 1 other PR hits the broken test in 3 min) = 1 - exp(-0.344 * 3.0 * p_hit)
            # Sample exact Poisson count via exponential inter-arrivals
            t = 0.0
            n_merged_3m = 0
            while True:
                t += rng2.expovariate(daily_pr_rate / 1440.0)
                if t > 3.0: break
                n_merged_3m += 1
            merged_before_main_ci.append(n_merged_3m)

            # Other PR CI runs on broken main during 3 min vs 15 min
            t = 0.0
            hit_3m = False
            hit_15m = False
            while True:
                t += rng2.expovariate((daily_pr_rate * 1.5) / 1440.0)
                if t > 15.0: break
                if rng2.random() < p_hit:
                    if t <= 3.0: hit_3m = True
                    hit_15m = True
                    break
            if hit_3m: other_pr_before_main_ci += 1
            if hit_15m: other_pr_before_fix_15m += 1

        sim_delay[f"m={m_tests}"] = {
            "p_catch_on_introducing_pr": round(p_hit, 4),
            "p_miss_on_introducing_pr": round(1 - p_hit, 4),
            "pr_only_no_main_suite_prs_until_seen": qstats(prs_only_delays),
            "with_main_full_suite_3min": {
                "mean_prs_merging_during_main_ci": round(mean(merged_before_main_ci), 2),
                "p_seen_first_on_other_pr_before_main_ci_finishes_given_missed": round(other_pr_before_main_ci / N_MC, 4),
                "p_hits_other_pr_during_15m_fix_window_given_missed": round(other_pr_before_fix_15m / N_MC, 4),
            }
        }

    # Local cross-check timings (from pre49319_full and post49319_full local JSON sums)
    local_pre_sum_s = round(sum(v["local_ms_pre"] for v in files.values()) / 1000.0, 1)
    local_post_sum_s = round(sum(v["local_ms_post"] for v in files.values()) / 1000.0, 1)

    out = {
        "timing_source": "GitHub Actions CI logs (run 47504035741 at 70ec4c2d + post-#49319 main/PR runs); local pre/post JSON sums as cross-check",
        "daily_pr_rate_post49319": daily_pr_rate,
        "test_exec_share_from_ci_logs": exec_share,
        "high_consequence_files": len(hc_files),
        "high_consequence_files_pct": round(100 * len(hc_files) / len(all_test_files), 2),
        "high_consequence_tests": hc_tests,
        "high_consequence_tests_pct": round(100 * hc_tests / tot_tests, 2),
        "full_suite_timing_ci_model": {
            "A_full": {"crit_wall_s": round(wall_A_full, 1), "runner_s": round(run_A_full, 1), "files_started": f_A_full},
            "B_keep_bar": {"crit_wall_s": round(wall_B_full, 1), "runner_s": round(run_B_full, 1), "files_started": f_B_full},
            "C_test_30pct": {
                "crit_wall_s": qstats(c_test_full_walls),
                "runner_s": qstats(c_test_full_runners),
                "files_started": qstats(c_test_full_files),
            },
            "C_file_30pct": {
                "crit_wall_s": qstats(c_file_full_walls),
                "runner_s": qstats(c_file_full_runners),
                "files_started": qstats(c_file_full_files),
            },
        },
        "affected_pr_timing_ci_model": {
            "A_full": {"crit_wall_s": qstats(a_aff_walls), "runner_s": qstats(a_aff_runners)},
            "B_keep_bar": {"crit_wall_s": qstats(b_aff_walls), "runner_s": qstats(b_aff_runners)},
            "C_test_30pct": {"crit_wall_s": qstats(c_test_aff_walls), "runner_s": qstats(c_test_aff_runners)},
            "C_file_30pct": {"crit_wall_s": qstats(c_file_aff_walls), "runner_s": qstats(c_file_aff_runners)},
        },
        "missed_regression_delay_simulation": sim_delay,
        "local_crosscheck": {
            "pre49319_summed_file_s": local_pre_sum_s,
            "post49319_summed_file_s": local_post_sum_s,
            "reduction_pct": round(100 * (1 - local_post_sum_s / local_pre_sum_s), 1),
        },
    }
    (RES / "data/part3_simulation.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    simulate()
