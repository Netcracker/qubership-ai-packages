#!/usr/bin/env sh
# Runs one case of helmchart-authoring as a consumer of the skill would: the
# skill is copied out of this checkout, the repository is fetched at the
# case's base commit into a temporary directory, and claude runs there in safe
# mode, so no installed copy of the skill, no user CLAUDE.md or rule, and none
# of this repository's AGENTS.md files reach the session. Safe mode drops the
# repository's own instructions too, so the script appends its CLAUDE.md, or
# its AGENTS.md where it has no CLAUDE.md, to the system prompt.
#
# A case directory holds:
#   repo       the URL to fetch from
#   base       the full sha of the commit the task starts from
#   prompt.md  the task, with <skill> replaced by the path of the skill copy
#   check.sh   the runnable checks; called with the repository directory, the
#              base sha, and the path of the skill's check-chart.mjs
#
# Run from the repository root:
#   research/helmchart-authoring/cases/run-case.sh <case directory> <model> [<rev>]
# With <rev>, the skill is taken from that commit; without it, from the
# working copy. The output goes to <case directory>/<model>/$RUN_NAME/, which
# it replaces; where RUN_NAME is unset, to the first of run1, run2, ... that
# does not exist yet. It is written only after the session succeeds:
#   result.diff       every change relative to base, untracked files included
#   result-note.md    the session's final message
#   result-check.txt  the output of check.sh
#   run.txt           the session's cost, turns, and duration
#   skill-tree        the tree id of the skill that ran, see scripts/skill-tree.sh
set -eu

usage='usage: run-case.sh <case directory> <model> [<rev>]'
case_dir=${1:?$usage}
case_dir=$(cd "${case_dir%/}" && pwd)
model=${2:?$usage}
skill=agent-packages/helmchart-authoring/.apm/skills/helmchart-authoring
base=$(cat "$case_dir/base")

work=$(mktemp -d)
mkdir "$work/skill" "$work/out"
if [ $# -ge 3 ]; then
  git archive "$3" "$skill" | tar -x -C "$work/skill" --strip-components=5
  scripts/skill-tree.sh "$skill" "$3" > "$work/out/skill-tree"
else
  git ls-files -z --cached --others --exclude-standard -- "$skill" | xargs -0 tar -c |
    tar -x -C "$work/skill" --strip-components=5
  scripts/skill-tree.sh "$skill" > "$work/out/skill-tree"
fi

repo=$work/repo
git init -q "$repo"
git -C "$repo" fetch -q --depth 1 "$(cat "$case_dir/repo")" "$base"
git -C "$repo" checkout -q FETCH_HEAD

: > "$work/instructions.md"
for f in CLAUDE.md AGENTS.md; do
  if [ -f "$repo/$f" ]; then cat "$repo/$f" >> "$work/instructions.md"; break; fi
done

sed "s|<skill>|$work/skill|g" "$case_dir/prompt.md" > "$work/prompt.txt"
(cd "$repo" &&
  claude -p --safe-mode --settings '{"language":"English"}' --model "$model" \
    --append-system-prompt-file "$work/instructions.md" --output-format json \
    --permission-mode bypassPermissions --no-session-persistence < "$work/prompt.txt") > "$work/session.json"

python3 - "$work/session.json" "$work/out" <<'EOF'
import json, sys
session, out = sys.argv[1:]
d = json.load(open(session))
if d['is_error']:
    sys.exit(f"session failed: {d['result']}")
open(f'{out}/result-note.md', 'w').write(d['result'].rstrip('\n') + '\n')
open(f'{out}/run.txt', 'w').write(
    f"cost_usd: {d['total_cost_usd']:.2f}\nturns: {d['num_turns']}\n"
    f"duration_s: {d['duration_ms'] // 1000}\n")
EOF

git -C "$repo" add -A -N
git -C "$repo" diff "$base" > "$work/out/result.diff"

status=0
bash "$case_dir/check.sh" "$repo" "$base" "$work/skill/scripts/check-chart.mjs" > "$work/out/result-check.txt" 2>&1 || status=$?
echo "check.sh exited with $status" >> "$work/out/result-check.txt"

if [ -z "${RUN_NAME:-}" ]; then
  n=1
  while [ -e "$case_dir/$model/run$n" ]; do n=$((n + 1)); done
  RUN_NAME=run$n
fi
out_dir=$case_dir/$model/$RUN_NAME
rm -rf "${out_dir:?}"
mkdir -p "$out_dir"
cp "$work/out/"* "$out_dir/"
echo "$work"
