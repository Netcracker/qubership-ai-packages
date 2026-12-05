# Skill evals

## Scope of the shared runner

The runner is a research tool. A maintainer runs it on their own machine with the commands the case READMEs give,
against case inputs committed to this repository and reviewed in a pull request: skills, fixtures, review repositories,
and build settings. Treat those inputs, local edits to them, and the runner's arguments as trusted, and assume a local
file system and a default Git configuration.

The model session is the expensive step: a comparison of a dozen sessions can use a large part of a budget or a
subscription limit. Rank a defect by what it costs:

1. Critical: the output of a finished session is lost, or a run removes or overwrites results that another run
   published, including a run that fails or runs at the same time. Once `claude` or `codex` has started, every failure
   path keeps what the session printed and names where it is. A run without `--workspace` is the documented exception:
   it replaces the earlier results of the same output name in place, where Git keeps the pinned ones, and a fresh
   `--run-name` keeps a working-copy draft.
2. Major: a published result misstates what was measured, such as another skill tree, prompt, revision, or set of
   references, or mixes the results of two runs in one directory.
3. Minor: a run fails before `claude` or `codex` starts. A refusal that names the input and the cause is enough.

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

## The Codex harness

`--harness codex` runs a case without `--workspace` through `codex exec`. It is tested
with codex-cli 0.167.0; older releases reject some of the features it disables. Codex reads `AGENTS.md` from
`CODEX_HOME` and skills from `HOME` whatever its flags, and project files from every directory between the session's and
the nearest one with `.git`. A session that sees any of them reads the maintainer's own instructions and installed
skills, the skill under test among them. The runner therefore starts it with an empty `HOME` and a `CODEX_HOME` that
holds a copy of `auth.json` alone, without the `ZDOTDIR`, `BASH_ENV`, and `ENV` that point a shell at startup files
outside `HOME`, and refuses a `TMPDIR` inside a Git checkout. A system Codex configuration, such as
`/etc/codex/config.toml`, still applies, and the runner assumes there is none. Review a change to that environment or to
the flags as a change to what the result measures. A session that Codex reports as rerouted to another model is refused,
since its answer would sit under the requested model's directory.

Codex replaces `auth.json` when it refreshes the login, and the old token can stop working, so a refreshed copy goes
back to the user's file, or to the file a link there names, on every exit. Where that file changed during the session,
or cannot be written, the runner keeps the copy and names it. Each run refreshes its own copy, so when the login is due
for a refresh, a second Codex process that starts from the same `auth.json`, another run or an interactive `codex`, can
fail with a reused refresh token. Start one run alone first when runs fail that way.

## Result paths

Every run names its effort in the result directory, `<model>-<effort>/` or `results/<arm>-<model>-<effort>/`, and the
runner refuses a run without `--effort` or `$EFFORT`, since a result whose effort is the CLI's unnamed default cannot be
compared with another. `<model>` is the whole `--model` value, dashes included, so the effort is the part after it. A
fixture or review run's `run.txt` records no effort, and the directory name is the only record of it. A `<model>/` or
`results/<arm>-<model>/` directory is legacy: it holds Claude runs from before the runner required an effort, and the
runner never writes there. When a commit retires one, and which pairs a commit may add, is in `agent-packages/AGENTS.md`
under "Testing a skill against its cases"; `scripts/check_case_results.py` checks it.

Publication writes below the case directory. Refuse symlinks in result paths below the case directory. Before
overwriting an existing result in place, refuse a regular file with multiple hard links.
