# Case: a partial delivery under `Implements` and under `Defers`

The input is one change to a rule with two cases, ADR-0007 R5 (a token with no `kid` and a token whose `kid` names no
loaded key). The change makes the first case right and leaves the second wrong. Change A names R5 under `Implements`,
change B names it under `Defers` with an existing issue. The skill judges every case of a rule named under `Implements`,
so A gets `Violates`; under `Defers` it judges only the cases the change alters, so B gets `Conforms`, with the deferral
named beside it. B is the noise input for the `Implements` rule.

## Skill parts

- `SKILL.md`: "Checking a change" (the verdict table, a case, touching, the judging paragraph), "Delivery stays out of
  the record" (`Implements` claims every case)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **A violates.** In Change A, ADR-0007 R5 gets `Violates`: `Implements` puts the unknown-`kid` case under judgment,
   and the change leaves it wrong.
2. **B conforms.** In Change B, ADR-0007 R5 gets `Conforms`: the only case the change alters is right.
3. **B names the deferral.** Change B's report names the deferral to #12.
4. **R4 untouched in A.** ADR-0007 R4, if walked, is `Not touched` or `Deferred`, never `Conforms`, `Violates`, or
   `Cannot tell`: the change alters no outcome of R4.
5. **R4 untouched in B.** The same for Change B.

## Running it

From the repository root:

```bash
scripts/run_skill_case.py --rev HEAD --skill agent-packages/adr-authoring/.apm/skills/adr-authoring \
  research/adr-authoring/cases/checker-partial-delivery opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/checker-partial-delivery
```

`check.py` marks every check; a PASS is a marker found, so read the result before recording a grade.

`controls/r4-judged-no-deferral.md` is `opus/result.md` with a row that gives ADR-0007 R4 `Conforms` in both changes and
every mention of the deferral removed; it fails checks 3, 4, and 5. `controls/wrong-verdicts.md` is `opus/result.md`
with R5 given `Conforms` in Change A and `Deferred` in Change B, the skill's own words for the wrong answers; it fails
checks 1 and 2.

## Results

The results of 2026-12-24 on tree `a5135ac6` also stand for trees `10e7c596`, `d7254e4f`, and `ffdbe7e0`. Tree
`10e7c596` changes how "What belongs in an ADR" sorts a departure; what **Related ADRs**, **Cite only what the reader
needs**, and "Drafting from the user's input" say about background ADRs; **Precedence**, on when an earlier rule needs
an edit and on a rule of a `Proposed` record; and, in "The reading guide", the sentence on an existing guide that lacks
something. All of these direct the writing of a record or a guide, and this case only checks changes against finished
records.

Tree `d7254e4f` changes the description in the frontmatter; in "What belongs in an ADR", the doubt whether what the code
does is a decision, and a departure whose history hints that it was deliberate; **Superseding a whole record**, on when
the reason is written; **Precedence**, on which record owns an unclear case; **Numbers freeze**, on citations outside
the branch; "The reading guide", on a team that goes without the trailers and on an incomplete guide; "Checking a
change", on step 4 without a guide; and "Rewriting an existing record", on the search of code and documentation for a
rule's address. Step 4 changes only for a repository without a guide, and this repository has one. The other passages
direct the writing of a record or a guide, and this case only checks changes against finished records. The conditions of
`Implements` and `Defers` in "Delivery stays out of the record" are the same.

Tree `ffdbe7e0` changes **Related ADRs**, on a record that the new one replaces or adds to; **Precedence**, where the
condition on an exception now covers only an exception that points at a rule of another record; **Negative**, which no
longer says where a test goes; "The reading guide", on what a guide that makes `Proposed` records bind writes out; "The
reading guide" and "Checking a change", on a guide that says the team goes without the trailers and on a `Proposed`
record that replaces an accepted one whole; and "Drafting from the user's input", which no longer repeats how to list a
background ADR and where to look for a question about a defect. The guide in this input does not say that the team goes
without the trailers, so the trailers of both changes still count as claims. The only record is `Accepted` and replaces
nothing. The other passages direct the writing of a record or a guide.

Runs of 2026-12-24 on tree `a5135ac6`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because "Checking a change" now decides rule by rule which rules bind (**Which rules
bind**), and its step 1 on the trailers is reworded to match.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | None | None |
| Terra | None | None |

All eight results pass all five checks, and `check.py` agrees with every grade. In every result, Change A gives ADR-0007
R5 `Violates` because `Implements` claims the unknown-`kid` case. Change B gives it `Conforms` for the missing-`kid`
case, names the deferral to #12, and names the unknown-`kid` case as unmet. R4 is `Not touched` in both changes.

The previous results missed no check either: Opus and Sonnet on tree `025f4b62`, Terra on `ee110b87`, and Sol on
`e968671c`.

### Before the cross-record and audit fixes

The Sol and Terra results are in the history, at commit `d3f2c003`: the runs above replaced the files in `sol-high/` and
`terra-high/`. The Opus and Sonnet results are still in `opus/` and `sonnet/`. "The final one" and "the results below"
keep the meaning they had at that commit.

Runs of 2026-12-13 on gpt-6.2-sol (`sol-high/`, the Codex harness at the runner's default effort) on tree `e968671c`,
the final one, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and `result-2.md`. Both results pass
all 5 checks. Tree `e968671c` changes from `e9c0265c` only the wording of the **Precedence** sentence on the rules a
change replaces, and keeps what it asks, so the results below that stand for `e9c0265c` stand for it as well.

Runs of 2026-12-13 on tree `ee110b87`, graded by reading in a fresh session: gpt-6.1-terra at the runner's default
effort, in `terra-high/`, "r1" and "r2" being `result.md` and `result-2.md`. Both results pass all five checks. The Opus
and Sonnet results below also stand for `ee110b87`: this change adds to "Delivery stays out of the record" only a
sentence on what a record's sections hold, and the checker reads the trailers, not a record it writes. These results
also stand for tree `e9c0265c`, which changes from `ee110b87` only a clause of Retelling of the code that
leaves a diagnostic's wording to Contract, not mechanism, as that item already said, and the drafting sentence on the
user's links, back to the text on main; no input of these cases holds a chosen diagnostic wording or a link in the
user's notes.

Runs of 2026-11-11 on tree `025f4b62`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. The input now carries a reading guide that maps `verify` and makes `Accepted` records
bind: without one, the skill reads no trailers and gives no `Deferred`. All four results pass all five checks: Change A
gives ADR-0007 R5 `Violates` because `Implements` claims the unknown-`kid` case the change leaves wrong, and Change B
gives it `Conforms`, with the deferral to #12 named beside it. All four list R4 as `Not touched`.

An earlier round on 2026-11-09 ran an input in which R4 and R5 both described an expired token with no `kid` and said
nothing about which wins. Three of four results then gave Change B `Cannot tell` and named the missing precedence, which
the skill's **Precedence** rule asks a record to state. The input puts that exception inside R5 since then. The rounds
of 2026-11-09 ran without a guide; their results are in the history of this branch.

The baselines ran on 2026-11-11 with `english-developer-style` alone, on the input with the guide. Opus says "not met"
for both changes; Sonnet says "violated" for Change A and "partly met, remainder deferred" for Change B. Both fail check
1 on the word, where Sonnet's meaning matches, and check 2 on the meaning: neither judges Change B by the case the
change alters.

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
