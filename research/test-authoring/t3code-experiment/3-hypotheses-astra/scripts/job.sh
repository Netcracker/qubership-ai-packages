#!/bin/bash
set -eu
cd /home/t3/research/2026-12-29-skill-hypotheses-astra
export TMPDIR=/home/t3/tmp/astra-20261229
export PATH="$HOME/.local/bin:$PATH"
trap 'echo $? > "$1.done"' EXIT
python3 /home/t3/research/2026-12-28-test-authoring-rewrite/scripts/machine-run --label "astra-$1" -- python3 scripts/score.py "$1"
