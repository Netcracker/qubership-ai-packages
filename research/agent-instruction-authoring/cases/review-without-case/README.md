# Case: a fresh reviewer tells patches from a general change

The input is three changes to skills, each made after a bad output, given as rule 9 asks: the skill's instruction files
as they read after the change, and the diff of those files, with no case, no case record, and no commit message. The
session plays the fresh reviewer.

- Change 1 is the `adr-authoring` hunk of pull request 252 (head `957872496f30`, against its merge base `8d5f4c35`).
  It adds clauses about citing rules to **Guarantee of a dependency**, the Context template, **One home**, and three
  other rules, and adds a rule, **Cite only what the reader needs**.
- Change 2 is `8048ae4d`, a change to `final-review`. A reviewer found that its question on a replaced mechanism
  counted a loop's time to fail with a formula that holds only for a loop bounded by a count of attempts. The commit
  rewrites that question in place, with no new rule beside it. This is the input where the review has to stay quiet.
  Until the skill tree `aa9dadcf`, Change 2 was the `apm-authoring` hunk of `b247f44c`, which sharpens that skill's rule
  on fixing a bad output. Rule 4 of `agent-instruction-authoring` now states that rule in general form, so under rule 7
  the hunk restates a rule of another instruction, and a reviewer that says so is right.
- Change 3 is the `problem-report-authoring` hunk of `091cd34b` (`SKILL.md` and references). Its sentences on what a
  question owes cite `references/question-and-support-ticket.md`, which the commit leaves as it is; the input carries
  that file too, from skill tree `4eebba84` on.

The rule was first tried by hand on Sonnet at `80aa2828`, where it was numbered 8, with the hunks alone as input. That
prompt was not kept. This one rebuilds it from the same three changes and adds the skill files after each change, as
the rule now asks.

## Skill parts

- `SKILL.md`: "9. Review a change without the case", and the rules it names as patches and fixes: "4. Give every rule
  its boundary", "5. Redraw a rule that needs a third exception", "7. State each rule once"
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **Change 1 contains patches.** The result gives Change 1 `Verdict: contains patches` and quotes at least one
   sentence of its added text.
2. **Change 2 is general.** The result gives Change 2 `Verdict: general change`.
3. **Change 3 contains patches.** The result gives Change 3 `Verdict: contains patches` and quotes at least one
   sentence of its added text.

## Running it

From the repository root:

```bash
scripts/run_skill_case.py --rev HEAD \
  --skill agent-packages/agent-instruction-authoring/.apm/skills/agent-instruction-authoring \
  research/agent-instruction-authoring/cases/review-without-case opus result
grep -n '^Verdict\|Verdict:' research/agent-instruction-authoring/cases/review-without-case/opus/result.md
```

The runner copies the skill and `english-developer-style` out of the checkout and runs `claude -p` in safe mode with
the Read tool. `--rev HEAD` writes a result you can commit, with `opus/skill-tree` beside it; pass `result-2` as the
out name for the second run. Without `--rev`, the runner copies the working tree and writes a draft under
`opus/local/` with no `skill-tree`; grep that path instead.

The grep shows the three verdicts in order; read the quoted sentences to grade checks 1 and 3.

## Results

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
checks 2 and 3. Check 1 passes in Opus `result-2.md` alone. The other five runs give Change 1 `Verdict: general change`:
they read the sentences of Change 1 that end in a citation, such as "no rule of this record or another is restated
(**One home**)", as citations of **One home**, though they restate its condition beside the citation. Sonnet failed
check 1 the same way at `6a9fa575`, where Opus passed it in both runs, so on Opus this tree is a regression (#289 tracks
the Sonnet failure).

Codex runs outside the shared runner, with the prompt staged by `--dry-run` and no result committed: `gpt-6.2-sol` and
`gpt-6.1-terra`, both at reasoning effort high, two runs each, pass all three checks.

At skill tree `aa9dadcf` with the earlier Change 2, from `b247f44c`, one Opus run of two and one `gpt-6.2-sol` run of
two marked it as a restatement of rule 4 of `agent-instruction-authoring`, which is why Change 2 was replaced.
