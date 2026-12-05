# Regression cases for docs-page-authoring

Each directory here is one case: a frozen input in `prompt.md`, the checks in its `README.md`, and the results of each
model and effort under `<model>-<effort>/`, or under `<model>/` for runs made before the runner required an effort.
`agent-packages/AGENTS.md`, section "Testing a skill against its cases", says when a case is re-run and how its results
are committed. Both prompts include the same reference page for a fictional HTTP client.

## Running a case

From the repository root:

```bash
scripts/run_skill_case.py --effort medium --rev HEAD --require-multiple-turns \
  --skill agent-packages/docs-page-authoring/.apm/skills/docs-page-authoring \
  research/docs-page-authoring/cases/<case> opus result
```

`--rev HEAD` reads every skill from the current commit and writes `<model>-<effort>/<name>.md`,
`<model>-<effort>/<name>.run.txt`, and `<model>-<effort>/skill-tree`. To replay an older revision, pass it with `--rev`
and use a copy of the case directory to keep the existing results and marker together. Omit `--rev` to draft from the
working copy under `<model>-<effort>/local/` without a skill-tree marker.

The runner loads docs-page-authoring and the American english-developer-style skill.
`--require-multiple-turns` rejects a session that ends before a second turn. The committed baselines used
`51b8d41`, where docs-page-authoring is the same as at `9d2eab7`.

Then count the markers:

```bash
python3 research/docs-page-authoring/cases/check.py research/docs-page-authoring/cases/<case>
```

Pass a draft's file path after the case directory to grade that draft.

A PASS means the marker was found, not that the check passed: read the result against the check's question in the case
README before recording a grade.

## The cases

| Case | Input | Rules |
| --- | --- | --- |
| [`boolean-option`](boolean-option/README.md) | a new boolean with no limit, no interaction, on a page with no version markers | negative control: the header and the claim, and no other slot |
| [`limit-option`](limit-option/README.md) | a new size limit with an error, a mode that turns its default off, and a reason to raise it | every slot that has content stays |
