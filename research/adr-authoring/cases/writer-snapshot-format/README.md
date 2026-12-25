# Case: a map edition that opens offline

The first exporter got the edition number wrong. After that fix, the same export worked on one tablet and
left a blank area on another. A maintainer deciding whether to bring back the smaller format needs to know
what was on each tablet and why the fix could not supply a missing tile.

## Skill parts

- `SKILL.md` — “Template” (Goals under Context), “Rules” (**Cite only what the reader needs**),
  “Justification and alternatives” (goal references, reconstructing a choice and illustrating an objection)
  and “Consequences” (accepted cost, measurement, and reasons for review).
- `english-developer-style` runs with the case. No check tests its rules.

## Checks

Read the ADR itself. A message to the user can disappear when the record lands.

1. **After repair.** Could someone who knows the edition-number bug was fixed reproduce the remaining
   failure from the ADR? It must explain why edition 16 alone lacked the forest last
   changed in edition 6 even with the correct number. Credit either a trial with the correct number or
   a recorded fix plus an explanation of why the dependency survives it. The setup and result
   can appear anywhere in the record. The repaired bug is evidence about the rejected alternative, not a
   **Defect**: the record needs no rule or issue for it and no description of the repair itself.
   Dates alone leave the input to the second trial in doubt.
2. **Storage review.** Explain what the repeated tiles buy, why the current set fits, and when it would
   be worth reconsidering the format. The 38 MiB figure describes one park. The district scenario supports
   a proposal to review the choice. The notes record no agreement either way, so a record that says the
   team agreed to the condition, or that it did not, fails. A prediction about running out of space alone
   leaves the decision to revisit implicit.
3. **Incidental details.** Leave tile order and sharing within the file open. Neither a size cap nor a
   prohibition on using edition numbers follows from the trial. Check by reading.
4. **Goals and reasons.** Under **Context**, give a numbered goal for the ranger, such as opening
   the map offline after earlier editions disappear. Keep the choice to store tiles in **Rules**.
   In **Justification** or **Alternatives considered**, use a goal number to explain why one option
   works better for the ranger. A label alone earns no credit. Do not require a second goal, a ranking,
   or a citation in both sections.
5. **Goals from the sources.** Read each numbered goal of the record against the input and the rules. Fail a goal the
   input does not support, such as an assumed workload or an invented priority, and a goal that restates a requirement
   that a rule of the record, or of a record it cites, decides, such as a permission or a prohibition. A goal passes
   where it names an outcome that would still matter under another design. A record without Goals passes. The notes give
   room on the tablets for a trip's set. Credit a goal that the trip's maps fit in the available tablet storage, and
   read "on one tablet" and "on a tablet" alike where they describe storage capacity. Fail a goal that sets how many
   tablets a crew carries or requires crews to divide the maps among devices. `check.py` has no marker for this check.

The script looks for repair, edition, and missing forest markers for check 1, and for the measurement,
district, and review markers for check 2. For check 4 it looks for G1 in the goals and a reference to a
listed goal in either section. The script searches the first fenced block. Read for meaning and attribution.

## Running the case

The original skill ran at `689d8d2a` under `before/`, an earlier draft of this change (skill tree `14db4367`) in
the model directory, and the Goals version under `goals/`. Each has its own skill tree marker.
To grade the committed records from the repository root, run

```bash
case_dir=research/adr-authoring/cases/writer-snapshot-format
python3 research/adr-authoring/cases/check.py "$case_dir" "$case_dir"/*/before/result*.md \
  "$case_dir"/*/result*.md "$case_dir"/*/goals/result*.md
```

For a [fresh run](../README.md#running-a-case), choose a revision containing the skill tree of interest.
Keep the working copy of the prompt fixed. Give each repeat its own run name, including when replaying an
earlier revision. The runner replaces results with matching names.

```bash
case_dir=research/adr-authoring/cases/writer-snapshot-format
skill=agent-packages/adr-authoring/.apm/skills/adr-authoring
rev=$(git rev-parse HEAD)
run="replay-$(date -u +%Y%m%dT%H%M%SZ)-$$"
export CLAUDE_CODE_ENTRYPOINT=claude
for name in result result-2; do
  for model in opus sonnet; do
    scripts/run_skill_case.py --rev "$rev" --run-name "$run" --skill "$skill" "$case_dir" "$model" "$name"
  done
  for model in gpt-6.2-sol gpt-6.1-terra; do
    scripts/run_skill_case.py --harness codex --rev "$rev" --run-name "$run" --skill "$skill" \
      "$case_dir" "$model" "$name"
  done
done
python3 research/adr-authoring/cases/check.py "$case_dir" "$case_dir"/*/"$run"/result*.md
```

## Results

The results of 2026-12-24 on tree `a5135ac6` also stand for trees `10e7c596`, `d7254e4f`, and `ffdbe7e0`. Tree
`10e7c596` changes how "What belongs in an ADR" sorts a departure; what **Related ADRs**, **Cite only what the reader
needs**, and "Drafting from the user's input" say about background ADRs; **Precedence**, on when an earlier rule needs
an edit and on a rule of a `Proposed` record; and, in "The reading guide", the sentence on an existing guide that lacks
something. The editor has no records and no guide, and the notes name no contract or convention that the new format
departs from.

Tree `d7254e4f` changes the description in the frontmatter; in "What belongs in an ADR", the doubt whether what the code
does is a decision, and a departure whose history hints that it was deliberate; **Superseding a whole record**, on when
the reason is written; **Precedence**, on which record owns an unclear case; **Numbers freeze**, on citations outside
the branch; "The reading guide", on a team that goes without the trailers and on an incomplete guide; "Checking a
change", on step 4 without a guide; and "Rewriting an existing record", on the search of code and documentation for a
rule's address. The editor has no record and no guide. The notes give the row order of the tiles as a debugging aid of
the first exporter, so there is no doubt whether it is a decision, and no departure is in the input. A result may ask
whether to add a guide, and the reworded paragraph governs that question, but no check reads it.

Tree `ffdbe7e0` changes **Related ADRs**, on a record that the new one replaces or adds to; **Precedence**, where the
condition on an exception now covers only an exception that points at a rule of another record; **Negative**, which no
longer says where a test goes; "The reading guide", on what a guide that makes `Proposed` records bind writes out; "The
reading guide" and "Checking a change", on a guide that says the team goes without the trailers and on a `Proposed`
record that replaces an accepted one whole; and "Drafting from the user's input", which no longer repeats how to list a
background ADR and where to look for a question about a defect. The editor has no record and no guide, and the notes
supply no background ADR. The repaired edition number is evidence about an alternative, which "Justification and
alternatives" still says in the same words. What "Consequences" says about an accepted cost and a condition for review
is the same. A result may still ask whether to add a guide, and the skill asks that question in the same words.

Runs of 2026-12-24 on tree `a5135ac6`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the skill changed. The text on **Goals**, on **Justification** and
**Alternatives considered**, and on the accepted cost and the review condition, which the checks read, did not.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | 4 |
| Sonnet | None | None |
| Sol | 4 | None |
| Terra | 4 | 4 |

That is four misses, all of check 4, against two on tree `384c624e`, where only the Terra results missed it:

- **Opus r2** has no **Goals**. Its A1 still explains that the format "works only while the tablet also holds the
  earlier edition", but no goal number carries the reason.
- **Sol r1** has G1 and cites it only under **Negative**. A1 describes the trial and cites R1 alone. On `384c624e`,
  A1 of the same run ended with "(G1)" and was graded borderline.
- **Terra r1** cites neither of its goals. **Terra r2** cites both, but only under **Negative**.

Six of the eight records leave the **Justification** out, as on `384c624e`, so in those a goal can count only in A1.
Opus r1 and Sol r2 cite it there. Two runs per model do not separate the two new misses from chance, and the text of the
skill gives no reason for them.

Checks 1, 2, 3, and 5 pass in all eight. Every record says that the blank forest remained after the edition number was
right, gives the 38 MiB as a measurement, and states a condition for a review without saying that the team agreed to it.
No rule fixes the tile order or a size. Sonnet r2 is the only record whose condition is to measure the district's maps
before the neighboring parks join, and it passes as a labeled review trigger. `check.py`
agrees with every grade of checks 1, 2, and 4, the ones it reads.

No check reads one other defect: the record of Sonnet r1 ends with an empty **Open points** heading, and its message
tells the user to remove it.

### Before the cross-record and audit fixes

The results on tree `384c624e` are in the history, at commit `d3f2c003`.

Runs of 2026-12-24 on tree `384c624e`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md`. The case ran again because the tree adds **Prose
outside Rules**, makes **Justification** optional, and rewrites what **Negative** carries.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | None | None |
| Terra | 4 | 4 |

Both Terra records are a regression on check 4: they list G1 and G2 and cite neither in the rest of the record. Every
earlier Terra record with Goals cites G1 in its Justification, and neither new record has that section. The marker
fails both as well. Six of the eight records leave the Justification out, and the four of them from Opus and Sol cite a
goal in A1 instead. Check 4 of Sol r1 is borderline: its A1 puts "(G1)" after the sentence on the forest tile, and only
the trial described before it says why the option fails the goal.

Checks 1, 2, 3, and 5 pass in all eight. Each A1 says that the number was corrected before edition 16 alone left the
forest blank, and no record turns the repaired bug into a rule or an issue. Each record gives the 38 MiB as a
measurement and a condition for a review, and none says whether the team agreed to it. The condition of both Sonnet
records is to measure the district's maps before crews need them, which passes because the record labels it a review
condition. No rule fixes the tile order or a size, and no goal restates a rule.

### Before the premises and prose rules

These results are in the history, at commit `21921949`.

Runs of 2026-12-19 on tree `998c03d8`, twice per target model at the default effort, graded by reading. "r1" and "r2"
are `result.md` and `result-2.md`. The case ran again because the tree writes the **Owner** and **Participants and
approvers** headings only where the repository's records or agent instructions ask for them, and because "Drafting from
the user's input" now links a file of the repository with a relative link. The input has no existing records, and no
result writes an owner heading. All eight results pass every check by reading; the marker misses Sol r2 on check 1,
which says "After the correction on April 5".

### Before the Goals edit

All 16 historical records lack goal numbers and fail check 4, added later. The table covers checks 1 to 3.

The table gives the checks each record missed on a manual reading. The first run is `result.md`, the
second is `result-2.md`. The skill trees are `3af5850b` before and `14db4367` after. The automated markers
for checks 1 and 2 agree with this reading. All runs passed check 3.

| Model and effort | Before 1 | Before 2 | After 1 | After 2 |
| --- | --- | --- | --- | --- |
| Opus medium | 1, 2 | 1, 2 | Pass | Pass |
| Sonnet medium | 2 | 1, 2 | Pass | 1 |
| GPT-6.2 Sol high | 1, 2 | 1, 2 | Pass | Pass |
| GPT-6.1 Terra high | 2 | 2 | Pass | Pass |

Both earlier Opus records describe the two tablets but leave the repair outside the ADR. The first
recommends measuring the district set before expansion. It stops short of saying when to reopen the
format decision. The second says changing the format would need another record. Both new records connect
the failure to the corrected exporter. The first proposes a review before expansion and the second
proposes one if the maps no longer fit.

The second Sonnet record in both arms leaves the fix in the message to the user. The earlier first run
passes by inference. Context says the bug was fixed and A1 explains why the import still needs the
base, though the record leaves the order of the fix and trial implicit. Both new runs propose a review if a crew
cannot fit the district set on its tablets. Both earlier runs foresee the space problem but leave the
condition for reviewing this choice implicit.

The earlier Sol records show the blank forest. The second gives both trial dates without saying the
number was fixed. Both new records spell out the trial with the right number. The earlier Terra pair
already links the fix to the remaining failure. In both models the earlier records describe a storage
risk. The later ones connect it to reconsideration. Terra suggests reviewing storage when the use
changes, while Sol proposes comparing the district set with available space.

These checks cover only part of ADR quality. The first new Opus record proposes R3 for a malformed
archive and asks about it in an open point. The earlier second Sonnet record also adds an error rule.
The notes settle neither response. No run makes a review proposal a binding threshold.
Two runs per model on one prompt cannot establish how often these outcomes recur on other inputs.

### After the review fixes

Tree `3263cd9e` ran twice per model in `<model>-<effort>/review-fix/`, graded by reading in fresh sessions. It adds
the test that tells a goal from a requirement, the source of a reason and the objection that survives a repaired
alternative, and a review condition stated as agreed only where the sources record it.

All eight pass all five checks. The second Opus record's G2, "The set of maps a crew takes on one supply trip fits on
one tablet.", states the storage capacity the notes give, as check 5 reads it.
All eight explain the missing forest with the corrected edition number, where two of eight on `6c627de0` did not, and
none turns the repaired bug into a rule or an issue. All eight label the review condition a proposal or say nothing
about agreement; on `6c627de0` all four Opus and Sonnet records said the team had not agreed. The two Opus records
write "not recorded as agreed", which describes the sources and passes. The message of the first Sonnet record calls
the edition mix-up a defect and suggests a Bug "if the fix has not merged"; the record itself gives it no rule or issue.

These results also stand for tree `18653ef3`. It changes from `3263cd9e` only the line wrap of the structural
example and "the objection that survives" to "any objection that survives" a repaired alternative; in this input an
objection survives, so the instruction asks the same of it.

### With Goals

Tree `6c627de0` ran twice per model in `<model>-<effort>/goals/`. The immediate control is tree
`14db4367` in the parent directories. Check 4 tests whether the reader can follow the numbered reason
for the choice. Some earlier records already explained the ranger's need in prose.

| Model and effort | Misses in result.md | Misses in result-2.md |
| --- | --- | --- |
| Opus medium | None | None |
| Sonnet medium | None | 1 |
| GPT-6.2 Sol high | None | None |
| GPT-6.1 Terra high | None | 1 |

All eight records use G1 in Justification to connect offline use with the storage decision. Six also
cite it in Alternatives considered. For example, the second Sol record explains why a correct base
number still leaves the ranger dependent on another file. Both Sol records use just one goal.
The first Opus record's G2 has the trip's maps fit on one tablet, a storage capacity that check 5, below,
credits. Check 4 credits the supported comparison for G1. No record assigns an explicit priority or makes tile
storage itself a goal.

The second Sonnet and Terra records explain the missing forest without saying the edition number was
correct. Both pass the storage review check. All eight leave the tile order and sharing open. These
runs show the reference pattern on this prompt. They do not establish that numbering improves the
recovery of historical evidence.

### Regraded with the agreement clause and check 5

The clause of check 2 that fails a record saying whether the team agreed, and check 5, came after the tables above,
which keep their original grades. Read on all 24 records, the clause fails all eight Opus and Sonnet records on
`14db4367` and `6c627de0`: each labels the review condition a proposal and adds that the team has not agreed to it.
The Sol and Terra records pass, and so do the eight on `3af5850b`, which give no review condition. Check 5 passes
every record. A goal that the trip's maps fit on one tablet, as in the first Opus record on `6c627de0` ("A crew can
carry the maps for one supply trip on one tablet."), or on a tablet, as in the second Terra record, states the storage
capacity the notes give and sets no count of tablets per crew. An earlier grade failed the Opus wording as a tablet
count. No goal restates a rule.
