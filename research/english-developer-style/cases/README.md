# Regression cases for english-developer-style

Each directory here is one case: a frozen input in `prompt.md`, the checks in its `README.md`, and the results of each
model and effort under `<model>-<effort>/`, or under `<model>/` for runs made before the runner required an effort.
`agent-packages/AGENTS.md`, section "Testing a skill against its cases", says when a case is re-run and how its results
are committed. The inputs are written for the case, not copied from a real thread.

## Running a case

From the repository root:

```bash
scripts/run_skill_case.py --effort medium --rev HEAD --no-companion \
  --skill agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  research/english-developer-style/cases/<case> opus result
```

`--rev HEAD` reads every skill from the current commit and writes `<model>-<effort>/<name>.md`,
`<model>-<effort>/<name>.run.txt`, and `<model>-<effort>/skill-tree`. To replay an older revision, pass it with `--rev`
and use a copy of the case directory to keep the existing results and marker together. Omit `--rev` to draft from the
working copy under `<model>-<effort>/local/` without a skill-tree marker.

The runner loads the American english-developer-style skill. The British skill differs in spelling and quotation
style. The committed baselines used `9d2eab7`, before the rules these cases test.

Then grade the results:

```bash
python3 research/english-developer-style/cases/check.py research/english-developer-style/cases/<case>
```

Pass a draft's file path after the case directory to grade that draft.

`check.py` prints PASS, FAIL, or READ for every check of every result. A PASS means the marker was found, not that the
check passed: read the result against the check's question in the case README before recording a grade.

## The cases

| Case | Input | Rules |
| --- | --- | --- |
| [`review-nit-fixed`](review-nit-fixed/README.md) | a one-line nit, fixed | negative control: no section, heading, or restatement for one point |
| [`review-three-points`](review-three-points/README.md) | a review comment with three points | a section per point, opened by an exact quote; what holds before the dispute |
| [`error-negative-fetch-size`](error-negative-fetch-size/README.md) | a trivial validation | negative control: no action and no consequence where the fix is undoing the input |
| [`error-config-unreadable`](error-config-unreadable/README.md) | a config file the user cannot read | an action where the fix is not undoing the input; no consequence where execution stops |
