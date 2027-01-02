#!/usr/bin/env python3
"""Evaluate survival of Original vs Rewritten test sets on later origin/main checkpoints
(+7d, +14d, late_dec19 pre-#64051, and tip 2026-12-28).
Resumable (checkpoints after every PR), writes a marker file on completion or failure,
uses shared weekly checkpoints (git archive + vp i once per ckpt) under machine-run,
and evaluates BOTH Original and Rewrite on the exact same later commit with identical
helper files available."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
from collections import defaultdict
from pathlib import Path

os.environ["TMPDIR"] = "/home/t3/tmp/test-authoring-exp"
sys.path.insert(0, "/home/t3/research/2026-12-28-test-authoring-rewrite/scripts")
from harvest_arm_r import pkg_of

BASE = Path("/home/t3/research/2026-12-28-test-authoring-rewrite")
SCRIPTS = BASE / "scripts"
DATA = BASE / "data"
MACHINE_RUN = str(SCRIPTS / "machine-run")
RUN_ISO = str(SCRIPTS / "run_isolated.sh")

CHECKPOINTS = [
    ("2026-11-01", "8760d063e903406c8e8f695b0852c0a15fc1e00f", 1793531111),
    ("2026-11-08", "af65a55dc77f7a2adaae28a9a80032a2f4d61da1", 1794137659),
    ("2026-11-15", "649d9fc1ab16fd28f8d927155c4315ab8034963a", 1794743174),
    ("2026-11-22", "a35b3ca9f0237f0e6ecb8d2141fcf5d6cced5ff6", 1795348606),
    ("2026-11-29", "9677111b7495cffa3673599e6ff871eabd994fcc", 1795953404),
    ("2026-12-05", "70ec4c2d737917b35b24889435c2747e86301fc3", 1796462625),
    ("2026-12-12", "2eca90e084b14975f8f2aae2bf84c0ddd6bf690b", 1797076340),
    ("2026-12-19", "b3f115b2e4f6b78da8e29c29fa66630f6162ad82", 1797681512),
    ("2026-12-28", "ca46f7bd7b5bd49a0fb9e95645282d76dec63ded", 1798470923),
]

def pick_horizons(pr_ts: int):
    h7 = next((c for c in CHECKPOINTS if c[2] >= pr_ts + 7 * 86400), CHECKPOINTS[-1])
    h14 = next((c for c in CHECKPOINTS if c[2] >= pr_ts + 14 * 86400 and c[2] > h7[2]), CHECKPOINTS[-1])
    hpre64051 = CHECKPOINTS[-2]  # 2026-12-19, pre-#64051 contracts barrel removal
    htip = CHECKPOINTS[-1]       # 2026-12-28
    out = {"plus7d": h7, "plus14d": h14}
    if hpre64051[2] > h14[2]:
        out["late_dec19"] = hpre64051
    elif hpre64051[2] == h14[2]:
        out["late_dec19"] = hpre64051
    out["tip"] = htip
    return out

def git_show_opt(sha: str, rel: str):
    r = subprocess.run(["git", "show", f"{sha}:{rel}"], capture_output=True)
    return r.stdout if r.returncode == 0 else None

def setup_checkpoint_dir(ckpt_dir: Path, ckpt_sha: str, ckpt_label: str):
    marker = ckpt_dir / ".ckpt_ready.json"
    if marker.exists():
        info = json.loads(marker.read_text())
        if info.get("sha") == ckpt_sha and (ckpt_dir / "node_modules").exists():
            return
    if ckpt_dir.exists():
        shutil.rmtree(ckpt_dir)
    ckpt_dir.mkdir(parents=True)
    p1 = subprocess.Popen(["git", "archive", ckpt_sha], stdout=subprocess.PIPE)
    p2 = subprocess.Popen(["tar", "-x", "-C", str(ckpt_dir)], stdin=p1.stdout)
    p1.stdout.close()
    assert p2.wait() == 0 and p1.wait() == 0

    r = subprocess.run([
        "python3", MACHINE_RUN, "--label", f"surv-vpi-{ckpt_label}", "--",
        "timeout", "-k", "15", "240", RUN_ISO,
        "vp", "i", "--frozen-lockfile", "--",
        "--store-dir", "/home/t3/.local/share/pnpm/store/v11", "--prefer-offline"
    ], cwd=str(ckpt_dir), capture_output=True, text=True)
    if r.returncode != 0:
        r = subprocess.run([
            "python3", MACHINE_RUN, "--label", f"surv-vpi-{ckpt_label}-net", "--",
            "timeout", "-k", "15", "300", RUN_ISO,
            "vp", "i", "--frozen-lockfile", "--",
            "--store-dir", "/home/t3/.local/share/pnpm/store/v11"
        ], cwd=str(ckpt_dir), capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"vp i failed at {ckpt_label}: {r.stderr[-600:]}")
    marker.write_text(json.dumps({"label": ckpt_label, "sha": ckpt_sha}))

def dedupe_imports(text: str) -> str:
    seen_imports = set()
    deduped = []
    for ln in text.splitlines():
        stripped = ln.strip()
        if stripped.startswith("import ") and stripped.endswith(";"):
            if stripped in seen_imports:
                continue
            seen_imports.add(stripped)
        deduped.append(ln)
    return "\n".join(deduped) + "\n"

def place_suite_files(ckpt_dir: Path, ckpt_sha: str, parent_sha: str, pr_sha: str, arm: str, suite_files_root: Path, rel_files: list[str]):
    """Symmetrically place PR-era test code onto ckpt_dir while preserving ckpt's
    non-conflicting shared harness/helper updates for BOTH Original and Rewrite:
    - Existing file (present in parent & ckpt):
        * Original uses base=parent (so later human repairs to Original's own test lines
          conflict and --theirs restores verbatim PR-era Original tests while keeping ckpt's
          updated harness).
        * Rewrite uses base=pr_sha (so ckpt's post-PR harness updates merge cleanly and
          only Original's test block is replaced by Rewrite's test block; --theirs resolves
          any adjacent test hunk conflict while preserving ckpt's top-of-file harness).
    - New file (absent in parent) or deleted in ckpt: direct verbatim placement."""
    backups = {}
    modes = {}
    for rel in rel_files:
        dst = ckpt_dir / rel
        ckpt_bytes = dst.read_bytes() if dst.exists() else None
        backups[rel] = ckpt_bytes
        suite_bytes = (suite_files_root / rel).read_bytes()
        parent_bytes = git_show_opt(parent_sha, rel)
        base_bytes = parent_bytes if arm == "original" else git_show_opt(pr_sha, rel)

        if ckpt_bytes is not None and parent_bytes is not None and base_bytes is not None:
            with tempfile.TemporaryDirectory(dir="/home/t3/tmp/test-authoring-exp") as td:
                f_ours = Path(td) / "ours"
                f_base = Path(td) / "base"
                f_theirs = Path(td) / "theirs"
                f_ours.write_bytes(ckpt_bytes)
                f_base.write_bytes(base_bytes)
                f_theirs.write_bytes(suite_bytes)
                mr = subprocess.run(
                    ["git", "merge-file", "-p", str(f_ours), str(f_base), str(f_theirs)],
                    capture_output=True
                )
                if mr.returncode == 0:
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_text(dedupe_imports(mr.stdout.decode("utf-8", errors="replace")))
                    modes[rel] = "merged_3way_clean"
                    continue
                # Resolve hunk conflicts in favor of PR-era suite tests while keeping ckpt's non-conflicting harness updates
                mr_t = subprocess.run(
                    ["git", "merge-file", "-p", "--theirs", str(f_ours), str(f_base), str(f_theirs)],
                    capture_output=True
                )
                if mr_t.returncode == 0:
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_text(dedupe_imports(mr_t.stdout.decode("utf-8", errors="replace")))
                    modes[rel] = "merged_3way_theirs"
                    continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(suite_bytes)
        if parent_bytes is None:
            modes[rel] = "new_file_placed"
        else:
            modes[rel] = "overlay_deleted_in_ckpt" if ckpt_bytes is None else "overlay_fallback"
    return backups, modes

def restore_suite_files(ckpt_dir: Path, backups: dict):
    for rel, raw in backups.items():
        dst = ckpt_dir / rel
        if raw is None:
            if dst.exists():
                dst.unlink()
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(raw)

def run_and_filter_suite(ckpt_dir: Path, rel_files: list[str], target_fullnames: list[str], target_titles: list[str], label: str, tmp_dir: Path):
    by_pkg = defaultdict(list)
    for rf in rel_files:
        pkg, inner = pkg_of(rf)
        by_pkg[pkg].append(inner)

    full_set = set(target_fullnames or [])
    title_set = set(target_titles or [])
    has_targets = bool(full_set or title_set)

    matched_passed = 0
    matched_failed = 0
    matched_titles_seen = set()
    failed_details = []
    file_errors = []
    all_file_tests_total = 0
    all_file_tests_failed = 0

    for pkg, inners in by_pkg.items():
        if not (ckpt_dir / pkg).exists():
            file_errors.append(f"PACKAGE_MISSING: {pkg}")
            continue
        groups = []
        if pkg == "apps/web":
            bf = [x for x in inners if ".browser.test." in x]
            uf = [x for x in inners if ".browser.test." not in x]
            if uf: groups.append((["--project", "unit"], uf, "unit"))
            if bf: groups.append((["--project", "browser"], bf, "browser"))
        else:
            groups.append(([], inners, "default"))

        for extra, files_g, gname in groups:
            jpath = tmp_dir / f"{label}_{pkg.replace('/','_')}_{gname}.json"
            if jpath.exists():
                jpath.unlink()
            cmd = [
                "python3", MACHINE_RUN, "--label", f"surv-{label}", "--",
                "timeout", "-k", "15", "240", RUN_ISO,
                "vp", "test", "run", "--maxWorkers=4", "--testTimeout=20000", "--hookTimeout=20000",
                "--reporter=json", f"--outputFile={jpath}",
            ] + extra + files_g
            proc = subprocess.run(cmd, cwd=str(ckpt_dir / pkg), capture_output=True, text=True)
            if jpath.exists() and jpath.stat().st_size > 0:
                data = json.loads(jpath.read_text())
                for tr in data.get("testResults", []):
                    assertions = tr.get("assertionResults", [])
                    if tr.get("status") == "failed" and not assertions:
                        file_errors.append((tr.get("message") or "file load error")[:800])
                        continue
                    for a in assertions:
                        all_file_tests_total += 1
                        if a.get("status") == "failed":
                            all_file_tests_failed += 1
                        title = a.get("title") or ""
                        full = a.get("fullName") or ""
                        if not has_targets:
                            is_target = True
                        elif full_set:
                            is_target = (full in full_set) or (title in title_set)
                        else:
                            is_target = (title in title_set) or any(t in full for t in title_set)
                        if is_target:
                            matched_titles_seen.add(full or title)
                            if a.get("status") == "passed":
                                matched_passed += 1
                            elif a.get("status") == "failed":
                                matched_failed += 1
                                msgs = a.get("failureMessages") or []
                                failed_details.append({
                                    "fullName": full,
                                    "title": title,
                                    "message": ("\n".join(str(m) for m in msgs if m is not None))[:800],
                                })
            else:
                file_errors.append(f"NO_JSON rc={proc.returncode}: {(proc.stderr + proc.stdout)[-600:]}")

    if file_errors:
        status = "file_load_error"
    elif matched_failed > 0:
        status = "test_failed"
    elif matched_passed == 0 and has_targets:
        status = "target_tests_not_found"
    else:
        status = "all_passed"

    return {
        "status": status,
        "survived": status == "all_passed",
        "matched_passed": matched_passed,
        "matched_failed": matched_failed,
        "all_file_tests_total": all_file_tests_total,
        "all_file_tests_failed": all_file_tests_failed,
        "failed_details": failed_details,
        "file_errors": file_errors,
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs-json", required=True, help="JSON list of {slot_id, model}")
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    out_p = Path(args.out_json)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    marker_p = out_p.with_suffix(".marker.json")
    if marker_p.exists():
        marker_p.unlink()

    try:
        doc = json.loads((DATA / "sample_fixed.json").read_text())
        all_items = {x["slot_id"]: x for x in doc["pilot"] + doc["main"]}
        pairs = json.loads(Path(args.pairs_json).read_text())

        # Load existing results for resumability
        results = defaultdict(lambda: {"horizons": {}})
        if out_p.exists():
            prev = json.loads(out_p.read_text())
            for k, v in prev.items():
                results[k] = v

        # Group jobs by checkpoint SHA (deduplicating identical ckpt_sha for same key across horizons)
        jobs_by_ckpt = defaultdict(list)
        for p in pairs:
            slot = p["slot_id"]
            model = p["model"]
            key = f"{slot}_{model}"
            entry = all_items[slot]
            horizons = pick_horizons(entry["ts"])
            for hname, (clabel, csha, cts) in horizons.items():
                if hname in results[key].get("horizons", {}):
                    continue
                jobs_by_ckpt[(clabel, csha, cts)].append((entry, model, hname))

        ckpt_dir = Path("/home/t3/tmp/test-authoring-exp/survival_ckpt")
        tmp_dir = Path("/home/t3/tmp/test-authoring-exp/survival_json_tmp")
        tmp_dir.mkdir(parents=True, exist_ok=True)

        total_jobs = sum(len(v) for v in jobs_by_ckpt.values())
        done_jobs = 0
        print(f"Survival evaluation: {total_jobs} remaining (pair, horizon) jobs across {len(jobs_by_ckpt)} checkpoints", flush=True)

        for (clabel, csha, cts), jobs in sorted(jobs_by_ckpt.items()):
            print(f"=== Checkpoint {clabel} ({csha[:10]}): {len(jobs)} jobs ===", flush=True)
            setup_checkpoint_dir(ckpt_dir, csha, clabel)
            # Cache original runs per (slot, csha) so dual-model pairs reuse exact original result
            orig_cache = {}
            for entry, model, hname in jobs:
                slot = entry["slot_id"]
                key = f"{slot}_{model}"
                # Reuse if another horizon on the exact same ckpt_sha already ran for this key
                reused = None
                for eh, ev in results[key].get("horizons", {}).items():
                    if ev.get("ckpt_sha") == csha:
                        reused = ev
                        break
                if reused is not None:
                    results[key]["horizons"][hname] = reused
                    done_jobs += 1
                    print(f"  {key} [{hname}]: reused {clabel} (orig={reused['original']['status']} rw={reused['rewrite']['status']})", flush=True)
                    continue

                rw_dir = BASE / "arm_r" / "outputs" / key
                orig_dir = BASE / "arm_r" / "originals" / slot
                hmeta = json.loads((rw_dir / "harvest_meta.json").read_text())
                orig_files = hmeta["original_static"]["files"]
                orig_fulls = hmeta["original_static"].get("added_test_fullnames", [])
                orig_titles = hmeta["original_static"]["added_test_titles"]
                rw_files = hmeta["rewrite_static"]["files"]
                rw_fulls = hmeta["rewrite_static"].get("added_test_fullnames", [])
                rw_titles = hmeta["rewrite_static"]["added_test_titles"]

                # Original
                if (slot, csha) in orig_cache:
                    res_o = orig_cache[(slot, csha)]
                else:
                    b_o, m_o = place_suite_files(ckpt_dir, csha, entry["parent"], entry["sha"], "original", orig_dir / "files", orig_files)
                    try:
                        res_o = run_and_filter_suite(ckpt_dir, orig_files, orig_fulls, orig_titles, f"{slot}_orig_{hname}", tmp_dir)
                        res_o["placement"] = m_o
                    finally:
                        restore_suite_files(ckpt_dir, b_o)
                    orig_cache[(slot, csha)] = res_o

                # Rewrite
                if rw_files:
                    b_r, m_r = place_suite_files(ckpt_dir, csha, entry["parent"], entry["sha"], "rewrite", rw_dir / "files", rw_files)
                    try:
                        res_r = run_and_filter_suite(ckpt_dir, rw_files, rw_fulls, rw_titles, f"{key}_rw_{hname}", tmp_dir)
                        res_r["placement"] = m_r
                    finally:
                        restore_suite_files(ckpt_dir, b_r)
                else:
                    res_r = {"status": "no_rewrite_files", "survived": False}

                later_prod = subprocess.check_output([
                    "git", "log", "--first-parent", "--format=%h %cs %s",
                    f"{entry['sha']}..{csha}", "--"
                ] + entry["prod_files"]).decode("utf-8", errors="replace").splitlines()

                results[key]["slot_id"] = slot
                results[key]["pr"] = entry["pr"]
                results[key]["model"] = model
                results[key]["horizons"][hname] = {
                    "ckpt_label": clabel,
                    "ckpt_sha": csha,
                    "days_after_pr": round((cts - entry["ts"]) / 86400.0, 1),
                    "later_prod_commits": later_prod[:15],
                    "original": res_o,
                    "rewrite": res_r,
                }
                done_jobs += 1
                print(f"  [{done_jobs}/{total_jobs}] {key} [{hname} +{round((cts-entry['ts'])/86400,1)}d]: orig={res_o['status']} rw={res_r['status']}", flush=True)
                # Periodic checkpoint flush
                out_p.write_text(json.dumps(dict(results), indent=2))

        out_p.write_text(json.dumps(dict(results), indent=2))
        marker_p.write_text(json.dumps({
            "status": "done",
            "finished_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "pairs_total": len(pairs),
            "jobs_completed": done_jobs,
            "out_json": str(out_p),
        }, indent=2))
        print(f"Saved survival results to {out_p} and marker to {marker_p}", flush=True)
    except Exception as exc:
        marker_p.write_text(json.dumps({
            "status": "failed",
            "finished_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "error": str(exc),
            "traceback": traceback.format_exc()[-1000:],
        }, indent=2))
        raise

if __name__ == "__main__":
    main()
