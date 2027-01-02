#!/usr/bin/env python3
"""Stricter scrubber for PR statements (TASK.md): removes test names, test descriptions,
verification/proof sections, mock/fixture hints, review bot noise, and takeover chatter,
while keeping problem, change, user scenario, and scope limits intact."""
import json
import re
import shutil
from pathlib import Path

BASE = Path("/home/t3/research/2026-12-28-test-authoring-rewrite")
DATA = BASE / "data"
RAW_DIR = DATA / "pr_raw"
STMT_DIR = DATA / "pr_statements"

SECTION_DROP_RE = re.compile(
    r"(?im)^#{1,4}\s*(?:verification|test(?:ing|s| plan)?|how (?:it was |to )?test(?:ed)?|checks|proof|surfaces|surface parity|evidence|screenshots?|takeover|who did the work|review(?:s| notes)?|ci|checks?\s*&\s*review)\b.*$"
)
LINE_DROP_PATTERNS = [
    re.compile(r"^\s*<!--.*-->\s*$"),
    re.compile(r"\.(?:test|spec|e2e)\.(?:ts|tsx|js|jsx|mjs|cjs)\b"),
    re.compile(r"\b(?:vp test|vitest|unit test|regression test|regression case|browser test|e2e test|test suite|test file|tests? (?:added|updated|kept|passing|pass|fail|cover)|added (?:a |new )?tests?|covered by tests?|keep bar|15_testing|service fixture|cannot-verify)\b", re.I),
    re.compile(r"\b(?:mocked|mocks?|stubbed|fake forge|fakes?)\b", re.I),
    re.compile(r"^\s*(?:Runtime proof|Reviewed with|Run by the t3code|No code change in this pass|All \d+ checks passed)", re.I),
    re.compile(r"\b(?:Macroscope|CodeRabbit|sol-loop|generated with|co-authored-by)\b", re.I),
    re.compile(r"!\[[^\]]*\]\(https?://"),
    re.compile(r"^\s*\|[\s\-:|]+\|\s*$"),
]

def scrub_statement(pr_num: int, title: str, body: str) -> str:
    body = (body or "").replace("\r\n", "\n")
    lines = body.splitlines()
    kept = []
    dropping = False
    drop_level = 0
    for ln in lines:
        hm = re.match(r"^(#{1,4})\s+", ln)
        if hm:
            lvl = len(hm.group(1))
            if SECTION_DROP_RE.match(ln):
                dropping = True
                drop_level = lvl
                continue
            elif dropping and lvl <= drop_level:
                dropping = False
        if dropping:
            continue
        if any(p.search(ln) for p in LINE_DROP_PATTERNS):
            continue
        # Remove inline parenthetical mentioning test/spec/vitest/mock
        ln_clean = re.sub(r"\s*\([^)]*\b(?:test|spec|vitest|mock|fixture)[^)]*\)", "", ln, flags=re.I)
        # Remove inline sentences mentioning "evidence uses..." or "with external ... mocked"
        ln_clean = re.sub(r"[^.]*\b(?:evidence uses|regression case|unit test|vitest)\b[^.]*\.?", "", ln_clean, flags=re.I)
        kept.append(ln_clean)

    cleaned = "\n".join(kept).strip()
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    # Remove empty trailing headings
    cleaned = re.sub(r"(?m)^#{1,4}\s+[^\n]+\n\s*(?=^#{1,4}\s|\Z)", "", cleaned).strip()
    return f"# PR #{pr_num}: {title}\n\n{cleaned}\n" if cleaned else f"# PR #{pr_num}: {title}\n"

def main():
    doc = json.loads((DATA / "sample_fixed.json").read_text())
    all_items = doc["pilot"] + doc["main"] + doc["extra_arm_v"]
    short_prs = []
    for item in all_items:
        pr = item["pr"]
        raw_p = RAW_DIR / f"pr_{pr}.json"
        if not raw_p.exists():
            continue
        meta = json.loads(raw_p.read_text())
        out = scrub_statement(pr, meta.get("title") or item["subject"], meta.get("body") or "")
        (STMT_DIR / f"pr_{pr}.md").write_text(out)
        if len(out) < 120:
            short_prs.append((item["slot_id"], pr, len(out), out.strip()))
    # Update pilot exports TASK.md
    pilot_root = Path("/home/t3/tmp/test-authoring-exp/work/pilot")
    if pilot_root.exists():
        for item in doc["pilot"]:
            rd = pilot_root / f"{item['slot_id']}_pr{item['pr']}_{item['primary_model']}"
            if rd.exists():
                shutil.copy2(STMT_DIR / f"pr_{item['pr']}.md", rd / "TASK.md")
    print(f"Rescrubbed {len(all_items)} statements. Short (<120 chars): {len(short_prs)}")
    for s in short_prs[:10]:
        print("  SHORT:", s)

if __name__ == "__main__":
    main()
