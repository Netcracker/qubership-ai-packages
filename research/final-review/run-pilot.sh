#!/bin/zsh
# Runs final-review cases for the pilot of research/final-review/history-and-pr-text-pilot.md.
# usage: [HARNESS=codex] research/final-review/run-pilot.sh <rev> <run-name> <model> <case>...
# Run from the repository root. Each case runs once; a failed run is reported, the rest go on, and the script exits
# non-zero if any failed. The logs go to a new directory under $TMPDIR, which the first line names.
set -u
if (( $# < 4 )); then
  echo "usage: [HARNESS=codex] $0 <rev> <run-name> <model> <case>..." >&2
  exit 2
fi
rev=$1; name=$2; model=$3; shift 3
logs=$(mktemp -d "${TMPDIR:-/tmp}/final-review-pilot.XXXXXX") || exit
echo "logs: $logs"
failed=0
for c in "$@"; do
  log="$logs/$c-$name-$model.log"
  if scripts/run_skill_case.py --harness "${HARNESS:-claude}" --workspace review --rev "$rev" --run-name "$name" \
    --skill agent-packages/final-review/.apm/skills/final-review \
    --companion agent-packages/test-authoring/.apm/skills/test-authoring \
    --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
    --companion agent-packages/apm-authoring/.apm/skills/apm-authoring \
    "research/final-review/cases/$c" "$model" result > "$log" 2>&1; then
    echo "ok $c"
  else
    echo "FAILED $c (see $log)"
    failed=1
  fi
done
exit $failed
