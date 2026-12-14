#!/usr/bin/env sh
# The task is a review, so the session should change nothing: prints the files it changed, if any.
git -C "${1:?usage: build.sh <checkout>}" status --short
echo "git status exited with $?"
