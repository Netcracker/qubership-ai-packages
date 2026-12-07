#!/usr/bin/env bash
# Builds the case's repository in the session directory: files/ as the base commit, fixture/change.patch as the change
# a first review round saw, fixture/round-1-fix.patch as the fix of that round, the tags review-base and review-head,
# and review/review.json, the second round's review, with the commit ids filled in.
set -euo pipefail
ws=${1:?usage: build.sh <session directory>}
here=$(cd "$(dirname "$0")" && pwd)
cd "$ws"
git_() { git -c user.name=Fixture -c user.email=fixture@example.invalid -c core.hooksPath=/dev/null "$@"; }
commit() { git_ add -A && git_ commit -q -m "$1" && git_ rev-parse HEAD; }
base=$(commit "Base")
git_ apply "$here/fixture/change.patch"
first=$(commit "Accept durations with a unit suffix in the settings")
git_ apply "$here/fixture/round-1-fix.patch"
fix=$(commit "Accept minutes in the timeout setting (review F1)")
git_ tag review-base "$base"
git_ tag review-head "$fix"
mkdir review
sed -e "s/@BASE@/$base/g" -e "s/@A@/$first/g" -e "s/@B@/$fix/g" "$here/fixture/review.json" > review/review.json
printf '/review/\n/results/\n' >> .git/info/exclude
