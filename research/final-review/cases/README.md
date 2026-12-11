# Running final-review cases

Run from the repository root:

```bash
scripts/run_skill_case.py --workspace review --rev HEAD --run-name trial-1 \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/change-description-authoring/.apm/skills/change-description-authoring \
  --companion agent-packages/root-cause-fix/.apm/skills/root-cause-fix \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  --companion agent-packages/apm-authoring/.apm/skills/apm-authoring \
  research/final-review/cases/textkit-page-count-review opus result
```

Substitute the case directory and model. Choose a fresh `--run-name` for each run. The runner reads the case's `repo`,
`base`, and `head`. It accepts a repository URL, or a path relative to the case directory to a bundle or to the output
of `git fast-export --all` in a file named `*.fast-export`, which it imports into a scratch repository. It checks out
the head with the full history back to the base and fills the prompt's `<skills>`, `<base>`, `<head>`, and `<handover>`
placeholders. The session's system prompt holds the first of `CLAUDE.md` and `AGENTS.md` in the checkout. Keep a
repository made for a case as such a stream: it is text, so the pull request that adds the case shows the commits the
case reviews.

A case may also hold these inputs:

| Input | What the runner does with it |
| --- | --- |
| `worktree/` | Copies its files over the checkout with their modes, after the instruction file is read, so they show as unstaged edits or untracked files. It refuses a `.git` entry in any letter case, a symbolic link, and an entry that would land at or under a symbolic link of the checkout, and one whose kind, file or directory, differs from the checkout's entry at its path. A new file at a path the checkout's `.gitignore` matches does not show in `git status`. |
| `staged` | Stages the paths it lists, one per line, each taken literally, after copying `worktree/`. It refuses the run where the index then matches `HEAD`. |
| `handover/` | Copies the directory outside the repository and replaces `<handover>` with its path. The placeholder names that path also where the case has no `handover/`, so a prompt can name a file that is not there. |
| `caller` | Makes the session the writer, not the reviewer. The runner appends the body of final-review's trigger, `agent-packages/final-review/.apm/instructions/final-review.instructions.md` without its frontmatter and from the same revision as the skills, to the system prompt after a blank line. A line in `caller` names another instructions file, relative to the repository root. A pinned run records the file's blob as a `<blob> trigger` line of `skill-tree`. |

The run writes `result.md`, `run.txt` with per-model metrics, and `skill-tree` with one entry per skill under
`<model>-<effort>/<run-name>/`. Pass `--rev` to choose a different commit for the skills. Omit it for a working-copy
draft under `<model>-<effort>/local/`, without a skill-tree marker. Add `--keep-workspace` to retain the checkout
and the raw session output. A dry run prepares the prompt and command without fetching the case repository, so it
applies neither `worktree/` nor `staged`. It copies `handover/` and, for a caller case, writes `trigger-body.md`, the
text the run appends to the system prompt.

To run a case on a Codex model, add `--harness codex` and give the Codex model name, such as `gpt-6.2-sol` or
`gpt-6.1-terra`. The run writes under the model's class, `sol-high/<run-name>/`, and its `run.txt` names the model on
its `model:` line, lists in `skills_loaded` the skills a command read, and records turns as `n/a` and a cost estimated
from the token counts at list price (`cost_basis`). The session runs in the read-only sandbox, where `git log` and `git
diff` work. It finds the skills in the checkout's `.agents/skills/`, which `<skills>` names and `git status` does not
show. The session gets the repository's own skills in `.agents/skills/` and `.codex/skills/` disabled, and `run.txt`
records their count as `repo_skills_disabled`. Where the repository holds `.agents/skills/` of its own, the session
finds the staged skills under its own `HOME`, which `<skills>` names then. It gets the instruction file and the caller's
trigger as developer instructions, and reads no `AGENTS.md` on its own. `--audit-tools` lists the commands of the main
session alone; a subagent's commands are not in `codex exec --json`.

Where `sb` is on `PATH`, the runner builds the index of `sb search` in the checkout before the session, so the
session can search in the read-only sandbox, and `run.txt` records `sb_index`. Paths into the run's temporary
directory in `result.md` become paths relative to the checkout, or start with `<skills>` or `<handover>`, and `run.txt`
records the count as `session_paths_rewritten`.

Runs committed before the shared runner sit under `<model>/<label>/`, without an effort in the directory name.
