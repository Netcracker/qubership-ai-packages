# Running adversarial-code-review cases

Run from the repository root:

```bash
scripts/run_skill_case.py --workspace review --rev HEAD --run-name trial-1 --audit-tools \
  --skill agent-packages/adversarial-code-review/.apm/skills/adversarial-code-review \
  --no-companion \
  research/adversarial-code-review/cases/textkit-page-count-review opus result
```

Substitute the case directory and model. Choose a fresh `--run-name` for each run. The runner reads the case's `repo`,
`base`, and `head`. It accepts a repository URL, or a path relative to the case directory to a bundle or to the output
of `git fast-export --all` in a file named `*.fast-export`, which it imports into a scratch repository. It checks out
the head with the full history back to the base and fills the prompt's `<skills>`, `<base>`, and `<head>` placeholders.

The run writes `result.md`, `run.txt` with per-model metrics, and `skill-tree` with one entry per skill under
`<model>-<effort>/<run-name>/`. Pass `--rev` to choose a different commit for the skills. Omit it for a working-copy
draft under `<model>-<effort>/local/`, without a skill-tree marker. Add `--keep-workspace` to retain the checkout
and the raw session output. A dry run prepares the prompt and command without fetching the case repository.

`--audit-tools` adds `tools.txt` for all tool calls and `access.txt` for calls to inspect first. The latter flags
network tools, selected shell commands, and paths outside the checkout and copied skills. Treat it as a
guide to reviewing `tools.txt`, since relative paths are resolved from the checkout.
