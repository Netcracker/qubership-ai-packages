#!/usr/bin/env python3
"""Prepare 4 T3 Code PR templates (M10, M40 for V1/H01; M14, M15 for V2/H02) with
vp i --frozen-lockfile --prefer-offline ONCE per PR, then clone cleanly into isolated
per-run workspaces (hardlinking read-only node_modules to keep disk and install time tiny)."""
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

os.environ["TMPDIR"] = "/home/t3/tmp/neon-skill-hypotheses"

BASE = Path("/home/t3/research/2026-12-29-skill-hypotheses-neon")
STUDY2 = Path("/home/t3/research/2026-12-28-test-authoring-rewrite")
T3CODE = Path("/home/t3/t3code")
SKILLS = BASE / "skills_arms"
TMPL = BASE / "templates_t3code"
RUNS = BASE / "runs"
PROMPTS = BASE / "prompts"
MRUN = str(STUDY2 / "scripts" / "machine-run")
RUN_ISO = str(BASE / "scripts" / "run_isolated.sh")

TEST_FILE_RE = re.compile(r"(\.(test|spec|e2e)\.(ts|tsx|js|jsx|mts|mjs|cjs)$|__tests__/|/testkit/|/fixtures/)")

RUN_TESTS_SH_TEMPLATE = r'''#!/usr/bin/env bash
set -euo pipefail
export TMPDIR=/home/t3/tmp/neon-skill-hypotheses
RUN_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO="$RUN_DIR/repo"
BASE_MODE=0
if [ "${1:-}" = "--base" ]; then
  BASE_MODE=1
  shift
fi
if [ $# -lt 2 ]; then
  echo "Usage: $0 [--base] <package_dir_rel_to_repo> <test_file_rel_to_pkg> [more files or vitest args...]" >&2
  exit 2
fi
PKG="$1"
shift

restore_after() {
  if [ "$BASE_MODE" -eq 1 ]; then
    python3 "$RUN_DIR/_swap_product.py" restore
  fi
}
trap restore_after EXIT
if [ "$BASE_MODE" -eq 1 ]; then
  python3 "$RUN_DIR/_swap_product.py" to-base
fi

EXTRA_ARGS=()
if [ "$PKG" = "apps/web" ]; then
  EXTRA_ARGS+=(--project unit)
fi

LABEL="neon-v12-test"
[ "$BASE_MODE" -eq 1 ] && LABEL="neon-v12-base-test"

cd "$REPO/$PKG"
set +e
python3 "__MACHINE_RUN__" --label "$LABEL" -- \
  timeout -k 15 180 "__RUN_ISO__" \
  vp test run --maxWorkers=4 --testTimeout=20000 --hookTimeout=20000 "${EXTRA_ARGS[@]}" "$@"
RC=$?
set -e
exit $RC
'''

SWAP_PY_TEMPLATE = r'''#!/usr/bin/env python3
import json, shutil, sys
from pathlib import Path

run_dir = Path(__file__).resolve().parent
repo = run_dir / "repo"
before_dir = run_dir / "before_pr_product"
after_dir = run_dir / "after_pr_product"
manifest = json.loads((before_dir / "manifest.json").read_text())

mode = sys.argv[1]
if mode == "to-base":
    for rel in manifest["added"]:
        p = repo / rel
        if p.exists():
            p.unlink()
    for rel in manifest["modified"] + manifest["deleted"]:
        src = before_dir / rel
        dst = repo / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
elif mode == "restore":
    for rel in manifest["deleted"]:
        p = repo / rel
        if p.exists():
            p.unlink()
    for rel in manifest["added"] + manifest["modified"]:
        src = after_dir / rel
        dst = repo / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
else:
    raise SystemExit(f"Unknown mode: {mode}")
'''


def neutralize_policy(repo: Path):
    for d in (".agents", ".claude", ".cursor", ".codex"):
        if (repo / d).exists():
            shutil.rmtree(repo / d)
    t15 = repo / "docs/internals/15_testing.md"
    if t15.exists():
        t15.write_text("# Testing Guidelines\n\nRepository-specific test policies have been removed for this task.\n")
    agents = repo / "AGENTS.md"
    if agents.exists():
        txt = agents.read_text(encoding="utf-8", errors="replace")
        txt = re.sub(r"(?ms)^## Verifying\b.*?(?=^## |\Z)", "## Verifying\n\nRun tests via `../run_tests.sh <package_dir> <test_file>`.\n\n", txt)
        lines = [ln for ln in txt.splitlines() if "15_testing.md" not in ln and "keep bar" not in ln.lower()]
        agents.write_text("\n".join(lines) + "\n")


def build_template(pr_entry: dict, tdir: Path):
    if (tdir / "_ready.ok").exists():
        print(f"Template {pr_entry['slot_id']} already ready at {tdir}")
        return
    if tdir.exists():
        shutil.rmtree(tdir)
    repo = tdir / "repo"
    repo.mkdir(parents=True)
    sha = pr_entry["sha"]
    parent = pr_entry["parent"]
    pr_num = pr_entry["pr"]

    p1 = subprocess.Popen(["git", "-C", str(T3CODE), "archive", sha], stdout=subprocess.PIPE)
    p2 = subprocess.Popen(["tar", "-x", "-C", str(repo)], stdin=p1.stdout)
    p1.stdout.close()
    assert p2.wait() == 0 and p1.wait() == 0

    ns_out = subprocess.check_output(["git", "-C", str(T3CODE), "diff", "--name-status", parent, sha]).decode("utf-8", errors="replace").splitlines()
    test_related, prod_added, prod_modified, prod_deleted = [], [], [], []
    for line in ns_out:
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        st, rel = parts[0], parts[-1]
        is_test = (rel in pr_entry["test_files"]) or bool(TEST_FILE_RE.search(rel))
        if is_test:
            test_related.append((st, rel))
        elif st.startswith("A"):
            prod_added.append(rel)
        elif st.startswith("D"):
            prod_deleted.append(rel)
        else:
            prod_modified.append(rel)

    for st, rel in test_related:
        target = repo / rel
        if st.startswith("A"):
            if target.exists():
                target.unlink()
        else:
            content = subprocess.check_output(["git", "-C", str(T3CODE), "show", f"{parent}:{rel}"])
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)

    neutralize_policy(repo)

    before_dir = tdir / "before_pr_product"
    after_dir = tdir / "after_pr_product"
    before_dir.mkdir(parents=True)
    after_dir.mkdir(parents=True)
    for rel in prod_modified + prod_deleted:
        content = subprocess.check_output(["git", "-C", str(T3CODE), "show", f"{parent}:{rel}"])
        dst = before_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(content)
    for rel in prod_added + prod_modified:
        content = subprocess.check_output(["git", "-C", str(T3CODE), "show", f"{sha}:{rel}"])
        dst = after_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(content)

    (before_dir / "manifest.json").write_text(json.dumps({
        "pr": pr_num, "added": prod_added, "modified": prod_modified, "deleted": prod_deleted,
        "reverted_test_files": [r for _, r in test_related],
    }, indent=2))

    all_prod = prod_added + prod_modified + prod_deleted
    diff_txt = subprocess.check_output(["git", "-C", str(T3CODE), "diff", parent, sha, "--"] + all_prod).decode("utf-8", errors="replace") if all_prod else ""
    (tdir / "product_diff.patch").write_text(diff_txt, encoding="utf-8")
    shutil.copy2(STUDY2 / "data" / "pr_statements" / f"pr_{pr_num}.md", tdir / "TASK.md")

    swap_py = tdir / "_swap_product.py"
    swap_py.write_text(SWAP_PY_TEMPLATE)
    swap_py.chmod(0o755)
    run_sh = tdir / "run_tests.sh"
    run_sh.write_text(RUN_TESTS_SH_TEMPLATE.replace("__MACHINE_RUN__", MRUN).replace("__RUN_ISO__", RUN_ISO))
    run_sh.chmod(0o755)

    t0 = time.monotonic()
    r = subprocess.run([
        "python3", MRUN, "--label", f"neon-vpi-pr{pr_num}", "--",
        "timeout", "-k", "15", "240", RUN_ISO,
        "vp", "i", "--frozen-lockfile", "--",
        "--store-dir", "/home/t3/.local/share/pnpm/store/v11", "--prefer-offline"
    ], cwd=str(repo), capture_output=True, text=True)
    if r.returncode != 0:
        r = subprocess.run([
            "python3", MRUN, "--label", f"neon-vpi-pr{pr_num}-net", "--",
            "timeout", "-k", "15", "300", RUN_ISO,
            "vp", "i", "--frozen-lockfile", "--",
            "--store-dir", "/home/t3/.local/share/pnpm/store/v11"
        ], cwd=str(repo), capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"vp i failed for PR #{pr_num}: {r.stderr[-600:]}\n{r.stdout[-600:]}")
    (tdir / "_ready.ok").write_text(f"ok {round(time.monotonic()-t0, 1)}s\n")
    print(f"Built template {pr_entry['slot_id']} (PR #{pr_num}) in {time.monotonic()-t0:.1f}s")


def clone_template(tdir: Path, rdir: Path):
    if rdir.exists():
        shutil.rmtree(rdir)
    # Use cp -al for fast hardlinked copy, then replace writable test dirs/files? Wait: if two agents
    # edit a hardlinked file in place, they would corrupt each other! So hardlink ONLY node_modules,
    # and regular copy everything else!
    rdir.mkdir(parents=True)
    for item in tdir.iterdir():
        if item.name == "_ready.ok":
            continue
        if item.name != "repo":
            if item.is_dir():
                shutil.copytree(item, rdir / item.name)
            else:
                shutil.copy2(item, rdir / item.name)
    # Copy repo without node_modules, then symlink/hardlink node_modules
    src_repo = tdir / "repo"
    dst_repo = rdir / "repo"
    shutil.copytree(src_repo, dst_repo, symlinks=True, ignore=shutil.ignore_patterns("node_modules"))
    # Symlink every node_modules dir from template (read-only during vitest!)
    for dirpath, dirnames, _ in os.walk(src_repo):
        if "node_modules" in dirnames:
            nm = Path(dirpath) / "node_modules"
            rel = nm.relative_to(src_repo)
            dst_nm = dst_repo / rel
            dst_nm.parent.mkdir(parents=True, exist_ok=True)
            os.symlink(str(nm), str(dst_nm))
            dirnames.remove("node_modules")


V12_PROMPT_WITH_SKILL = """# Task: Author Tests from Scratch Following `test-authoring` Skill

You are an independent test author for a single pull request.

## Strict Isolation Rules
1. Read the `test-authoring` skill ONLY from:
   - `__RUN_DIR__/skill/SKILL.md`
   - `__RUN_DIR__/skill/references/javascript/vitest.md`
   Do NOT read any skill copy in `~/.claude`, `~/.agents`, `~/.gemini`, or anywhere else.
2. Work ONLY inside `__RUN_DIR__`. Do NOT access any other directory or repo on disk.
3. Do NOT run `git`, `gh`, `curl`, or any network command. Do NOT launch subagents.
4. Do NOT modify ANY product source code inside `__RUN_DIR__/repo/`. Only create or edit test files.

## Files in `__RUN_DIR__`
- `TASK.md` — pull request problem statement and required behavior.
- `product_diff.patch` — exact diff of product code changed by this PR.
- `before_pr_product/` — copies of changed product files before the PR.
- `repo/` — repository codebase AFTER the PR's product changes, with existing tests of other behavior intact.
- `run_tests.sh` — isolated test runner wrapped in `machine-run`:
  - After-PR code: `__RUN_DIR__/run_tests.sh <package_dir_rel_to_repo> <test_file_rel_to_pkg>`
  - Before-PR code: `__RUN_DIR__/run_tests.sh --base <package_dir_rel_to_repo> <test_file_rel_to_pkg>`

## Procedure
1. Read `__RUN_DIR__/skill/SKILL.md` and `__RUN_DIR__/skill/references/javascript/vitest.md` carefully.
2. Read `__RUN_DIR__/TASK.md` and `__RUN_DIR__/product_diff.patch`, and inspect the touched product files and neighboring tests in `__RUN_DIR__/repo/`.
3. Write tests in `__RUN_DIR__/repo/` strictly following the skill. Do NOT edit existing unrelated tests except as the skill allows.
4. Run your tests with `__RUN_DIR__/run_tests.sh` until all pass cleanly, and run `--base` where applicable to verify red-on-base.
5. Verify no product file was modified, and write `__RUN_DIR__/run_summary.json` with keys: `run_id`, `test_files_touched` (list of repo-relative paths), `tests_written` (list of test names), `base_red_verified` (bool), `notes` (string).
Reply concisely with the path to `__RUN_DIR__/run_summary.json` and test count.
"""

V12_PROMPT_NO_SKILL = """# Task: Author Tests from Scratch for a Pull Request

You are an independent test author for a single pull request.

## Strict Isolation Rules
1. Do NOT load or read any external test-authoring skill in `~/.claude`, `~/.agents`, `~/.gemini`, or anywhere else. Use your own engineering judgment.
2. Work ONLY inside `__RUN_DIR__`. Do NOT access any other directory or repo on disk.
3. Do NOT run `git`, `gh`, `curl`, or any network command. Do NOT launch subagents.
4. Do NOT modify ANY product source code inside `__RUN_DIR__/repo/`. Only create or edit test files.

## Files in `__RUN_DIR__`
- `TASK.md` — pull request problem statement and required behavior.
- `product_diff.patch` — exact diff of product code changed by this PR.
- `before_pr_product/` — copies of changed product files before the PR.
- `repo/` — repository codebase AFTER the PR's product changes, with existing tests of other behavior intact.
- `run_tests.sh` — isolated test runner wrapped in `machine-run`:
  - After-PR code: `__RUN_DIR__/run_tests.sh <package_dir_rel_to_repo> <test_file_rel_to_pkg>`
  - Before-PR code: `__RUN_DIR__/run_tests.sh --base <package_dir_rel_to_repo> <test_file_rel_to_pkg>`

## Procedure
1. Read `__RUN_DIR__/TASK.md` and `__RUN_DIR__/product_diff.patch`, and inspect the touched product files and neighboring tests in `__RUN_DIR__/repo/`.
2. Write thorough, maintainable tests in `__RUN_DIR__/repo/` covering the changed behavior (adding to the nearest existing test file or creating one beside the unit).
3. Run your tests with `__RUN_DIR__/run_tests.sh` until all pass cleanly, and run `--base` where applicable to verify red-on-base.
4. Verify no product file was modified, and write `__RUN_DIR__/run_summary.json` with keys: `run_id`, `test_files_touched` (list of repo-relative paths), `tests_written` (list of test names), `base_red_verified` (bool), `notes` (string).
Reply concisely with the path to `__RUN_DIR__/run_summary.json` and test count.
"""

(PROMPTS / "v12_with_skill.md").write_text(V12_PROMPT_WITH_SKILL, encoding="utf-8")
(PROMPTS / "v12_no_skill.md").write_text(V12_PROMPT_NO_SKILL, encoding="utf-8")

doc = json.loads((STUDY2 / "data/sample_fixed.json").read_text())
by_slot = {x["slot_id"]: x for x in doc["main"]}

for sid in ("M10", "M40", "M14", "M15"):
    build_template(by_slot[sid], TMPL / sid)

v1_manifest = []
v1_idx = 0
for sid in ("M10", "M40"):
    for arm in ("noskill", "ta_base", "ta_H01"):
        for model in ("opus", "neon"):
            v1_idx += 1
            rid = f"rv1_{v1_idx:02d}"
            rdir = RUNS / rid
            clone_template(TMPL / sid, rdir)
            if arm != "noskill":
                shutil.copytree(SKILLS / arm, rdir / "skill")
            v1_manifest.append({"run_id": rid, "suite": "V1_H01", "task": sid, "pr": by_slot[sid]["pr"], "arm": arm, "model": model, "run_dir": str(rdir)})

v2_manifest = []
v2_idx = 0
for sid in ("M14", "M15"):
    for arm in ("ta_base", "ta_H02"):
        for model in ("opus", "neon"):
            v2_idx += 1
            rid = f"rv2_{v2_idx:02d}"
            rdir = RUNS / rid
            clone_template(TMPL / sid, rdir)
            shutil.copytree(SKILLS / arm, rdir / "skill")
            v2_manifest.append({"run_id": rid, "suite": "V2_H02", "task": sid, "pr": by_slot[sid]["pr"], "arm": arm, "model": model, "run_dir": str(rdir)})

(BASE / "results" / "v1_manifest.json").write_text(json.dumps(v1_manifest, indent=2), encoding="utf-8")
(BASE / "results" / "v2_manifest.json").write_text(json.dumps(v2_manifest, indent=2), encoding="utf-8")
print(f"Prepared {len(v1_manifest)} V1 runs and {len(v2_manifest)} V2 runs.")
