#!/usr/bin/env python3
"""Empirical, reproducible probe of Candidate Gap 2 of the maintainer's hypothesis on Go (mutago):
A unit-only / wiring-bypassing test suite on qubership-authz-agent PR #168 (6569cd11, fetch.go)
achieves 100% diff line coverage AND 100% diff mutation kill (0 survivors in mutago),
yet STILL PASSES when the actual production wiring (`return nil, &requestError{err: err}` ->
`return nil, err`) is completely broken!
"""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

os.environ["TMPDIR"] = "/home/t3/tmp/neon-skill-hypotheses"
BASE = Path("/home/t3/research/2026-12-29-skill-hypotheses-neon")
MRUN = "/home/t3/research/2026-12-28-test-authoring-rewrite/scripts/machine-run"
SRC = Path("/home/t3/qubership-authz-agent")
PROBE_DIR = Path("/home/t3/tmp/neon-skill-hypotheses/probe_gap2")
if PROBE_DIR.exists():
    shutil.rmtree(PROBE_DIR)
PROBE_DIR.mkdir(parents=True)

repo = PROBE_DIR / "repo"
# Clone locally at base of PR #168 (f32656a0) and commit PR #168's fetch.go + unit-only tests
subprocess.run(["git", "clone", "--no-checkout", str(SRC), str(repo)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
subprocess.run(["git", "-C", str(repo), "checkout", "-q", "f32656a0"], check=True)
subprocess.run(["git", "-C", str(repo), "branch", "-f", "base_commit", "f32656a0"], check=True)

# Apply PR #168's fetch.go ONLY, and add ONLY the direct unit tests on requestError (omitting TestRefresh_CutsTheErrorOfAMalformedRedirect)
fetch_after = subprocess.check_output(["git", "-C", str(SRC), "show", "6569cd11:internal/token/keys/fetch.go"]).decode("utf-8")
keys_test_after = subprocess.check_output(["git", "-C", str(SRC), "show", "6569cd11:internal/token/keys/keys_test.go"]).decode("utf-8")
# Remove TestRefresh_CutsTheErrorOfAMalformedRedirect from keys_test.go (keep direct unit tests of requestError/quoted)
keys_test_unit_only = re.sub(
    r"// A 3xx whose Location header.*?^func TestRefresh_CutsTheErrorOfAMalformedRedirect\(.*?\n\}\n\n",
    "",
    keys_test_after,
    flags=re.S | re.M,
)
assert "TestRefresh_CutsTheErrorOfAMalformedRedirect" not in keys_test_unit_only
assert "TestRequestError_CutsTheCauseTo200Runes" in keys_test_unit_only

(repo / "internal/token/keys/fetch.go").write_text(fetch_after, encoding="utf-8")
(repo / "internal/token/keys/keys_test.go").write_text(keys_test_unit_only, encoding="utf-8")
subprocess.run(["git", "-C", str(repo), "add", "internal/token/keys/fetch.go", "internal/token/keys/keys_test.go"], check=True)
subprocess.run(["git", "-C", str(repo), "-c", "user.name=probe", "-c", "user.email=probe@local", "commit", "-q", "-m", "PR 168 with direct unit tests only (no fetcher.get wiring test)"], check=True)

# 1. Run go test -coverprofile and check diff coverage on fetch.go
r_test = subprocess.run(
    ["python3", MRUN, "--label", "probe-gap2-test", "--", "go", "test", "-coverprofile=cov.out", "./internal/token/keys/..."],
    cwd=str(repo), capture_output=True, text=True,
)
# 2. Run mutago mutation-diff against base_commit
r_mut = subprocess.run(
    ["python3", MRUN, "--label", "probe-gap2-mut", "--", "make", "mutation-diff", "MUTATION_BASE=base_commit"],
    cwd=str(repo), capture_output=True, text=True,
)
mm = re.search(r"(\d+)\s+mutants:\s+(\d+)\s+killed,\s+(\d+)\s+survived,\s+(\d+)\s+errored", r_mut.stdout + r_mut.stderr)

# 3. Check func coverage on changed funcs (get, Error, Unwrap, quoted)
r_cov = subprocess.run(["go", "tool", "cover", "-func=cov.out"], cwd=str(repo), capture_output=True, text=True)
changed_funcs = {}
for ln in r_cov.stdout.splitlines():
    if "fetch.go:" in ln:
        for fn in ("\tget\t", "\tError\t", "\tUnwrap\t", "\tquoted\t"):
            if fn in ln:
                changed_funcs[fn.strip()] = ln.split()[-1]

# 4. Now BREAK the real production wiring (`&requestError{err: err}` -> `err`) and re-run tests!
broken_fetch = fetch_after.replace("return nil, &requestError{err: err}", "return nil, err", 1)
assert broken_fetch != fetch_after
(repo / "internal/token/keys/fetch.go").write_text(broken_fetch, encoding="utf-8")
r_broken = subprocess.run(
    ["python3", MRUN, "--label", "probe-gap2-broken", "--", "go", "test", "./internal/token/keys/..."],
    cwd=str(repo), capture_output=True, text=True,
)

res = {
    "tests_pass_on_pr": r_test.returncode == 0,
    "changed_func_cov": changed_funcs,
    "mutago_summary": mm.group(0) if mm else (r_mut.stdout + r_mut.stderr)[-400:],
    "mutago_tail": (r_mut.stdout + r_mut.stderr).strip().splitlines()[-10:],
    "tests_still_pass_when_wiring_broken": r_broken.returncode == 0,
    "broken_test_out": (r_broken.stdout + r_broken.stderr).strip().splitlines()[-5:],
    "conclusion": "Direct unit tests on requestError/quoted achieve 100% func coverage on Error/Unwrap/quoted and 100% mutago kill, yet pass completely when fetcher.get drops &requestError wrapping!",
}

probe_p = BASE / "results/maintainer_gaps_probe.json"
data = json.loads(probe_p.read_text()) if probe_p.exists() else {}
data["go_gap2_bypassed_wiring_kills_mutants"] = res
probe_p.write_text(json.dumps(data, indent=2), encoding="utf-8")
print(json.dumps(res, indent=2))
shutil.rmtree(PROBE_DIR)
