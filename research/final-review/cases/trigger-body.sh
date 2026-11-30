#!/usr/bin/env sh
# Prints the body of an instructions file without its frontmatter, as apm
# compile merges it into a consumer's AGENTS.md or CLAUDE.md. Carriage returns
# are dropped, so a file with CRLF line endings reads the same. Fails, naming
# the file, where it cannot be read, where the frontmatter is not opened and
# closed by a line "---", or where nothing but white space follows it, so a
# writer session never starts with a trigger it did not get.
#
#   trigger-body.sh <file> [<name for messages>]
set -eu

file=${1:?usage: trigger-body.sh <file> [<name for messages>]}
name=${2:-$file}
# The file is read before the frontmatter is parsed, so a file that cannot be
# read is not also reported as one without a frontmatter.
text=$(tr -d '\r' < "$file") || { echo "$name: cannot be read" >&2; exit 1; }
body=$(printf '%s\n' "$text" | awk '
  NR == 1 && $0 != "---" { exit 2 }
  /^---$/ && fm < 2 { fm++; next }
  fm >= 2 { print }
  END { if (fm < 2) exit 2 }
') || { echo "$name: no frontmatter opened and closed by a line ---" >&2; exit 1; }
printf '%s\n' "$body" | grep -q '[^[:space:]]' || { echo "$name: nothing follows the frontmatter" >&2; exit 1; }
printf '%s\n' "$body"
