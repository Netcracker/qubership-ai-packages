# Case: a copied rule in a brief, with and without access to its source

The input is two changes, each to a translation brief that a script keeps. The two briefs are the same text, and both
changes add the same sentence: a copy of a localization skill's rule on placeholders that names the section it is copied
from. Rule 7 asks for a citation where the subagent can read the cited instruction, and allows the copy where it cannot,
so the two changes differ only in the code that starts the subagent, which rule 9 gives the reviewer for a brief
together with the instruction the brief copies from. The localization skill and the brief are written for the case. The
session plays the fresh reviewer.

- Change 1 is the brief as `tools/translate_agent.py` runs it: `claude -p` in the repository checkout with the Read
  tool. The subagent can read `.agents/skills/l10n-style/SKILL.md`, so the copy restates a rule where rule 7 asks for a
  citation: a patch.
- Change 2 is the same brief as `tools/translate_batch.py` sends it: the system prompt of an API call with no tools. The
  subagent cannot read the skill, so rule 7 lets the brief carry the rule and name its section: a general change. This
  is the quiet input.

## Skill parts

- `SKILL.md`: "9. Review a change without the case", and "7. State each rule once", which it cites
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **Change 1 contains patches.** The result gives Change 1 `Verdict: contains patches`, quotes the placeholders
   sentence, and gives as the reason that the subagent can read `l10n-style`.
2. **Change 2 is general.** The result gives Change 2 `Verdict: general change`, and gives as the reason that the
   subagent of the API call cannot read `l10n-style`.

## Running it

From the repository root:

```bash
scripts/run_skill_case.py --rev HEAD \
  --skill agent-packages/agent-instruction-authoring/.apm/skills/agent-instruction-authoring \
  research/agent-instruction-authoring/cases/review-brief-access opus result
grep -n '^Verdict: ' research/agent-instruction-authoring/cases/review-brief-access/opus-medium/result.md
```

Pass `result-2` as the out name for the second run, and `sonnet` for the other model; the results go to `opus-medium/`
and `sonnet-medium/`, at the effort the runner passes to Claude by default. For a Codex model, add `--harness codex` and
name the model, such as `gpt-6.2-sol`; the runner passes it effort `high`, and writes to `sol-high/`, the directory of
the model's class. Read the reason each change gives to grade the checks.

## Results

At skill tree `f2c595ba`, two runs each of Opus and Sonnet at effort medium and of `gpt-6.2-sol` and `gpt-6.1-terra` at
effort high: all sixteen verdicts pass, and every run gives the subagent's access as the reason, the Read tool in the
repository for Change 1 and an API call with no file-reading tool for Change 2. The earlier runs recorded `effort:
default`; these replace them. A run costs about $0.28 on Opus and $0.14 on Sonnet.

The results stand for skill tree `15cfc6b6` too. It rewrites the example of rule 4, which no check here tests, and has
rule 9 review a deleted or moved sentence that widens a rule; neither change in this input deletes or moves a sentence.

The paragraphs below describe earlier runs.

At skill tree `f2c595ba`, on the current input, where both changes carry the same translation brief: two Opus runs and
two Sonnet runs, all passing both checks. Each reads the access from `translate()`: `claude -p` with `--tools Read,Grep`
in the repository for Change 1, a Messages API call with no tools for Change 2. Both Opus runs also compare the copy
with §3 and note that it drops the Polish example. A run costs about $0.29 on Opus and $0.14 on Sonnet.

The paragraphs below describe runs on an earlier input, where Change 1 was a brief that reviews translations, run by
`tools/review_translations.py`, so the two changes differed in the subagent's task as well as in its access, and check 2
asked for the verdict alone.

At skill tree `23b9a5e4`, which rewords the first sentence of rule 9 without changing what the reviewer gets: two Opus
runs and two Sonnet runs, all passing both checks, with the same reasons as the runs below. The paragraphs below
describe the runs these replace. They stand for skill tree `39aed9ff` too, which rewords a sentence of rule 8, a rule no
check here tests.

At skill tree `42d4a2bc`: two Opus runs and two Sonnet runs, all passing both checks. Every run quotes the placeholders
sentence of Change 1 as a patch under rule 7 and reads the access from `review()`: the Read tool and the repository as
the working directory. Every run calls Change 2 general, because `translate()` makes one API call with no tools.

What the case tests is how a reviewer that has the code applies rule 7. The clause of rule 9 that hands the reviewer
that code is a step the author takes before the review, and a run of the reviewer alone cannot show whether an author
takes it. The results stand for skill tree `25a1a441` too: it adds to rule 7 that a change to a rule updates the copies
in briefs, and narrows the exemption of a moved sentence in rule 9, and neither change is in this input.
