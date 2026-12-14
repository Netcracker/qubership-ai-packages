#!/bin/sh
set -eu

# The runner starts here in its temporary Git repository. Keep the package outside it.
package=$(mktemp -d ../repo-essentials.XXXXXXXX)
repo=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
git -C "$repo" archive "$CASE_REV:agent-packages/qubership-repo-essentials" > "$package.tar"
tar -xf "$package.tar" -C "$package"
rules=$package/.apm/instructions
case "$CASE_ARM" in
    without) rm "$rules/qubership-tool-versions.instructions.md" ;;
    with) test -f "$rules/qubership-tool-versions.instructions.md" ;;
    *) exit 1 ;;
esac

mkdir -p .claude/rules
for file in "$rules"/*.instructions.md; do
    name=$(basename "$file" .instructions.md)
    sed '1,/^---$/d' "$file" > ".claude/rules/$name.md"
done
