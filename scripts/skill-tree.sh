#!/usr/bin/env sh
# Prints the git tree id of a skill directory; see scripts/skill_tree.py.
# Needs python3, 3.9 or later, on PATH.
#
#   scripts/skill-tree.sh <skill directory> <rev>   the skill in a revision's tree
#   scripts/skill-tree.sh <skill directory>         the skill in the working copy
SKILL_TREE_COMMAND=$0
export SKILL_TREE_COMMAND
exec python3 "$(dirname -- "$0")/skill_tree.py" "$@"
