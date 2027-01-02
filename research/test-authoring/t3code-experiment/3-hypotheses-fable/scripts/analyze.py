#!/usr/bin/env python3
"""Build results/t3_runs.csv (one row per writer run) and print the paired comparisons.

Tests added are counted by title without the describe path: a test whose block was renamed is not new.
Defects: D* seeded by study 2, X* mechanical, E* seeded blind for this study. A defect that no run and no reference
set of its slot catches is listed apart and left out of the "caught by someone" denominators.
"""
import collections, csv, glob, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from grade_run import count_own_doubles  # noqa: E402

OUT = Path("/home/t3/research/2026-12-29-skill-hypotheses-fable/results")


def titles(path):
    c = collections.Counter()
    for stem in glob.glob(str(path.with_suffix("")) + ".*.json"):
        d = json.load(open(stem))
        for tr in d.get("testResults", []):
            for a in tr.get("assertionResults", []):
                c[(Path(tr["name"]).name, a.get("title") or a.get("fullName"))] += 1
    return c


def load():
    rows = []
    for f in sorted(glob.glob(str(OUT / "t3" / "*.json"))):
        g = json.load(open(f))
        raw = OUT / "raw" / g["run_id"]
        after, before = titles(raw / "clean.json"), titles(raw / "before.json")
        added = sum((after - before).values()); removed = sum((before - after).values())
        defects = {d["defect_id"]: d for d in g["defects"] if d.get("applied")}
        x = OUT / "t3x" / (g["run_id"] + ".json")
        has_extra = x.exists()
        if has_extra:
            defects.update({d["defect_id"]: d for d in json.load(open(x))["defects"] if d.get("applied")})
        # Doubles in deleted lines: a harness that moved inside the file is not a new double.
        own_removed = 0
        for df in glob.glob(str(raw / "files" / "**" / "*.diff"), recursive=True):
            lines = open(df, errors="replace").read().splitlines()
            gone = "\n".join(l[1:] for l in lines if l.startswith("-") and not l.startswith("---"))
            new_text = open(df[:-5], errors="replace").read()
            own_removed += count_own_doubles(gone, new_text + "\n" + gone)["own_total"]
        rep2 = {json.loads(l)["run_id"] for l in open(OUT / "runs.jsonl") if '"rep": "2"' in l}
        # A second run of the control arm is shown as arm C2: the difference C2 - C is the noise of one run.
        rows.append({"run_id": g["run_id"], "slot": g["slot"], "arm": g["arm"] + ("2" if g["run_id"] in rep2 else ""), "model": g["model"],
                     "tests_added": added, "tests_removed": removed, "lines_added": g["added_lines"],
                     "lines_deleted": sum(v["deleted"] for v in g["per_file"].values()),
                     "own_doubles": g["doubles"].get("own_total", 0), "own_removed": own_removed,
                     "own_net": g["doubles"].get("own_total", 0) - own_removed, "own_layer": g["doubles"].get("own_layer", 0),
                     "own_vi_mock": g["doubles"].get("own_vi_mock", 0), "boundary_layer": g["doubles"].get("boundary_layer", 0),
                     "vi_fn": g["doubles"].get("vi_fn", 0), "clean_passed": g["clean_passed"],
                     "product_changed": len(g["product_changed"]), "wall_ms": g["clean_wall_ms"], "has_extra": has_extra,
                     "_caught": {k: bool(v.get("caught")) for k, v in defects.items()},
                     "_load_error": [k for k, v in defects.items() if v.get("load_error")]})
    return rows


def main():
    rows = load()
    by_slot = collections.defaultdict(list)
    for r in rows:
        by_slot[r["slot"]].append(r)
    live = {}
    for slot, rs in by_slot.items():
        ids = sorted({k for r in rs for k in r["_caught"]})
        live[slot] = [k for k in ids if any(r["_caught"].get(k) for r in rs)]
        dead = [k for k in ids if k not in live[slot]]
        print(f"{slot}: defects {len(ids)}, caught by at least one set {len(live[slot])}, by none {dead}")
    for r in rows:
        L = live[r["slot"]]
        for pre, name in (("D", "seeded"), ("X", "mech"), ("E", "extra")):
            ks = [k for k in L if k.startswith(pre)]
            r[f"{name}_caught"] = sum(1 for k in ks if r["_caught"].get(k)); r[f"{name}_live"] = len(ks)
        if not r["has_extra"]:
            # The extra defects have not been run against this set: they are unknown, not missed.
            L = [k for k in L if not k.startswith("E")]
            r["extra_caught"] = r["extra_live"] = ""
        r["caught"] = sum(1 for k in L if r["_caught"].get(k)); r["live"] = len(L)
        r["missed"] = " ".join(k for k in L if not r["_caught"].get(k))
    cols = [c for c in rows[0] if not c.startswith("_")]
    with open(OUT / "t3_runs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    print()
    fmt = "{:5} {:5} {:7} {:>5} {:>5} {:>4} {:>4} {:>7} {:>7}  {}"
    print(fmt.format("slot", "model", "arm", "tests", "lines", "own", "net", "caught", "live", "missed"))
    for r in sorted(rows, key=lambda r: (r["slot"], r["model"], r["arm"])):
        print(fmt.format(r["slot"], r["model"], r["arm"], r["tests_added"], r["lines_added"], r["own_doubles"], r["own_net"], r["caught"], r["live"], r["missed"]))
    print()
    models = ("opus", "neon")
    for other in ("C2", "A", "B", "N"):
        for model in models:
            pairs = []
            for slot, rs in sorted(by_slot.items()):
                c = [r for r in rs if r["arm"] == "C" and r["model"] == model]
                o = [r for r in rs if r["arm"] == other and r["model"] == model]
                if c and o:
                    pairs.append((slot, c[0], o[0]))
            if not pairs:
                continue
            print(f"## {other} vs C, {model}, {len(pairs)} tasks")
            tc = to = 0
            for slot, a, b in pairs:
                # Defects are compared on the set that was run against both test sets.
                common = [k for k in live[slot] if k in a["_caught"] and k in b["_caught"]]
                ca = sum(a["_caught"][k] for k in common); cb = sum(b["_caught"][k] for k in common)
                only_a = " ".join(k for k in common if a["_caught"][k] and not b["_caught"][k])
                only_b = " ".join(k for k in common if b["_caught"][k] and not a["_caught"][k])
                print(f"  {slot}: tests {a['tests_added']}->{b['tests_added']}, lines {a['lines_added']}->{b['lines_added']}, "
                      f"own doubles added {a['own_doubles']}->{b['own_doubles']}, net {a['own_net']}->{b['own_net']}, caught {ca}->{cb} of {len(common)}"
                      + (f"; only C: {only_a}" if only_a else "") + (f"; only {other}: {only_b}" if only_b else ""))
                tc += ca; to += cb
            def tot(k, i):
                return sum(p[i][k] for p in pairs)
            def pct(x, y):
                return f"{(y - x) / x * 100:+.0f}%" if x else "n/a"
            print(f"  total: tests {tot('tests_added',1)}->{tot('tests_added',2)} ({pct(tot('tests_added',1), tot('tests_added',2))}), "
                  f"lines {tot('lines_added',1)}->{tot('lines_added',2)} ({pct(tot('lines_added',1), tot('lines_added',2))}), "
                  f"own doubles added {tot('own_doubles',1)}->{tot('own_doubles',2)}, net {tot('own_net',1)}->{tot('own_net',2)}, caught {tc}->{to}")


if __name__ == "__main__":
    main()
