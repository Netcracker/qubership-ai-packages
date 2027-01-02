#!/usr/bin/env python3
"""Self-check: recompute a random sample of graded values from the raw output, by another route.

For each sampled (run, defect) the raw Vitest JSON of that defect run is read again and the number of failed
assertions is counted; "caught" must equal "at least one failed". For each sampled run the number of added tests is
recounted from the test file diff kept under raw/<id>/files (lines that open a test), and the own-module doubles are
listed from the same diff so that they can be read by hand. Writes results/selfcheck.txt.
"""
import glob, json, random, re
from pathlib import Path

O = Path("/home/t3/research/2026-12-29-skill-hypotheses-fable/results")
random.seed(20261229)
out = []
graded = [json.load(open(f)) for f in sorted(glob.glob(str(O / "t3" / "*.json")))]
writers = [g for g in graded if g["model"] in ("opus", "neon")]
pairs = []
for g in writers:
    ds = [d for d in g["defects"] if d.get("applied")]
    x = O / "t3x" / (g["run_id"] + ".json")
    if x.exists():
        ds += [d for d in json.load(open(x))["defects"] if d.get("applied")]
    pairs += [(g, d) for d in ds]
bad = 0
for g, d in random.sample(pairs, 12):
    failed = total = 0
    files = glob.glob(str(O / "raw" / g["run_id"] / f"def_{d['defect_id']}.*.json"))
    for f in files:
        for tr in json.load(open(f)).get("testResults", []):
            for a in tr.get("assertionResults", []):
                total += 1
                failed += a.get("status") == "failed"
    ok = (failed > 0) == bool(d.get("caught"))
    bad += not ok
    out.append(f"{g['run_id']} {g['slot']} {g['arm']} {g['model']} {d['defect_id']}: graded caught={d.get('caught')}, "
               f"raw files {len(files)}, assertions {total}, failed {failed} -> {'agrees' if ok else 'DISAGREES'}")
out.append("")
for g in random.sample(writers, 6):
    opened = 0
    for f in glob.glob(str(O / "raw" / g["run_id"] / "files" / "**" / "*.diff"), recursive=True):
        for l in open(f, errors="replace"):
            if l.startswith("+") and re.match(r"\+\s*(it|test)(\.effect|\.scoped|\.live)?(\.each\b.*)?\(", l):
                opened += 1
    out.append(f"{g['run_id']} {g['slot']} {g['arm']} {g['model']}: graded tests_added (full names) {g['tests_added']}, "
               f"lines in the diff that open a test {opened} (a table opens once and adds several), own doubles "
               f"{g['doubles'].get('own_total')} {g['doubles'].get('own_layer_tags')}")
out.append("")
out.append(f"defect verdicts that disagree with the raw output: {bad} of 12")
(O / "selfcheck.txt").write_text("\n".join(out) + "\n")
print("\n".join(out))
