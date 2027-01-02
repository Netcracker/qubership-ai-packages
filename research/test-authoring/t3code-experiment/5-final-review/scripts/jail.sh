#!/usr/bin/env bash
# jail.sh RUNDIR CMD...: run CMD in a private mount namespace that shows RUNDIR as /mnt and hides the studies, the
# repositories, other runs, transcripts, installed skills, and user instructions. Working directory: /mnt/repo.
set -euo pipefail
export RUN_DIR="$1"; shift
# shellcheck disable=SC2016 # the inner shell expands these
exec unshare -m --map-current-user --keep-caps bash -c '
set -euo pipefail
H=/home/t3
mount --bind "$RUN_DIR" /mnt
for d in research projects Documents private t3code tmp .agents .claude/projects .claude/skills .claude/rules .claude/agents \
  .claude/plugins .claude/file-history .claude/sessions .claude/shell-snapshots .gemini/antigravity-cli/brain \
  .gemini/antigravity-cli/skills .gemini/antigravity-cli/conversations .gemini/antigravity-cli/implicit .claude-2 .t3; do
  if [ -d "$H/$d" ]; then mount -t tmpfs -o size=512m,mode=700 tmpfs "$H/$d"; fi
done
for d in "$H"/*/ "$H/.config/gh"; do
  if [ -d "$d" ] && ! mountpoint -q "$d"; then mount -t tmpfs -o size=512m,mode=700 tmpfs "$d"; fi
done
mount -t tmpfs -o size=1g,mode=700 tmpfs /tmp
mount --bind /dev/null "$H/.claude/CLAUDE.md"
unset RUN_DIR
export TMPDIR=/tmp
cd /mnt/repo
exec setpriv --bounding-set -all --inh-caps -all --ambient-caps -all "$@"
' jail "$@"
