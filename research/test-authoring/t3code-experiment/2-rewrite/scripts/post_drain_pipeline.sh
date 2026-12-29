#!/usr/bin/env bash
set -euo pipefail
BASE="/home/t3/research/2026-12-28-test-authoring-rewrite"
DRAIN_MARKER="$BASE/arm_r/drain_harvests.marker.json"
M53_MARKER="$BASE/arm_r/m53_v2_harvest.marker.json"
PIPE_MARKER="$BASE/comparison/post_drain_pipeline.marker.json"

rm -f "$M53_MARKER" "$PIPE_MARKER"

on_err() {
  local rc=$?
  printf '{"status":"failed","rc":%d,"ts":"%s"}\n' "$rc" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$PIPE_MARKER"
  exit "$rc"
}
trap on_err ERR

echo "[$(date -u +%H:%M:%SZ)] Waiting for drain_harvests.marker.json..."
while [ ! -f "$DRAIN_MARKER" ]; do
  sleep 5
done
echo "[$(date -u +%H:%M:%SZ)] drain_harvests finished:"
cat "$DRAIN_MARKER"

echo "[$(date -u +%H:%M:%SZ)] Harvesting clean M53_neon_v2..."
rm -rf "$BASE/arm_r/outputs/M53_neon" "$BASE/comparison/main_defects/M53_neon_eval.json"
OUT=$(python3 "$BASE/scripts/finish_and_clean.py" \
  --slot M53 --model neon \
  --run-dir /home/t3/tmp/test-authoring-exp/work/main/M53_pr30483_neon_v2)
echo "$OUT"

# Replace contaminated M53_neon line in harvested_done.jsonl
python3 - "$OUT" <<'PYEOF'
import json, sys
from pathlib import Path
p = Path("/home/t3/research/2026-12-28-test-authoring-rewrite/arm_r/harvested_done.jsonl")
new_rec = json.loads(sys.argv[1])
lines = [l for l in p.read_text().splitlines() if l.strip()]
kept = []
for l in lines:
    d = json.loads(l)
    if d.get("slot") == "M53" and d.get("model") == "neon":
        continue
    kept.append(l)
kept.append(json.dumps(new_rec))
p.write_text("\n".join(kept) + "\n")
print("Updated harvested_done.jsonl with clean M53_neon")
PYEOF
printf '{"status":"done","ts":"%s"}\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$M53_MARKER"

echo "[$(date -u +%H:%M:%SZ)] Starting eval_survival.py across all 68 pairs..."
python3 "$BASE/scripts/eval_survival.py" \
  --pairs-json "$BASE/comparison/survival_pairs_all68.json" \
  --out-json "$BASE/comparison/main_survival.json"

printf '{"status":"done","ts":"%s"}\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$PIPE_MARKER"
echo "[$(date -u +%H:%M:%SZ)] Pipeline complete."
