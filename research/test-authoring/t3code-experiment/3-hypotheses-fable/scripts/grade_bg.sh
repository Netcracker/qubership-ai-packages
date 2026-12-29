#!/usr/bin/env bash
# Grade writer runs one after another, detached. Usage: grade_bg.sh RUN_ID...
O=/home/t3/research/2026-12-29-skill-hypotheses-fable
export TMPDIR=/home/t3/tmp/fable-hyp
cd /home/t3/t3code || exit 1
for rid in "$@"; do
# shellcheck disable=SC2086
  nohup setsid python3 $O/scripts/grade_run.py "$rid" > $O/results/logs/grade-$rid.log 2>&1 &
done
