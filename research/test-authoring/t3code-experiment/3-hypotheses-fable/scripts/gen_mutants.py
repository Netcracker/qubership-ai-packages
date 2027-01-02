#!/usr/bin/env python3
"""Generate mechanical mutants on the lines a PR added to product code.

Usage (cwd /home/t3/t3code): gen_mutants.py SLOT [N=6]
One mutant changes one operator or literal on one added line. The line has to be unique in its file, so that the
edit applies as an exact one-off replacement. The sample is fixed by a seed derived from the slot.
"""
import json, random, re, subprocess, sys
from pathlib import Path

OUT = Path("/home/t3/research/2026-12-29-skill-hypotheses-fable")
STUDY = Path("/home/t3/research/2026-12-28-test-authoring-rewrite")
OPS = [
    ("eq", re.compile(r"(?<![=!])===(?!=)"), "!=="), ("ne", re.compile(r"!==(?!=)"), "==="),
    ("and", re.compile(r"&&"), "||"), ("or", re.compile(r"\|\|(?!=)"), "&&"),
    ("true", re.compile(r"\btrue\b"), "false"), ("false", re.compile(r"\bfalse\b"), "true"),
    ("lt", re.compile(r"(?<=\s)<(?=\s)"), "<="), ("gt", re.compile(r"(?<=\s)>(?=\s)"), ">="),
    ("le", re.compile(r"(?<=\s)<=(?=\s)"), "<"), ("ge", re.compile(r"(?<=\s)>=(?=\s)"), ">"),
    ("not", re.compile(r"(?<![!=\w])!(?=[\w(])"), ""), ("nullish", re.compile(r"\?\?(?!=)"), "&&"),
    ("plus1", re.compile(r"\+ 1\b"), "- 1"), ("minus1", re.compile(r"- 1\b"), "+ 1"),
]


def main():
    slot = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    doc = json.loads((STUDY / "data" / "sample_fixed.json").read_text())
    e = {x["slot_id"]: x for x in doc["main"]}[slot]
    cands = []
    for rel in e["prod_files"]:
        if not re.search(r"\.(ts|tsx|mts|js|mjs)$", rel) or rel.endswith(".d.ts"):
            continue
        try:
            new = subprocess.check_output(["git", "show", f"{e['sha']}:{rel}"]).decode()
        except subprocess.CalledProcessError:
            continue
        diff = subprocess.check_output(["git", "diff", "-U0", e["parent"], e["sha"], "--", rel]).decode()
        added = [l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")]
        for line in added:
            s = line.strip()
            if not s or s.startswith(("//", "*", "/*", "import ", "export type", "type ")) or new.count(line + "\n") != 1:
                continue
            code = line.split("//")[0]
            for name, rx, rep in OPS:
                ms = list(rx.finditer(code))
                if ms:
                    m = ms[0]
                    cands.append({"file": rel, "op": name, "old_str": line + "\n",
                                  "new_str": line[:m.start()] + rep + line[m.end():] + "\n"})
    rnd = random.Random(f"fable-mutants-{slot}")
    rnd.shuffle(cands)
    picked, seen = [], set()
    for c in cands:  # at most one mutant per line first
        if c["old_str"] not in seen:
            picked.append(c); seen.add(c["old_str"])
        if len(picked) == n:
            break
    defects = [{"defect_id": f"X{i+1}", "kind": "mechanical:" + c["op"], "description": c["new_str"].strip(),
                "edits": [{"file": c["file"], "old_str": c["old_str"], "new_str": c["new_str"]}]}
               for i, c in enumerate(picked)]
    (OUT / "results" / "mutants").mkdir(parents=True, exist_ok=True)
    (OUT / "results" / "mutants" / f"{slot}.json").write_text(json.dumps(
        {"slot_id": slot, "candidates": len(cands), "defects": defects}, indent=1))
    print(slot, "candidates", len(cands), "picked", len(defects))


if __name__ == "__main__":
    main()
