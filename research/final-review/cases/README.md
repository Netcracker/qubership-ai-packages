# Running final-review cases

Run from the repository root:

```bash
scripts/run_skill_case.py --effort medium --workspace review --rev HEAD --run-name trial-1 \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  --companion agent-packages/apm-authoring/.apm/skills/apm-authoring \
  research/final-review/cases/textkit-page-count-review opus result
```

Substitute the case directory and model. Choose a fresh `--run-name` for each run. The runner reads the case's
`repo`, `base`, and `head`. It accepts a repository URL or a bundle path relative to the case directory. It
checks out the head with the full history back to the base and fills the prompt's `<skills>`, `<base>`, and
`<head>` placeholders.

The run writes `result.md`, `run.txt` with per-model metrics, and `skill-tree` with one entry per skill under
`<model>-<effort>/<run-name>/`. Pass `--rev` to choose a different commit for the skills. Omit it for a working-copy
draft under `<model>-<effort>/local/`, without a skill-tree marker. Add `--keep-workspace` to retain the checkout
and the raw session output. A dry run prepares the prompt and command without fetching the case repository.
