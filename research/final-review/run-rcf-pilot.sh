#!/bin/zsh
# Runs root-cause-fix fixture cases with address-review as the skill under test, for the pilot of
# research/final-review/history-and-pr-text-pilot.md.
# usage: research/final-review/run-rcf-pilot.sh <rev> <run-name> <model> claude|codex <case>...
# Run from the repository root; each run gets an empty XDG_CACHE_HOME. A failed run is reported, the rest go on, and
# the script exits non-zero if any failed. The logs go to a new directory under $TMPDIR, which the first line names.
set -u
if (( $# < 5 )) || [[ $4 != (claude|codex) ]]; then
  echo "usage: $0 <rev> <run-name> <model> claude|codex <case>..." >&2
  exit 2
fi
rev=$1; name=$2; model=$3; harness=$4; shift 4
logs=$(mktemp -d "${TMPDIR:-/tmp}/rcf-pilot.XXXXXX") || exit
echo "logs: $logs"
# Stage change-description-authoring only at a revision whose final-review declares it, as a consumer install does.
deps=()
if git show "${rev}:agent-packages/final-review/apm.yml" | grep -q '^ *- \.\./change-description-authoring$'; then
  deps=(--companion agent-packages/change-description-authoring/.apm/skills/change-description-authoring)
fi
failed=0
for c in "$@"; do
  log="$logs/$c-$name-$model.log"
  cache=$(mktemp -d "$logs/xdg.XXXXXX") || exit
  if XDG_CACHE_HOME=$cache scripts/run_skill_case.py --harness "$harness" \
    "research/root-cause-fix/cases/$c" "$model" "$name" \
    --workspace fixtures --rev "$rev" \
    --skill agent-packages/address-review/.apm/skills/address-review \
    --companion agent-packages/root-cause-fix/.apm/skills/root-cause-fix \
    --companion agent-packages/final-review/.apm/skills/final-review \
    --companion agent-packages/test-authoring/.apm/skills/test-authoring \
    "${deps[@]}" \
    --companion agent-packages/pythondoc-authoring/.apm/skills/pythondoc-authoring \
    --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
    > "$log" 2>&1; then
    echo "ok $c"
  else
    echo "FAILED $c (see $log)"
    failed=1
  fi
  rm -rf "$cache"
done
exit $failed
