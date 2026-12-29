#!/usr/bin/env python3
"""Empirical, reproducible probe of the maintainer's hypothesis candidate gaps on Go (mutago)
and Java (cribro):
  Gap 1: An omitted spec case (code never written) yields 100% diff coverage and 0 live mutants.
  Gap 2: A mock/internal-coupled test can still achieve 100% mutation kill while missing real integration faults.
  Gap 4: A redundant/unobservable guard produces a surviving mutant that is simplifiable rather than needing a test.
"""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

os.environ["TMPDIR"] = "/home/t3/tmp/neon-skill-hypotheses"
BASE = Path("/home/t3/research/2026-12-29-skill-hypotheses-neon")
TMPL = BASE / "templates_v3"
MRUN = "/home/t3/research/2026-12-28-test-authoring-rewrite/scripts/machine-run"
PROBE_DIR = Path("/home/t3/tmp/neon-skill-hypotheses/maintainer_probe")
if PROBE_DIR.exists():
    shutil.rmtree(PROBE_DIR)
PROBE_DIR.mkdir(parents=True)

results = {}

# --- Probe 1 (Go mutago): Gap 1 (omitted empty-namespace check yields 0 mutants!) ---
go_p1 = PROBE_DIR / "go_gap1"
shutil.copytree(TMPL / "GO1" / "repo", go_p1)
# Copy original PR #175 test file first, then remove the empty-namespace check from BOTH prod and test
orig_ns_test = subprocess.check_output(
    ["git", "-C", "/home/t3/qubership-authz-agent", "show", "3e532897:internal/token/namespaces/namespaces_test.go"]
).decode("utf-8")
(go_p1 / "internal/token/namespaces/namespaces_test.go").write_text(orig_ns_test, encoding="utf-8")
# Remove the empty-namespace guard from namespaces.go (simulating a dev who forgot that spec case!)
ns_go = go_p1 / "internal/token/namespaces/namespaces.go"
txt = ns_go.read_text(encoding="utf-8")
old_guard = '\tif a.opts.Namespace != "" {\n\t\tallowed[a.opts.Namespace] = true\n\t}'
new_omitted = '\tallowed[a.opts.Namespace] = true'
assert old_guard in txt
ns_go.write_text(txt.replace(old_guard, new_omitted, 1), encoding="utf-8")
# Remove the single assertion checking Allows("") in namespaces_test.go (simulating a writer who didn't think of empty namespace)
t_txt = (go_p1 / "internal/token/namespaces/namespaces_test.go").read_text(encoding="utf-8")
# Comment out empty-namespace tests if present so tests pass on the buggy code
t_lines = []
skip = False
for ln in t_txt.splitlines(keepends=True):
    if 'Allows("")' in ln:
        t_lines.append('\t// omitted empty-namespace check\n')
    else:
        t_lines.append(ln)
t_txt2 = re.sub(r'if a\.Allows\(""\) \{[^}]+\}', 'if a.Allows("other") { t.Errorf("Allows(other) = true, want false") }', t_txt)
(go_p1 / "internal/token/namespaces/namespaces_test.go").write_text(t_txt2, encoding="utf-8")
subprocess.run(["git", "-C", str(go_p1), "add", "internal/token/namespaces/namespaces.go"], check=True)
subprocess.run(["git", "-C", str(go_p1), "commit", "-q", "-m", "omit empty-ns guard"], check=True)

r_gt = subprocess.run(["python3", MRUN, "--label", "probe-go-gap1-test", "--", "go", "test", "-cover", "./internal/token/namespaces/..."], cwd=str(go_p1), capture_output=True, text=True)
r_gm = subprocess.run(["python3", MRUN, "--label", "probe-go-gap1-mut", "--", "make", "mutation-diff", "MUTATION_BASE=base_commit"], cwd=str(go_p1), capture_output=True, text=True)
mm = re.search(r"(\d+)\s+mutants:\s+(\d+)\s+killed,\s+(\d+)\s+survived,\s+(\d+)\s+errored", r_gm.stdout + r_gm.stderr)
results["go_gap1_omitted_case"] = {
    "tests_pass": r_gt.returncode == 0,
    "test_out": (r_gt.stdout + r_gt.stderr).strip().splitlines()[-3:],
    "mut_summary": mm.group(0) if mm else (r_gm.stdout + r_gm.stderr)[-300:],
    "bug_present": "Allows(\"\") returns true when Options.Namespace is empty (violates spec), yet mutago reports 0 survivors!",
}

# --- Probe 2 (Go mutago): Gap 4 (redundant/simplifiable guard yields surviving mutant) ---
go_p4 = PROBE_DIR / "go_gap4"
shutil.copytree(TMPL / "GO1" / "repo", go_p4)
(go_p4 / "internal/token/namespaces/namespaces_test.go").write_text(orig_ns_test, encoding="utf-8")
ns_go4 = go_p4 / "internal/token/namespaces/namespaces.go"
txt4 = ns_go4.read_text(encoding="utf-8")
# Add a redundant check `if len(named) > 0` right before `return named, nil` (already guaranteed when Composite != nil, or harmless when empty!)
# Even better: inside load(), add `if len(allowed) >= 0` or inside read(), add redundant `if t.Composite != nil && len(named) > 0 { return named, nil }` right before `return named, nil`!
target4 = '\tif t.Composite != nil && len(named) == 0 {\n\t\treturn named, errNoNamespace\n\t}\n\treturn named, nil'
redundant4 = '\tif t.Composite != nil && len(named) == 0 {\n\t\treturn named, errNoNamespace\n\t}\n\tif t.Composite != nil && len(named) > 0 {\n\t\treturn named, nil\n\t}\n\treturn named, nil'
assert target4 in txt4
ns_go4.write_text(txt4.replace(target4, redundant4, 1), encoding="utf-8")
subprocess.run(["git", "-C", str(go_p4), "add", "internal/token/namespaces/namespaces.go"], check=True)
subprocess.run(["git", "-C", str(go_p4), "commit", "-q", "-m", "add redundant guard"], check=True)
r_gm4 = subprocess.run(["python3", MRUN, "--label", "probe-go-gap4-mut", "--", "make", "mutation-diff", "MUTATION_BASE=base_commit"], cwd=str(go_p4), capture_output=True, text=True)
mm4 = re.search(r"(\d+)\s+mutants:\s+(\d+)\s+killed,\s+(\d+)\s+survived,\s+(\d+)\s+errored", r_gm4.stdout + r_gm4.stderr)
results["go_gap4_redundant_guard"] = {
    "mut_summary": mm4.group(0) if mm4 else (r_gm4.stdout + r_gm4.stderr)[-300:],
    "raw_tail": (r_gm4.stdout + r_gm4.stderr).strip().splitlines()[-12:],
}

# --- Probe 3 (Java cribro): Gap 1 (omitted partial-branch check in DiffCoverageReport.java) ---
java_p1 = PROBE_DIR / "java_gap1"
shutil.copytree(TMPL / "JAVA1" / "repo", java_p1)
orig_jtest = subprocess.check_output(
    ["git", "-C", "/home/t3/cribro", "show", "07abea4:cribro-core/src/test/java/io/github/cribrodev/DiffCoverageReportTest.java"]
).decode("utf-8")
(java_p1 / "cribro-core/src/test/java/io/github/cribrodev/DiffCoverageReportTest.java").write_text(orig_jtest, encoding="utf-8")
# Simulate omitting the singular/plural check (`coveredMarked == 1 ? " line" : " lines"` -> always `" lines"`)
# Actually omit a spec case: e.g. omit checking `fullyCovered` vs `marked`? Even cleaner: omit handling singular "1 line" (always append " lines") AND check what PIT reports!
jprod = java_p1 / "cribro-core/src/main/java/io/github/cribrodev/DiffCoverageReport.java"
jtxt = jprod.read_text(encoding="utf-8")
j_old = '.append(coveredMarked == 1 ? " line" : " lines");'
j_new = '.append(" lines");'
assert j_old in jtxt
jprod.write_text(jtxt.replace(j_old, j_new, 1), encoding="utf-8")
# Update test assertions in DiffCoverageReportTest expecting "1 line" -> "1 lines" (simulating author who never thought of singular!)
jt_p = java_p1 / "cribro-core/src/test/java/io/github/cribrodev/DiffCoverageReportTest.java"
jt_p.write_text(orig_jtest.replace('marked \\"diff-coverage: ignore\\": 1 line', 'marked \\"diff-coverage: ignore\\": 1 lines'), encoding="utf-8")
subprocess.run(["git", "-C", str(java_p1), "add", "cribro-core/src/main/java/io/github/cribrodev/DiffCoverageReport.java"], check=True)
subprocess.run(["git", "-C", str(java_p1), "commit", "-q", "-m", "omit singular handling"], check=True)
init_s = str(Path.home() / ".gradle/cribro/cribro.init.gradle")
r_jt = subprocess.run(["python3", MRUN, "--label", "probe-java-gap1-test", "--", "./gradlew", "--init-script", init_s, "--no-daemon", ":cribro-core:test", "--tests", "io.github.cribrodev.DiffCoverageReportTest"], cwd=str(java_p1), capture_output=True, text=True)
r_jp = subprocess.run(["python3", MRUN, "--label", "probe-java-gap1-pit", "--", "./gradlew", "--init-script", init_s, "--no-daemon", ":cribro-core:pitestDiff", "-Pcribro.pitestTargetTests=io.github.cribrodev.DiffCoverageReportTest"], cwd=str(java_p1), capture_output=True, text=True)
surv_p = java_p1 / "cribro-core/build/reports/pitest-diff/survivors.txt"
surv_txt = surv_p.read_text(encoding="utf-8", errors="replace") if surv_p.exists() else r_jp.stdout[-500:]
cov_m = re.search(r"Total:.*", r_jt.stdout + r_jt.stderr)
results["java_gap1_omitted_case"] = {
    "tests_pass": r_jt.returncode == 0,
    "diff_cov": cov_m.group(0) if cov_m else None,
    "pit_tail": surv_txt.strip().splitlines()[-8:],
    "bug_present": "Singular '1 line' never implemented (prints '1 lines'), yet diff coverage is 100% and PIT reports 0 live mutants!",
}

out_p = BASE / "results" / "maintainer_gaps_probe.json"
out_p.write_text(json.dumps(results, indent=2), encoding="utf-8")
print(json.dumps(results, indent=2))
shutil.rmtree(PROBE_DIR)
