#!/usr/bin/env bash
# Commits the code before the change as the tag `base`, and files/ on top of it as the tag `start`.
set -euo pipefail
ws=${1:?usage: build.sh <session directory>}
case_dir=$(cd "$(dirname "$0")" && pwd)
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR GIT_CONFIG
cd "$ws"
git config --local user.name Fixture
git config --local user.email fixture@example.invalid
git config --local core.hooksPath /dev/null
git config --local commit.gpgSign false
printf '/results/\n' >> .git/info/exclude
cp -R "$case_dir/base/." .
git add -A
git commit -q -m "Base"
git tag base
cp -R "$case_dir/files/." .
git add -A
git commit -q -F "$case_dir/change-message.txt"
git tag start
