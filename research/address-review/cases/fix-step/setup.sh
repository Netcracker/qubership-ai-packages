#!/bin/sh
# Builds the case's repository from the copied files/: files/ as the commit on main, the variant's change as the commit
# on the branch search-links, and the review report of a variant that has one as review/report.md. Git ignores review/.
set -e
session=${1:?usage: setup.sh <session directory> <variant>}
variant=${2:?usage: setup.sh <session directory> <variant>}
fixture=$(cd "$(dirname "$0")/fixture" && pwd)
cd "$session"
git init -q -b main
git config user.name "Case Author"
git config user.email case@example.invalid
git config commit.gpgSign false
git config core.hooksPath /dev/null
git add -A
git commit -q -m "Start linkkit"
git checkout -q -b search-links
cp "$fixture/$variant/links.py" linkkit/links.py
cp "$fixture/test_links.py" tests/test_links.py
git commit -q -a -m "Add search and tag links"
mkdir review
[ ! -f "$fixture/$variant/report.txt" ] || cp "$fixture/$variant/report.txt" review/report.md
printf '/review/\n__pycache__/\n' >> .git/info/exclude
