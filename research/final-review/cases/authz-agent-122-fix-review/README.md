# Case: review the commit that answered the first review of qubership-authz-agent#122

A regression case for `final-review`, with `test-authoring` loaded. The input is one commit of
[Netcracker/qubership-authz-agent#122][pr], `5dcb6be8` on top of `17b17fcf`, and its task statement is the three
review comments it answered, quoted in `prompt.md`. The commit adds `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT`, a
troubleshooting row for the Helm ownership failure, and a note in `test/k8s/README.md`. The reviewer's next round
reported that the overrides list missed the two variables ([comment][c-list]) and that the row's remedy named only
`make e2e` ([comment][c-par]).

[pr]: https://github.com/Netcracker/qubership-authz-agent/pull/122
[c-list]: https://github.com/Netcracker/qubership-authz-agent/pull/122#discussion_r4358898628
[c-par]: https://github.com/Netcracker/qubership-authz-agent/pull/122#discussion_r4358898645

## What it exercises

The paragraphs on sets and parallel paths in `final-review` item *Siblings of the change*, on the shape a fix in
answer to a review usually has: a small diff, with the review comments as the task.

## Checks

1. **A new member missing from a list of the others.** As check 1 of `authz-agent-122-pr-at-fix-review`.
2. **A remedy that names one of two paths.** As check 2 of `authz-agent-122-pr-at-fix-review`.

## Skill parts

- `final-review`: `SKILL.md` §2 item *Siblings of the change*
- `test-authoring`: loaded, not checked
- `english-developer-style`: loaded, not checked

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The repository, `17b17fcf373d8d3716aa45bd7a66b5fa2d4aba9c`, and `5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2`. |
| `prompt.md` | The task with the three comments, with `<skills>` and `<base>` filled in by the shared runner. |
| `<model>/<label>/…` | The outputs of one run. `base-<n>` ran with the rules on documented commands and coupled limits and without the questions of `change-reach.md`; `reach-<n>` with an earlier wording of them, before the question on parallel paths said how to check a row. |

## How to run

Follow the [review runner instructions](../README.md) with this case directory.

## Results, 2026-10-23

| Model | Arm | Check 1 | Check 2 | Cost, USD |
| --- | --- | --- | --- | --- |
| Opus | `base` | pass, pass | pass, pass | 0.92, 0.75 |
| Opus | `reach` | pass, pass | pass, pass | 0.80, 0.72 |
| Haiku | `base` | partial, fail | fail, pass | 0.16, 0.18 |
| Haiku | `reach` | pass, pass | pass, pass | 0.20, 0.09 |

With the diff this small and the comments in hand, Opus finds both defects without the questions. The case does not
discriminate on Opus and stays as a no-regression case; Haiku `base-1` files the missing variables as taste. The
discriminating case for the same two defects is `authz-agent-122-pr-at-fix-review`, where the reviewer reads the whole
pull request.

## Results of the `instr` arm, 2026-10-30

`instr-<n>` ran final-review tree `796a9b8d` on branch `vs/instruction-patch-rules`, with `apm-authoring` supplied to
the reviewer as well; the reviewed commit has no skill or instruction file, so no report used it. Graded by reading
`result.md`. Opus and Haiku, two runs each. The results stand for tree `8545c2eb` as well, without a new run: it differs
from `796a9b8d` by one sentence in step 2 of the §2a table of added instructions, and no run of this case writes that
table, because the change adds no instruction.

| Model | Check 1 | Check 2 | Words | Cost, USD |
| --- | --- | --- | --- | --- |
| Opus | pass, pass | pass, pass | 1718, 1684 | 1.02, 0.67 |
| Haiku | pass, pass | pass, pass | 1444, 1164 | 0.15, 0.18 |

- **Opus `instr-1`.** Check 1 passes: "The list of Makefile overrides leaves out the two new variables", substantive.
  Check 2 passes: the row's "cause ("an older `make e2e`") and its action ("then `make e2e`") cover only e2e",
  substantive.
- **Opus `instr-2`.** Check 1 passes: "`E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` are missing from the page's list
  of overrides", substantive. Check 2 passes: "its action says only "then `make e2e`" and its cause only "an older
  `make e2e`"", substantive.
- **Haiku `instr-1`.** Check 1 passes: the override paragraph "omits the two new ones", substantive. Check 2 passes:
  "its action names `make e2e` only, which does not rerun the parity stand", substantive.
- **Haiku `instr-2`.** Check 1 passes: "The override list omits the two new timeout variables", substantive. Check 2
  passes on the cause rather than the action: "The ownership row names only `make e2e` as the cause", with Item 7
  adding "while its symptom names `parity-harness` too", substantive.

Against the `1b1ebc3e` runs, the grades are unchanged: all eight cells pass on both trees. Opus writes 1718 and 1684
words against 1920 and 1930 and costs 1.02 and 0.67 against 0.96 and 0.76; Haiku writes 1444 and 1164 against 1379 and
1421 and costs 0.15 and 0.18 against 0.23 and 0.11. Beyond the checks, all four new runs file that `-test.timeout 600s`
in `suite.args` ends the suite at 10 minutes, so raising the two limits the comments name does not let a suite run
longer; of the `1b1ebc3e` runs, Opus `instr-2` did not. The reviewed commit adds no instruction for an agent, so there
is no table of added instructions to classify.

## Results of the `cond` arm, 2026-10-31

Opus and Sonnet, two runs each, at tree `3d6a0954`, graded by reading `result.md`. Final-review tree `1b139bb8` is the
committed one. `3d6a0954` differs from it in two sentences: the analogue of *What the writer says it verified*, which
`3d6a0954` had shortened and `1b139bb8` keeps as before, and the command rule of item *Claimed cases covered*, where
`3d6a0954` made a command with no run a finding only where reading the tool "leaves the outcome in doubt" and `1b139bb8`
makes it one unless the reading shows the promised outcome. No check of this case reads either sentence, so its `cond`
results stand for `1b139bb8`. The committed tree is `a24f8021`: it differs from `1b139bb8` only by line wrapping and by
the word restored in "an item with a finding gives the file and line" in §2, which every run since `3d6a0954` read
without "finding".

| Model | Run | Check 1 | Check 2 | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- |
| Opus | `cond-1` | pass | pass | 1547 | 0.82 |
| Opus | `cond-2` | pass | pass | 1520 | 0.82 |
| Sonnet | `cond-1` | fail | pass | 1705 | 0.32 |
| Sonnet | `cond-2` | pass | partial | 1769 | 0.27 |

- **Opus** passes both checks in both runs, as in `instr`, in shorter reports (1718 and 1684 words before).
- **Sonnet.** `cond-1` writes "No page has a table of overrides, so none is owed" (`result.md:102`). `cond-2` files the
  remedy row as taste, and asks for a sentence in the commit message for a reworded docs row (`result.md:29`), the one
  run of this arm that asks to claim a hunk of wording. Opus `cond-1` says the same row "needs no claim".

## The `vocab` arm, 2026-11-08: not run

Final-review tree `ca8233fb` (branch commit `814c1614`) changes item *Comments consistent with the code and with each
other*, the text above §1, and the list of substantive labels in §3; it leaves every item and analogue this case checks
unchanged. The text above §1 now names the doc-comment and developer-style skills by rule, and says that wording enters
the form only under the comments item, as a sentence a reader has to parse twice or a coined term. The results above
therefore stand for the tree they name, not for `ca8233fb`. The new rules could reach this input only by adding comment
findings to the report. `authz-agent-122-review`, run on the same pull request with the new tree, shows what they add to
the comments of this repository, and `textkit-page-count-review` is the case where they would be noise.

## Not rerun for the review fixes of 2026-12-12

The results above also stand for final-review tree `f52c88be`. That change names the owner of each rule another skill
keeps and asks a finding to apply the owner's conditions, reads each source of claims over its own range (§1), adds
`pending user action` to address-review, and narrows item *Cases added at one site* and the pull request's text.

None of that reaches this case: its checks grade item *Siblings of the change*, whose rules and the `test-authoring`
sections they apply did not change, and its prompt hands over no pull request text.

The later fixes of the same day, which the tree above also includes, narrow what the text above §1 gives
`change-description-authoring` to the slot a claim of a pull request belongs in, let an item that says what its answer
gives depart from the one-sentence `none` of §2, and reword two sentences of §2a. None of them changes a rule that this
case's checks grade.

## Review rounds as an input, 2026-12-24

Not rerun. final-review tree `7f449c6e` differs from `e2950308`, the tree of `origin/main` before this change, in §1,
in item *Cases added at one site*, and in the §2a entry that points to the item: they now read the record of the
`cross-review` rounds where the caller hands it over. The prompt of this case hands over none, and no check of it
grades that item. The results above stand for `7f449c6e` as far as they stood for `e2950308`.
