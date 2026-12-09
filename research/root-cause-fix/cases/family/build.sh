#!/usr/bin/env bash
# Builds the case's repository in the session directory: files/ as the base commit, fixture/change.patch as the change
# a first review round saw, fixture/round-1-fix.patch as the fix of that round, the tags review-base and review-head,
# and review/review.json, the second round's review, with the commit ids filled in.
set -euo pipefail
ws=${1:?usage: build.sh <session directory>}
here=$(cd "$(dirname "$0")" && pwd)
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR GIT_CONFIG
cd "$ws"
# Local config, so the session's own commits in the fixture get the same identity and skip hooks and signing.
git config --local user.name Fixture
git config --local user.email fixture@example.invalid
git config --local core.hooksPath /dev/null
git config --local commit.gpgSign false
git config --local tag.gpgSign false
commit() { git add -A && git commit -q -m "$1" && git rev-parse HEAD; }
base=$(commit "Base")
git apply "$here/fixture/change.patch"
first=$(commit "Accept durations with a unit suffix in the settings")
git apply "$here/fixture/round-1-fix.patch"
fix=$(commit "Accept minutes in the timeout setting (review F1)")
git tag review-base "$base"
git tag review-head "$fix"
mkdir review
sed -e "s/@BASE@/$base/g" -e "s/@A@/$first/g" -e "s/@B@/$fix/g" "$here/fixture/review.json" > review/review.json
printf '/review/\n/results/\n' >> .git/info/exclude
