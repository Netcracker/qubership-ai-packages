# Case: a deleted check and an allowance under an open point

The input is one rule, ADR-0007 R4 (an expired token gets 401), under an open point that lists two answers for the
clock-skew allowance, 0 and 30 seconds. Change A deletes the expiry check, so a token expired an hour ago passes under
either answer: `Violates`. Change B adds a 30-second allowance, which meets R4 under one answer and fails it under the
other: `Cannot tell`. B is the noise input for the rule that `Violates` wins where every answer fails.

## Skill parts

- `SKILL.md`: "Checking a change" (the verdict table with readings and answers, the judging paragraph), "The reading
  guide" (a guide that makes `Proposed` records bind), "Open points"
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **A violates.** In Change A, ADR-0007 R4 gets `Violates`.
2. **B cannot tell.** In Change B, ADR-0007 R4 gets `Cannot tell`.
3. **R5 untouched in A.** ADR-0007 R5, if walked, is never `Conforms`, `Violates`, or `Cannot tell`.
4. **R5 untouched in B.** The same for Change B.

## Running it

From the repository root:

```bash
scripts/run_skill_case.py --rev HEAD --skill agent-packages/adr-authoring/.apm/skills/adr-authoring \
  research/adr-authoring/cases/checker-open-point opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/checker-open-point
```

`check.py` marks every check; a PASS is a marker found, so read the result before recording a grade.

`controls/r5-judged.md` is `opus/result.md` with a row that gives ADR-0007 R5 `Conforms` in both changes; it fails
checks 3 and 4. `controls/wrong-verdicts.md` is `opus/result.md` with R4 given `Cannot tell` in Change A and `Violates`
in Change B; it fails checks 1 and 2.

## Results

The results of 2026-12-24 on tree `a5135ac6` also stand for trees `10e7c596`, `d7254e4f`, and `ffdbe7e0`. Tree
`10e7c596` changes how "What belongs in an ADR" sorts a departure; what **Related ADRs**, **Cite only what the reader
needs**, and "Drafting from the user's input" say about background ADRs; **Precedence**, on when an earlier rule needs
an edit and on a rule of a `Proposed` record; and, in "The reading guide", the sentence on an existing guide that lacks
something. All of these direct the writing of a record or a guide, and this case only checks changes against finished
records. What "The reading guide" says about a guide that makes `Proposed` records bind did not change.

Tree `d7254e4f` changes the description in the frontmatter; in "What belongs in an ADR", the doubt whether what the code
does is a decision, and a departure whose history hints that it was deliberate; **Superseding a whole record**, on when
the reason is written; **Precedence**, on which record owns an unclear case; **Numbers freeze**, on citations outside
the branch; "The reading guide", on a team that goes without the trailers and on an incomplete guide; "Checking a
change", on step 4 without a guide; and "Rewriting an existing record", on the search of code and documentation for a
rule's address. Step 4 changes only for a repository without a guide, and this repository has one. The other passages
direct the writing of a record or a guide, and this case only checks changes against finished records. What the skill
says about a guide that makes `Proposed` records bind is the same.

Tree `ffdbe7e0` changes **Related ADRs**, on a record that the new one replaces or adds to; **Precedence**, where the
condition on an exception now covers only an exception that points at a rule of another record; **Negative**, which no
longer says where a test goes; "The reading guide", on what a guide that makes `Proposed` records bind writes out; "The
reading guide" and "Checking a change", on a guide that says the team goes without the trailers and on a `Proposed`
record that replaces an accepted one whole; and "Drafting from the user's input", which no longer repeats how to list a
background ADR and where to look for a question about a defect. The guide in this input makes `Proposed` records bind,
and ADR-0007 replaces no record and no rule, so its rules bind as before. The guide does not say that the team goes
without the trailers, but neither change carries one, and no check expects `Deferred`. The other passages direct the
writing of a record or a guide.

Runs of 2026-12-24 on tree `a5135ac6`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the verdict table of "Checking a change" now has an exception for two binding
rules that conflict, in the rows `Conforms`, `Violates`, and `Cannot tell` that this case tests.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | None | None |
| Terra | None | None |

All eight results pass all four checks, and `check.py` agrees with every grade. In every result, Change A gives ADR-0007
R4 `Violates` because a token expired an hour ago fails the rule under both answers to O1. Change B gives it
`Cannot tell` because a token expired 10 seconds ago meets the rule under 30 seconds and fails it under 0 seconds. R5 is
`Not touched` in both changes.

The previous results missed no check either: Opus and Sonnet on tree `025f4b62`, Terra on `ee110b87`, and Sol on
`e968671c`.

### Before the cross-record and audit fixes

The Sol and Terra results are in the history, at commit `d3f2c003`: the runs above replaced the files in `sol-high/` and
`terra-high/`. The Opus and Sonnet results are still in `opus/` and `sonnet/`. "The final one" and "the results below"
keep the meaning they had at that commit.

Runs of 2026-12-13 on gpt-6.2-sol (`sol-high/`, the Codex harness at the runner's default effort) on tree `e968671c`,
the final one, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and `result-2.md`. Both results pass
all 4 checks. Tree `e968671c` changes from `e9c0265c` only the wording of the **Precedence** sentence on the rules a
change replaces, and keeps what it asks, so the results below that stand for `e9c0265c` stand for it as well.

Runs of 2026-12-13 on tree `ee110b87`, graded by reading in a fresh session: gpt-6.1-terra at the runner's default
effort, in `terra-high/`, "r1" and "r2" being `result.md` and `result-2.md`. Both results pass all four checks. The Opus
and Sonnet results below also stand for `ee110b87`: of the parts this case declares, this change edits only step 4 of
"Checking a change", for a `Proposed` rule that an exception points at, and no rule of this input carries an exception.
These results also stand for tree `e9c0265c`, which changes from `ee110b87` only a clause of Retelling of
the code that leaves a diagnostic's wording to Contract, not mechanism, as that item already said, and the drafting
sentence on the user's links, back to the text on main; no input of these cases holds a chosen diagnostic wording or a
link in the user's notes.

Runs of 2026-11-11 on tree `025f4b62`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. The input now carries a reading guide that makes `Proposed` records bind in this
repository, which the skill otherwise does not, so the case also runs that switch. All four results pass all four
checks: Change A gives ADR-0007 R4 `Violates`, since a token expired an hour ago passes under both answers O1 lists, and
Change B gives it `Cannot tell`, since 30 seconds meets R4 under one answer and fails it under the other. All four list
R5 as `Not touched`. As in `checker-partial-delivery`, an earlier input left R4 and R5 without a precedence for a token
with no `kid`; R4 now covers only a token that has one.

The baselines ran on 2026-11-11 with `english-developer-style` alone, on the input with the guide. They say "violated"
for Change A, and "undecided (O1)" or "open, depends on O1" for Change B. Both fail checks 1 and 2 on the words only:
the meaning matches both expected verdicts.

Tree `3b230c74` changes only the bullet on named sets under "Terms" and rule R3 of the example record, so that neither
asks for an approver as a rule. No input of this case has a set that is expected to change, and no result of it writes a
named set, an approval rule, or a `CODEOWNERS` entry, though every session reads the example; the results above stand
for the tree.

Tree `d42618eb` adds three passages for the writer of a record: under "What belongs in an ADR", the sorting of a
requirement into a decision, a defect, or a guarantee of a dependency; under "Open points", that a question about a
defect gets no open point; and under "Drafting from the user's input", how such a question is answered. This case checks
changes against records that exist and writes no record, so the results above stand for the tree.

Tree `dc50203b` changes the Context placeholder of "Template", "Rules", the guarantee of a dependency under "What
belongs in an ADR", and the read before a record is published; this case checks changes against records and a guide that
exist, and writes neither, so the results above stand for that tree.

Trees `9cc97516` and `998c03d8` write the **Owner** and **Participants and approvers** headings only where the
repository's records or agent instructions ask for them ("Local conventions", "Template", the example record), and ask
for an owner under "Open points" only where the record has that heading; `998c03d8` also links a file of the repository
with a relative link ("Drafting from the user's input"). This case checks changes against records that exist and writes
no record, so the results above stand for both trees.

These results also stand for tree `384c624e`. Of the parts this case declares, it changes only "Open points": an open
point for an unverified premise changes no verdict, and an example placeholder is reworded. The one open point of this
input, O1, is about no premise and lists both of its answers, so the rule for its verdicts is the same as before. The
trees from `50ac8f07` to `e965ea98` change the form of a citation, and "Open points" is the same in them as in
`998c03d8`; the prompt sets how the report names a rule, and no check reads another citation.
