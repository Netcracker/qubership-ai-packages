#!/usr/bin/env python3
"""Create one blinded writer run directory for a T3 Code task.

Usage (cwd must be /home/t3/t3code, read-only git access): make_run.py SLOT ARM MODEL [REP]
ARM: C (skill at origin/main), A (H1), B (H2), N (no skill), S (shortened skill).
The directory name is random, so neither the path nor the brief names the arm.
"""
import hashlib, json, os, secrets, shutil, subprocess, sys, time
from pathlib import Path

OUT = Path("/home/t3/research/2026-12-29-skill-hypotheses-fable")
EXP = Path("/home/t3/tmp/fable-hyp/exp")
STUDY = Path("/home/t3/research/2026-12-28-test-authoring-rewrite")
sys.path.insert(0, str(OUT / "scripts"))
import prepare_export  # noqa: E402


def snapshot(repo: Path) -> dict:
    snap = {}
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in ("node_modules", ".turbo", "dist", ".vite", ".vite-temp")]
        for f in files:
            p = Path(root) / f
            if p.is_symlink():
                continue
            snap[str(p.relative_to(repo))] = hashlib.sha1(p.read_bytes()).hexdigest()
    return snap


def main():
    slot, arm, model = sys.argv[1:4]
    rep = sys.argv[4] if len(sys.argv) > 4 else "1"
    doc = json.loads((STUDY / "data" / "sample_fixed.json").read_text())
    entry = {x["slot_id"]: x for x in doc["main"]}[slot]
    rid = "r" + secrets.token_hex(4)
    run_dir = EXP / "runs" / rid
    info = prepare_export.prepare_export(entry, run_dir)
    if arm in ("C", "A", "B", "S"):
        shutil.copytree(OUT / "work" / "skills" / arm / "test-authoring", run_dir / "skill" / "test-authoring")
    tmpl = (OUT / "prompts" / ("writer_noskill.md" if arm not in ("C", "A", "B", "S") else "writer_skill.md")).read_text()
    (run_dir / "brief.md").write_text(tmpl.replace("__RUN_DIR__", str(run_dir)))
    (run_dir / "_snapshot.json").write_text(json.dumps(snapshot(run_dir / "repo")))
    rec = {"run_id": rid, "slot": slot, "pr": entry["pr"], "arm": arm, "model": model, "rep": rep,
           "run_dir": str(run_dir), "created": time.strftime("%Y-%m-%dT%H:%M:%S"), "vpi_s": info["vpi_s"]}
    with open(OUT / "results" / "runs.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec))


if __name__ == "__main__":
    main()
