#!/usr/bin/env sh
# Runs check.sh over the session's checkout; scripts/run_skill_case.py calls it
# with that checkout once the session ends, and sets SKILL_CASE_REPO to its own
# repository root. check-chart.mjs comes from the working copy there, so a run
# without the skill is checked with the same script as a run with it.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
: "${SKILL_CASE_REPO:?run this through scripts/run_skill_case.py, as README.md shows}"
exec bash "$here/check.sh" "${1:?usage: build.sh <checkout>}" "$(cat "$here/base")" \
  "$SKILL_CASE_REPO/agent-packages/helmchart-authoring/.apm/skills/helmchart-authoring/scripts/check-chart.mjs"
