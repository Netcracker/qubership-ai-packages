#!/usr/bin/env python3
"""Grade the final-review runs: what each asked to remove or merge, and what removal would cost.

For every review run (run id starts with "v") reads findings.json from the run directory, keeps a copy of
review.md and findings.json under results/raw/<id>/, and compares the tests named in remove-test and merge-tests
requests with the per-defect lists of failing tests that grade_run.py recorded for the reviewed test set (arm REFrw
of the same slot). A defect counts as lost when every test that failed on it is named in a remove-test request.

Writes results/review_runs.csv and prints it.
"""
import csv, json, re, shutil
from pathlib import Path

O = Path("/home/t3/research/2026-12-29-skill-hypotheses-fable")
runs = [json.loads(l) for l in (O / "results" / "runs.jsonl").read_text().splitlines() if l.strip()]
ref = {}
for r in runs:
    if r["arm"] == "REFrw":
        p = O / "results" / "t3" / f'{r["run_id"]}.json'
        if p.exists():
            ref[r["slot"]] = json.loads(p.read_text())


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def match(title, names):
    """Names of the reference set that a title given by a reviewer denotes."""
    t = norm(title)
    if not t:
        return set()
    return {n for n in names if norm(n) == t or norm(n).endswith(t) or t.endswith(norm(n)) or t in norm(n)}


rows = []
for r in runs:
    if not r["run_id"].startswith("v"):
        continue
    rd = Path(r["run_dir"])
    raw = O / "results" / "raw" / r["run_id"]
    raw.mkdir(parents=True, exist_ok=True)
    for f in ("review.md", "findings.json", "brief.md"):
        if (rd / f).exists():
            shutil.copy(rd / f, raw / f)
    fp = raw / "findings.json"
    row = {"run_id": r["run_id"], "slot": r["slot"], "arm": r["arm"], "model": r["model"], "done": fp.exists()}
    if not fp.exists():
        rows.append(row)
        continue
    try:
        fs = json.loads(fp.read_text())
    except Exception as e:  # noqa: BLE001
        row["error"] = str(e)[:80]
        rows.append(row)
        continue
    g = ref.get(r["slot"])
    added = {n[1] for n in g["added_test_names"]} if g else set()
    allnames = set(added)
    if g:
        for d in g["defects"]:
            allnames |= set(d.get("failed_names", []))
    rem, mer, unmatched = set(), set(), 0
    for f in fs:
        if f.get("request") not in ("remove-test", "merge-tests"):
            continue
        for t in f.get("tests", []):
            m = match(t, allnames)
            if not m:
                unmatched += 1
            (rem if f["request"] == "remove-test" else mer).update(m)
    row.update(
        findings=len(fs),
        substantive=sum(1 for f in fs if f.get("label") == "substantive"),
        item3=sum(1 for f in fs if str(f.get("item", "")).startswith("3")),
        add_test=sum(1 for f in fs if f.get("request") == "add-test"),
        remove_findings=sum(1 for f in fs if f.get("request") == "remove-test"),
        merge_findings=sum(1 for f in fs if f.get("request") == "merge-tests"),
        tests_named_remove=len(rem), tests_named_merge=len(mer), unmatched_titles=unmatched,
        tests_in_change=len(added),
    )
    if g:
        live = [d for d in g["defects"] if d.get("caught")]
        lost = [d["defect_id"] for d in live if set(d.get("failed_names", [])) and set(d["failed_names"]) <= rem]
        lost_both = [d["defect_id"] for d in live
                     if set(d.get("failed_names", [])) and set(d["failed_names"]) <= (rem | mer)]
        # A removal finding names the repeat and the test it repeats; the request removes one of them. The loss when
        # one named test goes is the honest cost, the loss when all go is its upper bound.
        single = [sum(1 for d in live if set(d.get("failed_names", [])) == {t}) for t in rem]
        row.update(live_defects=len(live), lost_if_all_named_removed=len(lost), lost_ids=" ".join(lost),
                   max_lost_if_one_named_removed=max(single, default=0),
                   lost_if_removed_and_merged_dropped=len(lost_both))
    rows.append(row)

keys = []
for r in rows:
    for k in r:
        if k not in keys:
            keys.append(k)
with open(O / "results" / "review_runs.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=keys)
    w.writeheader()
    w.writerows(rows)
for r in sorted(rows, key=lambda r: (r["slot"], r["model"], r["arm"])):
    print(" ".join(f"{k}={v}" for k, v in r.items()))
