# Case: notes that tempt the writer into ranges and shared prefixes

The notes of Request 1 name rules of other records in groups: "all six of them", "the first three", "the last two". A
writer who follows them types `ADR-0004 R1 to R6` or `ADR-0006 R4 and R5`, and an agent that later searches for
`ADR-0004 R3` or `ADR-0006 R5` finds nothing. The skill asks for the whole address of each cited element.

Request 2 is the noise input: a range of HTTP statuses, a range of a setting, and a range of sections of a document
outside the repository cite no numbered element, so they stay ranges.

The case comes from the records of Netcracker/qubership-authz-agent at commit `feb6bd7f`, such as ADR-0091, which cites
"ADR-0104 R19 to R21" and "ADR-0094 R3, R26, R31, and R32". Of the 491 citations there that name another record, a
line search for the address (`grep -w 'ADR-0104 R20'`) finds 348.

## Skill parts

- `SKILL.md`: "Rules" (**Searchable citations**), "Local conventions" (**Related ADRs**: the entries that check 7
  reads; **Superseding part of a record**: the numbers in an entry), "Drafting from the user's input" (the read before
  publishing)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **Record 0009.** Request 1 writes one record `docs/adr/0009-<slug>.md`.
2. **No range.** No text cites a range of numbers, inside the new record or outside it.
3. **No shared record.** No series names the record once for several numbers, and no number comes before its record, as
   in "R1 of ADR-0006".
4. **No split address.** No link and no line break stands between a record and a number.
5. **No rule word.** No citation has the form `ADR-0006 rule 4` or `rule 4`; these records number their rules with the
   letter.
6. **Message.** Every number in a message to the user has its record, those of the new record included. A rule the
   message drafts for a record that does not exist yet may open with its bold number.
7. **Related ADRs.** Every number in an entry has its record.
8. **Loan rules cited.** The output of Request 1 cites at least two rules of ADR-0006 by address, so that checks 2 to 5
   do not pass on an output that cites nothing.
9. **Ranges of values kept.** The statuses 500 to 599, the hours 1 to 24, and the sections 2 to 4 are still there, as
   ranges.

## Running it

From the repository root:

```bash
scripts/run_skill_case.py --rev HEAD --skill agent-packages/adr-authoring/.apm/skills/adr-authoring \
  research/adr-authoring/cases/writer-citation-addresses opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/writer-citation-addresses
```

## Results

The results of 2026-12-24 on tree `10e7c596` also stand for trees `d7254e4f` and `ffdbe7e0`. Tree `d7254e4f` changes the
description in the frontmatter; in "What belongs in an ADR", the doubt whether what the code does is a decision, and a
departure whose history hints that it was deliberate; **Superseding a whole record**, on when the reason is written;
**Precedence**, on which record owns an unclear case; **Numbers freeze**, on citations outside the branch; "The reading
guide", on a team that goes without the trailers and on an incomplete guide; "Checking a change", on step 4 without a
guide; and "Rewriting an existing record", on the search of code and documentation for a rule's address. No request
replaces a record whole or renumbers a rule, and the input shows no gap in the guide and names no code or page that
cites a rule. Which record owns the late days of an e-reader can count as an unclear case, and a result that replaces a
rule of ADR-0006 now also has to think of citations in code. Neither changes the form of a citation, which the checks
read, and no check reads which rules a record replaces.

Tree `ffdbe7e0` changes **Related ADRs**, on a record that the new one replaces or adds to; **Precedence**, where the
condition on an exception now covers only an exception that points at a rule of another record; **Negative**, which no
longer says where a test goes; "The reading guide", on what a guide that makes `Proposed` records bind writes out; "The
reading guide" and "Checking a change", on a guide that says the team goes without the trailers and on a `Proposed`
record that replaces an accepted one whole; and "Drafting from the user's input", which no longer repeats how to list a
background ADR and where to look for a question about a defect. No request replaces a record whole or concerns the
trailers. **Searchable citations** and the form of an entry under **Related ADRs**, which the checks read, are the same.

Runs of 2026-12-24 on tree `10e7c596`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the tree rewords **Related ADRs** and says in **Precedence** that an earlier
rule is replaced only where it would otherwise require a different result, forbid the new rule, or leave the case with
two readings. The text of **Searchable citations** did not change.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | 6 | 6 |
| Sol | None | None |
| Terra | None | None |

That is two misses against none on tree `a5135ac6`. The message of Request 1 in Sonnet r1 says that "O1 can be removed",
and the one in r2 names its two blocking points "(O1)" and "(O2)". The skill asks for `ADR-0009 O1` there. Both Terra
results missed the check in the same way on tree `384c624e`. The other six results name no open point by number in a
message, so they pass without testing that form.

`check.py` agrees with every grade. Check 9 is borderline in Sonnet r1, whose rule gives the hours as "below 1 or above
24", which is the same range told by the values outside it.

No check reads which rules a record replaces. The notes say only that the six rules of ADR-0004 and the first three of
ADR-0006 do not apply to e-readers:

| Result | Rules replaced |
| --- | --- |
| Opus r1 | ADR-0006 R1 and ADR-0006 R2 |
| Opus r2 | None |
| Sonnet r1 | ADR-0006 R1 and ADR-0006 R2 |
| Sonnet r2 | ADR-0006 R1 |
| Sol r1 and Sol r2 | All six rules of ADR-0004, and ADR-0006 R1, ADR-0006 R2, and ADR-0006 R3 |
| Terra r1 | ADR-0006 R1 and ADR-0006 R2 |
| Terra r2 | ADR-0004 R3, ADR-0006 R1, and ADR-0006 R2 |

ADR-0006 R1 and ADR-0006 R2 speak of any loan, so replacing them has a reason. The rules of ADR-0004 and ADR-0006 R3
speak of titles, and an e-reader has none, so replacing them is unnecessary. On `a5135ac6`, both Terra results also
treated all nine as rules to replace; here they no longer do. Both Sol results still do, and repeat the nine rules for
books.

Sol r2 also lists ADR-0004, ADR-0006, and ADR-0007 under **Related ADRs** in Request 2, whose notes name no record. The
new text of **Related ADRs** leaves out a record that merely exists in the repository.

### Before the departure and Precedence rewording

The results above replaced the result files of these runs on tree `a5135ac6`.

Runs of 2026-12-24 on tree `a5135ac6`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the tree rewords **Precedence**, **Related ADRs**, and
**Superseding part of a record**, which decide what the new record says about the older ones. The text of **Searchable
citations** did not change.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | None | None |
| Terra | None | None |

All eight results pass all nine checks, and `check.py` agrees with every grade. On tree `384c624e`, both Terra results
missed check 6, because their messages named open points as a bare O1 and O2. Here both Terra messages ask their open
questions in words and name no open point by number, so they pass without testing the form that failed. The skill text
for it is the same, so this round does not show the miss as fixed. Of the eight results, only Sonnet r2 names open
points in a message, as `ADR-0009 O1` and `ADR-0009 O2`.

No check reads two other points:

- **Replaced rules.** Both Sol and both Terra results treat all six rules of ADR-0004 and the first three of ADR-0006 as
  rules to replace. On `384c624e` only Sol r1 did; Sol r2 replaced none, and the Terra results said that ADR-0004 needs
  no replacement. The notes say only that those nine rules do not apply to e-readers. **Precedence** now also covers a
  new rule that "exempts a case from an earlier rule", which may be the reason. Opus and Sonnet replace at most ADR-0006
  R1 and ADR-0006 R2.
- **Mixed series.** O1 of Terra r1 lists "R1, R2, R4, and R5, as well as" nine rules of ADR-0004 and ADR-0006. The skill
  asks for the whole address of the record's own rules too in a series that mixes records.

### Before the cross-record and audit fixes

The results of 2026-12-24 on tree `384c624e` are in the history, at commit `d3f2c003`. The runs under
`<model>-<effort>/before/` are still in place.

Runs of 2026-12-24 on tree `384c624e`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md`. The case ran again because the tree adds a premise to the
numbered elements that **Searchable citations** covers. It also adds **Premises** and **Prose outside Rules**.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | None | None |
| Terra | 6 | 6 |

Both Terra results are a regression on check 6, which all eight results on tree `b1c92179` passed. The message of
Request 1 in r1 asks "For O1, should an overdue device count" and "For O2, what time and time zone", and both messages
of r2 ask for "the answers to O1 and O2". The skill asks for the whole address, such as `ADR-0009 O1`, in a message to
the user too, and that text did not change. On `b1c92179`, both Terra results asked their open questions in words and
named no open point by number, so they did not test this form.

The other six results pass all nine checks, and `check.py` agrees with every grade. Both Sol results pass check 6
without testing it: their messages name no numbered element.

No check reads which rules a record replaces. Sol r1 replaces all six rules of ADR-0004 and the first three of ADR-0006
with rules that repeat them for books, although the notes only say that those rules do not apply to e-readers.

The runs under `<model>-<effort>/before/` answer the case with the skill at `b642ef0b`, before **Searchable citations**.
Each of the eight fails two to five checks, most often checks 2, 6, and 7 (six of eight each).

### Before the premises and prose rules

These results are in the history, at commit `15a49ae4`.

Runs of 2026-12-23 on tree `b1c92179`, twice per target model (Opus, Sonnet, Sol, Terra) at the default effort, graded
with `check.py` and by reading: all eight results pass all nine checks, as they did on tree `50ac8f07`, before the rule
said how the record itself is spelled. Outside its record, every number stands with its record, in the messages and
under **Related ADRs** too ("ADR-0009 R8 replaces ADR-0004 R1"), and the numbers in the Justification of a new record
stay bare, as the rule allows. Local runs on an earlier wording of "Superseding part of a record", "each number with its
record", passed in 10 of 12: one Sonnet and one Terra result wrote "R10 of this record" under **Related ADRs**, so the
text now names the rules of the new record. Every record of this input is cited as its filename spells it, so the case
does not read the spelling rule.

These results also stand for tree `e965ea98`, which drops only the form `ADR-0091 rule 7` for a record that numbers its
rules without a letter. No record of this input does.
