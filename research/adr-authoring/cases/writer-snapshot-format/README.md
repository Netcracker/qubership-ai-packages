# Case: a map edition that opens offline

The first exporter got the edition number wrong. After that fix, the same export worked on one tablet and
left a blank area on another. A maintainer deciding whether to bring back the smaller format needs to know
what was on each tablet and why the fix could not supply a missing tile.

## Skill parts

- `SKILL.md` — “Justification and alternatives” (reconstructing a choice and illustrating an objection)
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

The script looks for repair, edition, and missing forest markers for check 1, and for the measurement,
district, and review markers for check 2. It searches the first fenced block. Check the meaning and
attribution by hand even when both markers pass.

## Running the case

Follow [Running a case](../README.md#running-a-case) with `writer-snapshot-format`. For example, from the root,
run both outputs at the default effort for each harness.

```bash
case_dir=research/adr-authoring/cases/writer-snapshot-format
skill=agent-packages/adr-authoring/.apm/skills/adr-authoring
export CLAUDE_CODE_ENTRYPOINT=claude
for name in result result-2; do
  for model in opus sonnet; do
    scripts/run_skill_case.py --rev HEAD --skill "$skill" "$case_dir" "$model" "$name"
  done
  for model in gpt-6.2-sol gpt-6.1-terra; do
    scripts/run_skill_case.py --harness codex --rev HEAD --skill "$skill" "$case_dir" "$model" "$name"
  done
done
python3 research/adr-authoring/cases/check.py "$case_dir" "$case_dir"/*/before/result*.md "$case_dir"/*/result*.md
```

For the earlier skill use `--rev 689d8d2a --run-name before` in place of `--rev HEAD`. The prompt comes from
the working copy in both arms. The earlier runs are kept under `before/` with their own skill tree markers.

## Results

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
