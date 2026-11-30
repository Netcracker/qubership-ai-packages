#!/usr/bin/env sh
# Prints the git tree id of a skill directory: one hash over the names and
# the committed content of its files. Dates, line endings in the working
# copy, and ignored files do not enter it. A case result records it in
# skill-tree, so a rebase or an amend that leaves the skill unchanged can
# be told apart from a change to the skill without reading the history.
#
# Run from the repository root:
#   scripts/skill-tree.sh <skill directory> <rev>   the skill in a revision's tree
#   scripts/skill-tree.sh <skill directory>         the skill in the working copy
set -eu

dir=${1:?usage: skill-tree.sh <skill directory> [<rev>]}
# Repeated slashes, `./` segments, and a trailing slash are dropped, as
# scripts/run_skill_case.py drops them; a `..` segment is not resolved.
dir=$(printf '%s\n' "$dir" | sed -e 's#//*#/#g' -e ':a' -e 's#^\./##' -e 's#/\./#/#g' -e 'ta' -e 's#/\.$##' -e 's#/$##')
# The path is a directory name, so `:`, `*`, or `[` in it is literal, and a
# replace ref must not make the id name other bytes than the ones committed.
export GIT_LITERAL_PATHSPECS=1 GIT_NO_REPLACE_OBJECTS=1

if [ $# -ge 2 ]; then
  git rev-parse "$2:$dir"
  exit
fi

# A private index, so the caller's staged changes are left alone, and a
# private object store that reads the repository's as an alternate, so no
# object is added to the repository's store and a read-only one works, as in
# scripts/run_skill_case.py. git splits the alternates on `:` and reads an
# entry in double quotes as a C string.
store=$(git rev-parse --path-format=absolute --git-path objects)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/objects"
quoted=$(printf '%s' "$store" | sed 's/[\\"]/\\&/g')
GIT_INDEX_FILE=$tmp/index
GIT_OBJECT_DIRECTORY=$tmp/objects
GIT_ALTERNATE_OBJECT_DIRECTORIES="\"$quoted\"${GIT_ALTERNATE_OBJECT_DIRECTORIES:+:$GIT_ALTERNATE_OBJECT_DIRECTORIES}"
export GIT_INDEX_FILE GIT_OBJECT_DIRECTORY GIT_ALTERNATE_OBJECT_DIRECTORIES
git read-tree HEAD
git add -A -- "$dir"
git write-tree --prefix="$dir/"
