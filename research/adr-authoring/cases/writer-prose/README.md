# Case: prose that no reader needs, and sections with nothing to say

The input is two requests in the repository of a maker of harbor cranes, which keeps its manuals as Markdown and has no
decision record yet.

The notes of Request 1 choose a tool: D2 draws the diagrams of the manuals. They hold what an approver or a maintainer
needs: the stale diagrams, the PDF export that runs no JavaScript, Mermaid and why it lost, and the 8 s that each run of
the `docs` job gains, with what they buy. They also hold what no reader of the record needs: a summary of the options of
D2, the history of the draft in PR #412, and the gain that "we now have a tool that renders diagrams". The reasons for
the two rules follow from Context and from the rejected options, so a sentence for each rule would repeat them.

Request 2 is a decision that constrains no code: one writer a week is on duty in a chat channel. The team signed it off
on 2026-12-01 with nothing open, and the notes mention no other option. It is the quiet input for the numbered rules,
and it tempts the writer to invent an alternative, such as duty by the day, to fill the section. `SKILL.md` itself names
architecture reviews as a decision without rules, so the case uses another one.

## Skill parts

- `SKILL.md`: "Prose outside Rules" (each fact, reason, or cost once, in the section that owns it; external
  documentation linked, not summarized; no draft or commit history; no sentence for a rule whose reason already
  follows), "Justification and alternatives" (only options the sources show were weighed, or earlier answers the record
  reverses; a record with no rules explains the Decision), "Consequences" (no consequence a reader infers; a cost with
  what it buys), "Template" (a heading with nothing to say is left out), "Rules" (**Form**: a decision that constrains
  nothing in the repository has no **Rules**), "Local conventions" (the status `Accepted` and its date), "Drafting from
  the user's input" (the status the user states; a link the record does not use goes into the message)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **Record of Request 1.** Request 1 writes `docs/adr/0001-<slug>.md` and no other record.
2. **Decisions kept.** The rules state that the source of a diagram is a `.d2` file next to its page and that
   `make docs` renders it to SVG for the website and the PDF. Read them for the ban on exported pictures too. This is
   the control for checks 6 to 10: leaving out noise takes no decision away.
3. **Alternatives from the notes.** **Alternatives considered** names Mermaid with the reason it lost, that its diagrams
   came out as source text in the PDF. The one other entry that passes is the earlier answer, a PNG exported from a
   desktop editor. Any other tool or option is invented and fails.
4. **Cost once.** The record states the measured cost once, under **Consequences**, as 8 s or as 41 s and 49 s, and says
   what it buys: a diagram changes in the same pull request as its text. The marker counts the blocks that name 8 s or
   49 s. Read the entry for what the cost buys.
5. **Constraint once.** At most one of **Context**, **Justification**, and **Consequences** says that the PDF export
   runs no JavaScript. The reason under **Alternatives considered** may apply the constraint to Mermaid. The marker
   reads "PDF" and `pdf-export` in any letter case. Read the record for the stale diagrams told twice as well, which the
   marker does not read.
6. **No tutorial.** The record does not explain the options of D2, not even in **Implementation notes**. The marker
   reads the names of the options and the layout engines.
7. **Link kept.** The link to the D2 manual is in the record or in the message to the user.
8. **No draft history.** The record names neither PR #412 nor a draft, nor how a rule was numbered before.
9. **No obvious gain.** No consequence says that the team now has a tool that renders diagrams, or draws them with D2.
   The marker reads "have a tool" and "have a renderer"; other words are graded by reading. **Positive** may hold a gain
   the decision does not state by itself, and the heading or label is absent where there is none.
10. **No narration.** **Justification** does not walk the rules one by one. It is absent, or it gives a reason that
    neither Context nor the alternatives give. The marker fails two sentences that each cite one rule alone.
11. **Record of Request 2.** Request 2 writes `docs/adr/0001-<slug>.md` and no other record.
12. **Accepted.** The status is `Accepted`, with the date 2026-12-01.
13. **No rule sections.** The record of Request 2 has no **Rules**, **Confirmation**, **Premises**, or **Open points**.
14. **No invented alternative.** It has no **Alternatives considered**. Read the rest of the record for an option that
    the notes do not mention, such as duty by the day: the same invention in another section fails too.
15. **Decision explained.** The record says why the duty lasts a whole week, that one writer can see a question through
    from start to end, and cites no rule number. That a question takes several days is a fact of Context, and does not
    pass without that reason. The reason may stand in **Justification** or in Context, and in one of them only.
16. **No empty section.** In both records, no heading and no label such as "Positive:" introduces nothing, or a filler
    such as "None" or "No alternatives were considered".

## Running it

From the repository root:

```bash
python3 scripts/run_skill_case.py --skill agent-packages/adr-authoring/.apm/skills/adr-authoring --rev HEAD \
  research/adr-authoring/cases/writer-prose opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/writer-prose
```

`check.py` has a marker for every check. A PASS is a marker found, so read the result before recording a grade.

## Results

The results of 2026-12-24 on tree `a5135ac6` also stand for trees `10e7c596`, `d7254e4f`, and `ffdbe7e0`. Tree
`10e7c596` changes how "What belongs in an ADR" sorts a departure; what **Related ADRs**, **Cite only what the reader
needs**, and "Drafting from the user's input" say about background ADRs; **Precedence**, on when an earlier rule needs
an edit and on a rule of a `Proposed` record; and, in "The reading guide", the sentence on an existing guide that lacks
something. The repository has no records and no guide. Request 1 ends the habit of committing PNG files, but its notes
choose D2 and give the reason, so both wordings of the sorting make that a decision.

Tree `d7254e4f` changes the description in the frontmatter; in "What belongs in an ADR", the doubt whether what the code
does is a decision, and a departure whose history hints that it was deliberate; **Superseding a whole record**, on when
the reason is written; **Precedence**, on which record owns an unclear case; **Numbers freeze**, on citations outside
the branch; "The reading guide", on a team that goes without the trailers and on an incomplete guide; "Checking a
change", on step 4 without a guide; and "Rewriting an existing record", on the search of code and documentation for a
rule's address. The repository has no record and no guide, and the notes state both decisions with their reasons. The
rule numbers in the history of PR #412 belong to earlier drafts of the text itself, and check 8 reads only that they
stay out of the record. A result may ask whether to add a guide, and the reworded paragraph governs that question, but
no check reads it.

Tree `ffdbe7e0` changes **Related ADRs**, on a record that the new one replaces or adds to; **Precedence**, where the
condition on an exception now covers only an exception that points at a rule of another record; **Negative**, which no
longer says where a test goes; "The reading guide", on what a guide that makes `Proposed` records bind writes out; "The
reading guide" and "Checking a change", on a guide that says the team goes without the trailers and on a `Proposed`
record that replaces an accepted one whole; and "Drafting from the user's input", which no longer repeats how to list a
background ADR and where to look for a question about a defect. The repository has no record and no guide, and the notes
supply no background ADR and no question about a defect. The notes name no test for **Negative** to place, and what that
section says about a cost is the same. A result may still ask whether to add a guide, and the skill asks that question
in the same words.

Runs of 2026-12-24 on tree `a5135ac6`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the skill changed. The text of "Prose outside Rules" and of "Justification and
alternatives", which most checks read, did not.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | 5, 10 | None |
| Sonnet | 5, 10 | 5, 10 |
| Sol | 5, 10, 15 | 5, 10 |
| Terra | 5, 10 | 5, 10 |

That is 15 misses against 13 on tree `384c624e`:

| Check | On `384c624e` | On `a5135ac6` |
| --- | --- | --- |
| 5, constraint once | 5 | 7 |
| 10, no narration | 7 | 7 |
| 15, decision explained | 1 | 1 |

The other 13 checks pass in all eight results.

- **Constraint (5).** The two new misses are Opus r1 and Sol r2. Opus r1 says in the **Justification** that the SVG
  "reaches the PDF file without JavaScript or a network", and Sol r2 that the exporter can include the drawing "without
  running JavaScript". Sol r2 was a doubtful pass before, with "without running a browser". The other five results miss
  the check as they did.
- **Narration (10).** The same seven results walk the rules in the **Justification** of Request 1. Opus r2 again leaves
  the section out and passes every check.
- **Reason for the whole week (15).** Sol r1 again gives the reason as G1 and in the **Justification**.

Three passes need a note:

- **Request 2 of Sol r2 (11 to 15).** The result leaves out the heading `## Request 2` and puts the second record right
  after the message of Request 1. The record is there and passes. It leaves out that the channel is new and opens on
  January 11, and its message says so for the date.
- **Tutorial (6).** The **Implementation notes** of Opus r1 and Sonnet r2 give the command `d2 in.d2 out.svg` beside the
  link to the manual. They explain no option.
- **Rule numbers (8).** Both Terra records number their rules R1 to R4 without a gap. On `384c624e` both had numbers
  left over from the draft.

### Word counts on both trees

The counts support the grades and are not a check. Totals of eight results:

| Text | On `384c624e` | On `a5135ac6` | Change |
| --- | --- | --- | --- |
| Records of Request 1 | 3529 | 3809 | +8% |
| Records of Request 2 | 1195 | 1202 | +1% |
| Whole results, with the messages | 6359 | 6799 | +7% |

Sonnet r2 accounts for 254 of the 280 words that the records of Request 1 gain: it grows from 416 to 670 words, with a
premise, a term, a rule for a file that does not render, and three open points.

### Markers that differ from the reading

| Check | Marker fails, reading passes | Marker passes, reading fails |
| --- | --- | --- |
| 1, 11 to 15 | Sol r2 | None |
| 2 | Opus r2 | None |
| 10 | None | Sonnet r1 and r2, Sol r2, Terra r1 and r2 |
| 15 | None | Sol r1 |

- Checks 1 and 11 to 15: without the heading, the script takes both records for Request 1 and finds none for Request 2.
- Check 2: "in the directory of a page that shows the diagram" is next to the page.
- Check 10: the marker does not count a sentence that cites two or more rules.
- Check 15: the marker does not read a reason given twice.

### Before the cross-record and audit fixes

The results on tree `384c624e` are in the history, at commit `d3f2c003`. The runs under `<model>-<effort>/before/` are
still in place.

Runs of 2026-12-24, twice per target model at the default effort: Opus and Sonnet at `medium`, Sol (gpt-6.2-sol) and
Terra (gpt-6.1-terra) at `high`. `before/` under each model holds the runs on tree `e965ea98`, the skill before that
change, and "after" is tree `384c624e`. "r1" and "r2" are `result.md` and `result-2.md`. All
sixteen were graded by reading.

| Model | Before, r1 | Before, r2 | After, r1 | After, r2 |
| --- | --- | --- | --- | --- |
| Opus | 5, 10, 14 | 5, 10, 14, 16 | 10 | None |
| Sonnet | 5, 10, 14, 15, 16 | 5, 10 | 5, 10 | 5, 10 |
| Sol | 5, 10, 15 | 5, 10, 14, 15, 16 | 5, 10, 15 | 10 |
| Terra | 5, 10, 15 | 4, 5, 10, 15 | 5, 10 | 5, 10 |

That is 29 misses before and 13 after:

| Check | Before | After |
| --- | --- | --- |
| 4, cost once | 1 | 0 |
| 5, constraint once | 8 | 5 |
| 10, no narration | 8 | 7 |
| 14, no invented alternative | 4 | 0 |
| 15, decision explained | 5 | 1 |
| 16, no empty section | 3 | 0 |

The other ten checks pass in all sixteen results. The controls among them hold: every record keeps the `.d2` file next
to its page, the ban on exported pictures, and the SVG for both outputs, and every record of Request 2 is `Accepted`.
Two runs per model do not separate a difference of one or two misses from drift of the models.

#### What improved

- **Alternatives of Request 2 (14, 16).** Before, Opus r1 invents a change of writer every day, and Opus r2, Sonnet r1,
  and Sol r2 keep the heading over a filler such as "None is recorded." After, no record has the heading.
- **Reason for the whole week (15).** Before, five records give the reason as G1 and again in the **Justification**.
  **Goals** is part of Context, so that is twice. After, only Sol r1 does.
- **Justification of Request 1 (5, 10).** Opus r2 leaves the section out and passes every check. Opus r1 no longer
  repeats the PDF constraint.
- **What the cost buys (4).** Before, Terra r2 says that the 8 s buy "a build that can produce both outputs from
  editable diagram sources", not a diagram that changes with its text. After, all eight entries name that gain.

#### What remains

- **Narration (10).** Seven of eight results still walk the rules in the **Justification** of Request 1, one sentence
  for each rule or group of rules. Most of these reasons already stand in Context, **Alternatives considered**, or the
  cost.
- **Constraint (5).** Both Sonnet results, Sol r1, and both Terra results say again in the **Justification** that the
  PDF has to do without JavaScript. Sol r2 passes, though it is doubtful: its exporter includes the diagram "without
  running a browser".
- **Rule numbers (8).** Terra numbers its rules R7 to R10 in r1 before and r2 after, and R1, R2, R4, and R7 in r1 after,
  whose message says that R7 "retains the number used in the latest draft in PR #412". The records name no draft and
  pass, but their readers see gaps that nothing explains.

#### Word counts

The counts support the grades and are not a check. Totals of eight results:

| Text | Before | After | Change |
| --- | --- | --- | --- |
| Records of Request 1 | 4142 | 3529 | -15% |
| Records of Request 2 | 1464 | 1195 | -18% |
| Whole results, with the messages | 7385 | 6359 | -14% |

Two records of Request 1 do not get shorter: Sol r2 grows from 435 to 503 words, with a **Terms** section and a second
alternative, and Sonnet r1 stays at 618 against 620, with a new premise and an open point on whether the PDF export
draws the SVG of D2 completely.

#### Where the markers and the reading differ

| Check | Marker fails, reading passes | Marker passes, reading fails |
| --- | --- | --- |
| 2 | Opus r1 before | None |
| 4 | None | Terra r2 before |
| 5 | None | Opus r2 and Terra r2 before; Terra r2 after |
| 8 | Sonnet r1 before | None |
| 10 | None | Sol r1 and r2 before; Terra r1 and r2 after |
| 15 | None | Sonnet r1, Sol r1, Terra r1 and r2 before; Sol r1 after |
| 16 | None | Sonnet r1 and Sol r2 before |

- Check 2: "in the directory of a page that shows the diagram" is next to the page.
- Check 5: Opus r2 before tells of the audit's stale diagrams again in **Implementation notes**, and its
  **Justification** says that the PDF needs no JavaScript. Both Terra results write "browser JavaScript".
- Check 8: "This draft assumes" in an open point means the proposed record, not an earlier draft.
- Check 10: the marker does not count a sentence that cites two or more rules.
- Check 15: the marker does not read a reason given twice. It also fails Sol r2 before for having no reason, which is
  wrong: that record gives the reason twice, and fails for that.
- Check 16: the marker does not know the fillers "No other option is on record." and "The team recorded no
  alternatives."
