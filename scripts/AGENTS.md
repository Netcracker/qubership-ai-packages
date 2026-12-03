# Skill evals

## Git support for the shared runner

Run the shared runner from a full checkout or linked worktree of this repository.
The runner copies local skill files from disk, including untracked files that Git does not ignore. Use `--rev` with
a commit, branch, or tag for a historical replay or a result you intend to commit. A pinned run resolves the commit
once and reads every skill from it. Keep working-copy drafts under the runner's `local/` output directory.

Sparse checkouts, unresolved merges, alternate indexes, and submodules inside skills are outside the working-copy
contract. Git's staged contents and clean filters do not determine the local copy. When a selected skill cannot be
copied, stop before invoking the model and report the input and cause.

Review runner changes against the supported workflows. Preserve the caller's index, the provenance of committed
results, and the separation between the checkout and the model session. Add support for other Git setups when
a contributor has a workflow that needs it.

## Skill paths and links

Run evals against trusted repository content, including local edits. Use repository-relative skill paths without `..`.
Select real skill directories in the working tree or the pinned commit. Use linked worktrees or pinned `--rev` runs for
A/B comparisons. Symlinked skill roots and links that depend on files outside the copied skill bundle are outside scope.

Require `SKILL.md` to be a regular file. Copy inputs with multiple hard links as separate regular files. Preserving
hard link relationships is outside scope.

Refuse symlinks in result paths below the case directory. Before overwriting an existing result in place, refuse a
regular file with multiple hard links.

## Fixture and review cases

When authoring fixture cases, leave the session's `.claude/` and `.claude/skills/` paths absent or use real
directories. Apply the same rule to the paths created by fixture setup scripts.

When adding or changing a review case's repository or revisions, or changing the review checkout logic, compare
the runner's `git rev-list <base>..<head>` commit set with the same range in a full-history checkout. Include merge
histories when verifying changes to checkout logic.
