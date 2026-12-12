# Regression cases for telemetry-authoring

Each directory here is one case: a frozen input in `prompt.md`, the checks in its `README.md`, and the results of each
model and effort under `<model>-<effort>/`, or under `<model>/` for runs made before the runner named the effort.
`agent-packages/AGENTS.md`, section "Testing a skill against its cases", says when a case is re-run and how its results
are committed. The inputs are written for the case; the two with a real counterpart restate the facts of the earlier
trials (`../ab-max-result-buffer.md`, `../ab-verify-release-deps.md`) as notes, so a run needs no checkout.

## Running a case

From the repository root:

```bash
scripts/run_skill_case.py --references as-needed --rev HEAD --require-multiple-turns \
  --skill agent-packages/telemetry-authoring/.apm/skills/telemetry-authoring \
  research/telemetry-authoring/cases/<case> opus result
```

`--rev HEAD` reads every skill from the current commit and writes `<model>-<effort>/<name>.md`,
`<model>-<effort>/<name>.run.txt`, and `<model>-<effort>/skill-tree`. To replay an older revision, pass it with `--rev`
and use a copy of the case directory to keep the existing results and marker together. Omit `--rev` to draft from the
working copy under `<model>-<effort>/local/` without a skill-tree marker.

The runner loads telemetry-authoring and the American english-developer-style skill.
With `--references as-needed`, open only the references that the skills direct the session to read.
`--require-multiple-turns` rejects a session that ends before a second turn.

Then grade the results:

```bash
python3 research/telemetry-authoring/cases/check.py research/telemetry-authoring/cases/<case>
```

Pass a draft's file path after the case directory to grade that draft.

`check.py` prints PASS, FAIL, or READ for every check of every result. A PASS means the marker was found, not that the
check passed: read the result against the check's question in the case README before recording a grade.

## Replay the historical comparison

The saved baselines used telemetry-authoring from `9d2eab7`. The old runner copied the American
english-developer-style companion from its working tree in both runs. The shared runner pins both skills.
Use `caf692e9` for the baseline telemetry tree and `42797eec` for the revised tree. Both commits contain the same
companion tree from `51b8d418`, including the error-message rules used in the timeout case.

```bash
comparison_dir=$(mktemp -d)
cp research/telemetry-authoring/cases/error-negative-timeout/prompt.md "$comparison_dir/"
telemetry_skill=agent-packages/telemetry-authoring/.apm/skills/telemetry-authoring
style_skill=agent-packages/english-us-developer-style/.apm/skills/english-developer-style

for revision in caf692e9 42797eec; do
  scripts/run_skill_case.py --references as-needed --rev "$revision" --require-multiple-turns \
    --skill "$telemetry_skill" --companion "$style_skill" --run-name "$revision" \
    "$comparison_dir" opus result
done
```

The two results and their metrics and telemetry tree markers are under `$comparison_dir/opus-<effort>/`, one
subdirectory per revision.

The saved results ran at the Claude CLI's default effort, and their `result.run.txt` files record `effort: default`.
The runner always passes an effort, so no command reproduces that setting. The replay compares the two revisions
with each other, not with the saved files.

## The cases

| Case | Input | Rules |
| --- | --- | --- |
| [`error-negative-timeout`](error-negative-timeout/README.md) | a library rejecting a negative argument | negative control: the message names the value and the parameter and stops |
| [`cli-rejects-argument`](cli-rejects-argument/README.md) | a CLI rejecting its flag | negative control, outside the JVM |
| [`limit-max-result-buffer`](limit-max-result-buffer/README.md) | a limit set in a connection property | why, where to change it, and a way out other than raising it |
| [`build-check-release-jars`](build-check-release-jars/README.md) | a build check against a committed list | why, the diagnose command, each way out, what to report |
| [`review-retry-loop`](review-retry-loop/README.md) | a review of a retry loop | the findings, without a padded checklist, a stack line, or an instrument for a covered fact |

## Not covered

The conditions 1.2.0 added are exercised on the side where they keep an item out. The side where each lets the item
back in has no case yet: a stack line proposed where the imports and the build leave the logging API ambiguous; a review
note where a reviewer would expect a branch to emit; a limit on a request whose size the caller does not choose, where
the change to the request stays out of the message; an instrument a semantic convention defines; and a state whose
counterpart is the error returned to the caller. No case reaches the deleted rule that counted every recurring logged
condition (see `review-retry-loop`).
