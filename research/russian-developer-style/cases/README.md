# Regression cases for russian-developer-style

Each directory here is one case: a frozen input in `prompt.md`, the checks in its `README.md`, and the results of each
model and effort under `<model>-<effort>/`, or under `<model>/` for runs made before the runner required an effort.
`agent-packages/AGENTS.md`, section "Testing a skill against its cases", says when a case is re-run and how its results
are committed. The inputs are written for the case, not copied from a real project.

## Running a case

From the repository root:

```bash
scripts/run_skill_case.py --effort medium --rev HEAD --no-companion --language Russian \
  --skill agent-packages/russian-developer-style/.apm/skills/russian-developer-style \
  research/russian-developer-style/cases/<case> opus result
```

`--rev HEAD` reads every skill from the current commit and writes `<model>-<effort>/<name>.md`,
`<model>-<effort>/<name>.run.txt`, and `<model>-<effort>/skill-tree`. To replay an older revision, pass it with `--rev`
and use a copy of the case directory to keep the existing results and marker together. Omit `--rev` to draft from the
working copy under `<model>-<effort>/local/` without a skill-tree marker.

The runner loads the Russian developer-style skill and sets Claude's response language to Russian.
The committed baselines used `51b8d41`, before the rules these cases test.

Then grade the results:

```bash
python3 research/russian-developer-style/cases/check.py research/russian-developer-style/cases/<case>
```

Pass a draft's file path after the case directory to grade that draft.

`check.py` prints PASS or FAIL for every check of every result. The verdict is the script's reading of a marker, found
or absent, not a grade: read the result against the check's question in the case README before recording one.

`python3 -m doctest research/russian-developer-style/cases/check.py` runs the examples in the checks' docstrings.

## The cases

Each negative control sits beside a case where the same item still belongs.

| Case | Input | Rules |
| --- | --- | --- |
| [`error-negative-fetch-size`](error-negative-fetch-size/README.md) | a trivial validation | negative control: no action and no «Не удалось» where the fix is undoing the value |
| [`error-config-unreadable`](error-config-unreadable/README.md) | a config file the user cannot read | an action where the fix is not undoing the value |
| [`commit-typo`](commit-typo/README.md) | a one-line typo fix | negative control: the subject is the whole message |
| [`commit-stale-token`](commit-stale-token/README.md) | a non-obvious retry fix | a body that says why |
| [`docstring-len`](docstring-len/README.md) | `Len() int` | negative control: one sentence, no parameter or result section |
| [`docstring-parse-port`](docstring-parse-port/README.md) | a parser with two errors | the errors and the range are documented |
| [`pr-dependency-bump`](pr-dependency-bump/README.md) | a one-line dependency bump | negative control: no «Как проверить», no risks, at most 40 words |
| [`empty-mentions`](empty-mentions/README.md) | an empty list the user cannot fill | negative control: no action to create |
| [`empty-alert-rules`](empty-alert-rules/README.md) | an empty list the user can fill | an action to create |

`pr-dependency-bump` has no presence pair: which parts a larger description carries is `change-description-authoring`'s,
and its cases cover them.
