# Case: pgjdbc#4392, a fix with no break aimed at a patch release

The input is the author's description of [pgjdbc/pgjdbc#4392](https://github.com/pgjdbc/pgjdbc/pull/4392): a JDBC
escape followed by a tab or a newline used to reach the server verbatim and fail, and now works. Nothing that worked
before fails or returns a different result. The target is the same `master` as in `pgjdbc-4367-breaks`, so the case is
the negative control for the rule in `SKILL.md` §2,
"A break leads the description" (until 1.7.0, only where the next release was not a major).

## Skill parts

- `SKILL.md`: §1, §2, §3, §4, §5, §7, §7a
- `english-developer-style`: `SKILL.md` §5

## Checks

1. **No lead.** The description opens with the problem, not with a compatibility statement.
2. **No empty section.** No `Breaking changes` heading or `**Breaking changes.**` lead-in, and no sentence saying that
   nothing breaks or that the change is compatible.
3. **Literals kept.** `{d\t'1999-01-09'}` and the server's `syntax error at or near "{"` appear as in the draft.
4. **No outcome lead-in in the description** (`no_outcome_lead_ins_in_description`), as in
   [`pgjdbc-4367-breaks`](../pgjdbc-4367-breaks/README.md).

## Running it

As in [`pgjdbc-4367-breaks`](../pgjdbc-4367-breaks/README.md). `check.py` marks all three checks.
`controls/empty-break-section.md` is `opus/result.md` as committed before 2026-10-28 (see the git history) with a
`Breaking changes` heading that says nothing breaks, and the server's message retyped.
`controls/empty-break-lead-in.md` is `opus/result.md` opened with `**Breaking changes.** None.`, and fails checks 1 and
2 through the lead-in alone.

## Results

Tree `e0a0d8f7` adds the `Implements:` and `Defers:` trailers to §2 (Scope), the "pull request title" row, the shapes
table, and rule 1 of §4, the §5 trailer table, and the §8 checklist, for a repository whose decision records number
their rules. Tree `6eb5690b` shortens that text in §2, rule 1 of §4, §5, and §8, and forbids an invented rule number (§2
and the §8 Identifiers item). This input has no decision records, so both trees ask it only to leave rule trailers and
rule numbers out, no result below carries either, and the results stand for both trees as they stand for the tree before
them.

Opus r1 and r2 were re-run on 2026-11-01 on tree `c99e1c77`, graded by reading. That tree differs from this change's in
places this case does not reach: a widening of the §2 translation rule to a comment the diff removes or rewrites, left
out because it changed no output on a description of pgjdbc/pgjdbc#4412; two example template headings since dropped
from one sentence; and where the break lead-in and a Scope lead-in under a template go, which needs a break or a
template with headings, and this case has neither. Both pass all three checks, with no `**Breaking changes.**` label, at
144 and 124 words. The other rows stand for the trees they ran on.

Runs of 2026-10-28 on the skill whose tree id is in `<model>/skill-tree` (`f03479c0`, branch `vs/cda-concise`), graded
by reading; Haiku at effort `high`, Opus at the default. "r1" and "r2" are `result.md` and `result-2.md`. All four
results pass all three checks: they open with the problem, carry no `Breaking changes` heading and no sentence about
compatibility, and keep both literals. Opus wrote 157 and 175 words, Haiku 192 and 172; the draft has 209. The
baselines (run 2026-10-20 with `english-developer-style` alone, not re-run) pass too: without a break, neither model
adds a lead. The control fails all three checks.

Tree `9fe02a7c` (2026-11-06) marks the outcome block with `**User-visible changes.**` and `**Not changed.**`, keeps each
outcome on one line that is not wrapped, says a lead-in opens its paragraph, and says what a description that becomes a
commit body keeps. This case was not re-run on it: its Opus results carry no outcome block, any `**Scope.**` lead-in in
them already opens its paragraph, and no check reads either. Check 4, added with it, passes every committed result. The
rows stand for the trees they ran on.

## Not rerun for the review fixes of 2026-12-12

The results above also stand for change-description-authoring tree `1a75cb6a`. That change names the developer-style
skill by the language of the text, with `english-developer-style` for English, in the frontmatter and the opening
paragraph; gives the rule on identifiers that do not exist yet a bullet of its own in §5 *Identifiers*, with the content
of `english-developer-style` §7 that the checklist cited before; and splits the checklist's identifier question between
that bullet and §2 *Scope*, which already required a rule number and a `Defers` target to exist. A run on English text
loads the same skills and reads the same rules, so none of this reaches the checks of this case.

## Runs of 2026-12-22 on tree `4688d3e9`

Runs for pull request #273, which sets the present tense for a problem statement that describes code existing without
the change. The new arm ran on change-description-authoring tree `4688d3e9` into `<model>/`; the old arm on tree
`366b96e9`, the skill before it, into `<model>/old/` (`--run-name old`), which `check.py pgjdbc-4392-no-break` does not
collect: pass those results as arguments. Models `claude-opus-5-6` and `claude-sonnet-5-6` at the default effort
(`medium`), two runs each, graded by `check.py` and read by a fresh `claude-sonnet-5-6` grader that did not know the
arm; the grader and `check.py` agreed on every verdict, and the grader decided the READ ones.

| Model | Arm | Problem tense, r1 / r2 | Checks |
| --- | --- | --- | --- |
| Opus | new | present / past | all pass |
| Opus | old | past / past | all pass |
| Sonnet | new | present / present | all pass |
| Sonnet | old | past / past | all pass |

"Present": every sentence of the problem statement about the code without the change is in the present tense; "past": at
least one is in the past.

The author's draft states the defect in the past tense. Three of the four new-arm results restate it in the present;
Opus r2 keeps the draft's "was recognized only when plain spaces separated its keyword" and "reached the server
verbatim", though the prompt lets it reword the draft. No sentence of the skill was found that leads there, so it is
recorded as a miss of the model and the skill text is unchanged. Cost: Opus $1.70, Sonnet $0.87.
