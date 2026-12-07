#!/usr/bin/env bash
# Prints a commit of the whole working tree, untracked files included, whose parent is HEAD, for the workers of a wave
# to start from. The commit is built from a copy of the index, so a path tracked only in the index stays, and the real
# index is left as it was. The copy is removed whether or not a command fails; on failure the script exits with the
# failed command's status and prints nothing on stdout.
set -u
index=$(mktemp) || exit
if cp "$(git rev-parse --git-path index)" "$index" &&
  GIT_INDEX_FILE=$index git add -A &&
  tree=$(GIT_INDEX_FILE=$index git write-tree) &&
  base=$(git commit-tree "$tree" -p HEAD -m "wave base")
then
  rm -f "$index"
  echo "$base"
else
  rc=$?
  rm -f "$index"
  exit "$rc"
fi
