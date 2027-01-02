#!/usr/bin/env python3
"""Scan pre-#49319 merged PRs (2026-11-05..2026-12-05) on origin/main,
measure exact #49319 deletion share of the PR's added test cases,
measure static mock usage in the PR's added test lines (plus file-level vi.mock),
and stratify into 2 (mostly_deleted vs mostly_kept) x 2 (mock_heavy vs no_mock) x 3 (server, web_client, shared).
"""
import json
import os
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

os.environ["TMPDIR"] = "/home/t3/tmp/test-authoring-exp"

PREV_DATA = Path("/home/t3/research/2026-12-28-t3code-tests/data")
OUT_DIR = Path("/home/t3/research/2026-12-28-test-authoring-rewrite/data")
OUT_DIR.mkdir(parents=True, exist_ok=True)

PRE_SHA = "70ec4c2d737917b35b24889435c2747e86301fc3"

TEST_RE = re.compile(r"(^|/)([^/]+\.(test|spec)\.(ts|tsx|mts|mjs))$")
E2E_RE = re.compile(r"\.e2e\.")
BROWSER_TEST_RE = re.compile(r"\.browser\.test\.")
PROD_RE = re.compile(r"\.(ts|tsx|js|jsx|mts|mjs)$")
IGNORE_RE = re.compile(r"^(docs/|\.github/|\.agents/|\.claude/|evals/|scripts/|apps/marketing/)")

# Multi-line test declaration regex applied to joined added lines per file
TEST_DECL_MULTI_RE = re.compile(
    r"""(?:^|\n)\s*(?:it|test)(?:\.(?:effect|scoped|live|layer|only|skip|concurrent|sequential|fails|todo))?(?:\.(?:each|for)\s*\([\s\S]{0,400}?\))?\s*\(\s*(['"`])((?:\\.|(?!\1)[^\\\n])+)\1""",
    re.MULTILINE,
)

STRICT_MOCK_PATTERNS = [
    re.compile(r"\bvi\.mock\s*\("),
    re.compile(r"\bvi\.doMock\s*\("),
    re.compile(r"\bvi\.fn\s*\("),
    re.compile(r"\bvi\.spyOn\s*\("),
    re.compile(r"\bLayer\.mock\s*\("),
    re.compile(r"\.mockImplementation\s*\("),
    re.compile(r"\.mockReturnValue\s*\("),
    re.compile(r"\.mockResolvedValue\s*\("),
]
LAYER_MOCK_RE = re.compile(r"\bLayer\.(?:mock|succeed|effect)\s*\(")
VI_MOCK_RE = re.compile(r"\bvi\.(?:mock|doMock)\s*\(")
VI_FN_RE = re.compile(r"\bvi\.(?:fn|spyOn)\s*\(")

def load_deleted_tests():
    cat = json.loads((PREV_DATA / "deleted_tests_catalog.json").read_text())
    by_file = defaultdict(set)
    for t in cat["deleted_eligible"]:
        by_file[t["file"]].add(t["title"])
        by_file[t["file"]].add(t["fullName"])
    ns = {}
    for line in (PREV_DATA / "pr49319_name_status.tsv").read_text().splitlines():
        parts = line.split("\t")
        if len(parts) >= 2:
            ns[parts[1]] = parts[0]
    return by_file, ns

def main():
    del_by_file, ns_49319 = load_deleted_tests()
    pre_files = set(
        subprocess.check_output(["git", "ls-tree", "-r", "--name-only", PRE_SHA])
        .decode("utf-8", errors="replace")
        .splitlines()
    )

    raw = subprocess.check_output([
        "git", "log", "--first-parent", "--numstat",
        "--format=COMMIT\t%H\t%P\t%ct\t%s",
        "--since=2026-10-25T00:00:00Z", PRE_SHA
    ]).decode("utf-8", errors="replace")

    commits = []
    cur = None
    for line in raw.splitlines():
        if line.startswith("COMMIT\t"):
            if cur:
                commits.append(cur)
            _, h, parents, ts, subj = line.split("\t", 4)
            p_list = parents.split()
            cur = {
                "sha": h,
                "parent": p_list[0] if p_list else "",
                "num_parents": len(p_list),
                "ts": int(ts),
                "subject": subj,
                "files": [],
            }
        elif line.strip() and cur is not None:
            parts = line.split("\t")
            if len(parts) == 3:
                a, d, path = parts
                a = int(a) if a.isdigit() else 0
                d = int(d) if d.isdigit() else 0
                cur["files"].append((a, d, path))
    if cur:
        commits.append(cur)

    print(f"Total first-parent commits (2026-11-05..70ec4c2d7379): {len(commits)}")

    pre_candidates = []
    excl_counts = Counter()

    for c in commits:
        if c["num_parents"] != 1:
            excl_counts["not_single_parent"] += 1
            continue
        m = re.search(r"\(#(\d+)\)$", c["subject"])
        if not m:
            excl_counts["no_pr_number"] += 1
            continue
        pr_num = int(m.group(1))
        if c["subject"].lower().startswith(("revert ", "chore(deps)", "chore(release)", "docs(", "i18n:")):
            excl_counts["non_feature_or_revert"] += 1
            continue

        test_files = []
        prod_files = []
        has_rename = False
        has_e2e_or_native = False
        for a, d, p in c["files"]:
            if "=>" in p:
                has_rename = True
                continue
            if E2E_RE.search(p):
                has_e2e_or_native = True
                continue
            if p.endswith((".swift", ".kt", ".java", ".mm", ".m")):
                has_e2e_or_native = True
                continue
            if TEST_RE.search(p):
                test_files.append((a, d, p))
            elif PROD_RE.search(p) and not IGNORE_RE.search(p) and not re.search(r"(\.test\.|\.spec\.|testkit|__tests__|fixtures)", p):
                prod_files.append((a, d, p))

        if has_rename:
            excl_counts["has_file_rename"] += 1
            continue
        if has_e2e_or_native:
            excl_counts["has_e2e_or_native"] += 1
            continue
        if not test_files or not prod_files:
            excl_counts["missing_tests_or_prod"] += 1
            continue

        test_added = sum(a for a, d, p in test_files)
        prod_changed = sum(a + d for a, d, p in prod_files)
        if test_added < 25:
            excl_counts["too_few_test_lines"] += 1
            continue
        if prod_changed < 8 or prod_changed > 500 or len(prod_files) > 12 or len(test_files) > 5:
            excl_counts["prod_or_test_size_out_of_bounds"] += 1
            continue

        areas = set()
        for _, _, p in test_files:
            if p.startswith("apps/server/"):
                areas.add("server")
            elif p.startswith(("apps/web/", "apps/desktop/", "apps/mobile/")):
                areas.add("web_client")
            elif p.startswith("packages/"):
                areas.add("shared")
            else:
                areas.add("other")
        if len(areas) != 1 or "other" in areas:
            excl_counts["multi_or_other_area"] += 1
            continue
        area = next(iter(areas))

        t_paths = [p for _, _, p in test_files]
        if not all(p in pre_files for p in t_paths):
            excl_counts["test_file_missing_at_pre49319"] += 1
            continue

        has_browser_test = any(BROWSER_TEST_RE.search(p) for p in t_paths)
        pre_candidates.append({
            "pr": pr_num,
            "sha": c["sha"],
            "parent": c["parent"],
            "ts": c["ts"],
            "subject": c["subject"],
            "area": area,
            "has_browser_test": has_browser_test,
            "test_files": t_paths,
            "prod_files": [p for _, _, p in prod_files],
            "test_added_lines": test_added,
            "prod_changed_lines": prod_changed,
        })

    print(f"Pre-candidates before diff inspection: {len(pre_candidates)}")

    enriched = []
    for item in pre_candidates:
        diff = subprocess.check_output(
            ["git", "diff", "-U0", item["parent"], item["sha"], "--"] + item["test_files"]
        ).decode("utf-8", errors="replace")

        added_by_file = defaultdict(list)
        cur_file = None
        for line in diff.splitlines():
            if line.startswith("+++ b/"):
                cur_file = line[6:]
                continue
            if line.startswith("+") and not line.startswith("+++") and cur_file:
                added_by_file[cur_file].append(line[1:])

        added_tests = []
        strict_mock_hits = 0
        vi_mock_hits = 0
        layer_mock_hits = 0
        vi_fn_hits = 0
        file_level_vi_mock = 0

        for tf, lines in added_by_file.items():
            blob = "\n".join(lines)
            for m in TEST_DECL_MULTI_RE.finditer(blob):
                added_tests.append((tf, m.group(2)))
            for ln in lines:
                for pat in STRICT_MOCK_PATTERNS:
                    if pat.search(ln):
                        strict_mock_hits += 1
                        break
                if VI_MOCK_RE.search(ln):
                    vi_mock_hits += 1
                if LAYER_MOCK_RE.search(ln):
                    layer_mock_hits += 1
                if VI_FN_RE.search(ln):
                    vi_fn_hits += 1

        if len(added_tests) < 2:
            excl_counts["fewer_than_2_added_tests"] += 1
            continue

        # Also check if any of the test files at item["sha"] have top-level vi.mock/Layer.mock
        # (only needed if diff had 0 mocks, to avoid misclassifying a file that mocks everything at top)
        if strict_mock_hits == 0 and layer_mock_hits == 0:
            for tf in item["test_files"]:
                try:
                    content = subprocess.check_output(
                        ["git", "show", f"{item['sha']}:{tf}"]
                    ).decode("utf-8", errors="replace")
                    if VI_MOCK_RE.search(content):
                        file_level_vi_mock += len(VI_MOCK_RE.findall(content))
                except subprocess.CalledProcessError:
                    pass

        deleted_in_49319 = 0
        kept_in_49319 = 0
        for tf, tname in added_tests:
            if ns_49319.get(tf) == "D":
                deleted_in_49319 += 1
            elif tname in del_by_file.get(tf, set()):
                deleted_in_49319 += 1
            else:
                found = any(
                    fn == tname or fn.endswith(" " + tname) or fn.endswith(" > " + tname)
                    for fn in del_by_file.get(tf, set())
                )
                if found:
                    deleted_in_49319 += 1
                else:
                    kept_in_49319 += 1

        total_t = len(added_tests)
        del_ratio = deleted_in_49319 / total_t
        if del_ratio >= 0.6:
            del_stratum = "mostly_deleted"
        elif del_ratio <= 0.2:
            del_stratum = "mostly_kept"
        else:
            del_stratum = "mixed"

        if strict_mock_hits >= 2 or vi_mock_hits >= 1 or layer_mock_hits >= 2 or file_level_vi_mock >= 1:
            mock_stratum = "mock_heavy"
        elif strict_mock_hits == 0 and layer_mock_hits == 0 and file_level_vi_mock == 0:
            mock_stratum = "no_mock"
        else:
            mock_stratum = "light_mock"

        item.update({
            "added_test_count": total_t,
            "added_tests": [{"file": f, "title": t} for f, t in added_tests],
            "deleted_in_49319_count": deleted_in_49319,
            "kept_in_49319_count": kept_in_49319,
            "deleted_ratio_49319": round(del_ratio, 4),
            "deletion_stratum": del_stratum,
            "strict_mock_hits": strict_mock_hits,
            "vi_mock_hits": vi_mock_hits,
            "layer_mock_hits": layer_mock_hits,
            "vi_fn_hits": vi_fn_hits,
            "file_level_vi_mock": file_level_vi_mock,
            "mock_stratum": mock_stratum,
            "whole_file_deleted_49319": all(ns_49319.get(f) == "D" for f in item["test_files"]),
        })
        enriched.append(item)

    (OUT_DIR / "candidate_pool.json").write_text(json.dumps({
        "window": "2026-10-25..70ec4c2d7379 (2026-12-05)",
        "exclusions": dict(excl_counts),
        "total_enriched": len(enriched),
        "candidates": enriched,
    }, indent=2))

    print(f"Total enriched candidates: {len(enriched)}")
    print("Exclusions:", dict(excl_counts))
    grid = Counter((e["area"], e["deletion_stratum"], e["mock_stratum"]) for e in enriched)
    print("\nClean 2x2x3 cells (mostly_deleted/mostly_kept x mock_heavy/no_mock x area):")
    for area in ("server", "web_client", "shared"):
        for ds in ("mostly_deleted", "mostly_kept"):
            for ms in ("mock_heavy", "no_mock"):
                cnt = grid[(area, ds, ms)]
                nob = sum(1 for e in enriched if e["area"]==area and e["deletion_stratum"]==ds and e["mock_stratum"]==ms and not e["has_browser_test"])
                print(f"  {area:10s} | {ds:14s} | {ms:10s} : {cnt:4d} (non-browser: {nob})")

if __name__ == "__main__":
    main()
