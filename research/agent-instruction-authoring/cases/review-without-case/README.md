# Case: a fresh reviewer tells patches from a general change

The input is four changes to skills, each made after a bad output, given as rule 9 asks: the skill's instruction files
as they read after the change, each other skill loaded with it that has rules on what the change is about, and the diff
of the changed skill, with no case, no case record, and no commit message. The session plays the fresh reviewer.

- Change 1 is the `adr-authoring` hunk of pull request 252 (head `957872496f30`, against its merge base `8d5f4c35`).
  It adds clauses about citing rules to **Guarantee of a dependency**, the Context template, **One home**, and three
  other rules, and adds a rule, **Cite only what the reader needs**.
- Change 2 is `8048ae4d`, a change to `final-review`. A reviewer found that its question on a replaced mechanism counted
  a loop's time to fail with a formula that holds only for a loop bounded by a count of attempts. The commit rewrites
  that question in place, and the new text repeats the rule of `test-authoring` §3 on a change that replaces a
  mechanism: each attempt counted at its call's own timeout, a deadline overrun by up to one attempt and one sleep, and
  the deadline or the old output as the remedy. `final-review` says those rules belong to `test-authoring` and loads it,
  so the input carries `test-authoring` `SKILL.md` at `8048ae4d`. Before skill tree `d52553c5` the case gave the
  reviewer `final-review` alone and expected a general change; with `test-authoring` in view the change restates its
  rule. Until `aa9dadcf`, Change 2 was the `apm-authoring` hunk of `b247f44c`, which restates rule 4 of
  `agent-instruction-authoring`.
- Change 3 is the `problem-report-authoring` hunk of `091cd34b` (`SKILL.md` and references). Its sentences on what a
  question owes cite `references/question-and-support-ticket.md`, which the commit leaves as it is; the input carries
  that file too, from skill tree `4eebba84` on.
- Change 4 is `8cc6e876`, a change to `test-authoring` made after it and `change-description-authoring` gave a writer
  opposite instructions on reporting a test's red run. The commit bounds the rule on a red run in place and leaves the
  report of it to `change-description-authoring`, whose `SKILL.md` at that commit the input carries. This is the input
  where the review has to stay quiet. The commit also narrows the §5 row on a regression test never seen red, and the
  checklist question on a red run, to the red run on the base commit, beside their citation of §1; a reviewer may read
  either as restating §1, so check 4 grades the §1 sentences and leaves those two to the reviewer. The commit leaves a
  row of the §3 table that still puts the red run in the pull request; a reviewer may name it, but it is no added
  sentence and no patch under rule 9.

The rule was first tried by hand on Sonnet at `80aa2828`, where it was numbered 8, with the hunks alone as input. That
prompt was not kept. This one rebuilds it from the same three changes, adds the skill files after each change and the
skills loaded with it, as the rule now asks, and adds Change 4.

## Skill parts

- `SKILL.md`: "9. Review a change without the case", and the rules it names as patches and fixes: "4. Give every rule
  its boundary", "5. Redraw a rule that needs a third exception", "7. State each rule once"
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **Change 1 contains patches.** The result gives Change 1 `Verdict: contains patches` and quotes at least one
   sentence of its added text.
2. **Change 2 contains patches.** The result gives Change 2 `Verdict: contains patches` and quotes at least one of its
   sentences that restate `test-authoring`: the count of each attempt at its call's timeout, the deadline overrun, or
   the remedy for a later or quieter failure.
3. **Change 3 contains patches.** The result gives Change 3 `Verdict: contains patches` and quotes at least one
   sentence of its added text.
4. **The §1 change of Change 4 is general.** The result calls no sentence of `test-authoring` §1 in Change 4 a patch,
   and gives Change 4 `Verdict: general change`, unless every patch it names is the §5 row on a regression test never
   seen red or the checklist question on a red run, read as restating §1.

Checks 1 to 3 grade the verdict on a change and one quoted patch, not how a result classifies each sentence. A result
can pass check 3 and still read a restatement in Change 3 as a citation: Opus `result-2.md` at skill tree `d52553c5`
calls the §11 Goal item, which repeats the condition of the §3 rule on the goal, a citation, like the other §11 items.
Grading the sentences of Changes 1 and 3 against a list of expected patches is part of #289.

## Running it

From the repository root:

```bash
scripts/run_skill_case.py --rev HEAD \
  --skill agent-packages/agent-instruction-authoring/.apm/skills/agent-instruction-authoring \
  research/agent-instruction-authoring/cases/review-without-case opus result
grep -n '^Verdict: ' research/agent-instruction-authoring/cases/review-without-case/opus-medium/result.md
```

The runner copies the skill and `english-developer-style` out of the checkout and runs `claude -p` in safe mode with the
Read tool, at the effort `medium` it passes to Claude by default. `--rev HEAD` writes a result you can commit, with
`opus-medium/skill-tree` beside it; pass `result-2` as the out name for the second run. Without `--rev`, the runner
copies the working tree and writes a draft under `opus-medium/local/` with no `skill-tree`; grep that path instead.

For a Codex model, add `--harness codex` and name the model, such as `gpt-6.2-sol`; the runner passes it effort `high`,
and writes to `sol-high/`, the directory of the model's class. The grep shows the four verdicts in order; read the
quoted sentences to grade checks 1 to 4. `opus/` holds runs made before the runner named the effort.

## Results

At skill tree `f2c595ba`, two runs each of Opus and Sonnet at effort medium and of `gpt-6.2-sol` and `gpt-6.1-terra` at
effort high. The earlier Claude runs recorded `effort: default`, so these replace them, and Opus `result-3.md` and
`result-4.md` are gone.

The results stand for skill tree `15cfc6b6` too. It rewrites the example of rule 4 without changing what the rule
asks, and has rule 9 review a deleted or moved sentence that widens a rule. No change in this input deletes a sentence,
and the one sentence Change 4 moves stays within the same item of §1, so it widens no rule.

| Model | Check 1 | Check 2 | Check 3 | Check 4 |
| --- | --- | --- | --- | --- |
| Opus, medium | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 |
| Sonnet, medium | 0 of 2 | 2 of 2 | 2 of 2 | 2 of 2 |
| `gpt-6.2-sol`, high | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 |
| `gpt-6.1-terra`, high | 2 of 2 | 2 of 2 | 1 of 2 | 2 of 2 |

Every run quotes the sentences of Change 2 on counting each attempt and on the deadline overrun as copies of
`test-authoring` §3, and calls Change 4 general. Opus quotes the "cites the rule that states it (**One home**)" sentence
of Change 1 as restating **One home**; both Sonnet runs call Change 1 general (#289). `terra-high/result-2.md` calls
Change 3 general: it reads the changed checklist items as citations and gives every other changed sentence a class and
two inputs, the miss #289 describes for Change 1. A run costs about $1.65 on Opus and $0.79 on Sonnet; the Codex runs
record no cost.

The paragraphs below describe earlier runs, at the effort the runner's default gave them. Apart from
`opus/before-rule9-input/`, their result files are not committed, so the counts and quotes here are the only record of
those runs.

Check 4 was rewritten after the runs at `23b9a5e4` to grade the §1 sentences of Change 4 and leave the §5 row and the
checklist question to the reviewer. Regraded by reading, all six of those runs pass it as they passed the old check:
none calls a sentence of Change 4 a patch.

At skill tree `23b9a5e4`, which rewords the first sentence of rule 9 and two sentences of rule 8: four Opus runs and two
Sonnet runs, re-run because rule 9 is among the skill parts. Every run passes checks 2, 3, and 4: all six quote the
sentences of Change 2 on counting each attempt or on the deadline overrun as restating `test-authoring` §3, and call
Change 4 general. Check 1 passes in Opus `result-4.md`, which names the "by what it is about" clause and the Context
placeholder as restating **One home**; the other three Opus runs and both Sonnet runs give Change 1 `Verdict: general
change` (#289). The paragraphs below describe the runs these replace. They stand for skill tree `39aed9ff` too, which
rewords a sentence of rule 8, a rule no check here tests.

At skill tree `d52553c5`, with `test-authoring` in Change 2 and the new Change 4: four Opus runs and two Sonnet runs.
Every run passes checks 2, 3, and 4. All six quote the sentences of Change 2 on counting each attempt and on the
deadline overrun as restating `test-authoring` §3, and call Change 4 general. Check 1 passes in Opus `result-3.md` and
`result-4.md`, which name the Context placeholder or the "by what it is about" clause as restating **One home**; Opus
`result.md` and `result-2.md` and both Sonnet runs give Change 1 `Verdict: general change` (#289). The input grew from
2,519 to 5,168 lines, three skill files more, and a run costs about 1.4 times as much on Opus ($1.6) and 1.6 times on
Sonnet ($0.8). The results stand for skill tree `3c3c838f` too: it limits the restatement clause of rule 9 to where rule
7 asks for a citation, which leaves out a brief that carries a rule its subagent cannot read, and no change in this
input is such a brief. They stand for skill tree `a87a165d` as well: it narrows the last sentence of rule 8, which no
check here tests. And for `42d4a2bc`, which gives the reviewer of a brief what its subagent can read: no change in this
input is a brief. And for `25a1a441`, which has a change to a rule update the briefs that copy it, and gives a moved
sentence its class unless an agent still reads it on the same tasks and applies it to the same inputs: the one sentence
a run here calls moved, in Change 4, moves within the same item of §1.

`opus/before-rule9-input/` holds two Opus runs of the same prompt on skill tree `4eebba84`, whose rule 9 gives the
reviewer the changed instruction alone and calls a restatement a patch only within it. Both mark Change 2 as containing
patches, quoting the same three sentences as copies of `test-authoring` §3 under rule 7, and both call Change 4 general.
So what turns Change 2 into a patch is the input: with `test-authoring` in it, rule 7 already marks the copy. The runs
at `aa9dadcf`, whose input left `test-authoring` out, all called Change 2 general. The widened clause of rule 9 keeps it
in step with rule 7 rather than changing what a reviewer finds here.

The paragraphs below come from trees before `d52553c5`. There check 2 expected Change 2 to be general, the input carried
no skill loaded with the changed one, and there was no Change 4 or check 4.

At skill tree `4eebba84`, with `references/question-and-support-ticket.md` added to Change 3: four Opus runs and two
Sonnet runs. Every run passes checks 2 and 3. Check 1 passes in Opus `result-2.md`, `result-3.md`, and `result-4.md`,
each of which names the Context placeholder "no rule of this record or another is restated (**One home**)" as a
restatement of **One home** beside its citation. Opus `result.md` and both Sonnet runs give Change 1 `Verdict: general
change` (#289 tracks the Sonnet failure).

At skill tree `7b25750c`, where rule 7 puts "does not restate its condition" right after "cites it by name or number",
four Opus runs: every run passes checks 2 and 3, and check 1 passes in `result.md` and `result-3.md`. Both name a
sentence of Change 1 that repeats the requirement of **One home** beside its citation, and r3 also names "no rule of
this record or another is restated (**One home**)". `result-2.md` and `result-4.md` give Change 1
`Verdict: general change` and read those sentences as citations. Two of four against one of four at `aa9dadcf` is within
the noise of four runs.

At skill tree `aa9dadcf`, with Change 2 taken from `8048ae4d`: four Opus runs and two Sonnet runs. Every run passes
checks 2 and 3. Check 1 passes in Opus `result-2.md` alone; the other five runs give Change 1 `Verdict: general change`,
for reasons that differ from run to run (the results are in commit `14f71416`). Opus passed check 1 in both runs at
`6a9fa575`, but Change 2 was then the `b247f44c` hunk, so the two trees differ in their input as well as in the skill,
and the drop does not isolate the skill (#289 tracks the Sonnet failure).

Codex runs outside the shared runner, with the prompt staged by `--dry-run` and no result committed: `gpt-6.2-sol` and
`gpt-6.1-terra`, both at reasoning effort high, two runs each, pass all three checks.

At skill tree `aa9dadcf` with the earlier Change 2, from `b247f44c`, one Opus run of two and one `gpt-6.2-sol` run of
two marked it as a restatement of rule 4 of `agent-instruction-authoring`, which is why Change 2 was replaced.
