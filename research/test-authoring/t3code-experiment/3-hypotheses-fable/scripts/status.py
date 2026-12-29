#!/usr/bin/env python3
"""Print one line per graded writer run."""
import glob, json
O = "/home/t3/research/2026-12-29-skill-hypotheses-fable/results/"
rows = [json.load(open(f)) for f in glob.glob(O + "t3/*.json")]
for r in sorted(rows, key=lambda r: (r["slot"], r["model"], r["arm"])):
    print(r["slot"], r["model"], r["arm"], r["run_id"], "tests", r["tests_added"], "lines", r["added_lines"],
          "own", r["doubles"].get("own_total"), "seeded", f'{r["caught_seeded"]}/{r["n_seeded"]}',
          "mech", f'{r["caught_mech"]}/{r["n_mech"]}', "clean", r["clean_passed"], "lost", len(r["lost_test_names"]),
          "prod", len(r["product_changed"]))
for f in sorted(glob.glob(O + "go/*.json")):
    r = json.load(open(f))
    print("GO", r["model"], r["arm"], r["run_id"], "leaf", r["leaf_tests"], "failed", len(r["leaf_failed"]),
          "+", r["test_lines_added"], "-", r["test_lines_deleted"], "diff", r["diff_mutants"], "pkg", r["pkg_mutants"],
          "prod", r["product_changed"])
