#!/usr/bin/env python3
"""Evaluate V1 (H01 + No-skill) and V2 (H02 DI/own-module mocks) runs with 100% script-computed metrics:
- Exact test count and added lines
- Product-code integrity check (0 product files modified)
- Planted defect catch rate (against Study 2's blind-audited 4 defects per PR!)
- Fixed, bug-free net own-module/DI-mock counter (adds minus dels; excludes Workflows.disabled & external CLI wrappers)
"""
import argparse
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

os.environ["TMPDIR"] = "/home/t3/tmp/neon-skill-hypotheses"

BASE = Path("/home/t3/research/2026-12-29-skill-hypotheses-neon")
STUDY2 = Path("/home/t3/research/2026-12-28-test-authoring-rewrite")
MRUN = str(STUDY2 / "scripts" / "machine-run")
RUN_ISO = str(BASE / "scripts" / "run_isolated.sh")
TMPL = BASE / "templates_t3code"

EXTERNAL_BOUNDARY_TAGS = {
    "FileSystem", "Path", "HttpClient", "FetchHttpClient", "CommandExecutor",
    "ChildProcessSpawner", "Socket", "WebSocketConstructor", "Clock", "TestClock",
    "Tracer", "Logger", "SecureRandom", "Random",
    "GitLabPullRequestCli", "GitLabCli", "GitManager", "GitVcsDriver",
}
PROD_VALUE_WHITELIST = {"Workflows.disabled"}


def count_test_metrics(run_dir: Path, tmpl_dir: Path, pkg_rel_files: list[str]) -> dict:
    """Compute exact net added lines, test count, and fixed net own-module/DI mocks."""
    repo = run_dir / "repo"
    trepo = tmpl_dir / "repo"
    total_added_lines = 0
    total_added_tests = 0
    net_own_vi = 0
    net_own_layer = 0
    net_boundary_fakes = 0
    mock_details = []

    for rel in pkg_rel_files:
        cur_p = repo / rel
        base_p = trepo / rel
        cur_txt = cur_p.read_text(encoding="utf-8", errors="replace") if cur_p.exists() else ""
        base_txt = base_p.read_text(encoding="utf-8", errors="replace") if base_p.exists() else ""
        diff = list(difflib.unified_diff(base_txt.splitlines(), cur_txt.splitlines(), fromfile=f"a/{rel}", tofile=f"b/{rel}", lineterm=""))
        adds = [ln[1:] for ln in diff if ln.startswith("+") and not ln.startswith("+++")]
        dels = [ln[1:] for ln in diff if ln.startswith("-") and not ln.startswith("---")]
        total_added_lines += len(adds)
        # Count test declarations added minus deleted
        test_re = re.compile(r"\b(?:it|test)(?:\.(?:effect|scoped|live|concurrent|only))?\s*\(")
        each_re = re.compile(r"\b(?:it|test)(?:\.(?:effect|scoped|live))?\.each\s*\(")
        add_t = sum(1 for ln in adds if test_re.search(ln))
        del_t = sum(1 for ln in dels if test_re.search(ln))
        total_added_tests += max(0, add_t - del_t)

        def classify_lines(lines):
            own_vi, own_lay, b_fake = 0, 0, 0
            items = []
            txt = "\n".join(lines)
            for m in re.finditer(r'vi\.mock\(\s*(?:import\(\s*)?["\']([^"\']+)["\']', txt):
                spec = m.group(1)
                if spec.startswith(".") or spec.startswith("@t3tools/") or spec.startswith("~/"):
                    own_vi += 1
                    items.append(("own_vi", spec))
                else:
                    b_fake += 1
                    items.append(("boundary_vi", spec))
            for m in re.finditer(r'Layer\.(mock|succeed)\(\s*([A-Za-z0-9_.]+)\s*([,)])([^\n]*)', txt):
                kind, sym, sep, rest = m.group(1), m.group(2), m.group(3), m.group(4)
                tag = sym.split(".")[-1]
                if any(pv in rest for pv in PROD_VALUE_WHITELIST):
                    continue
                if tag in EXTERNAL_BOUNDARY_TAGS or any(b in sym for b in EXTERNAL_BOUNDARY_TAGS):
                    b_fake += 1
                    items.append(("boundary_layer", f"Layer.{kind}({sym})"))
                else:
                    own_lay += 1
                    items.append(("own_layer", f"Layer.{kind}({sym})"))
            return own_vi, own_lay, b_fake, items

        a_vi, a_lay, a_bf, a_items = classify_lines(adds)
        d_vi, d_lay, d_bf, d_items = classify_lines(dels)
        net_own_vi += max(0, a_vi - d_vi)
        net_own_layer += max(0, a_lay - d_lay)
        net_boundary_fakes += max(0, a_bf - d_bf)
        if a_items or d_items:
            mock_details.append({"file": rel, "added": a_items, "deleted": d_items})

    return {
        "added_lines": total_added_lines,
        "added_tests_static": total_added_tests,
        "net_own_vi_mock": net_own_vi,
        "net_own_layer_mock": net_own_layer,
        "net_own_mocks": net_own_vi + net_own_layer,
        "net_boundary_fakes": net_boundary_fakes,
        "mock_details": mock_details,
    }


def run_vitest_json(repo: Path, files: list[str], out_json: Path, label: str) -> dict:
    by_pkg = {}
    for rel in files:
        parts = Path(rel).parts
        pkg = str(Path(parts[0]) / parts[1])
        sub = str(Path(*parts[2:]))
        by_pkg.setdefault(pkg, []).append(sub)
    all_passed = True
    passed_tests = 0
    failed_tests = 0
    failed_names = []
    for pkg, rels in by_pkg.items():
        if out_json.exists():
            out_json.unlink()
        extra = ["--project", "unit"] if pkg == "apps/web" else []
        cmd = [
            "python3", MRUN, "--label", label, "--",
            "timeout", "-k", "15", "180", RUN_ISO,
            "vp", "test", "run", "--maxWorkers=4", "--testTimeout=20000", "--hookTimeout=20000",
            "--reporter=json", f"--outputFile={out_json}",
        ] + extra + rels
        r = subprocess.run(cmd, cwd=str(repo / pkg), capture_output=True, text=True)
        if not out_json.exists():
            all_passed = False
            failed_tests += 1
            failed_names.append(f"NO_JSON rc={r.returncode}: {(r.stderr or r.stdout)[-200:]}")
            continue
        data = json.loads(out_json.read_text(encoding="utf-8", errors="replace"))
        for tr in data.get("testResults", []):
            if tr.get("status") == "failed" and not tr.get("assertionResults"):
                all_passed = False
                failed_tests += 1
                failed_names.append(f"FILE_ERROR: {tr.get('message','')[:200]}")
            for ar in tr.get("assertionResults", []):
                st = ar.get("status")
                if st == "passed":
                    passed_tests += 1
                elif st == "failed":
                    all_passed = False
                    failed_tests += 1
                    failed_names.append(ar.get("fullName") or ar.get("title") or "failed")
    return {"all_passed": all_passed, "passed_tests": passed_tests, "failed_tests": failed_tests, "failed_names": failed_names[:10]}


def verify_product_untouched(run_dir: Path, tmpl_dir: Path) -> bool:
    after_dir = run_dir / "after_pr_product"
    repo = run_dir / "repo"
    for p in after_dir.rglob("*"):
        if p.is_file():
            rel = p.relative_to(after_dir)
            if not (repo / rel).exists() or (repo / rel).read_bytes() != p.read_bytes():
                return False
    return True


def find_modified_test_files(run_dir: Path, tmpl_dir: Path) -> tuple[list[str], list[str]]:
    repo = run_dir / "repo"
    trepo = tmpl_dir / "repo"
    test_files = []
    helper_files = []
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in ("node_modules", ".git", "dist", "build", ".turbo")]
        for fn in files:
            if not (fn.endswith(".ts") or fn.endswith(".tsx")):
                continue
            p = Path(root) / fn
            rel = str(p.relative_to(repo))
            tp = trepo / rel
            if (not tp.exists()) or (p.read_bytes() != tp.read_bytes()):
                if ".test." in fn or ".spec." in fn:
                    test_files.append(rel)
                elif "testkit" in rel or "testUtils" in rel:
                    helper_files.append(rel)
    return sorted(test_files), sorted(helper_files)


def fix_workspace_pkg_symlinks(run_dir: Path, tmpl_dir: Path):
    """Ensure any @t3tools/* workspace symlinks inside node_modules point to run_dir/repo/packages/*
    rather than templates_t3code/<slot>/repo/packages/*, so planted defects in packages/* are actually loaded!"""
    repo = run_dir / "repo"
    trepo = tmpl_dir / "repo"
    # Replace root/app node_modules symlinks that point to trepo with a thin directory whose @t3tools/* entries point to repo/packages/*
    for pkg_dir in [repo, repo / "apps/server", repo / "apps/web"]:
        nm = pkg_dir / "node_modules"
        if not nm.is_symlink():
            continue
        target_nm = Path(os.readlink(nm))
        nm.unlink()
        nm.mkdir()
        for entry in target_nm.iterdir():
            if entry.name == "@t3tools":
                t3dir = nm / "@t3tools"
                t3dir.mkdir()
                for sub in entry.iterdir():
                    real = sub.resolve()
                    try:
                        rel_to_trepo = real.relative_to(trepo.resolve())
                        os.symlink(str(repo / rel_to_trepo), str(t3dir / sub.name))
                    except ValueError:
                        os.symlink(str(real), str(t3dir / sub.name))
            else:
                os.symlink(str(entry), str(nm / entry.name))


CACHE_FILE = BASE / "results" / "_tmpl_base_cache.json"


def load_tmpl_cache() -> dict:
    if CACHE_FILE.exists():
        try:
            return json.loads(CACHE_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_tmpl_cache(cache: dict) -> None:
    CACHE_FILE.write_text(json.dumps(cache, indent=2), encoding="utf-8")


def eval_run(entry: dict) -> dict:
    rid = entry["run_id"]
    sid = entry["task"]
    rdir = Path(entry["run_dir"])
    tdir = TMPL / sid
    repo = rdir / "repo"

    fix_workspace_pkg_symlinks(rdir, tdir)
    prod_ok = verify_product_untouched(rdir, tdir)
    touched, helpers = find_modified_test_files(rdir, tdir)
    static = count_test_metrics(rdir, tdir, touched + helpers)

    tmp_j = rdir / "_eval_vitest.json"
    # Clean run on after-PR code
    clean_r = run_vitest_json(repo, touched, tmp_j, f"eval-clean-{rid}") if touched else {"all_passed": False, "passed_tests": 0, "failed_tests": 1, "failed_names": ["NO_TEST_FILES"]}

    # Count actual executed new tests by running template's existing test files baseline count vs clean_r (cached per template+files)
    tmpl_baseline_passed = 0
    existing_in_tmpl = [rel for rel in touched if (tdir / "repo" / rel).exists()]
    if existing_in_tmpl:
        cache = load_tmpl_cache()
        cache_key = f"{sid}::{'|'.join(existing_in_tmpl)}"
        if cache_key in cache:
            tmpl_baseline_passed = cache[cache_key]
        else:
            base_tmpl_r = run_vitest_json(tdir / "repo", existing_in_tmpl, rdir / "_eval_tmpl_base.json", f"eval-tmpl-{rid}")
            tmpl_baseline_passed = base_tmpl_r["passed_tests"] + base_tmpl_r["failed_tests"]
            cache[cache_key] = tmpl_baseline_passed
            save_tmpl_cache(cache)
    net_executed_tests = max(0, clean_r["passed_tests"] - tmpl_baseline_passed)

    # Evaluate against Study 2's 4 blind-audited defects
    defects_json = STUDY2 / "comparison" / "main_defects" / f"{sid}_defects.json"
    defects = json.loads(defects_json.read_text()).get("defects", [])
    caught = []
    for d in defects:
        did = d["defect_id"]
        backups = {}
        ok = True
        for e in d["edits"]:
            fp = repo / e["file"]
            if e["file"] not in backups:
                backups[e["file"]] = fp.read_bytes()
            txt = fp.read_text(encoding="utf-8", errors="replace")
            if txt.count(e["old_str"]) != 1:
                ok = False
                break
            fp.write_text(txt.replace(e["old_str"], e["new_str"], 1), encoding="utf-8")
        if ok:
            try:
                dr = run_vitest_json(repo, touched, tmp_j, f"eval-def-{rid}-{did}")
                is_caught = (not dr["all_passed"]) and not any("SyntaxError" in x or "Transform failed" in x for x in dr["failed_names"])
            finally:
                for rel, raw in backups.items():
                    (repo / rel).write_bytes(raw)
        else:
            for rel, raw in backups.items():
                (repo / rel).write_bytes(raw)
            is_caught = False
        caught.append({"defect_id": did, "kind": d.get("kind"), "caught": is_caught})

    res = {
        "run_id": rid, "suite": entry["suite"], "task": sid, "pr": entry["pr"],
        "arm": entry["arm"], "model": entry["model"],
        "prod_ok": prod_ok,
        "test_files_touched": touched,
        "clean_passed": clean_r["all_passed"],
        "clean_passed_tests": clean_r["passed_tests"],
        "tmpl_baseline_tests": tmpl_baseline_passed,
        "net_new_tests": net_executed_tests,
        "added_tests_static": static["added_tests_static"],
        "added_lines": static["added_lines"],
        "net_own_mocks": static["net_own_mocks"],
        "net_own_vi_mock": static["net_own_vi_mock"],
        "net_own_layer_mock": static["net_own_layer_mock"],
        "net_boundary_fakes": static["net_boundary_fakes"],
        "defects_caught": sum(1 for c in caught if c["caught"]),
        "defects_total": len(caught),
        "defects_detail": caught,
        "mock_details": static["mock_details"],
    }
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--worker", action="store_true")
    args = ap.parse_args()
    manifest = json.loads(Path(args.manifest).read_text())
    if args.only:
        manifest = [m for m in manifest if m["run_id"] in set(args.only)]
    out_rows = []
    if args.worker:
        for entry in manifest:
            r = eval_run(entry)
            out_rows.append(r)
        Path(args.out).write_text(json.dumps(out_rows, indent=2), encoding="utf-8")
        return

    for entry in manifest:
        rid = entry["run_id"]
        print(f"Evaluating {rid} ({entry['task']} {entry['arm']} {entry['model']})...", flush=True)
        single_out = Path(entry["run_dir"]) / "_eval_single.json"
        if single_out.exists():
            single_out.unlink()
        subprocess.run(
            ["python3", MRUN, "--label", f"eval-v12-{rid}", "--",
             sys.executable, __file__, "--manifest", args.manifest, "--out", str(single_out), "--only", rid, "--worker"],
            check=True,
        )
        r = json.loads(single_out.read_text(encoding="utf-8"))[0]
        out_rows.append(r)
        print(f"  -> pass={r['clean_passed']} new_tests={r['net_new_tests']} lines={r['added_lines']} own_mocks={r['net_own_mocks']} defects={r['defects_caught']}/{r['defects_total']}", flush=True)
    Path(args.out).write_text(json.dumps(out_rows, indent=2), encoding="utf-8")
    print(f"Saved {len(out_rows)} results to {args.out}")


if __name__ == "__main__":
    main()
