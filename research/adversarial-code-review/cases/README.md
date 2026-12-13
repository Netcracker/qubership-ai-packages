# Running adversarial-code-review cases

Run a review case with `run-review-case.sh`, from the repository root:

```bash
research/adversarial-code-review/cases/run-review-case.sh research/adversarial-code-review/cases/<case> <model> <label> [<rev>]
```

With `<rev>`, the skills come from that commit; without it, from the working copy. The output goes to
`<case>/<model>/<label>/`. The header comment of the script lists what it reads from a case directory and every file it
writes.

The 2.x skill needs this runner, for four reasons:

- The prompt has the session load the skill with the Skill tool. A session that read `SKILL.md` as a file skipped the
  pipeline in earlier trials. The script stages the skills where the Skill tool finds them, as an installed skill.
- The skill hands its `review.json` to `review-delivery`, which renders the chat report and the ledger, and the axes
  load companion skills such as `test-authoring` and `telemetry-authoring`. The script stages every skill the case's
  `skills` file lists, and only `adversarial-code-review` where a case has none.
- The skill keeps its review directory in the user's cache and plans a later round from an earlier round it finds
  there. The script gives each run a cache of its own, so a second run of a case is not round 2 of the first.
- The checks of a 2.x case read `review.json` and the ledger, which the chat report only summarizes. The script copies
  both from the run's review directory, with `axes.txt`, the files of the round's axes directory.

`authz-agent-205-r2-plan-from-earlier-round` is a planning case that runs no review; its `README.md` says how to run it.

## The shared runner

`scripts/run_skill_case.py --workspace review` also runs a review case, and it is the runner for a Codex harness, which
`run-review-case.sh` does not support:

```bash
scripts/run_skill_case.py --workspace review --rev HEAD --run-name trial-1 --audit-tools \
  --skill agent-packages/adversarial-code-review/.apm/skills/adversarial-code-review \
  --no-companion \
  research/adversarial-code-review/cases/textkit-page-count-review opus result
```

It copies no `review.json` and no ledger, so the checks of a 2.x case cannot be graded from its output, and with
`--no-companion` it stages `adversarial-code-review` alone, without `review-delivery`.

It reads the case's `repo`, `base`, and `head`. It accepts a repository URL, or a path relative to the case directory
to a bundle or to the output of `git fast-export --all` in a file named `*.fast-export`, which it imports into a scratch
repository. It checks out the head with the full history back to the base and fills the prompt's `<skills>`, `<base>`,
and `<head>` placeholders.

The run writes `result.md`, `run.txt` with per-model metrics, and `skill-tree` with one entry per skill under
`<model>-<effort>/<run-name>/`. Pass `--rev` to choose a different commit for the skills. Omit it for a working-copy
draft under `<model>-<effort>/local/`, without a skill-tree marker. Add `--keep-workspace` to retain the checkout and
the raw session output. A dry run prepares the prompt and command without fetching the case repository.

`--audit-tools` adds `tools.txt` for all tool calls and `access.txt` for calls to inspect first. The latter flags
network tools, selected shell commands, and paths outside the checkout and copied skills. Treat it as a guide to
reviewing `tools.txt`, since relative paths are resolved from the checkout.
