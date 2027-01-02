#!/usr/bin/env python3
"""Prepare an isolated, git-free workspace export for an Arm R rewriting child.

Guarantees:
- NO .git directory, NO git history, NO remotes, NO later code.
- PR's test changes (and any test-only helper/fixture changes) reverted to parent commit.
- T3 Code's own test policy neutralized (docs/internals/15_testing.md, AGENTS.md, .agents/, .claude/).
- Product code at PR commit (<sha>) left intact, with exact before-PR product snapshot + product_diff.patch.
- Provides ./run_tests.sh [--base] <pkg_dir> <test_files...> wrapped in machine-run + run_isolated.sh.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

os.environ["TMPDIR"] = "/home/t3/tmp/test-authoring-exp"

BASE = Path("/home/t3/research/2026-12-28-test-authoring-rewrite")
SCRIPTS = BASE / "scripts"
DATA = BASE / "data"
SKILL_DIR = BASE / "skill" / "test-authoring"
MACHINE_RUN = str(SCRIPTS / "machine-run")
RUN_ISO = str(SCRIPTS / "run_isolated.sh")

TEST_FILE_RE = re.compile(r"(\.(test|spec|e2e)\.(ts|tsx|js|jsx|mts|mjs|cjs)$|__tests__/|/testkit/|/fixtures/)")

RUN_TESTS_SH_TEMPLATE = r'''#!/usr/bin/env bash
set -euo pipefail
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

if [ ! -d "$REPO/$PKG" ]; then
  echo "Package directory not found: $REPO/$PKG" >&2
  exit 2
fi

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
  HAS_BROWSER=0
  HAS_PROJECT_ARG=0
  for a in "$@"; do
    case "$a" in
      *".browser.test."*) HAS_BROWSER=1 ;;
      "--project"|"--project="*) HAS_PROJECT_ARG=1 ;;
    esac
  done
  if [ "$HAS_PROJECT_ARG" -eq 0 ]; then
    if [ "$HAS_BROWSER" -eq 1 ]; then
      EXTRA_ARGS+=(--project browser)
    else
      EXTRA_ARGS+=(--project unit)
    fi
  fi
fi

LABEL="armr-test"
[ "$BASE_MODE" -eq 1 ] && LABEL="armr-base-test"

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
        p = repo / d
        if p.exists():
            shutil.rmtree(p)

    t15 = repo / "docs/internals/15_testing.md"
    if t15.exists():
        t15.write_text(
            "# Testing Guidelines\n\n"
            "Repository-specific test policies have been removed for this task.\n"
            f"Follow ONLY the test-authoring skill at `{SKILL_DIR}`.\n"
        )

    agents = repo / "AGENTS.md"
    if agents.exists():
        txt = agents.read_text(encoding="utf-8", errors="replace")
        # Remove ## Verifying section up to next ## heading
        txt = re.sub(
            r"(?ms)^## Verifying\b.*?(?=^## |\Z)",
            "## Verifying\n\nRun tests via `../run_tests.sh <package_dir> <test_file>` and follow the provided `test-authoring` skill.\n\n",
            txt,
        )
        # Remove any remaining line referencing 15_testing.md or keep bar
        lines = [
            ln for ln in txt.splitlines()
            if "15_testing.md" not in ln and "keep bar" not in ln.lower()
        ]
        agents.write_text("\n".join(lines) + "\n")

def prepare_export(pr_entry: dict, run_dir: Path, install_deps: bool = True):
    sha = pr_entry["sha"]
    parent = pr_entry["parent"]
    pr_num = pr_entry["pr"]

    if run_dir.exists():
        shutil.rmtree(run_dir)
    repo = run_dir / "repo"
    repo.mkdir(parents=True)

    # 1. git archive at <sha> (zero .git metadata!)
    p1 = subprocess.Popen(["git", "archive", sha], stdout=subprocess.PIPE)
    p2 = subprocess.Popen(["tar", "-x", "-C", str(repo)], stdin=p1.stdout)
    p1.stdout.close()
    assert p2.wait() == 0 and p1.wait() == 0

    # 2. Classify all changed files between parent and sha
    ns_out = subprocess.check_output(
        ["git", "diff", "--name-status", parent, sha]
    ).decode("utf-8", errors="replace").splitlines()

    test_related = []
    prod_added = []
    prod_modified = []
    prod_deleted = []
    for line in ns_out:
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        status = parts[0]
        rel = parts[-1]
        is_test = (rel in pr_entry["test_files"]) or bool(TEST_FILE_RE.search(rel))
        if is_test:
            test_related.append((status, rel))
        else:
            if status.startswith("A"):
                prod_added.append(rel)
            elif status.startswith("D"):
                prod_deleted.append(rel)
            else:
                prod_modified.append(rel)

    # 3. Revert ALL test-related changes back to parent
    for status, rel in test_related:
        target = repo / rel
        if status.startswith("A"):
            if target.exists():
                target.unlink()
        else:
            # Restore from parent
            content = subprocess.check_output(["git", "show", f"{parent}:{rel}"])
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)

    # 4. Neutralize repo test policy
    neutralize_policy(repo)

    # 5. Save before_pr_product & after_pr_product snapshots and product_diff.patch
    before_dir = run_dir / "before_pr_product"
    after_dir = run_dir / "after_pr_product"
    before_dir.mkdir(parents=True)
    after_dir.mkdir(parents=True)
    for rel in prod_modified + prod_deleted:
        content = subprocess.check_output(["git", "show", f"{parent}:{rel}"])
        dst = before_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(content)
    for rel in prod_added + prod_modified:
        content = subprocess.check_output(["git", "show", f"{sha}:{rel}"])
        dst = after_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(content)

    manifest = {
        "pr": pr_num,
        "added": prod_added,
        "modified": prod_modified,
        "deleted": prod_deleted,
        "reverted_test_files": [r for _, r in test_related],
    }
    (before_dir / "manifest.json").write_text(json.dumps(manifest, indent=2))

    all_prod = prod_added + prod_modified + prod_deleted
    if all_prod:
        diff_txt = subprocess.check_output(
            ["git", "diff", parent, sha, "--"] + all_prod
        ).decode("utf-8", errors="replace")
    else:
        diff_txt = ""
    (run_dir / "product_diff.patch").write_text(diff_txt)

    # 6. Copy scrubbed TASK.md
    stmt_src = DATA / "pr_statements" / f"pr_{pr_num}.md"
    shutil.copy2(stmt_src, run_dir / "TASK.md")

    # 7. Write swap helper & run_tests.sh
    swap_py = run_dir / "_swap_product.py"
    swap_py.write_text(SWAP_PY_TEMPLATE)
    swap_py.chmod(0o755)

    run_sh = run_dir / "run_tests.sh"
    run_sh.write_text(
        RUN_TESTS_SH_TEMPLATE
        .replace("__MACHINE_RUN__", MACHINE_RUN)
        .replace("__RUN_ISO__", RUN_ISO)
    )
    run_sh.chmod(0o755)

    # 8. Install deps via vp i --frozen-lockfile --prefer-offline
    vpi_s = 0.0
    if install_deps:
        t0 = time.monotonic()
        r = subprocess.run([
            "python3", MACHINE_RUN, "--label", f"export-vpi-pr{pr_num}", "--",
            "timeout", "-k", "15", "240", RUN_ISO,
            "vp", "i", "--frozen-lockfile", "--",
            "--store-dir", "/home/t3/.local/share/pnpm/store/v11", "--prefer-offline"
        ], cwd=str(repo), capture_output=True, text=True)
        vpi_s = round(time.monotonic() - t0, 2)
        if r.returncode != 0:
            # Retry without --prefer-offline in case a single package wasn't cached
            r = subprocess.run([
                "python3", MACHINE_RUN, "--label", f"export-vpi-pr{pr_num}-net", "--",
                "timeout", "-k", "15", "300", RUN_ISO,
                "vp", "i", "--frozen-lockfile", "--",
                "--store-dir", "/home/t3/.local/share/pnpm/store/v11"
            ], cwd=str(repo), capture_output=True, text=True)
            vpi_s = round(time.monotonic() - t0, 2)
            if r.returncode != 0:
                raise RuntimeError(f"vp i failed for PR #{pr_num}: {r.stderr[-800:]}\n{r.stdout[-800:]}")

    # Verify NO .git exists anywhere inside run_dir
    assert not (repo / ".git").exists(), ".git leaked into export!"
    return {"run_dir": str(run_dir), "vpi_s": vpi_s, "prod_files": len(all_prod), "reverted_tests": len(test_related)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slot", required=True, help="Slot ID in sample_fixed.json, e.g. P01 or M01")
    ap.add_argument("--out", required=True, help="Target export directory")
    ap.add_argument("--no-install", action="store_true")
    args = ap.parse_args()

    doc = json.loads((DATA / "sample_fixed.json").read_text())
    all_items = {x["slot_id"]: x for x in doc["pilot"] + doc["main"]}
    if args.slot not in all_items:
        raise SystemExit(f"Unknown slot: {args.slot}")
    res = prepare_export(all_items[args.slot], Path(args.out), install_deps=not args.no_install)
    print(json.dumps(res, indent=2))

if __name__ == "__main__":
    main()
