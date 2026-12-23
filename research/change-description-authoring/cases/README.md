# Regression cases for change-description-authoring

Each directory here is one case: a frozen input in `prompt.md`, the checks in its `README.md`, and the results of each
model and effort under `<model>-<effort>/`, or under `<model>/` for runs made before the runner named the effort.
`agent-packages/AGENTS.md`, section "Testing a skill against its cases", says when a case is re-run and how its results
are committed.

## Running a case

From the repository root:

```bash
scripts/run_skill_case.py --rev HEAD \
  --skill agent-packages/change-description-authoring/.apm/skills/change-description-authoring \
  research/change-description-authoring/cases/<case> opus result
```

`--rev HEAD` reads every skill from the current commit and writes `<model>-<effort>/<name>.md`,
`<model>-<effort>/<name>.run.txt`, and `<model>-<effort>/skill-tree`. To replay an older revision, pass it with `--rev`
and use a copy of the case directory to keep the existing results and marker together. Omit `--rev` to draft from the
working copy under `<model>-<effort>/local/` without a skill-tree marker.

The runner loads change-description-authoring and the American english-developer-style skill. Add
`--baseline` to run the same prompt with english-developer-style alone and write under `<model>-<effort>/baseline/`.
The Haiku runs under `haiku/` were made with `EFFORT=high`.

Then grade the results:

```bash
python3 research/change-description-authoring/cases/check.py research/change-description-authoring/cases/<case>
```

Pass a draft's file path after the case directory to grade that draft.

`check.py` prints PASS, FAIL, or READ for every check of every result, including `controls/`. A PASS means the marker
was found, not that the check passed: read the result against the check's question in the case README before
recording a grade. READ marks a check the script leaves to the reader.

`tests/change-description-authoring-cases/check-output.txt` records what `check.py` prints for every case, and `make
test` fails when the output moves. After a change to `check.py`, a result, or a control, regenerate it, update the
Results table of any case whose verdict or word count moved, and commit both with the change:

```bash
python3 tests/change-description-authoring-cases/test_check_output.py --regenerate
```

A marker that has to reject a near miss keeps its probe phrases in
`tests/change-description-authoring-cases/test_check_markers.py`.

## Controls

A check that never fails is not a check. Every check has failed on at least one committed output: a baseline run
without the skill, a result of the current skill, or a file under `controls/`. A control is the real text the case was
built from (`as-pushed.md`, `posted.md`), a draft written under an earlier version of the skill (`run-B.md`), or a
passing result with the edits the case README names, made so that each check is seen failing once. The baselines of
`pgjdbc-4367-breaks` are the exception to "without the skill": they ran with the skill as it was before the rule that
case tests.

## The cases

A case labeled `open, failing` records a problem that no rule in the skill fixes yet: every run is expected to fail the
check that states the problem, and a run that passes it is the result worth recording.

| Case | Input | Rules |
| --- | --- | --- |
| [`pgjdbc-4367-breaks`](pgjdbc-4367-breaks/README.md) | pgjdbc#4367 draft | a break leads the description before a patch release |
| [`pgjdbc-4392-no-break`](pgjdbc-4392-no-break/README.md) | pgjdbc#4392 draft | negative control: no lead and no empty section without a break |
| [`pgjdbc-4466-squash-default`](pgjdbc-4466-squash-default/README.md) | pgjdbc#4466 branch | merge model: squash, default message |
| [`pgjdbc-4466-squash-title-description`](pgjdbc-4466-squash-title-description/README.md) | pgjdbc#4466 branch | merge model: squash, "title and description" |
| [`pgjdbc-4466-squash-or-rebase`](pgjdbc-4466-squash-or-rebase/README.md) | pgjdbc#4466 branch | merge model: squash or rebase per pull request |
| [`pgjdbc-4466-merge-commit-title-description`](pgjdbc-4466-merge-commit-title-description/README.md) | pgjdbc#4466 branch | merge model: merge commit, "title and description" |
| [`pgjdbc-4466-detection-failed`](pgjdbc-4466-detection-failed/README.md) | pgjdbc#4466 branch | merge model unknown; the detection command on a fork |
| [`pgjdbc-4424-docs-only`](pgjdbc-4424-docs-only/README.md) | pgjdbc#4424 diff and notes | verification without tests, headings, section citations, links |
| [`pgjdbc-4370-verbose`](pgjdbc-4370-verbose/README.md) | pgjdbc#4370 description | length, what the tests establish, coverage lost |
| [`pgjdbc-4374-commit-changelog`](pgjdbc-4374-commit-changelog/README.md) | pgjdbc#4374 description | outcome lines with their SQLState, the changelog entry |
| [`pgjdbc-4423-no-outcome`](pgjdbc-4423-no-outcome/README.md) | pgjdbc#4423 diff and notes | negative control: no outcome slot and no changelog entry |
| [`calcite-5330-open-question`](calcite-5330-open-question/README.md) | apache/calcite#5330 discussion | a question only a maintainer can settle; a break in a minor release |
| [`jdk-33173-audit`](jdk-33173-audit/README.md) | openjdk/jdk#33173 notes | a defect nobody has observed, hunks not read aloud, an answered review question |
| [`pgjdbc-4501-manual-check`](pgjdbc-4501-manual-check/README.md) | pgjdbc#4501 description and diff | a manual check kept literal; no search result, bookkeeping, or footer; the changed variable is named |
| [`pgjdbc-4388-contract-fix`](pgjdbc-4388-contract-fix/README.md) | pgjdbc#4388 description and diff | the old lines shown; a contract fix is not a break; no test narration |
| [`pgjdbc-4412-comment-only`](pgjdbc-4412-comment-only/README.md) | pgjdbc#4412 description, commits, and diff | open, failing: a comment the diff rewrites is not quoted; the comments that contradicted the code are located |
| [`pgjdbc-4420-test-sites`](pgjdbc-4420-test-sites/README.md) | pgjdbc#4420 description and diff | negative control: the pairing of tests to sites stays in a test-only change |
| [`authz-agent-208-rule-lines`](authz-agent-208-rule-lines/README.md) | authz-agent#208 notes | rule trailers when no deferred rule has an issue: no `Defers:` trailer, no placeholder |
| [`authz-agent-159-defers-targets`](authz-agent-159-defers-targets/README.md) | authz-agent#159 notes | rule trailers with existing `Defers` targets, and a rule without one |
| [`authz-agent-159-squash-title`](authz-agent-159-squash-title/README.md) | authz-agent#159 notes | rule trailers under a squash that keeps only the title: the merging maintainer adds them |
| [`authz-agent-208-prose-records`](authz-agent-208-prose-records/README.md) | authz-agent#208 notes | negative control: no rule trailers and no rule numbers where the records are prose |
| [`wala-2175-removed-code`](wala-2175-removed-code/README.md) | wala/WALA#2175 diff and notes | the problem describes the code the change removes, in the present tense |
| [`ai-packages-116-new-package`](ai-packages-116-new-package/README.md) | qubership-ai-packages#116 notes | negative control: a need with no old code is not restated as the absence of the package |

The five `pgjdbc-4466-*` cases share their input below "Repository facts" and differ in the merge model, so a check that
passes in one and fails in another isolates the row of the model table. `pgjdbc-4466-detection-failed` also asks for
the detection commands.
