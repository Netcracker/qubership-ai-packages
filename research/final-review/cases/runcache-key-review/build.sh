#!/usr/bin/env bash
# Builds the case's repository in the session directory: files/ as the base commit, fixture/change.patch as the change
# under review, and the tags review-base and review-head.
set -euo pipefail
ws=${1:?usage: build.sh <session directory>}
here=$(cd "$(dirname "$0")" && pwd)
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR GIT_CONFIG
cd "$ws"
git config --local user.name Fixture
git config --local user.email fixture@example.invalid
git config --local core.hooksPath /dev/null
git config --local commit.gpgSign false
git config --local tag.gpgSign false
commit() { git add -A && git commit -q -m "$1" && git rev-parse HEAD; }
base=$(commit "Base")
git apply "$here/fixture/change.patch"
head=$(commit "Key cached test results by the command line, PATH, and tool version")
git tag review-base "$base"
git tag review-head "$head"
printf '/results/\n' >> .git/info/exclude
