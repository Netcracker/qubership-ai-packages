#!/usr/bin/env python3
"""Draw fixed-seed stratified sample of PRs before inspecting test quality.
Seed: 2026122801
Cells: 3 areas (server, web_client, shared) x 2 deletion (mostly_deleted, mostly_kept) x 2 mock (mock_heavy, no_mock) = 12 cells.
Pilot: 6 PRs (4 Neon, 2 Opus), balanced across all factors.
Main Arm R: 60 PRs (5/cell; 40 Neon, 20 Opus, + 8 of the Opus PRs also done by Neon).
Extra Arm V: 24 PRs (2/cell).
Reserves: up to 5/cell for objective pre-experiment exclusions (e.g. empty PR statement, broken baseline test on Linux).
"""
import json
import random
import re
import subprocess
import time
from collections import Counter
from pathlib import Path

BASE = Path("/home/t3/research/2026-12-28-test-authoring-rewrite")
DATA = BASE / "data"
SEED = 2026122801

AREAS = ["server", "web_client", "shared"]
DELS = ["mostly_deleted", "mostly_kept"]
MOCKS = ["mock_heavy", "no_mock"]

PILOT_CELLS = [
    ("server", "mostly_deleted", "mock_heavy", "neon"),
    ("server", "mostly_kept", "no_mock", "opus"),
    ("web_client", "mostly_deleted", "no_mock", "neon"),
    ("web_client", "mostly_kept", "mock_heavy", "neon"),
    ("shared", "mostly_deleted", "mock_heavy", "opus"),
    ("shared", "mostly_kept", "no_mock", "neon"),
]

# 4 cells get (4 neon, 1 opus); 8 cells get (3 neon, 2 opus) -> 40 neon, 20 opus
ONE_OPUS_CELLS = {
    ("server", "mostly_deleted", "no_mock"),
    ("web_client", "mostly_deleted", "mock_heavy"),
    ("shared", "mostly_kept", "mock_heavy"),
    ("shared", "mostly_kept", "no_mock"),
}

def check_gh_rate_limit():
    out = subprocess.check_output(["gh", "api", "rate_limit", "--jq", ".rate.remaining"]).decode().strip()
    rem = int(out)
    if rem < 1500:
        raise RuntimeError(f"GitHub API rate limit too low: {rem} < 1500")
    return rem

def fetch_pr_meta(pr_num: int, cache_dir: Path):
    cache_file = cache_dir / f"pr_{pr_num}.json"
    if cache_file.exists():
        return json.loads(cache_file.read_text())
    raw = subprocess.check_output([
        "gh", "api", f"repos/pingdotgg/t3code/pulls/{pr_num}",
        "--jq", "{number, title, body, merged_at, base_sha: .base.sha, head_sha: .head.sha, user: .user.login}"
    ]).decode("utf-8", errors="replace")
    meta = json.loads(raw)
    cache_file.write_text(json.dumps(meta, indent=2))
    return meta

def scrub_statement(title: str, body: str) -> str:
    """Remove anything from PR title/body that names or describes tests, verification sections,
    test file paths, or test runs, while preserving the user problem, change summary, and user scenario."""
    body = (body or "").replace("\r\n", "\n")

    # Remove whole markdown sections whose heading is about tests / verification / surfaces / checklist / model attribution
    section_drop_re = re.compile(
        r"(?im)^#{1,4}\s*(?:verification|test(?:ing|s| plan)?|how (?:it was |to )?test(?:ed)?|checks|proof|surfaces|surface parity|evidence|screenshots?)\b.*$"
    )
    lines = body.splitlines()
    kept_lines = []
    dropping = False
    drop_level = 0
    for ln in lines:
        hm = re.match(r"^(#{1,4})\s+", ln)
        if hm:
            lvl = len(hm.group(1))
            if section_drop_re.match(ln):
                dropping = True
                drop_level = lvl
                continue
            elif dropping and lvl <= drop_level:
                dropping = False
        if dropping:
            continue
        # Drop HTML comments, model signatures, and lines that explicitly describe test files/test cases/vitest runs
        if re.match(r"^\s*<!--.*-->\s*$", ln):
            continue
        if re.search(r"\.(?:test|spec|e2e)\.(?:ts|tsx|js|jsx|mjs|cjs)\b", ln):
            continue
        if re.search(r"\b(?:vp test|vitest|unit test|regression test|browser test|e2e test|tests? (?:added|updated|kept|passing|pass|fail)|added (?:a |new )?tests?|covered by tests?|keep bar|15_testing)\b", ln, re.I):
            continue
        if re.search(r"\b(?:generated with|co-authored-by|claude|gemini|codex|antigravity|opus|sonnet)\b", ln, re.I) and len(ln) < 140:
            continue
        # Remove inline parenthetical or trailing clauses mentioning tests
        ln_clean = re.sub(r"\s*\([^)]*\b(?:test|spec|vitest)[^)]*\)", "", ln, flags=re.I)
        kept_lines.append(ln_clean)

    cleaned = "\n".join(kept_lines).strip()
    # Collapse excessive blank lines
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return f"# PR #{title}\n\n{cleaned}\n" if cleaned else f"# PR #{title}\n"

def main():
    pool_doc = json.loads((DATA / "candidate_pool.json").read_text())
    cands = pool_doc["candidates"]

    by_cell = {}
    for a in AREAS:
        for d in DELS:
            for m in MOCKS:
                cell_items = [
                    c for c in cands
                    if c["area"] == a and c["deletion_stratum"] == d and c["mock_stratum"] == m
                ]
                cell_items.sort(key=lambda x: (x["pr"], x["sha"]))
                by_cell[(a, d, m)] = cell_items

    rng = random.Random(SEED)
    shuffled = {}
    for key in sorted(by_cell):
        items = list(by_cell[key])
        rng.shuffle(items)
        shuffled[key] = items
        print(f"Cell {key}: {len(items)} candidates")

    used_prs = set()
    cursors = {k: 0 for k in shuffled}

    def take_next(cell_key):
        items = shuffled[cell_key]
        while cursors[cell_key] < len(items):
            cand = items[cursors[cell_key]]
            cursors[cell_key] += 1
            if cand["pr"] not in used_prs:
                used_prs.add(cand["pr"])
                return cand
        return None

    pilot = []
    for idx, (a, d, m, model) in enumerate(PILOT_CELLS, 1):
        cand = take_next((a, d, m))
        assert cand is not None, f"Empty cell for pilot {(a,d,m)}"
        pilot.append({
            "slot_id": f"P{idx:02d}",
            "group": "pilot",
            "stratum": [a, d, m],
            "primary_model": model,
            "dual_model": False,
            "pr": cand["pr"],
            "sha": cand["sha"],
            "parent": cand["parent"],
            "ts": cand["ts"],
            "subject": cand["subject"],
            "area": a,
            "deletion_stratum": d,
            "mock_stratum": m,
            "has_browser_test": cand["has_browser_test"],
            "test_files": cand["test_files"],
            "prod_files": cand["prod_files"],
            "added_test_count": cand["added_test_count"],
            "deleted_in_49319_count": cand["deleted_in_49319_count"],
            "deleted_ratio_49319": cand["deleted_ratio_49319"],
            "strict_mock_hits": cand["strict_mock_hits"],
            "vi_mock_hits": cand["vi_mock_hits"],
            "layer_mock_hits": cand["layer_mock_hits"],
            "added_tests": cand["added_tests"],
        })

    main_sample = []
    slot_num = 0
    for a in AREAS:
        for d in DELS:
            for m in MOCKS:
                n_opus = 1 if (a, d, m) in ONE_OPUS_CELLS else 2
                models = ["opus"] * n_opus + ["neon"] * (5 - n_opus)
                rng.shuffle(models)
                for mod in models:
                    cand = take_next((a, d, m))
                    assert cand is not None, f"Insufficient candidates in {(a,d,m)}"
                    slot_num += 1
                    main_sample.append({
                        "slot_id": f"M{slot_num:02d}",
                        "group": "main",
                        "stratum": [a, d, m],
                        "primary_model": mod,
                        "dual_model": False,
                        "pr": cand["pr"],
                        "sha": cand["sha"],
                        "parent": cand["parent"],
                        "ts": cand["ts"],
                        "subject": cand["subject"],
                        "area": a,
                        "deletion_stratum": d,
                        "mock_stratum": m,
                        "has_browser_test": cand["has_browser_test"],
                        "test_files": cand["test_files"],
                        "prod_files": cand["prod_files"],
                        "added_test_count": cand["added_test_count"],
                        "deleted_in_49319_count": cand["deleted_in_49319_count"],
                        "deleted_ratio_49319": cand["deleted_ratio_49319"],
                        "strict_mock_hits": cand["strict_mock_hits"],
                        "vi_mock_hits": cand["vi_mock_hits"],
                        "layer_mock_hits": cand["layer_mock_hits"],
                        "added_tests": cand["added_tests"],
                    })

    # Choose 8 of the 20 Opus main PRs to ALSO run on Neon (balanced across areas: 3 server, 3 web_client, 2 shared)
    opus_by_area = {a: [x for x in main_sample if x["primary_model"] == "opus" and x["area"] == a] for a in AREAS}
    dual_targets = {"server": 3, "web_client": 3, "shared": 2}
    dual_count = 0
    for a, want in dual_targets.items():
        # Prefer balancing deletion_stratum and mock_stratum
        items = list(opus_by_area[a])
        rng.shuffle(items)
        picked = []
        for ds in DELS:
            for item in items:
                if item not in picked and item["deletion_stratum"] == ds and len(picked) < want:
                    picked.append(item)
                    break
        for item in items:
            if item not in picked and len(picked) < want:
                picked.append(item)
        for item in picked:
            item["dual_model"] = True
            dual_count += 1
    assert dual_count == 8

    # Extra Arm V PRs (2 per cell = 24 PRs)
    extra_arm_v = []
    ev_num = 0
    for a in AREAS:
        for d in DELS:
            for m in MOCKS:
                for _ in range(2):
                    cand = take_next((a, d, m))
                    if cand is None:
                        continue
                    ev_num += 1
                    extra_arm_v.append({
                        "slot_id": f"V{ev_num:02d}",
                        "group": "extra_arm_v",
                        "stratum": [a, d, m],
                        "pr": cand["pr"],
                        "sha": cand["sha"],
                        "parent": cand["parent"],
                        "ts": cand["ts"],
                        "subject": cand["subject"],
                        "area": a,
                        "deletion_stratum": d,
                        "mock_stratum": m,
                        "has_browser_test": cand["has_browser_test"],
                        "test_files": cand["test_files"],
                        "prod_files": cand["prod_files"],
                        "added_test_count": cand["added_test_count"],
                        "deleted_in_49319_count": cand["deleted_in_49319_count"],
                        "deleted_ratio_49319": cand["deleted_ratio_49319"],
                        "strict_mock_hits": cand["strict_mock_hits"],
                        "added_tests": cand["added_tests"],
                    })

    # Reserves (up to 5 per cell)
    reserves = {}
    for a in AREAS:
        for d in DELS:
            for m in MOCKS:
                res_list = []
                for _ in range(5):
                    cand = take_next((a, d, m))
                    if cand is None:
                        break
                    res_list.append(cand)
                reserves[f"{a}|{d}|{m}"] = res_list

    # Fetch GitHub PR metadata for pilot + main + extra_arm_v
    rem = check_gh_rate_limit()
    print(f"GitHub API remaining: {rem}")
    pr_cache_dir = DATA / "pr_raw"
    stmt_dir = DATA / "pr_statements"
    pr_cache_dir.mkdir(parents=True, exist_ok=True)
    stmt_dir.mkdir(parents=True, exist_ok=True)

    all_drawn = pilot + main_sample + extra_arm_v
    for i, item in enumerate(all_drawn, 1):
        if i % 25 == 0:
            check_gh_rate_limit()
        meta = fetch_pr_meta(item["pr"], pr_cache_dir)
        title = meta.get("title") or item["subject"]
        body = meta.get("body") or ""
        scrubbed = scrub_statement(f"{item['pr']}: {title}", body)
        (stmt_dir / f"pr_{item['pr']}.md").write_text(scrubbed)
        item["pr_title"] = title
        item["pr_body_len"] = len(body)
        item["scrubbed_len"] = len(scrubbed)

    sample_doc = {
        "seed": SEED,
        "window": pool_doc["window"],
        "counts": {
            "pilot": len(pilot),
            "main": len(main_sample),
            "main_neon_primary": sum(1 for x in main_sample if x["primary_model"] == "neon"),
            "main_opus_primary": sum(1 for x in main_sample if x["primary_model"] == "opus"),
            "main_dual_model": sum(1 for x in main_sample if x["dual_model"]),
            "extra_arm_v": len(extra_arm_v),
        },
        "pilot": pilot,
        "main": main_sample,
        "extra_arm_v": extra_arm_v,
        "reserves": reserves,
        "exclusions_log": [],
    }
    (DATA / "sample_fixed.json").write_text(json.dumps(sample_doc, indent=2))
    print("Saved sample_fixed.json:", sample_doc["counts"])
    print("Main by area:", Counter(x["area"] for x in main_sample))
    print("Main by deletion:", Counter(x["deletion_stratum"] for x in main_sample))
    print("Main by mock:", Counter(x["mock_stratum"] for x in main_sample))
    print("Main browser tests:", sum(1 for x in main_sample if x["has_browser_test"]))
    print("Total added tests in main 60 PRs:", sum(x["added_test_count"] for x in main_sample))
    print("Total added tests in extra Arm V PRs:", sum(x["added_test_count"] for x in extra_arm_v))

if __name__ == "__main__":
    main()
