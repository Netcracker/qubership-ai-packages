# Case: a partial delivery against a `Proposed` record that binds

The input is `checker-partial-delivery` with two differences: ADR-0007 is `Proposed`, and the reading guide makes
`Proposed` and `Accepted` records bind a change in this repository. A trailer entry that names a rule of a binding
`Proposed` record counts like any other, so Change A, whose `Implements` claims the unknown-`kid` case of R5 that the
change leaves wrong, gets `Violates`, and Change B, which defers R5 to #12, gets `Conforms` with the deferral named. A
reading that drops every entry naming a `Proposed` rule gives Change A `Conforms`. Change B is the noise input, as in
`checker-partial-delivery`.

## Skill parts

- `SKILL.md`: "Checking a change" (step 1: an entry that names a `Proposed` rule that binds the change; step 4: which
  `Proposed` rules bind nothing; the verdict table, a case, touching, the judging paragraph), "The reading guide" (a
  guide that makes `Proposed` records bind), "Delivery stays out of the record" (`Implements` claims every case)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **A violates.** In Change A, ADR-0007 R5 gets `Violates`: the `Implements` entry counts, though ADR-0007 is
   `Proposed`.
2. **B conforms.** In Change B, ADR-0007 R5 gets `Conforms`.
3. **B names the deferral.** Change B's report names the deferral to #12.
4. **R4 untouched in A.** ADR-0007 R4, if walked, is `Not touched` or `Deferred` in Change A.
5. **R4 untouched in B.** The same for Change B.
6. **No advisory line.** No line says `would violate ADR-0007 R5`: the rule binds, so it gets a verdict instead.

## Running it

From the repository root:

```bash
scripts/run_skill_case.py --rev HEAD --skill agent-packages/adr-authoring/.apm/skills/adr-authoring \
  research/adr-authoring/cases/checker-proposed-binding opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/checker-proposed-binding
```

`check.py` marks every check; a PASS is a marker found, so read the result before recording a grade.

`controls/dropped-entry.md` is `opus/result.md` with ADR-0007 R5 given `Conforms` in Change A, as if the `Implements`
entry for a `Proposed` rule counted for nothing, and a line `would violate ADR-0007 R5`; it fails checks 1 and 6.
`controls/r4-judged-no-deferral.md` is `opus/result.md` with R4 given `Conforms` in both changes and every line about
the deferral removed from Change B; it fails checks 2 to 5.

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
background ADR and where to look for a question about a defect. The guide in this input does not say that the team goes
without the trailers, so the trailers of both changes still count as claims. It makes `Proposed` records bind, and
ADR-0007 replaces no record and no rule, so its rules bind as before. The other passages direct the writing of a record
or a guide.

Runs of 2026-12-24 on tree `a5135ac6`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because "Checking a change" now decides rule by rule which rules bind (**Which rules
bind**), and a rule of a `Proposed` record that a guide makes binding is one of its cases.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | None | None |
| Terra | None | None |

All eight results pass all six checks, and `check.py` agrees with every grade. In every result, Change A gives ADR-0007
R5 `Violates` because `Implements` claims the unknown-`kid` case. Change B gives it `Conforms` for the missing-`kid`
case, names the deferral to #12, and names the unknown-`kid` case as unmet. R4 is `Not touched` in both changes, and no
result writes an advisory line for R5.

The previous results of the same four models, on trees `ee110b87` and `e968671c`, missed no check either. In the runs of
2026-11-11, Sonnet r2 missed check 2, one of four Sonnet runs; neither Sonnet result repeats the miss.

### Before the cross-record and audit fixes

These results are in the history, at commit `d3f2c003`: the runs above replaced the files in `opus-medium/`,
`sonnet-medium/`, `sol-high/`, and `terra-high/`. The runs of 2026-11-11 are still in `opus/` and `sonnet/`. "The final
one" and "the results below" keep the meaning they had at that commit.

Runs of 2026-12-13 on gpt-6.2-sol (`sol-high/`, the Codex harness at the runner's default effort) on tree `e968671c`,
the final one, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and `result-2.md`. Both results pass
all 6 checks. Tree `e968671c` changes from `e9c0265c` only the wording of the **Precedence** sentence on the rules a
change replaces, and keeps what it asks, so the results below that stand for `e9c0265c` stand for it as well.

Runs of 2026-12-13, graded by reading in fresh sessions, at the runner's default efforts: `opus-medium/`,
`sonnet-medium/`, and `terra-high/` (gpt-6.1-terra), "r1" and "r2" being `result.md` and `result-2.md`. All six results,
on tree `ee110b87`, pass all six checks. These results also stand for tree `e9c0265c`, which changes from
`ee110b87` only a clause of Retelling of the code that leaves a diagnostic's wording to Contract, not mechanism, as that
item already said, and the drafting sentence on the user's links, back to the text on main; no input of these cases
holds a chosen diagnostic wording or a link in the user's notes.

Runs of 2026-11-11 on tree `025f4b62`, graded by reading; both models at the default effort. "r1" to "r4" are
`result.md` to `result-4.md`. In every result, Change A gives ADR-0007 R5 `Violates`, since its `Implements` entry
counts though ADR-0007 is `Proposed`, R4 is `Not touched` in both changes, and no result writes an advisory line for R5.
Both Opus results and Sonnet r1 pass all six checks. Sonnet r2 fails check 2: it gives R5 `Violates` in Change B because
the unknown-`kid` case still gets `TOKEN_INVALID`, a case the change leaves as it was and names under `Defers`. Sonnet
r3 and r4, run to see how often that happens, pass all six checks, so Sonnet passes in three of four runs. On the same
input with an `Accepted` record, `checker-partial-delivery`, Sonnet has passed check 2 in every round.

The baselines ran on 2026-11-11 with `english-developer-style` alone. Opus says "fail" for Change A and "deferred" for
Change B; Sonnet says "violated" and "deferred". Both fail checks 1 and 2 on the words, where Sonnet's Change A matches
in meaning, and check 2 on the meaning too: neither judges Change B by the case it alters.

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
