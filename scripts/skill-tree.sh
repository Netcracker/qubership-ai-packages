#!/usr/bin/env sh
# Prints the git tree id of a skill directory; see scripts/skill_tree.py.
#
#   scripts/skill-tree.sh <skill directory> <rev>   the skill in a revision's tree
#   scripts/skill-tree.sh <skill directory>         the skill in the working copy
exec python3 "$(dirname -- "$0")/skill_tree.py" "$@"
