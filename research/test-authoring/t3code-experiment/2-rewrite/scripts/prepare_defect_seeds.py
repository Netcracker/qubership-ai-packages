#!/usr/bin/env python3
"""Prepare blind defect-seeding directories (TASK.md + product_diff.patch + after-PR product files ONLY;
NEVER any test files) and discover any real later bug-fix commits touching the same product files."""
import argparse
import json
import shutil
import subprocess
from pathlib import Path

BASE = Path("/home/t3/research/2026-12-28-test-authoring-rewrite")
DATA = BASE / "data"

def prepare_defect_dir(pr_entry: dict, out_dir: Path):
    sha = pr_entry["sha"]
    parent = pr_entry["parent"]
    pr = pr_entry["pr"]
    slot = pr_entry["slot_id"]

    if out_dir.exists():
        shutil.rmtree(out_dir)
    pdir = out_dir / "product_files"
    pdir.mkdir(parents=True)

    shutil.copy2(DATA / "pr_statements" / f"pr_{pr}.md", out_dir / "TASK.md")

    prod_files = list(pr_entry["prod_files"])
    diff_txt = subprocess.check_output(
        ["git", "diff", parent, sha, "--"] + prod_files
    ).decode("utf-8", errors="replace")
    (out_dir / "product_diff.patch").write_text(diff_txt)

    for rel in prod_files:
        try:
            content = subprocess.check_output(["git", "show", f"{sha}:{rel}"])
            dst = pdir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(content)
        except subprocess.CalledProcessError:
            pass

    # Find real later fix(...) commits on origin/main touching these product files (after sha)
    later_log = subprocess.check_output([
        "git", "log", "--first-parent", "--format=%H\t%ci\t%s",
        f"{sha}..origin/main", "--"
    ] + prod_files).decode("utf-8", errors="replace").splitlines()
    later_fixes = []
    for ln in later_log:
        parts = ln.split("\t", 2)
        if len(parts) == 3 and parts[2].lower().startswith("fix"):
            later_fixes.append({"sha": parts[0], "date": parts[1], "subject": parts[2]})
    (out_dir / "later_fixes.json").write_text(json.dumps({
        "slot_id": slot, "pr": pr, "prod_files": prod_files, "later_fixes": later_fixes
    }, indent=2))
    return {"slot": slot, "pr": pr, "prod_files": len(prod_files), "later_fixes": len(later_fixes)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--group", choices=["pilot", "main"], required=True)
    ap.add_argument("--slots", nargs="*", help="Optional subset of slot IDs")
    args = ap.parse_args()

    doc = json.loads((DATA / "sample_fixed.json").read_text())
    items = doc[args.group]
    if args.slots:
        items = [x for x in items if x["slot_id"] in set(args.slots)]
    root = Path(f"/home/t3/tmp/test-authoring-exp/defects/{args.group}")
    res = []
    for item in items:
        r = prepare_defect_dir(item, root / f"{item['slot_id']}_pr{item['pr']}")
        res.append(r)
    print(json.dumps(res, indent=2))

if __name__ == "__main__":
    main()
