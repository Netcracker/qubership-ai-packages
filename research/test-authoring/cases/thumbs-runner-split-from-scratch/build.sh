#!/usr/bin/env bash
# Commits files/ as the repository's one commit, so that `git diff HEAD` shows what the session changed.
set -euo pipefail
ws=${1:?usage: build.sh <session directory>}
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR GIT_CONFIG
cd "$ws"
git config --local user.name Fixture
git config --local user.email fixture@example.invalid
git config --local core.hooksPath /dev/null
git config --local commit.gpgSign false
git add -A
git commit -q -m "Base"
git tag base
printf '/results/\n' >> .git/info/exclude
