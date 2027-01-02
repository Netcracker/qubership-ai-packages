#!/usr/bin/env python3
"""Re-evaluate the 4 exact behavioral defects on GO1 (internal/token/namespaces/namespaces.go)
for all 6 V3 GO1 runs (rv3_01..rv3_06) and update results/v3_eval.json."""
import json
import os
import subprocess
from pathlib import Path

os.environ["TMPDIR"] = "/home/t3/tmp/neon-skill-hypotheses"
BASE = Path("/home/t3/research/2026-12-29-skill-hypotheses-neon")
MRUN = "/home/t3/research/2026-12-28-test-authoring-rewrite/scripts/machine-run"

GO1_DEFECTS = [
    {
        "id": "GD1",
        "kind": "wrong_condition",
        "desc": "Empty Options.Namespace inserted into allowed map (Allows(\"\") returns true)",
        "old": '\tif a.opts.Namespace != "" {\n\t\tallowed[a.opts.Namespace] = true\n\t}',
        "new": '\tallowed[a.opts.Namespace] = true',
    },
    {
        "id": "GD2",
        "kind": "omitted_case",
        "desc": "Composite with empty domains fails to return errNoNamespace warning",
        "old": '\tif t.Composite != nil && len(named) == 0 {\n\t\treturn named, errNoNamespace\n\t}',
        "new": '\tif false {\n\t\treturn named, errNoNamespace\n\t}',
    },
    {
        "id": "GD3",
        "kind": "missing_state_reset",
        "desc": "Successful reload does not clear a.fault, so a later recurrence of the same error is suppressed",
        "old": '\ta.fault = cause\n\treturn allowed',
        "new": '\tif cause != "" {\n\t\ta.fault = cause\n\t}\n\treturn allowed',
    },
    {
        "id": "GD4",
        "kind": "omitted_case",
        "desc": "Own namespace added only on read error, omitted when topology file parses cleanly",
        "old": '\tif a.opts.Namespace != "" {\n\t\tallowed[a.opts.Namespace] = true\n\t}',
        "new": '\tif a.opts.Namespace != "" && err != nil {\n\t\tallowed[a.opts.Namespace] = true\n\t}',
    },
]

manifest = json.loads((BASE / "results/v3_manifest.json").read_text())
v3_eval_p = BASE / "results/v3_eval.json"
v3_rows = json.loads(v3_eval_p.read_text())
by_id = {r["run_id"]: r for r in v3_rows}

for entry in manifest:
    if entry["task"] != "GO1":
        continue
    repo = Path(entry["run_dir"]) / "repo"
    prod = repo / "internal/token/namespaces/namespaces.go"
    orig = prod.read_bytes()
    caught = []
    for d in GO1_DEFECTS:
        txt = prod.read_text(encoding="utf-8")
        assert txt.count(d["old"]) == 1, f"{d['id']} old not matched in {entry['run_id']}"
        prod.write_text(txt.replace(d["old"], d["new"], 1), encoding="utf-8")
        try:
            dr = subprocess.run(
                ["python3", MRUN, "--label", f"eval-godef-{entry['run_id']}-{d['id']}", "--", "go", "test", "./internal/token/namespaces/..."],
                cwd=str(repo), capture_output=True, text=True,
            )
            ok = dr.returncode != 0 and "[build failed]" not in (dr.stdout + dr.stderr)
        finally:
            prod.write_bytes(orig)
        caught.append({"id": d["id"], "kind": d["kind"], "caught": ok})
    by_id[entry["run_id"]]["defects_caught"] = sum(1 for c in caught if c["caught"])
    by_id[entry["run_id"]]["defects_total"] = len(caught)
    by_id[entry["run_id"]]["defects_detail"] = caught
    print(f"{entry['run_id']} ({entry['arm']} {entry['model']}): {by_id[entry['run_id']]['defects_caught']}/4 {[c['caught'] for c in caught]}")

v3_eval_p.write_text(json.dumps(v3_rows, indent=2), encoding="utf-8")
print("Updated results/v3_eval.json cleanly.")
