#!/bin/sh
# Turns the copied files/ into a repository with a short Conventional Commits history.
set -e
cd "$1"
git init -q -b main
git config user.name "Case Author"
git config user.email case@example.invalid
git config commit.gpgSign false
git add retrykit/__init__.py README.md
git commit -q -m "chore: start retrykit"
git add retrykit/backoff.py tests/test_backoff.py
git commit -q -m "feat(backoff): add exponential delay schedule"
