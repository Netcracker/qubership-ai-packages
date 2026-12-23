#!/usr/bin/env bash
set -euo pipefail

root=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
pkg=agent-packages/qubership-repo-essentials
common=agent-packages/qubership-common-essentials/.apm/instructions
copy=$(mktemp -d)
trap 'rm -rf "$copy"' EXIT
git -C "$root" archive "${CASE_REV:?}" "$pkg" "$common" | tar -x -C "$copy"
rules=$copy/$pkg/.apm/instructions
compat=$rules/qubership-repo-essentials.instructions.md
test -s "$compat"
case "${CASE_ARM:?}" in
    without) rm "$compat" ;;
    with) ;;
    *) exit 2 ;;
esac

mkdir -p "$1/.claude"
for file in "$copy/$common/"*.instructions.md "$rules/"*.instructions.md; do
    sed '1,/^---$/d' "$file"
done > "$1/.claude/CLAUDE.md"
