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

`--harness codex` runs a case without `--workspace`, or with `--workspace fixtures` or `--workspace review`, through
`codex exec`. It is tested with codex-cli 0.167.0; older releases reject some of the features it disables. A case
without `--workspace`, and a review case, run in the read-only sandbox. A review case finds the skills in the checkout's
`.agents/skills/`, and the instruction file and trigger a claude session gets as its system prompt reach it as developer
instructions. A fixtures case runs in the workspace-write sandbox and may write in three places: the session directory,
its `.git`, and a `HOME` and `TMPDIR` of its own. The `.git` is listed because workspace-write keeps it read-only and
the case commits. The session cannot change the run's files in `/tmp` or the runner's `TMPDIR`. It has no network,
unlike a claude session, and finds the skills in `.agents/skills/`. Its `run.txt` counts the tokens, tool calls, and
loaded skills of the main session alone, since `codex exec --json` reports no subagent's, and says so in `usage_scope`.
Without `XDG_*` variables (below), a cache the session keeps, such as the address-review ledger, goes to the empty
`$HOME/.cache`, so every Codex run starts with an empty cache, and an `XDG_CACHE_HOME` the caller sets has no effect.

Codex reads `AGENTS.md` from `CODEX_HOME` and skills from `HOME` whatever its flags, and project files from every
directory between the session's and the nearest one with `.git`. A session that sees any of them reads the maintainer's
own instructions and installed skills, the skill under test among them. The runner therefore starts it with an empty
`HOME` and a `CODEX_HOME` that holds only a link to the file the user's `auth.json` resolves to, without the `ZDOTDIR`,
`BASH_ENV`, and `ENV` that point a shell at startup files outside `HOME`. It also drops every `XDG_*` variable, through
which Git and other tools would read the user's configuration and cache. It refuses a `TMPDIR` inside a Git checkout. A
system Codex configuration, such as `/etc/codex/config.toml`, still applies, and the runner assumes there is none.
Review a change to that environment or to the flags as a change to what the result measures. A session that Codex
reports as rerouted to another model is refused, since its answer would sit under the requested model's directory.

A review checkout may hold `.agents/skills/` or `.codex/skills/` of its own, as this repository holds the first. Codex
reads skills from both directories of the session's directory and of each parent up to the project root, and no flag
turns that off. The runner keeps those skills in place and passes one `skills.config` entry with `enabled = false` for
each `SKILL.md` under them; Codex matches the entry against the path its walk reached the file by, so a symbolic link
there is refused. Where the checkout has `.agents/skills/`, the staged skills go to `.agents/skills/` under the
session's own `HOME`. `run.txt` records `repo_skills_disabled`.

Codex follows that link when it refreshes the login and replaces the file the link names, so the refreshed login lands
in the user's file. No lock covers the refresh request itself, so two Codex processes that refresh the same login at the
same moment, two runs or a run and an interactive `codex`, can send one refresh token twice, and the slower one fails.
Start one run alone first when runs fail that way.

## Semantic search and paths in results

A review session may run `sb search` (ast-bro), which writes its index into the repository root on first use and
downloads its embedding model where it is missing. A Codex session can do neither in its read-only sandbox, and a claude
session would leave the index in the checkout. Where `sb` is on `PATH`, the runner builds the index in the checkout
before it stages the skills and hides `.ast-bro/` through `.git/info/exclude`. The build runs in the runner's
environment, so `sb` finds its model cache as on any run and downloads the model there. The session gets that cache as
`AST_BRO_MODEL_DIR`: the runner's `AST_BRO_MODEL_DIR`, else its legacy `AST_OUTLINE_MODEL_DIR`, else `ast-bro/models` in
the platform cache directory. A failed build does not fail the run; `run.txt` records `sb_index: built` or
`sb_index: unavailable (<reason>)`.

The runner removes its temporary directory after the run, so a path into it is dead in a published result. In the
review and in the files a fixtures run collects, it rewrites each such path, in its `/var` and `/private/var` spellings
and with or without `file://`: a path in the checkout becomes relative to its root, and one in the staged skills or the
handover starts with `<skills>` or `<handover>`. A file that is not UTF-8 text is left alone, and `run.txt` records
`session_paths_rewritten`.

## Result paths

Every run names its effort in the result directory, `<model>-<effort>/` or `results/<arm>-<model>-<effort>/`. The effort
is `--effort`, else `$EFFORT`, else `DEFAULT_EFFORT` of the harness in `run_skill_case.py`. The runner always passes
one, because a result at an unnamed effort cannot be compared with another. The runner removes
`CLAUDE_CODE_EFFORT_LEVEL` from the environment of a `claude` session, so an exported value does not override the effort
it passes. For a Codex model the model part is its class: the runner drops the version and any snapshot date from an ID
such as `gpt-6.2-sol`, so a Codex run writes to `sol-high/` as a Claude run with the alias `opus` writes to
`opus-medium/`, and a newer model of the same class writes to the same directory. A Claude model is kept as given.
Without `--workspace`, `<out name>.run.txt` records the model as given. Which directories a commit keeps is in
`agent-packages/AGENTS.md`, under "Testing a skill against its cases".

Publication writes below the case directory. Refuse symlinks in result paths below the case directory. Before
overwriting an existing result in place, refuse a regular file with multiple hard links.
