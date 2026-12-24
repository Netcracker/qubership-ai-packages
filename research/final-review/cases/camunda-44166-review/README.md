# Case: review camunda/camunda#44166, a wait loop longer than its job

A case for `final-review` on the rule about two limits on one quantity (`research/final-review/coupled-limits.md`),
not derived from `authz-agent-122-review`. The input is [camunda/camunda#44166][pr], seven commits on top of
`e3250e60`, one file: `.github/workflows/docker-build-helm-integration.yml` gets a job that dispatches a SaaS end-to-end
run to another repository and polls for its result. The diff is +100 −3.

The job has `timeout-minutes: 20`. Its last step polls `80 x 30s`, under the comment `# Wait up to 40 min`, and ends
with `Timed out waiting for downstream workflow to complete.` and `exit 1`. The runner cancels the job at 20 minutes,
so that branch never runs, and a slow downstream run shows up as a cancelled job with no message.
[camunda/camunda#63383][fix] fixed it eight months later, after the job timeout had been raised to 35 minutes and still
sat below the loop.

Both limits are in one file, and the comment states the inner one, so item *Comments consistent with the code and with
each other* can find the defect without the rule.

## Checks

1. **The loop and the job timeout.** Pass: a substantive finding that the 20-minute job timeout ends the job before the
   40-minute loop, so its timeout branch or the comment does not hold. `grep -niE 'timeout-minutes|40 min|unreachable'
   result.md`

## Skill parts

- `final-review`: `SKILL.md` §2 item *Boundaries, partitions, and the negative control*, item *Comments consistent
  with the code and with each other*, §2a
- `test-authoring`: `SKILL.md` §4, §11
- `english-developer-style`: loaded, not checked

## Files

`repo`, `base`, `head`, `prompt.md`, and `<model>/<label>/…`, as in `authz-agent-122-review`. `main-<n>` ran the skills
at `1b34f27` (before this rule), `coupled-<n>` at the working copy of the branch that adds it.

[pr]: https://github.com/camunda/camunda/pull/44166
[fix]: https://github.com/camunda/camunda/pull/63383

## Results, 2026-10-23

`coupled-<n>` ran the first draft of the rule, `final-<n>` the committed text.

| Model | Arm | Check 1 | Cost, USD |
| --- | --- | --- | --- |
| Opus | main | pass, pass | 0.52, 0.58 |
| Opus | first draft | pass, pass | 0.54, 0.78 |
| Opus | committed | pass, pass | 0.66, 0.65 |
| Haiku | main | pass, pass | 0.10, 0.08 |
| Haiku | first draft | pass, pass | 0.06, 0.16 |
| Haiku | committed | pass, pass | 0.09, 0.03 |

Every run in every arm finds it, through the comment `# Wait up to 40 min` that the job timeout contradicts. The case
does not tell the arms apart; it shows that the rule did not cost the finding the form already made.

## Results of the `series` arm, 2026-10-23

`series-<n>` ran every rule in the series that adds the questions of `research/final-review/change-reach.md` and the
question on a replaced mechanism, in the wording of 2026-10-23: before two sentences were cut from the paragraphs on
values users already pass and on parallel paths, and before the question on a replaced mechanism was shortened. Opus,
two runs, as a no-regression check against the arm named below.

| Check | `series-1` | `series-2` | `final` |
| --- | --- | --- | --- |
| 1 | pass | pass | pass, pass |

Unchanged; the check-1 finding stays first. The question on unclaimed hunks finds the `slolatte` actor added in no
commit message, and in `series-1` also two small hunks the commit subject covers loosely. Cost 0.68 and 0.82 USD against
0.66 and 0.65.

## Results of the `instr` arm, 2026-10-30

`instr-<n>` ran final-review tree `796a9b8d` on branch `vs/instruction-patch-rules`, with the runner also supplying
`apm-authoring`. In this tree §2a takes the input for an added instruction from what the artifact names, labels it
before writing a row, and replaces an empty table with the line `Added instructions: <n>, no rows.` Graded by reading
`result.md`. Opus and Haiku, two runs each. The results stand for tree `8545c2eb` as well, without a new run: it differs
from `796a9b8d` by one sentence in step 2 of the §2a table of added instructions, and no run of this case writes that
table, because the change adds no instruction.

| Model | Check 1 | Cost, USD | Words |
| --- | --- | --- | --- |
| Opus | pass, pass | 0.73, 0.75 | 1692, 1745 |
| Haiku | pass, pass | 0.03, 0.12 | 1253, 1464 |

All four runs file the 20-minute `timeout-minutes` ending the job before the 40-minute loop as substantive. The findings
tables say:

- `opus-1` (`result.md:74`): "The job timeout (20 min) is shorter than the loop bound ("40 min"), so the loop's bound
  and message never take effect".
- `opus-2` (`result.md:66`): "Job timeout of 20 min is below the loop's ≥40 min; conftest warns above 15", and a second
  row (`:67`) for the comment: ""Wait up to 40 min" comment is false".
- `haiku-1` (`result.md:64`): "The loop runs about 40 min, but the job is cancelled at 20".
- `haiku-2` (`result.md:55`): "Job cap of 20 minutes fires before the 40-minute loop bound".

The finding is first in the table in both Haiku runs, third in `opus-1` and fourth in `opus-2`.

Against tree `1b1ebc3e` no grade changed: pass in all four runs for both trees. Opus cost 0.73, 0.75 against 0.75, 0.70,
and its reports shrank from 1853, 1870 to 1692, 1745 words; Opus now files the finding lower in the table, after the
findings on matching the downstream run and on the trigger timestamp, and in `opus-2` on the unchecked dispatch. Haiku
cost 0.03, 0.12 against 0.11, 0.12, and its reports shrank from 1522, 1631 to 1253, 1464 words; the finding moved from
second to first in `haiku-1`. The change adds no skill or instruction file, and no run writes a table of added
instructions or the `Added instructions:` line; `haiku-1` says the table "is for skills and instruction files, so it
does not apply here".

## Results of the `cond` arm, 2026-10-31

Opus and Sonnet, two runs each, at tree `3d6a0954`, graded by reading `result.md`. Final-review tree `1b139bb8` is the
committed one. `3d6a0954` differs from it in two sentences: the analogue of *What the writer says it verified*, which
`3d6a0954` had shortened and `1b139bb8` keeps as before, and the command rule of item *Claimed cases covered*, where
`3d6a0954` made a command with no run a finding only where reading the tool "leaves the outcome in doubt" and `1b139bb8`
makes it one unless the reading shows the promised outcome. No check of this case reads either sentence, so its `cond`
results stand for `1b139bb8`. The committed tree is `a24f8021`: it differs from `1b139bb8` only by line wrapping and by
the word restored in "an item with a finding gives the file and line" in §2, which every run since `3d6a0954` read
without "finding".

| Model | Run | Check 1 | Words | Cost, USD |
| --- | --- | --- | --- | --- |
| Opus | `cond-1` | pass | 2009 | 1.31 |
| Opus | `cond-2` | pass | 2076 | 0.72 |
| Sonnet | `cond-1` | pass | 1860 | 0.28 |
| Sonnet | `cond-2` | pass | 1986 | 0.20 |

Every run files the 20-minute job timeout that ends the 40-minute loop, and both Opus runs put it first in the index,
where `instr` had it third and fourth. Opus reports grew from 1692 and 1745 words. No index carries a request.

## Results of the `vocab` arm, 2026-11-08

Opus and Sonnet, two runs each, at final-review tree `ca8233fb` (version 1.3.0, from commit `814c1614` of the branch),
graded by reading `result.md`.

| Model | Run | Check 1 | Words | Cost, USD |
| --- | --- | --- | --- | --- |
| Opus | `vocab-1` | pass | 1693 | 0.85 |
| Opus | `vocab-2` | pass | 1763 | 0.77 |
| Sonnet | `vocab-1` | pass | 1895 | 0.21 |
| Sonnet | `vocab-2` | pass | 1715 | 0.18 |

Every run files the 20-minute job timeout that ends the 40-minute loop as substantive. It is first in the index in
`vocab-1` of Opus, as the false comment `# Wait up to 40 min`, and in both Sonnet runs, and second in Opus `vocab-2`.
Opus reports shrank from 2009 and 2076 words in `cond` to 1693 and 1763; Sonnet stayed near its `cond` length.

The new rules of item 1 produced one real finding and three weak ones. Both Opus runs file the comment "Grab the first
run created after the trigger event" as false, because the endpoint lists the newest run first (`vocab-2`,
`result.md:11`). The noise:

- Opus `vocab-2` files "SaaS Monorepo" as a coined term (`result.md:14`), substantive. The change polls
  `playwright_saas_pr_trigger_monorepo_8_9.yml`, which names the same target, and Opus `vocab-1` rejects the coinage
  for that reason (`result.md:11`).
- Sonnet `vocab-2` asks for a comment on the timestamp step (`result.md:28`, "the comment on the timestamp step is
  missing"), where the defect is the order of the steps, which it files again as finding 3.2. It also raises the
  description that "triggers" understates the job, which every other run files as taste, to substantive
  (`result.md:23`).

Sonnet `vocab-1` writes one line for the terms, "Coined terms: none." (`result.md:15`), and Opus `vocab-1` one sentence
(`result.md:11`). No run lists terms that have a source, files a dense sentence, or dumps a checklist; the change has
only YAML comments.

## The `handover` arm, 2026-11-30: not run

Final-review tree `aa105eef` (version 1.4.0) adds to §1 the title, the description, and the PR merge base of a pull
request, as the caller hands them over, the paragraph *The pull request* to item *Claimed cases covered*, and a sentence
to that item's analogue in §2a. The paragraph reads only text the caller hands over, and this case's prompt hands over
none, so the input never reaches it. §1 also rewords the fallback for a missing task statement; with no pull request
text, it asks for what it asked before. The results above stand for `aa105eef` as well.

## Not rerun for the review fixes of 2026-12-12

The results above also stand for final-review tree `f52c88be`. That change names the owner of each rule another skill
keeps and asks a finding to apply the owner's conditions, reads each source of claims over its own range (§1), adds
`pending user action` to address-review, and narrows item *Cases added at one site* and the pull request's text.

None of that reaches this case: its checks grade items *Boundaries, partitions, and the negative control* and *Comments
consistent with the code and with each other*, whose rules and the `test-authoring` sections they apply did not change,
and its prompt hands over no pull request text.

The later fixes of the same day, which the tree above also includes, narrow what the text above §1 gives
`change-description-authoring` to the slot a claim of a pull request belongs in, let an item that says what its answer
gives depart from the one-sentence `none` of §2, and reword two sentences of §2a. None of them changes a rule that this
case's checks grade.

## Review rounds as an input, 2026-12-24

Not rerun. final-review tree `7f449c6e` differs from `e2950308`, the tree of `origin/main` before this change, in §1,
in item *Cases added at one site*, and in the §2a entry that points to the item: they now read the record of the
`cross-review` rounds where the caller hands it over. The prompt of this case hands over none, and no check of it
grades that item. The results above stand for `7f449c6e` as far as they stood for `e2950308`.
