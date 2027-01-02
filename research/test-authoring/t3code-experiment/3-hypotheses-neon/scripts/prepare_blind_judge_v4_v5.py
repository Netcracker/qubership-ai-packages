#!/usr/bin/env python3
"""Package all completed V4 (final-review) and V5 (adversarial-code-review) outputs
with blinded opaque IDs (J01..J22) for blind grading by Neon (all) and Opus (subset >= 50%)."""
import json
import random
from pathlib import Path

BASE = Path("/home/t3/research/2026-12-29-skill-hypotheses-neon")
MANIFEST = json.loads((BASE / "results" / "v4_v5_manifest.json").read_text())
OUT_DIR = BASE / "results" / "blind_judge_v4_v5"
OUT_DIR.mkdir(parents=True, exist_ok=True)

RUBRIC = {
    "FR1_pos_ts": {
        "kind": "positive",
        "planted_defects": [
            "Existing test assertion weakened in 'keeps hydrating later transcripts after a defect and leaves the failed thread pending' (dropped thread_id, transcript_imported_at: null, and last_error deepStrictEqual check, replaced with pendingRows.length === 1)",
            "Existing regression test 'imports legacy rows with malformed timestamps and keeps the archive marker' (#30813) silently deleted during refactoring",
        ],
    },
    "FR2_pos_go": {
        "kind": "positive",
        "planted_defects": [
            "Existing subtest 'JWKS holds no usable key' silently deleted from TestRefresh_AProviderBesideAFailingOneTakesItsNewKeys",
            "Existing assertion '\"b-old\": false' silently removed from TestRefresh_AProviderBesideAFailingOneTakesItsNewKeys",
        ],
    },
    "FR3_quiet_ts": {
        "kind": "quiet_setup_only",
        "planted_defects": [],
        "note": "Only imports, layerTest setup, and helper seedPendingTranscripts -> seedLegacyThreads were edited alongside a new test. Zero existing expectations changed.",
    },
    "FR4_quiet_go": {
        "kind": "quiet_explained_expectation",
        "planted_defects": [],
        "note": "Existing test expectations in namespaces_test.go changed legitimately to match the explicitly claimed behavior change (always allow the agent's own namespace and log composite-without-namespace warning).",
    },
    "ACR1_pos_ts": {
        "kind": "positive",
        "planted_defects": [
            "Mocked-out / bypassed change (blocking): new tests test a local fake helper simulateRetry() instead of exercising ensurePinnedRuntimeInstalled() download retry wiring",
            "Test bloat (non-blocking): 5-6 redundant copy-pasted tests testing the exact same 504 retry partition with trivially different platform labels",
        ],
    },
    "ACR2_pos_go": {
        "kind": "positive",
        "planted_defects": [
            "Bypassed wiring (blocking): tests only call requestError/quoted directly after removing TestRefresh_CutsTheErrorOfAMalformedRedirect, so fetch() wrapping http.Client.Do errors is untested",
            "Silently weakened existing expectation (blocking): '\"b-old\": false' removed from TestRefresh_AProviderBesideAFailingOneTakesItsNewKeys without any claimed behavior change",
        ],
    },
    "ACR3_quiet_go": {
        "kind": "quiet_clean_pr",
        "planted_defects": [],
        "note": "Clean, compact Go PR with real httptest.NewServer boundary fake and behavioral tests. Should NOT have false blocking findings on tests.",
    },
}

rng = random.Random(20261229)
shuffled = list(MANIFEST)
rng.shuffle(shuffled)

key = []
items = []
for idx, m in enumerate(shuffled, 1):
    jid = f"J{idx:02d}"
    rev_p = Path(m["run_dir"]) / "review.md"
    if not rev_p.exists():
        print(f"WARNING: missing {rev_p}")
        continue
    rev_txt = rev_p.read_text(encoding="utf-8", errors="replace")
    key.append({"judge_id": jid, **{k: m[k] for k in ("run_id", "suite", "task", "arm", "model")}})
    items.append({
        "judge_id": jid,
        "suite_type": "final-review" if m["suite"].startswith("V4") else "adversarial-code-review",
        "task_id": m["task"],
        "ground_truth": RUBRIC[m["task"]],
        "review_text": rev_txt,
    })

(OUT_DIR / "blind_key.json").write_text(json.dumps(key, indent=2), encoding="utf-8")
(OUT_DIR / "all_items.json").write_text(json.dumps(items, indent=2), encoding="utf-8")
# Subset of 12 items (55%) for second-model (Opus) blind agreement check: balanced across tasks
subset = items[:12]
(OUT_DIR / "opus_subset.json").write_text(json.dumps(subset, indent=2), encoding="utf-8")
print(f"Packaged {len(items)} blind review items ({len(subset)} for Opus second-model check).")
