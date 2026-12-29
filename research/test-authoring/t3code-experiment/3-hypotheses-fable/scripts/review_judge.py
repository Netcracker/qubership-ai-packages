#!/usr/bin/env python3
"""Compare the removal requests a blind reader found in the review reports with those the reviews declared.

The reader (a fresh Neon agent) saw the 18 reports under random names, without arm, model, or task. For each request
it names the one test that would disappear; the script then counts the live defects that only this test catches, from
the per-defect lists of failing tests of the reviewed set. Writes results/review_judge.csv.
"""
import csv, json, re
from pathlib import Path

O = Path("/home/t3/research/2026-12-29-skill-hypotheses-fable/results")
key = json.loads((O / "review_judge_key.json").read_text())
rem = json.loads((O / "review_judge_removals.json").read_text())
runs = {}
for l in (O / "runs.jsonl").read_text().splitlines():
    r = json.loads(l); runs[r["run_id"]] = r
ref = {}
for r in runs.values():
    if r["arm"] == "REFrw" and (O / "t3" / f'{r["run_id"]}.json').exists():
        ref[r["slot"]] = json.loads((O / "t3" / f'{r["run_id"]}.json').read_text())
declared = {r["run_id"]: r for r in csv.DictReader(open(O / "review_runs.csv"))}


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


rows = []
for jid, rid in sorted(key.items(), key=lambda kv: (runs[kv[1]]["slot"], runs[kv[1]]["model"], runs[kv[1]]["arm"])):
    r = runs[rid]; g = ref[r["slot"]]
    live = [d for d in g["defects"] if d.get("caught")]
    names = {n for d in live for n in d["failed_names"]} | {n[1] for n in g["added_test_names"]}
    items = rem.get(jid, [])
    lost = 0; unmatched = 0
    for it in items:
        t = norm(it["test_to_remove"])
        m = {n for n in names if t and (norm(n).endswith(t) or t in norm(n))}
        if not m:
            unmatched += 1
        if len(m) == 1:
            lost += sum(1 for d in live if set(d["failed_names"]) == m)
    d = declared.get(rid, {})
    rows.append({"run_id": rid, "slot": r["slot"], "arm": r["arm"], "model": r["model"], "rep": r.get("rep", "1"),
                 "reader_remove": sum(i["action"] == "remove" for i in items),
                 "reader_merge": sum(i["action"] == "merge" for i in items),
                 "reader_substantive": sum(i["label"] == "substantive" for i in items),
                 "declared_remove": d.get("remove_findings", ""), "declared_merge": d.get("merge_findings", ""),
                 "test_to_remove": " | ".join(i["test_to_remove"] for i in items)[:200],
                 "title_not_matched_to_a_test": unmatched, "live_defects": len(live),
                 "defects_only_that_test_catches": lost})
with open(O / "review_judge.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for x in rows:
    print(x["slot"], x["model"], x["arm"], x["rep"], x["run_id"], "reader rm/merge", x["reader_remove"], x["reader_merge"], "subst", x["reader_substantive"],
          "declared", x["declared_remove"], x["declared_merge"], "lost", x["defects_only_that_test_catches"], "unmatched", x["title_not_matched_to_a_test"], "|", x["test_to_remove"][:90])
