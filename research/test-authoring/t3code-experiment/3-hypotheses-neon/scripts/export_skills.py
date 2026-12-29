#!/usr/bin/env python3
"""Export clean isolated skill trees for every validated arm (base and patched)."""
import shutil
import subprocess
from pathlib import Path

BASE = Path("/home/t3/research/2026-12-29-skill-hypotheses-neon")
REPO = BASE / "repo-skills"
PATCHES = BASE / "patches"
OUT = BASE / "skills_arms"

ARMS = [
    ("ta_base", "agent-packages/test-authoring/.apm/skills/test-authoring", None),
    ("ta_H01", "agent-packages/test-authoring/.apm/skills/test-authoring", "H01.diff"),
    ("ta_H02", "agent-packages/test-authoring/.apm/skills/test-authoring", "H02.diff"),
    ("ta_H03", "agent-packages/test-authoring/.apm/skills/test-authoring", "H03.diff"),
    ("fr_base", "agent-packages/final-review/.apm/skills/final-review", None),
    ("fr_H06", "agent-packages/final-review/.apm/skills/final-review", "H06.diff"),
    ("acr_base", "agent-packages/adversarial-code-review/.apm/skills/adversarial-code-review", None),
    ("acr_H09", "agent-packages/adversarial-code-review/.apm/skills/adversarial-code-review", "H09.diff"),
]

if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir(parents=True)

for name, rel_src, patch_name in ARMS:
    subprocess.run(["git", "-C", str(REPO), "checkout", "--", "."], check=True)
    subprocess.run(["git", "-C", str(REPO), "clean", "-fd"], check=True)
    if patch_name:
        subprocess.run(["git", "-C", str(REPO), "apply", str(PATCHES / patch_name)], check=True)
    shutil.copytree(REPO / rel_src, OUT / name)
    print(f"Exported {name} -> {OUT / name}")

subprocess.run(["git", "-C", str(REPO), "checkout", "--", "."], check=True)
subprocess.run(["git", "-C", str(REPO), "clean", "-fd"], check=True)
print("Done exporting all skill arms.")
