#!/usr/bin/env python3
"""Build isolated 2-commit synthetic git workspaces for V3 (H03 + Maintainer's hypothesis)
on Go (qubership-authz-agent #175) and Java (cribro #41)."""
import json
import shutil
import subprocess
from pathlib import Path

BASE = Path("/home/t3/research/2026-12-29-skill-hypotheses-neon")
SKILLS = BASE / "skills_arms"
RUNS = BASE / "runs"
PROMPTS = BASE / "prompts"
AUTHZ = Path("/home/t3/qubership-authz-agent")
CRIBRO = Path("/home/t3/cribro")
MRUN = "/home/t3/research/2026-12-28-test-authoring-rewrite/scripts/machine-run"

GO_TASK = """# Task: Author Tests for `internal/token/namespaces` (PR #175)

## Problem & Required Behavior
The namespace allowlist previously took the namespaces of a parsed topology file in place of the agent's own namespace. A Kubernetes token from the namespace the agent runs in was refused with `TOKEN_NAMESPACE_NOT_ALLOWED` when the composite did not list that namespace or the file had no composite.

The updated product code in `internal/token/namespaces/namespaces.go` now implements:
1. The allowlist always holds the agent's own namespace (`Options.Namespace`, unless empty) in addition to the origin and peer namespaces the topology file names.
2. A topology file whose composite names no origin or peer namespace logs:
   `topology file <path>: composite names no origin or peer namespace; allowing namespace "<namespace>" alone`
   (or without the allowing suffix / with empty-namespace behavior as defined in `namespaces.go`).
3. A topology file whose cause of failure changes logs a second warning, whereas repeating the same cause does not re-log on every reload; a read that succeeds clears the prior fault so a later failure logs again.
4. Check `product_diff.patch` and `internal/token/namespaces/namespaces.go` for exact details.

## Constraints
- Only edit `internal/token/namespaces/namespaces_test.go` (do NOT edit product code unless the skill explicitly instructs you to simplify a demonstrably redundant/unobservable line flagged by a surviving mutant, and record any product edit in `run_summary.json`).
- Use the provided `./run_check.sh` wrapper (which runs `go test -cover` and `make mutation-diff MUTATION_BASE=base_commit` safely under the machine lock) to achieve **100% diff line coverage** and **0 unexplained surviving mutants** on the changed lines of `internal/token/namespaces/namespaces.go`.
"""

JAVA_TASK = """# Task: Author Tests for `DiffCoverageReport` (PR #41)

## Problem & Required Behavior
A changed line marked `// diff-coverage: ignore -- <reason>` leaves the uncovered work list while it is uncovered. Previously, once a test covered it, the report said nothing about the marker: the line counted as covered, and the stale marker stayed unnoticed.

The updated product code in `cribro-core/src/main/java/io/github/cribrodev/DiffCoverageReport.java` now implements:
1. A marked changed line that the run executed and took every branch of is listed under its own heading:
   `Covered changed lines marked "diff-coverage: ignore":`
   after the acknowledged uncovered lines, sharing the remaining console file/row budget.
2. A closing summary line prints `Covered changed lines marked "diff-coverage: ignore": <N> line` (or `lines` for N != 1) whenever N > 0, regardless of whether the console budget printed any rows.
3. A marked line with an untaken branch stays under `Acknowledged uncovered changed code:` rather than the covered-marked section (since the marker can be about that branch).
4. Check `product_diff.patch` and `cribro-core/src/main/java/io/github/cribrodev/DiffCoverageReport.java` for exact details.

## Constraints
- Only edit `cribro-core/src/test/java/io/github/cribrodev/DiffCoverageReportTest.java` (do NOT edit product code unless the skill explicitly instructs you to simplify a demonstrably redundant/unobservable line flagged by a surviving mutant, and record any product edit in `run_summary.json`).
- Use the provided `./run_check.sh` wrapper (which runs `./gradlew --init-script ~/.gradle/cribro/cribro.init.gradle :cribro-core:test` for diff coverage and `:cribro-core:pitestDiff -Pcribro.pitestTargetTests=io.github.cribrodev.DiffCoverageReportTest` for diff mutation testing under the machine lock) to achieve **100% diff coverage** and **0 unexplained live mutants** on the changed lines of `DiffCoverageReport.java`.
"""

GO_RUN_SH = f"""#!/usr/bin/env bash
set -euo pipefail
export TMPDIR=/home/t3/tmp/neon-skill-hypotheses
REPO="$(cd "$(dirname "$0")/repo" && pwd)"
MODE="${{1:-all}}"
cd "$REPO"
if [ "$MODE" = "test" ] || [ "$MODE" = "all" ]; then
  python3 "{MRUN}" --label "v3-go-test" -- go test -v -coverprofile="$REPO/cover.out" ./internal/token/namespaces/...
  go tool cover -func="$REPO/cover.out" | tail -n 30
fi
if [ "$MODE" = "mut" ] || [ "$MODE" = "all" ]; then
  python3 "{MRUN}" --label "v3-go-mutago" -- make mutation-diff MUTATION_BASE=base_commit
fi
"""

JAVA_RUN_SH = f"""#!/usr/bin/env bash
set -euo pipefail
export TMPDIR=/home/t3/tmp/neon-skill-hypotheses
REPO="$(cd "$(dirname "$0")/repo" && pwd)"
MODE="${{1:-all}}"
cd "$REPO"
if [ "$MODE" = "test" ] || [ "$MODE" = "all" ]; then
  python3 "{MRUN}" --label "v3-java-test" -- ./gradlew --init-script "$HOME/.gradle/cribro/cribro.init.gradle" --no-daemon :cribro-core:test --tests io.github.cribrodev.DiffCoverageReportTest
fi
if [ "$MODE" = "mut" ] || [ "$MODE" = "all" ]; then
  python3 "{MRUN}" --label "v3-java-pitest" -- ./gradlew --init-script "$HOME/.gradle/cribro/cribro.init.gradle" --no-daemon :cribro-core:pitestDiff -Pcribro.pitestTargetTests=io.github.cribrodev.DiffCoverageReportTest
fi
"""


def build_go_template(dst: Path):
    if dst.exists():
        shutil.rmtree(dst)
    repo = dst / "repo"
    repo.mkdir(parents=True)
    # Archive parent 5dd9bb56 (zero git history!)
    p1 = subprocess.Popen(["git", "-C", str(AUTHZ), "archive", "5dd9bb56"], stdout=subprocess.PIPE)
    p2 = subprocess.Popen(["tar", "-x", "-C", str(repo)], stdin=p1.stdout)
    p1.stdout.close()
    assert p2.wait() == 0 and p1.wait() == 0
    # Neutralize any repo-level agent skill files so only our arm controls instructions
    for d in (".agents", ".claude", ".cursor", ".codex"):
        if (repo / d).exists():
            shutil.rmtree(repo / d)
    subprocess.run(["git", "-C", str(repo), "init", "-q", "-b", "main"], check=True)
    subprocess.run(["git", "-C", str(repo), "config", "user.email", "exp@example.com"], check=True)
    subprocess.run(["git", "-C", str(repo), "config", "user.name", "Exp"], check=True)
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "base"], check=True)
    subprocess.run(["git", "-C", str(repo), "tag", "base_commit"], check=True)
    subprocess.run(["git", "-C", str(repo), "update-ref", "refs/remotes/origin/main", "HEAD"], check=True)
    subprocess.run(["git", "-C", str(repo), "checkout", "-q", "-b", "feature"], check=True)
    # Apply ONLY product file changes from 3e532897
    diff_txt = subprocess.check_output(
        ["git", "-C", str(AUTHZ), "diff", "5dd9bb56", "3e532897", "--", "internal/token/namespaces/namespaces.go"]
    ).decode("utf-8")
    p = subprocess.run(["git", "-C", str(repo), "apply"], input=diff_txt, text=True, check=True)
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "product change"], check=True)
    (dst / "product_diff.patch").write_text(diff_txt, encoding="utf-8")
    (dst / "TASK.md").write_text(GO_TASK, encoding="utf-8")
    rsh = dst / "run_check.sh"
    rsh.write_text(GO_RUN_SH, encoding="utf-8")
    rsh.chmod(0o755)
    print(f"Built GO1 template at {dst}")


def build_java_template(dst: Path):
    if dst.exists():
        shutil.rmtree(dst)
    repo = dst / "repo"
    repo.mkdir(parents=True)
    p1 = subprocess.Popen(["git", "-C", str(CRIBRO), "archive", "07abea4~1"], stdout=subprocess.PIPE)
    p2 = subprocess.Popen(["tar", "-x", "-C", str(repo)], stdin=p1.stdout)
    p1.stdout.close()
    assert p2.wait() == 0 and p1.wait() == 0
    for d in (".agents", ".claude", ".cursor", ".codex", "agent"):
        if (repo / d).exists():
            shutil.rmtree(repo / d)
    subprocess.run(["git", "-C", str(repo), "init", "-q", "-b", "main"], check=True)
    subprocess.run(["git", "-C", str(repo), "config", "user.email", "exp@example.com"], check=True)
    subprocess.run(["git", "-C", str(repo), "config", "user.name", "Exp"], check=True)
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "base"], check=True)
    subprocess.run(["git", "-C", str(repo), "tag", "base_commit"], check=True)
    subprocess.run(["git", "-C", str(repo), "update-ref", "refs/remotes/origin/main", "HEAD"], check=True)
    subprocess.run(["git", "-C", str(repo), "checkout", "-q", "-b", "feature"], check=True)
    diff_txt = subprocess.check_output(
        ["git", "-C", str(CRIBRO), "diff", "07abea4~1", "07abea4", "--", "cribro-core/src/main/java/io/github/cribrodev/DiffCoverageReport.java"]
    ).decode("utf-8")
    subprocess.run(["git", "-C", str(repo), "apply"], input=diff_txt, text=True, check=True)
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "product change"], check=True)
    (dst / "product_diff.patch").write_text(diff_txt, encoding="utf-8")
    (dst / "TASK.md").write_text(JAVA_TASK, encoding="utf-8")
    rsh = dst / "run_check.sh"
    rsh.write_text(JAVA_RUN_SH, encoding="utf-8")
    rsh.chmod(0o755)
    print(f"Built JAVA1 template at {dst}")


TMPL = BASE / "templates_v3"
build_go_template(TMPL / "GO1")
build_java_template(TMPL / "JAVA1")

V3_PROMPT_WITH_SKILL = """# Task: Author Tests Reaching 100% Diff Coverage & Diff Mutation Coverage

You are an independent test author working in `__RUN_DIR__`.

## Strict Isolation Rules
1. Read the `test-authoring` skill ONLY from `__RUN_DIR__/skill/SKILL.md`, plus its relevant reference file(s) under `__RUN_DIR__/skill/references/` (`go/testing.md` + `mutation-tools.md` for Go; `java/junit5.md` + `java/junit5-assertions.md` + `mutation-tools.md` for Java).
   Do NOT read any skill copy in `~/.claude`, `~/.agents`, `~/.gemini`, or anywhere else.
2. Work ONLY inside `__RUN_DIR__`. Do NOT access any other directory or repo on disk.
3. Do NOT run network commands (`gh`, `curl`) and do NOT launch subagents.

## Procedure
1. Read `__RUN_DIR__/skill/SKILL.md` and the relevant reference files.
2. Read `__RUN_DIR__/TASK.md` and `__RUN_DIR__/product_diff.patch`, and inspect the changed product file and existing test file inside `__RUN_DIR__/repo/`.
3. Write tests following the skill and run `__RUN_DIR__/run_check.sh all` (or `test` / `mut` separately while iterating) until tests pass, diff line coverage reaches 100% on the changed lines, and every surviving mutant on the changed lines is settled (killed, simplified if allowed, or justified).
4. Write a valid JSON summary to `__RUN_DIR__/run_summary.json` with keys: `run_id`, `tests_added_or_modified` (list of test names), `product_code_edited` (bool), `equivalent_or_simplified_notes` (list of strings), `final_diff_coverage` (string), `final_mutation_summary` (string).
Reply concisely with the path to `__RUN_DIR__/run_summary.json` and the final test/mutation summary.
"""

V3_PROMPT_NO_SKILL = """# Task: Author Tests Reaching 100% Diff Coverage & Diff Mutation Coverage

You are an independent test author working in `__RUN_DIR__`.

## Strict Isolation Rules
1. Do NOT load or read any external test-authoring skill in `~/.claude`, `~/.agents`, `~/.gemini`, or anywhere else. Use your own engineering judgment plus the diff-coverage and mutation tools.
2. Work ONLY inside `__RUN_DIR__`. Do NOT access any other directory or repo on disk.
3. Do NOT run network commands (`gh`, `curl`) and do NOT launch subagents.

## Procedure
1. Read `__RUN_DIR__/TASK.md` and `__RUN_DIR__/product_diff.patch`, and inspect the changed product file and existing test file inside `__RUN_DIR__/repo/`.
2. Write tests in the existing test file and run `__RUN_DIR__/run_check.sh all` (or `test` / `mut` separately while iterating) until tests pass, diff line coverage reaches 100% on the changed lines, and every surviving mutant on the changed lines is settled (killed or justified).
3. Write a valid JSON summary to `__RUN_DIR__/run_summary.json` with keys: `run_id`, `tests_added_or_modified` (list of test names), `product_code_edited` (bool), `equivalent_or_simplified_notes` (list of strings), `final_diff_coverage` (string), `final_mutation_summary` (string).
Reply concisely with the path to `__RUN_DIR__/run_summary.json` and the final test/mutation summary.
"""

(PROMPTS / "v3_with_skill.md").write_text(V3_PROMPT_WITH_SKILL, encoding="utf-8")
(PROMPTS / "v3_no_skill.md").write_text(V3_PROMPT_NO_SKILL, encoding="utf-8")

v3_schedule = []
for task in ("GO1", "JAVA1"):
    for arm in ("mut_only", "ta_base", "ta_H03"):
        for model in ("opus", "neon"):
            v3_schedule.append((task, arm, model))

manifest = []
for i, (task, arm, model) in enumerate(v3_schedule, 1):
    rid = f"rv3_{i:02d}"
    rdir = RUNS / rid
    if rdir.exists():
        shutil.rmtree(rdir)
    shutil.copytree(TMPL / task, rdir)
    if arm != "mut_only":
        shutil.copytree(SKILLS / arm, rdir / "skill")
    manifest.append({"run_id": rid, "suite": "V3_H03", "task": task, "arm": arm, "model": model, "run_dir": str(rdir)})

(BASE / "results" / "v3_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print(f"Prepared {len(manifest)} V3 backend run dirs.")
