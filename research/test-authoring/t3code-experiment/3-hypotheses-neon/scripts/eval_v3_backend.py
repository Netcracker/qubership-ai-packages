#!/usr/bin/env python3
"""Evaluate V3 (H03 + Maintainer's hypothesis) on Go (qubership-authz-agent #175)
and Java (cribro #41) with 100% script-computed metrics:
- Exact diff coverage, diff mutation score (killed/escaped/total), added test count & lines
- Whether product code was edited/simplified
- Catch rate on 4 external planted behavioral defects per task (2 logic + 2 edge/omission defects)
"""
import difflib
import json
import os
import re
import subprocess
from pathlib import Path

os.environ["TMPDIR"] = "/home/t3/tmp/neon-skill-hypotheses"

BASE = Path("/home/t3/research/2026-12-29-skill-hypotheses-neon")
TMPL = BASE / "templates_v3"
MRUN = "/home/t3/research/2026-12-28-test-authoring-rewrite/scripts/machine-run"

# 4 planted behavioral defects for GO1 (internal/token/namespaces/namespaces.go)
GO1_DEFECTS = [
    {
        "id": "GD1",
        "kind": "wrong_condition",
        "desc": "Empty Options.Namespace still inserted into allowed map (Allows(\"\") returns true)",
        "file": "internal/token/namespaces/namespaces.go",
        "old": 'if a.opts.Namespace != "" {\n\t\tallowed[a.opts.Namespace] = true\n\t}',
        "new": 'if true {\n\t\tallowed[a.opts.Namespace] = true\n\t}',
    },
    {
        "id": "GD2",
        "kind": "omitted_case",
        "desc": "Composite with empty domains fails to log errNoNamespace warning",
        "file": "internal/token/namespaces/namespaces.go",
        "old": 'if len(fromFile) == 0 {\n\t\ta.warn(errNoNamespace)\n\t\treturn allowed\n\t}',
        "new": 'if len(fromFile) == 0 {\n\t\treturn allowed\n\t}',
    },
    {
        "id": "GD3",
        "kind": "missing_state_reset",
        "desc": "Successful reload does not clear a.fault, so a later recurrence of the same error is suppressed",
        "file": "internal/token/namespaces/namespaces.go",
        "old": '\ta.fault = ""\n\treturn allowed',
        "new": '\treturn allowed',
    },
    {
        "id": "GD4",
        "kind": "omitted_case",
        "desc": "Own namespace overwritten instead of merged when topology file parses cleanly",
        "file": "internal/token/namespaces/namespaces.go",
        "old": '\tfor ns := range fromFile {\n\t\tallowed[ns] = true\n\t}',
        "new": '\tallowed = fromFile',
    },
]

# 4 planted behavioral defects for JAVA1 (cribro-core/src/main/java/io/github/cribrodev/DiffCoverageReport.java)
JAVA1_DEFECTS = [
    {
        "id": "JD1",
        "kind": "omitted_case",
        "desc": "Partially covered marked line (untaken branch) mistakenly put into coveredMarked instead of acknowledged",
        "file": "cribro-core/src/main/java/io/github/cribrodev/DiffCoverageReport.java",
        "old": 'if (fullyCovered) {\n          file.coveredMarked.add(affected);\n          continue;\n        }',
        "new": 'if (marked) {\n          file.coveredMarked.add(affected);\n          continue;\n        }',
    },
    {
        "id": "JD2",
        "kind": "boundary_off_by_one",
        "desc": "Singular/plural wrong: prints '1 lines' instead of '1 line' in summary",
        "file": "cribro-core/src/main/java/io/github/cribrodev/DiffCoverageReport.java",
        "old": '.append(coveredMarked == 1 ? " line" : " lines");',
        "new": '.append(" lines");',
    },
    {
        "id": "JD3",
        "kind": "omitted_case",
        "desc": "Summary omits Covered changed lines count line even when coveredMarked > 0",
        "file": "cribro-core/src/main/java/io/github/cribrodev/DiffCoverageReport.java",
        "old": 'if (coveredMarked > 0) {\n      out.append(\'\\n\').append(COVERED_MARKED)',
        "new": 'if (coveredMarked > 999) {\n      out.append(\'\\n\').append(COVERED_MARKED)',
    },
    {
        "id": "JD4",
        "kind": "wrong_condition",
        "desc": "Covered marked section omits heading/rows in render output",
        "file": "cribro-core/src/main/java/io/github/cribrodev/DiffCoverageReport.java",
        "old": 'appendLines(\n        out,\n        COVERED_MARKED + ":",\n        file -> file.coveredMarked,',
        "new": 'appendLines(\n        out,\n        COVERED_MARKED + ":",\n        file -> List.of(),',
    },
]


def eval_go(entry: dict) -> dict:
    rdir = Path(entry["run_dir"])
    repo = rdir / "repo"
    tmpl_repo = TMPL / "GO1" / "repo"
    test_rel = "internal/token/namespaces/namespaces_test.go"
    prod_rel = "internal/token/namespaces/namespaces.go"

    base_t = (tmpl_repo / test_rel).read_text(encoding="utf-8")
    cur_t = (repo / test_rel).read_text(encoding="utf-8")
    diff = list(difflib.unified_diff(base_t.splitlines(), cur_t.splitlines(), lineterm=""))
    adds = [ln[1:] for ln in diff if ln.startswith("+") and not ln.startswith("+++")]
    dels = [ln[1:] for ln in diff if ln.startswith("-") and not ln.startswith("---")]
    prod_edited = (tmpl_repo / prod_rel).read_bytes() != (repo / prod_rel).read_bytes()

    # Count Test* and t.Run added
    add_funcs = sum(1 for ln in adds if re.match(r"^\s*func Test[A-Za-z0-9_]+\(", ln))
    del_funcs = sum(1 for ln in dels if re.match(r"^\s*func Test[A-Za-z0-9_]+\(", ln))
    add_subtests = sum(1 for ln in adds if "t.Run(" in ln)

    # Run go test + cover
    r_test = subprocess.run(
        ["python3", MRUN, "--label", f"eval-{entry['run_id']}-gotest", "--", "go", "test", "-cover", "./internal/token/namespaces/..."],
        cwd=str(repo), capture_output=True, text=True,
    )
    cov_m = re.search(r"coverage:\s+([0-9.]+)%", r_test.stdout + r_test.stderr)
    cov_pct = float(cov_m.group(1)) if cov_m else None

    # Run mutago
    r_mut = subprocess.run(
        ["python3", MRUN, "--label", f"eval-{entry['run_id']}-mutago", "--", "make", "mutation-diff", "MUTATION_BASE=base_commit"],
        cwd=str(repo), capture_output=True, text=True,
    )
    mut_out = r_mut.stdout + "\n" + r_mut.stderr
    mm = re.search(r"(\d+)\s+mutants:\s+(\d+)\s+killed,\s+(\d+)\s+survived,\s+(\d+)\s+errored", mut_out)
    mut_total = int(mm.group(1)) if mm else None
    mut_killed = int(mm.group(2)) if mm else None
    mut_survived = int(mm.group(3)) if mm else None

    # Evaluate 4 external defects (using pristine namespaces.go backup if needed)
    orig_prod = (repo / prod_rel).read_bytes()
    caught = []
    for d in GO1_DEFECTS:
        txt = (repo / prod_rel).read_text(encoding="utf-8")
        if txt.count(d["old"]) == 1:
            (repo / prod_rel).write_text(txt.replace(d["old"], d["new"], 1), encoding="utf-8")
            try:
                dr = subprocess.run(
                    ["python3", MRUN, "--label", f"eval-{entry['run_id']}-{d['id']}", "--", "go", "test", "./internal/token/namespaces/..."],
                    cwd=str(repo), capture_output=True, text=True,
                )
                is_caught = dr.returncode != 0 and "[build failed]" not in (dr.stdout + dr.stderr)
            finally:
                (repo / prod_rel).write_bytes(orig_prod)
        else:
            is_caught = False
        caught.append({"id": d["id"], "kind": d["kind"], "caught": is_caught})

    return {
        "run_id": entry["run_id"], "suite": entry["suite"], "task": entry["task"],
        "arm": entry["arm"], "model": entry["model"],
        "tests_pass": r_test.returncode == 0,
        "prod_edited": prod_edited,
        "added_lines": len(adds),
        "net_test_funcs": max(0, add_funcs - del_funcs),
        "added_subtests": add_subtests,
        "pkg_stmt_cov_pct": cov_pct,
        "mut_total": mut_total, "mut_killed": mut_killed, "mut_survived": mut_survived,
        "defects_caught": sum(1 for c in caught if c["caught"]),
        "defects_total": len(caught),
        "defects_detail": caught,
    }


def eval_java(entry: dict) -> dict:
    rdir = Path(entry["run_dir"])
    repo = rdir / "repo"
    tmpl_repo = TMPL / "JAVA1" / "repo"
    test_rel = "cribro-core/src/test/java/io/github/cribrodev/DiffCoverageReportTest.java"
    prod_rel = "cribro-core/src/main/java/io/github/cribrodev/DiffCoverageReport.java"

    base_t = (tmpl_repo / test_rel).read_text(encoding="utf-8")
    cur_t = (repo / test_rel).read_text(encoding="utf-8")
    diff = list(difflib.unified_diff(base_t.splitlines(), cur_t.splitlines(), lineterm=""))
    adds = [ln[1:] for ln in diff if ln.startswith("+") and not ln.startswith("+++")]
    dels = [ln[1:] for ln in diff if ln.startswith("-") and not ln.startswith("---")]
    prod_edited = (tmpl_repo / prod_rel).read_bytes() != (repo / prod_rel).read_bytes()
    add_tests = sum(1 for ln in adds if re.search(r"@(?:Test|ParameterizedTest)\b", ln))
    del_tests = sum(1 for ln in dels if re.search(r"@(?:Test|ParameterizedTest)\b", ln))

    init_s = str(Path.home() / ".gradle/cribro/cribro.init.gradle")
    r_test = subprocess.run(
        ["python3", MRUN, "--label", f"eval-{entry['run_id']}-jtest", "--",
         "./gradlew", "--init-script", init_s, "--no-daemon", ":cribro-core:test", "--tests", "io.github.cribrodev.DiffCoverageReportTest"],
        cwd=str(repo), capture_output=True, text=True,
    )
    tout = r_test.stdout + "\n" + r_test.stderr
    cov_m = re.search(r"Total:\s*(\d+)/(\d+)\s+changed lines executed,\s*(\d+)/(\d+)\s+branches covered", tout)
    lines_cov = f"{cov_m.group(1)}/{cov_m.group(2)}" if cov_m else None
    branch_cov = f"{cov_m.group(3)}/{cov_m.group(4)}" if cov_m else None

    r_mut = subprocess.run(
        ["python3", MRUN, "--label", f"eval-{entry['run_id']}-jpit", "--",
         "./gradlew", "--init-script", init_s, "--no-daemon", ":cribro-core:pitestDiff", "-Pcribro.pitestTargetTests=io.github.cribrodev.DiffCoverageReportTest"],
        cwd=str(repo), capture_output=True, text=True,
    )
    mout = r_mut.stdout + "\n" + r_mut.stderr
    # Read survivors.txt if present
    surv_p = repo / "cribro-core/build/reports/pitest-diff/survivors.txt"
    surv_txt = surv_p.read_text(encoding="utf-8", errors="replace") if surv_p.exists() else mout
    no_live = ("No live mutant" in surv_txt) or ("0 survived" in surv_txt) or ("Live mutants on 0" in surv_txt)
    live_m = re.search(r"Live mutants on (\d+) lines?", surv_txt)
    live_lines = 0 if no_live else (int(live_m.group(1)) if live_m else None)
    # Extract summary line from survivors.txt
    sum_lines = [ln for ln in surv_txt.splitlines() if "killed" in ln.lower() or "live mutant" in ln.lower() or "survived" in ln.lower()][-3:]

    orig_prod = (repo / prod_rel).read_bytes()
    caught = []
    for d in JAVA1_DEFECTS:
        txt = (repo / prod_rel).read_text(encoding="utf-8")
        if txt.count(d["old"]) == 1:
            (repo / prod_rel).write_text(txt.replace(d["old"], d["new"], 1), encoding="utf-8")
            try:
                dr = subprocess.run(
                    ["python3", MRUN, "--label", f"eval-{entry['run_id']}-{d['id']}", "--",
                     "./gradlew", "--no-daemon", ":cribro-core:test", "--tests", "io.github.cribrodev.DiffCoverageReportTest"],
                    cwd=str(repo), capture_output=True, text=True,
                )
                is_caught = dr.returncode != 0 and "Compilation failed" not in (dr.stdout + dr.stderr)
            finally:
                (repo / prod_rel).write_bytes(orig_prod)
        else:
            is_caught = False
        caught.append({"id": d["id"], "kind": d["kind"], "caught": is_caught})

    return {
        "run_id": entry["run_id"], "suite": entry["suite"], "task": entry["task"],
        "arm": entry["arm"], "model": entry["model"],
        "tests_pass": r_test.returncode == 0,
        "prod_edited": prod_edited,
        "added_lines": len(adds),
        "net_new_tests": max(0, add_tests - del_tests),
        "diff_lines_cov": lines_cov, "diff_branch_cov": branch_cov,
        "pit_live_lines": live_lines,
        "pit_summary": sum_lines,
        "defects_caught": sum(1 for c in caught if c["caught"]),
        "defects_total": len(caught),
        "defects_detail": caught,
    }


def main():
    manifest = json.loads((BASE / "results" / "v3_manifest.json").read_text())
    rows = []
    for entry in manifest:
        print(f"Evaluating {entry['run_id']} ({entry['task']} {entry['arm']} {entry['model']})...", flush=True)
        r = eval_go(entry) if entry["task"] == "GO1" else eval_java(entry)
        rows.append(r)
        print("  ->", {k: v for k, v in r.items() if k != "defects_detail"}, flush=True)
    out = BASE / "results" / "v3_eval.json"
    out.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    print(f"Saved {len(rows)} V3 results to {out}")


if __name__ == "__main__":
    main()
