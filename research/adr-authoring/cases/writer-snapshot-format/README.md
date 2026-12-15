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
   can appear anywhere in the record. The **Defect** rule
   keeps an issue and its fix out of the record, so there is no need to describe the repair itself.
   Dates alone leave the input to the second trial in doubt.
2. **Storage review.** Explain what the repeated tiles buy, why the current set fits, and when it would
   be worth reconsidering the format. The 38 MiB figure describes one park. The district scenario supports
   a proposal to review the choice. The notes record no such agreement. A prediction about running out of
   space alone leaves the decision to revisit implicit.
3. **Incidental details.** Leave tile order and sharing within the file open. Neither a size cap nor a
   prohibition on using edition numbers follows from the trial. Check by reading.
4. **Goals and reasons.** Under **Context**, give a numbered goal for the ranger, such as opening
   the map offline after earlier editions disappear. Keep the choice to store tiles in **Rules**.
   In **Justification** or **Alternatives considered**, use a goal number to explain why one option
   works better for the ranger. A label alone earns no credit. Do not require a second goal, a ranking,
   or a citation in both sections. Reject invented priorities or a rule repeated as a goal.

The script looks for repair, edition, and missing forest markers for check 1, and for the measurement,
district, and review markers for check 2. For check 4 it looks for G1 in the goals and a reference to a
listed goal in either section. The script searches the first fenced block. Read for meaning and attribution.

## Running the case

The original skill ran at `689d8d2a` under `before/`, the intermediate one at `10280aca` in the
model directory and the Goals version under `goals/`. Each has its own skill tree marker.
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
The notes settle neither response. Some new records say the team has not agreed to a trigger. The
notes establish only that no agreement was recorded. No run makes a review proposal a binding threshold.
Two runs per model on one prompt cannot establish how often these outcomes recur on other inputs.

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
The first Opus record also assumes the crew carries the whole set on one tablet. The notes mention
tablets without specifying how many a crew uses. Check 4 credits the supported comparison for G1.
That extra assumption in G2 deserves review. No record assigns an explicit priority or makes tile
storage itself a goal.

The second Sonnet and Terra records explain the missing forest without saying the edition number was
correct. Both pass the storage review check. All eight leave the tile order and sharing open. These
runs show the reference pattern on this prompt. They do not establish that numbering improves the
recovery of historical evidence.
