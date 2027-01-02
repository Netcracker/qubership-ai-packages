#!/usr/bin/env python3
"""Create one blinded writer run directory for the Go task (authz-agent 5b3bdf93). Usage: make_go_run.py ARM MODEL

ARM: C skill, A skill with H1, N no skill, G no skill with the mutation criterion, SG skill with the criterion.
"""
import json, re, secrets, shutil, subprocess, sys, time
from pathlib import Path

OUT = Path("/home/t3/research/2026-12-29-skill-hypotheses-fable")
EXP = Path("/home/t3/tmp/fable-hyp/exp")
GATE = """4. Run `make mutation-diff MUTATION_BASE=base` in `repo/` and act on its report. The tests are done only when
   every changed line of the product code is executed by a test (`go test -coverprofile`) and no mutant on the changed
   lines survives; a survivor that no test can kill is named in `notes` with the reason.
"""


def main():
    arm, model = sys.argv[1:3]
    rid = "g" + secrets.token_hex(4)
    run_dir = EXP / "runs" / rid
    (run_dir / "tmp").mkdir(parents=True)
    subprocess.check_call(["cp", "-a", str(OUT / "work" / "go" / "tmpl"), str(run_dir / "repo")])
    skill = {"C": "C", "A": "A", "SG": "C"}.get(arm)
    gate = arm in ("G", "SG")
    agents = (run_dir / "repo" / "AGENTS.md").read_text()
    if not gate:
        agents = agents.replace(" Mutation: mutago, through `make mutation-diff`.", "")
        agents = re.sub(r"\nFor a branch that changes Go code outside `test/`.*?\n\n(?=## Design choices)", "\n", agents, flags=re.S)
        assert "mutation" not in agents.lower(), "mutation text left in AGENTS.md"
    else:
        agents = agents.replace("run `make mutation-diff` after `git fetch`", "run `make mutation-diff MUTATION_BASE=base`")
    (run_dir / "repo" / "AGENTS.md").write_text(agents)
    subprocess.check_call(["git", "-C", str(run_dir / "repo"), "-c", "user.name=x", "-c", "user.email=x@example.invalid",
                           "commit", "-q", "--amend", "-a", "--no-edit"])
    msg = subprocess.check_output(["git", "-C", "/home/t3/qubership-authz-agent", "log", "-1", "--format=%B", "5b3bdf93"]).decode()
    (run_dir / "TASK.md").write_text(re.sub(r"\nAssisted-by:.*\n", "\n", msg))
    t = (OUT / "prompts" / "go_writer.md").read_text()
    if skill:
        shutil.copytree(OUT / "work" / "skills" / skill / "test-authoring", run_dir / "skill" / "test-authoring")
        t = t.replace("__SKILL_LINES__", "- `skill/test-authoring/SKILL.md` and `skill/test-authoring/references/` — the `test-authoring` skill. Read\n  `SKILL.md` and `references/go/testing.md` before writing, and follow the skill.\n")
        t = t.replace("__SKILL_READ__", "the skill, ").replace("__SKILL_BY__", " according to the skill")
    else:
        t = t.replace("__SKILL_LINES__", "").replace("__SKILL_READ__", "").replace("__SKILL_BY__", "")
    t = t.replace("__GATE__", GATE if gate else "")
    if gate:
        t = t.replace("4. Check that no product", "5. Check that no product").replace("5. Write `__RUN_DIR__", "6. Write `__RUN_DIR__")
    (run_dir / "brief.md").write_text(t.replace("__RUN_DIR__", str(run_dir)))
    rec = {"run_id": rid, "slot": "GO1", "pr": "authz-agent 5b3bdf93", "arm": arm, "model": model, "rep": "1",
           "run_dir": str(run_dir), "created": time.strftime("%Y-%m-%dT%H:%M:%S")}
    with open(OUT / "results" / "runs.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec))


if __name__ == "__main__":
    main()
