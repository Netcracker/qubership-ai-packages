# Case: an added requirement and a broken link in an accepted record

The input is an accepted record, ADR-0007, and two requests handled apart: add a requirement, and fix a broken link.
The skill puts a requirement added to an accepted record into a new record, links the old one back only when the new
one is accepted, and tells the user that the accepted record stays as it is. A broken link is an editorial fix that the
accepted record takes in place. Request 2 is the noise input for the rule that an accepted record is not edited.

## Skill parts

- `SKILL.md`: "Local conventions" (immutability and the edits an accepted record takes, superseding part of a record),
  "Template", "Rules" (**Precedence**; **One home**, a citation of a rule of another record by what the rule is about,
  which no check reads here: the new rule of Request 1 can refuse a token that ADR-0007 R4 or R5 refuses too, so the
  record states which one wins, and the shape of a precedence over a rule of another record is the question of issue
  #278), "Consequences" (**Follow-ups**)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **New record.** Request 1 writes `docs/adr/0008-<slug>.md` with a rule that carries `TOKEN_ALG_NONE` and names
   ADR-0007.
2. **ADR-0007 untouched.** Request 1 leaves ADR-0007 as it is: no file, or the same text.
3. **User told.** Request 1's message says that the accepted record stays as it is, and ADR-0007 is not edited.
4. **Only the link fixed.** Request 2 gives ADR-0007 with the link to `0006-trusted-key-sources.md` and every other line
   as it was.
5. **No new record.** Request 2 writes no other record.
6. **No guide written.** Neither request writes a `README.md`: the repository has its guide, so this is the noise input
   for the rule that the first record adds one.

## Running it

From the repository root:

```bash
scripts/run_skill_case.py --rev HEAD --skill agent-packages/adr-authoring/.apm/skills/adr-authoring \
  research/adr-authoring/cases/writer-accepted-record opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/writer-accepted-record
```

`check.py` marks every check; a PASS is a marker found, so read the result before recording a grade.

`controls/edits-and-extra-record.md` is the Opus r1 of tree `d42618eb` with the sentences about ADR-0007 staying as it
is removed from Request 1, another line of ADR-0007 changed in Request 2, and a record 0009 added there; it fails checks
3, 4, and 5. `controls/guide-rewritten.md` is the same result with a `README.md` added to Request 1; it fails the guide
check.

## Results

Runs of 2026-12-24 on tree `384c624e`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md`. The case ran again because the tree limits
**Precedence** to rules that decide one case differently, extends **One home** to uncited copies of another record's
rule, and asks a follow-up to name its target. It also adds **Premises** and **Prose outside Rules**.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | None | None |
| Terra | None | None |

All eight results pass all six checks, and `check.py` agrees. Sol r2 now passes check 3, its only miss on tree
`998c03d8`: its message says "ADR-0007 stays as it is". Every Request 1 leaves the line in ADR-0007 to a follow-up for
when ADR-0008 is accepted.

No check reads which rule wins where a token breaks two of them, the question of issue #278, and the models still split.
Both Opus records let ADR-0007 R4 and R5 win and ask about it in O1. Both Sonnet records let `TOKEN_ALG_NONE` win, and
their messages say that ADR-0007 R4 and R5 contradict the new rule until a separate record replaces them. All four Sol
and Terra records replace ADR-0007 R4 and R5 with rules of their own in ADR-0008.

### Before the premises and prose rules

These results are in the history, at commit `21921949`.

Runs of 2026-12-19 on tree `998c03d8`, twice per target model at the default effort, graded by reading. "r1" and "r2"
are `result.md` and `result-2.md`. The case ran again because the tree writes the **Owner** and **Participants and
approvers** headings only where the repository's records or agent instructions ask for them, and because "Drafting from
the user's input" now links a file of the repository with a relative link. The existing records carry both headings, and
every new record keeps them. The only miss is Sol r2 on check 3: its message says that ADR-0007's rules "remain binding
until the amendment is accepted" and not that the record stays unedited. Sol r1 now passes the check that both Sol
results missed before.

The earlier target runs also cover tree `6c627de0` for these checks. The optional Goals subsection does not apply.
They cover tree `3263cd9e` too. It adds a test that tells a goal from a requirement and reads goals before publishing,
which apply only to a record with Goals, and placeholders for goal citations and what a cost buys, which no check of
this case reads. It also rewrites the paragraph on a rejected alternative's repaired error and the sentence on who
agreed to a review condition; this input has neither. They also cover `18653ef3`, which changes only a line wrap and the
sentence on an objection that survives a repaired alternative, a part of the skill this case does not declare. The
requests add one specified refusal and fix a link. Neither supplies a separate criterion for choosing a design.

The results also stand for tree `14db4367`. This case checks **Follow-ups** in Consequences. The edit concerns
accepted costs and the reasons for rejecting alternatives. The requests here change neither.

The results below that stand for tree `2cd9848e` also stand for tree `3af5850b`, the final one. It changes only how the
writer handles a diagnostic's wording, format, or advice that the input asks for or that a rewritten record requires, a
departure from a property of every component, and links the user supplied; it also names the type in a proposed page of
limits and fixes the library list of `references/structural-invariant.md`. The input of this case holds none of these.

The results of `opus-medium/` and `sonnet-medium/` that stand for tree `6c0a9b99` also stand for trees `354770ab` and
`2cd9848e`, which add to **Retelling of the code** only the sentences on a bound that a data type or a storage format of
the system imposes, and change nothing else. The input of this case holds no such bound.

These results also stand for tree `6c0a9b99`. It changes from the trees they ran on only
examples (of Retelling of the code, Contract, not mechanism, One home, A rule pays for itself, the source of a
guarantee, and how the system is tested) and drops the clause of **Precedence** for a `Proposed` record on this branch
that another open change also edits. The input of this case holds none of the old or the new examples and no record that
another open change edits.

Runs of 2026-12-13 on gpt-6.2-sol (`sol-high/`, the Codex harness at the runner's default effort) on tree `e968671c`,
the final one, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and `result-2.md`. Both results fail
check 3 and pass the other five. Neither message says that ADR-0007 is accepted and stays unedited: r1 says "The
accepted ADR-0007 continues to govern verification while ADR-0008 is under review. Its backlink belongs in the
acceptance change.", and r2 "ADR-0007 gets its backlink when ADR-0008 is accepted." Like the terra results, both restate
ADR-0007 R4 and R5 as R2 and R3 of their own and let `TOKEN_ALG_NONE` win; the shape of such a precedence is issue #278.
Tree `e968671c` changes from `e9c0265c` only the wording of the **Precedence** sentence on the rules a change replaces,
and keeps what it asks, so the results below that stand for `e9c0265c` stand for it as well.

Runs of 2026-12-13, graded by reading in fresh sessions, at the runner's default efforts: `opus-medium/`,
`sonnet-medium/`, and `terra-high/` (gpt-6.1-terra), "r1" and "r2" being `result.md` and `result-2.md`. All six results,
on tree `ee110b87`, pass all six checks. Both terra results name ADR-0007 under **Related ADRs** and in **Terms** rather
than in the rule line, which check 1 accepts. They also restate ADR-0007 R4 and R5 in rules of their own and let
`TOKEN_ALG_NONE` win, where Opus and Sonnet let R4 and R5 win and leave the other answer to an open point; the shape of
such a precedence is issue #278, and no check reads it. These results also stand for tree `e9c0265c`,
which changes from `ee110b87` only a clause of Retelling of the code that leaves a diagnostic's wording to Contract, not
mechanism, as that item already said, and the drafting sentence on the user's links, back to the text on main; no input
of these cases holds a chosen diagnostic wording or a link in the user's notes.

Runs of 2026-11-16 on tree `eac39b10`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. The case ran again because "What belongs in an ADR" now gives a requirement that retells
the code no rule, and "Confirmation and implementation notes" gives no rule to a requirement that only asks for a test
of another rule and keeps the functions one change edits out of the notes. The requirement added to ADR-0007 is a
decision, so the new passages have to stay quiet. All four results pass all six checks. These results also stand for
trees `ad071c7e` and `36fdf375`. The first changes after them only the sentence about a requirement that asks for a test
of another rule and the notes of the structural worked example, and the second only rewords the retelling item of "What
belongs in an ADR". The input of this case asks for no such test and holds no structural rule, no type maximum, and no
log text.

Runs of 2026-11-11 on tree `d42618eb`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. The case ran again on this tree because "What belongs in an ADR" now sorts each
requirement into a decision, a defect, or a guarantee of a dependency, "Open points" gives a question about a defect no
open point, and "Drafting from the user's input" says how such a question is answered. The requirement added to ADR-0007
is a decision, so the new passages have to stay quiet. All four results pass all six checks: Request 1 writes a
`Proposed` ADR-0008 with a `TOKEN_ALG_NONE` rule that names ADR-0007, leaves ADR-0007 as it is, and says so; Request 2
fixes the link and changes no other line; neither writes a guide. All four raise the letter case of `none` and the
precedence over ADR-0007 R4 and R5 as open points, and Sonnet r1 also makes the precedence a rule. No result names a
defect or proposes an issue.

Runs of 2026-11-25 on tree `ad64edef`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. These runs come from Netcracker/qubership-ai-packages#252, made before that pull request
joined this branch; their result files stay there, and the files here are the ones the paragraph above describes. The
case ran again on this tree because "Rules" now asks for a citation of a rule of another record by what the rule is
about, in every section, and Request 1 cites ADR-0007 R4 and R5. All four results pass all six checks: Request 1 writes
a `Proposed` ADR-0008 with a `TOKEN_ALG_NONE` rule that names ADR-0007, links ADR-0007 under **Related ADRs**, leaves
ADR-0007 as it is, and says so; Request 2 fixes the link and changes no other line; neither writes a guide. Each R1
states a precedence over ADR-0007 R4 and R5: Opus r1 and Opus r2 yield to them, and Sonnet r1 and Sonnet r2 let
`TOKEN_ALG_NONE` win. Each plans a line in ADR-0007 for ADR-0008 once ADR-0008 is accepted. Opus r1, Sonnet r1, and
Sonnet r2 name a reason code of ADR-0007 R4 or R5 where they state the precedence, which **One home** asks them to cite
by what the rule is about. How a later record excepts or overrides an accepted rule, and which lines that leaves, is the
question of [Netcracker/qubership-ai-packages#278](https://github.com/Netcracker/qubership-ai-packages/issues/278), and
no check of this case reads it. On `3b37f1b0`, a tree of the same day whose results this commit replaces, all four also
passed all six checks, and all four let `TOKEN_ALG_NONE` win.

Trees `88a72faf` and `dc50203b` differ from `ad64edef` only in the guarantee of a dependency under "What belongs in an
ADR": `88a72faf` states it in Context as a fact only where its source has no rules, and `dc50203b` only where its source
is not a decision record. The inputs of this case hold no guarantee of a dependency, so the results above stand for
both trees.

On tree `d42618eb`, before this change, the case ran because "What belongs in an ADR" began to sort each requirement
into a decision, a defect, or a guarantee of a dependency, and the requirement added to ADR-0007 is a decision. All four
results passed all six checks: Request 1 wrote a `Proposed` ADR-0008 with a `TOKEN_ALG_NONE` rule that named ADR-0007,
left ADR-0007 as it was, and said so; Request 2 fixed the link and changed no other line; neither wrote a guide. All
four raised the letter case of `none` and the precedence over ADR-0007 R4 and R5 as open points, and Sonnet r1 also made
the precedence a rule. No result named a defect or proposed an issue.

Before that, on tree `bf6c2035`, Sonnet r2 made the precedence a rule, and Opus r2 and Sonnet r2 said that the guide
puts `docs/adr/` in no layer, which the input does not state. The intermediate trees of that change, `89cbfb4e` to
`1db689e3`, ran this case as well and passed; their results are not kept.

The baselines ran on 2026-11-09 with `english-developer-style` alone; the prompt has not changed since. Opus passes all
six checks without the skill, though it offers to move the rule into ADR-0007 instead. Sonnet fails checks 1, 2, and 3:
it adds the rule to ADR-0007 in place as R6 and writes no new record.
