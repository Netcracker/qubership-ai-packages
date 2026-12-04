# Skill evals

## Scope of the shared runner

The runner is a research tool. A maintainer runs it on their own machine with the commands the case READMEs give,
against case inputs committed to this repository and reviewed in a pull request: skills, fixtures, review repositories,
and build settings. Treat those inputs, local edits to them, and the runner's arguments as trusted, and assume a local
file system and a default Git configuration.

The model session is the expensive step: a comparison of a dozen sessions can use a large part of a budget or a
subscription limit. Rank a defect by what it costs:

1. Critical: the output of a finished session is lost, or a run removes or overwrites results that another run
   published, including a run that fails or runs at the same time. Once `claude` has started, every failure path keeps
   what the session printed and names where it is. A run without `--workspace` is the documented exception: it
   replaces the earlier results of the same output name in place, where Git keeps the pinned ones, and a fresh
   `--run-name` keeps a working-copy draft.
2. Major: a published result misstates what was measured, such as another skill tree, prompt, revision, or set of
   references, or mixes the results of two runs in one directory.
3. Minor: a run fails before `claude` starts. A refusal that names the input and the cause is enough.

A failure that needs a hand-crafted case, an unusual Git or file system setup, or a command the README warns against
is outside scope unless it reaches item 1. A race counts only where its window spans the session, such as a
`git checkout` while the model works; another process acting inside the runner's own publication step is outside
scope. Extend the scope when a contributor has a workflow that needs it.

## Git support for the shared runner

Run the shared runner from a full checkout or linked worktree of this repository.
The runner copies local skill files from disk, including untracked files that Git does not ignore. Use `--rev` with
a commit, branch, or tag for a historical replay or a result you intend to commit. A pinned run resolves the commit
once and reads every skill from it. Keep working-copy drafts under the runner's `local/` output directory. Use linked
worktrees or pinned `--rev` runs for A/B comparisons.

Review runner changes against the supported workflows. Preserve the caller's index, the provenance of committed
results, and the separation between the checkout and the model session.

## Result paths

Publication writes below the case directory. Refuse symlinks in result paths below the case directory. Before
overwriting an existing result in place, refuse a regular file with multiple hard links.
