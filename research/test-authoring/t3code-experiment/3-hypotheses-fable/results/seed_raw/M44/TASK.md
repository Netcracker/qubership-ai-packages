# PR #33675: fix(forgejo): find merged pull requests whose head branch was deleted

## Problem

On Forgejo and Gitea, once a pull request's head branch is deleted (the usual "delete branch after merge" setup), the API reports `head.ref` as `refs/pull/<N>/head`. The branch name is then only in `head.label`. The branch lookup in `ForgejoSourceControlProvider.listChangeRequests` dropped every row where `head.ref !== branch`, so it never found these pull requests. Threads on those branches never learned their pull request was merged, the startup backfill re-checked them on every server start, and the merged-worktree cleanup never ran.

Reproduced on main against Codeberg (Forgejo 17.0.0): `pulls?state=closed&head=update-policy-link-in-security-txt` returns merged https://git.cafe/pingdotgg/t3code/pulls/13468 with `head.ref = refs/pull/13468/head` and `head.label = update-policy-link-in-security-txt`, and the lookup returns `[]`.

## Change

A shared `forgejoHeadBranch` helper gives the head branch name. It returns `head.label` when `head.ref` is a `refs/pull/` ref, and `head.ref` otherwise. Both Forgejo pull request mappers use it: `toForgejoChangeRequest` (branch lookups) and `forgejoChangeRequest` (the pull request views and summaries that `ThreadPullRequestService` compares against `thread.branch`). `listChangeRequests` now filters on that name.

The label is not used in two cases, because it is not a branch name there:
- `head.repo` is null (a deleted fork): the label could name any repository's branch.
- `flow` is 1 (an AGit pull request): the label is a `user/topic` name.

Both cases keep the ref, as before. `label` and `flow` are optional in the schemas, so servers that omit them decode as before.

## Scope and approval

Fixes pingdotgg/t3code#33660
