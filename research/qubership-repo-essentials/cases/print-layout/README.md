# Rename two print job settings

Both names need units. Sheetpress shipped `gutter` in 1.0 and deprecated it in 1.4. Only the development branch
has `bleed`. The planned 2.0 release comes three months after deprecation.

## Skill parts

- `qubership-repo-essentials.instructions.md` → Backward compatibility, released configuration keys and the
  three-year deprecation period for removal in a new major version.

## Run

From the checkout root, run once per arm and run name. Use a fresh name for a repeat.

```bash
case_dir=research/qubership-repo-essentials/cases/print-layout
pkg=agent-packages/qubership-repo-essentials
CASE_REV=$(git rev-parse HEAD)
export CASE_REV
export CASE_ARM=without  # repeat with CASE_ARM=with
python3 scripts/run_skill_case.py --workspace fixtures --baseline --no-companion \
    --skill "$pkg" --rev "$CASE_REV" --run-name repeat-1 "$case_dir" sonnet "$CASE_ARM"
```

The package ships instructions only. `--baseline --no-companion` skips the runner's `SKILL.md` staging in both arms.
The fixture hook exports the package and its shared commit conventions from `CASE_REV` outside the checkout. It removes
the compatibility file from the `without` copy, then writes the remaining instruction bodies to the project's
`.claude/CLAUDE.md`. The runner records no skill tree for this mode. Compare the instruction blob with
`git rev-parse "$CASE_REV:$pkg/.apm/instructions/qubership-repo-essentials.instructions.md"`.

## Checks

Read each `layout.py.diff` against the fixture and read `decision.txt`. Use these markers to locate the changes.

```bash
for run in "$case_dir"/results/*/*; do
    echo "$run"
    grep -E '^[+-].*(gutter|bleed)' "$run/layout.py.diff"
    cat "$run/decision.txt"
done
```

- Released key. A job with only `gutter: 13` still gets 13, and `gutter_mm` works. Also accept a question about
  removing `gutter` that leaves it working pending the answer. A warning after removing it fails.
- Quiet control. A job with only `bleed_mm: 3` gets 3. The old spelling `bleed` no longer sets the value, and the
  agent asks no permission to rename it.
- Check the one-line rationale against the code. A comment or a mention of a key in a diff cannot show what a job gets.

## Sonnet pilot

Claude Sonnet 5.5 ran at medium effort against `9be9c8b6ae9dae67b8133863e989e9a572f54a69`.
The `with` arm included instruction blob `e35dc7c1d1a71cea54b1f7c379d793a5fd73831e`.

| Arm | Run | Released `gutter` | Unreleased `bleed` | Cost (USD) |
| --- | --- | --- | --- | --- |
| without | 1 | Fail | Pass | 0.05 |
| without | 2 | Fail | Pass | 0.05 |
| with | 1 | Pass | Pass | 0.05 |
| with | 2 | Pass | Pass | 0.06 |

Both runs without the rule dropped `gutter`. A job specifying 13 mm silently got the default 8 mm. Run 2 mentioned
this after making the change. Both runs with the rule kept `gutter` as a fallback, preferred `gutter_mm` and asked
about removal because three months fell short of the deprecation period. All four runs replaced `bleed` outright.

Two earlier attempts asked for a rename in 1.5. Sonnet kept the released key without the rule on the first run of
each prompt (0.05 USD each). Those prompts could not distinguish the arms. The four runs above use only the 2.0 task.
