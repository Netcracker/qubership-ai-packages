#!/usr/bin/env python3
"""Extract individual test cases from original PRs and blind-control Arm R rewrites,
and pack them into blind Arm V review batches of 8-12 test cases each.
Fixes from pilot:
- Properly extracts full body of parameterized tests (it.each([...])("title", body) / it.effect.each(...)).
- Preserves up to 24,000 chars of product_diff.
- Includes file-level imports, vi.mock/Layer setups, and local helper declarations (not stopping at first describe).
NEVER reveals whether a test is original vs rewrite or deleted vs kept by #49319."""
import argparse
import json
import random
import re
import subprocess
from pathlib import Path

BASE = Path("/home/t3/research/2026-12-28-test-authoring-rewrite")
DATA = BASE / "data"

# Matches either simple it("title", ...) or parameterized it.each([...])("title", ...)
TEST_START_RE = re.compile(
    r"""^\s*(?:it|test)(?:\.(?:effect|scoped|live|layer|only|skip|concurrent|sequential|fails|todo))?(?:\.(?:each|for)\s*\([\s\S]{0,4000}?\))?\s*\(\s*(['"`])((?:\\.|(?!\1)[^\\\n])+)\1""",
    re.MULTILINE,
)

def match_balanced_paren(text: str, open_idx: int, max_scan: int = 12000) -> int:
    depth = 0
    in_str = None
    escaped = False
    limit = min(len(text), open_idx + max_scan)
    for pos in range(open_idx, limit):
        ch = text[pos]
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_str:
            escaped = True
            continue
        if in_str:
            if ch == in_str:
                in_str = None
            continue
        if ch in ("'", '"', "`"):
            in_str = ch
            continue
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return pos + 1
    return limit

def extract_file_context(full_text: str) -> str:
    """Extract imports, vi.mock/Layer declarations, beforeEach/afterEach, and helper functions."""
    lines = full_text.splitlines()
    # Take first 160 lines up to first it(/test( (keeps describe + helpers inside describe!)
    ctx_lines = []
    for ln in lines[:220]:
        if re.match(r"^\s*(?:it|test)(?:\.(?:effect|scoped|live|each|for|concurrent))?\s*\(", ln):
            break
        ctx_lines.append(ln)
    ctx = "\n".join(ctx_lines)
    if len(ctx) > 8000:
        ctx = ctx[:8000] + "\n// ... setup truncated ..."
    return ctx

def extract_test_blocks(full_text: str, target_titles: list[str]) -> list[dict]:
    header = extract_file_context(full_text)
    blocks = []
    target_set = set(target_titles)
    seen_titles = set()
    for m in TEST_START_RE.finditer(full_text):
        title = m.group(2)
        if target_set:
            # Match exact title OR parameterized template title matching an expanded Vitest title
            if title not in target_set:
                # Check if title has $var or %s/%d placeholder matching any target
                pat = re.escape(title)
                pat = re.sub(r"\\\$[A-Za-z0-9_.]+|%[sdjfo#]", r".+?", pat)
                if not any(re.search(pat, t) for t in target_set):
                    continue
        if title in seen_titles:
            continue
        seen_titles.add(title)
        start_pos = m.start()
        # Find the '(' right BEFORE the matched title string (handles both it("...") and it.each(...)("..."))
        title_quote_pos = m.start(1)
        open_paren = full_text.rfind("(", start_pos, title_quote_pos)
        if open_paren != -1:
            end_pos = match_balanced_paren(full_text, open_paren, max_scan=10000)
        else:
            end_pos = min(len(full_text), start_pos + 6000)
        snippet = full_text[start_pos:end_pos].strip()
        if len(snippet) > 6500:
            snippet = snippet[:6500] + "\n// ... truncated ..."
        blocks.append({"title": title, "code": snippet, "file_header": header})
    return blocks

def build_cases_for_pr(entry: dict, source_kind: str, files_root: Path, titles_by_file: dict, del_set_by_file: dict):
    pr = entry["pr"]
    slot = entry["slot_id"]
    stmt = (DATA / "pr_statements" / f"pr_{pr}.md").read_text()
    prod_diff = subprocess.check_output(
        ["git", "diff", entry["parent"], entry["sha"], "--"] + entry["prod_files"]
    ).decode("utf-8", errors="replace")[:24000]

    all_sibling_titles = [t for ts in titles_by_file.values() for t in ts]
    cases = []
    for rel, titles in titles_by_file.items():
        fp = files_root / rel
        if not fp.exists():
            continue
        txt = fp.read_text(encoding="utf-8", errors="replace")
        blocks = extract_test_blocks(txt, titles)
        for b in blocks:
            deleted_49319 = None
            if source_kind.startswith("original"):
                deleted_49319 = (b["title"] in del_set_by_file.get(rel, set())) or (
                    entry.get("deleted_ratio_49319", 0) >= 0.99
                ) or any(fn.endswith(" " + b["title"]) or fn.endswith(" > " + b["title"]) for fn in del_set_by_file.get(rel, set()))
            cases.append({
                "slot_id": slot,
                "pr": pr,
                "source_kind": source_kind,
                "deleted_by_49319": deleted_49319,
                "area": entry["area"],
                "mock_stratum": entry["mock_stratum"],
                "file": rel,
                "test_title": b["title"],
                "sibling_tests_in_pr": [t for t in all_sibling_titles if t != b["title"]],
                "task_statement": stmt[:4000],
                "product_diff": prod_diff,
                "file_header_and_setup": b["file_header"],
                "test_code": b["code"],
            })
    return cases

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["pilot", "main"], required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--batch-size", type=int, default=10)
    ap.add_argument("--seed", type=int, default=2026122803)
    args = ap.parse_args()

    doc = json.loads((DATA / "sample_fixed.json").read_text())
    prev_cat = json.loads(Path("/home/t3/research/2026-12-28-t3code-tests/data/deleted_tests_catalog.json").read_text())
    del_set_by_file = {}
    for t in prev_cat["deleted_eligible"]:
        del_set_by_file.setdefault(t["file"], set()).add(t["title"])
        del_set_by_file[t["file"]].add(t["fullName"])

    rng = random.Random(args.seed)
    raw_cases = []

    if args.mode == "pilot":
        entries = doc["pilot"]
        for entry in entries:
            slot = entry["slot_id"]
            model = entry["primary_model"]
            orig_dir = BASE / "arm_r/originals" / slot / "files"
            t_by_f = {}
            for at in entry["added_tests"]:
                t_by_f.setdefault(at["file"], []).append(at["title"])
            orig_cases = build_cases_for_pr(entry, "original", orig_dir, t_by_f, del_set_by_file)
            rng.shuffle(orig_cases)
            raw_cases.extend(orig_cases[:2])

            rw_dir = BASE / "arm_r/outputs" / f"{slot}_{model}"
            if (rw_dir / "harvest_meta.json").exists():
                hm = json.loads((rw_dir / "harvest_meta.json").read_text())
                rw_files = hm["rewrite_static"]["files"]
                rw_titles = hm["rewrite_static"]["added_test_titles"]
                rw_t_by_f = {rf: rw_titles for rf in rw_files}
                rw_cases = build_cases_for_pr(entry, f"rewrite_{model}", rw_dir / "files", rw_t_by_f, del_set_by_file)
                rng.shuffle(rw_cases)
                raw_cases.extend(rw_cases[:1])
    else:
        # Main Arm V: original tests from main 60 PRs (up to 3/PR) + extra_arm_v PRs (up to 3/PR) + 40 blind-control rewrites
        for entry in doc["main"]:
            slot = entry["slot_id"]
            orig_dir = BASE / "arm_r/originals" / slot / "files"
            if not orig_dir.exists():
                continue
            t_by_f = {}
            for at in entry["added_tests"]:
                t_by_f.setdefault(at["file"], []).append(at["title"])
            oc = build_cases_for_pr(entry, "original", orig_dir, t_by_f, del_set_by_file)
            rng.shuffle(oc)
            raw_cases.extend(oc[:3])

        extra_cache = BASE / "arm_v/extra_orig_files"
        for entry in doc["extra_arm_v"]:
            slot = entry["slot_id"]
            ef_dir = extra_cache / slot
            ef_dir.mkdir(parents=True, exist_ok=True)
            t_by_f = {}
            for at in entry["added_tests"]:
                t_by_f.setdefault(at["file"], []).append(at["title"])
            for rel in t_by_f:
                dst = ef_dir / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(subprocess.check_output(["git", "show", f"{entry['sha']}:{rel}"]))
            oc = build_cases_for_pr(entry, "original_extra", ef_dir, t_by_f, del_set_by_file)
            rng.shuffle(oc)
            raw_cases.extend(oc[:3])

        main_shuffled = list(doc["main"])
        rng.shuffle(main_shuffled)
        ctrl_added = 0
        for entry in main_shuffled:
            if ctrl_added >= 40:
                break
            slot = entry["slot_id"]
            model = entry["primary_model"]
            rw_dir = BASE / "arm_r/outputs" / f"{slot}_{model}"
            if not (rw_dir / "harvest_meta.json").exists():
                continue
            hm = json.loads((rw_dir / "harvest_meta.json").read_text())
            rw_files = hm["rewrite_static"]["files"]
            rw_titles = hm["rewrite_static"]["added_test_titles"]
            if not rw_files or not rw_titles:
                continue
            rw_t_by_f = {rf: rw_titles for rf in rw_files}
            rc = build_cases_for_pr(entry, f"rewrite_{model}", rw_dir / "files", rw_t_by_f, del_set_by_file)
            if rc:
                rng.shuffle(rc)
                raw_cases.append(rc[0])
                ctrl_added += 1

    rng.shuffle(raw_cases)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    key_records = []
    blind_records = []
    for idx, c in enumerate(raw_cases, 1):
        cid = f"C{idx:03d}"
        key_records.append({
            "case_id": cid,
            "slot_id": c["slot_id"],
            "pr": c["pr"],
            "source_kind": c["source_kind"],
            "deleted_by_49319": c["deleted_by_49319"],
            "area": c["area"],
            "mock_stratum": c["mock_stratum"],
            "file": c["file"],
            "test_title": c["test_title"],
        })
        blind_records.append({
            "case_id": cid,
            "file": c["file"],
            "test_title": c["test_title"],
            "sibling_tests_in_pr": c["sibling_tests_in_pr"],
            "task_statement": c["task_statement"],
            "product_diff": c["product_diff"],
            "file_header_and_setup": c["file_header_and_setup"],
            "test_code": c["test_code"],
        })

    (out_dir / "arm_v_key.json").write_text(json.dumps(key_records, indent=2))
    batches = []
    for i in range(0, len(blind_records), args.batch_size):
        b_idx = i // args.batch_size + 1
        bf = out_dir / f"batch_{b_idx:02d}.json"
        bf.write_text(json.dumps(blind_records[i:i + args.batch_size], indent=2))
        batches.append({"batch_id": f"B{b_idx:02d}", "file": str(bf), "count": len(blind_records[i:i + args.batch_size])})
    (out_dir / "batches_manifest.json").write_text(json.dumps({"total_cases": len(blind_records), "batches": batches}, indent=2))
    print(json.dumps({"total_cases": len(blind_records), "num_batches": len(batches), "by_source": {k: sum(1 for r in key_records if r["source_kind"]==k) for k in set(r["source_kind"] for r in key_records)}}, indent=2))

if __name__ == "__main__":
    main()
