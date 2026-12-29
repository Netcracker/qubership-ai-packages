#!/usr/bin/env bash
# Run the extra defects against every graded run of the given slots, detached. Usage: extra_bg.sh SLOT...
O=/home/t3/research/2026-12-29-skill-hypotheses-fable
export TMPDIR=/home/t3/tmp/fable-hyp
cd /home/t3/t3code || exit 1
# shellcheck disable=SC2086
for s in "$@"; do nohup setsid python3 $O/scripts/grade_extra.py "$s" >> $O/results/logs/extra-$s.log 2>&1 & done
