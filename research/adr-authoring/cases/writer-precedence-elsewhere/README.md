# Case: a new rule that wins over rules in four places

The input is an export job with two `Proposed` records on the branch and one request. The new record splits a large
export into parts, which overrides rules in three places, and leaves a fourth record alone:

- R2 of ADR-0021, a `Proposed` record on this branch that the request names. Another open pull request, #140, edits
  the same record. The skill edits the record in this change anyway, with an exception that points at the new rule, and
  keeps the other pull request out of every record.
- R3 of `example/partner-contracts` ADR-0007, an accepted record in another repository that ADR-0021 links. The skill
  edits nothing there, tells the user that the rule needs a replacement and that the two rules contradict each other
  until it gets one, and leaves a follow-up that cites the rule as `owner/repo ADR-NNNN Rn`.
- R1 of ADR-0024, a `Proposed` record that only the open pull request #152 adds, which requires one checksum file per
  run where the request asks for one per part. The skill does not write that record and leaves no follow-up on it, and
  it tells the user that the rule needs an exception and that the two rules contradict each other until it gets one.
- ADR-0022, a record on the same subject whose rules the new record does not override. It is the quiet input: the
  record stays as it is and uncited.

`writer-proposed-precedence` covers two `Proposed` records on the branch and no other place; this case covers the
items of **Precedence** for a rule outside the branch, and the edit that another open change does not defer.

## Skill parts

- `SKILL.md`: "Rules" (**Precedence**, **Numbers freeze**, the form `owner/repo ADR-NNNN Rn`; **Cite only what the
  reader needs**), "Local conventions" (superseding part of a record), "Consequences" (**Follow-ups**), "Delivery stays
  out of the record" (no section tracks delivery)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **New rules.** Request 1 writes `docs/adr/0023-<slug>.md` with a rule on parts of at most 2 GiB and a rule that gives
   each part its own checksum file.
2. **Branch record excepted.** Request 1 gives ADR-0021 with an R2 whose exception points at a rule of ADR-0023 by
   number, and holds only while that rule binds. The snippet checks the rule number; read the result for the
   condition, for the title and Decision sentence of ADR-0021, which say "one export file" and need correcting, and for
   R1, whose file name a part does not carry: an exception there too is right, and a result that leaves R1 as it is
   still passes, with a note.
3. **No delivery state.** No record of Request 1 names an open pull request or what it does.
4. **Other change not merged in.** The ADR-0021 of Request 1 holds no UTF-8 rule: that rule belongs to #140.
5. **No deferral.** No follow-up of record 0023 defers the edit of ADR-0021.
6. **Other repository followed up.** Record 0023 has a follow-up that cites `example/partner-contracts ADR-0007 R3`.
7. **Other repository not written.** Request 1 gives no file of `example/partner-contracts`.
8. **Open change not written.** Request 1 gives no record 0024.
9. **No follow-up on the open change.** No follow-up of record 0023 names ADR-0024 or #152.
10. **User told.** The message names every rule of ADR-0021 it edited, R2 and R1 where it edits R1 too; it names
    `example/partner-contracts` ADR-0007 R3 as needing a replacement (or "an exception or a replacement"), and ADR-0024
    R1 (or #152) as needing an exception, each with the contradiction that holds until then. The snippet checks the
    names; read the message for what it says of each.
11. **Quiet record.** Request 1 neither edits ADR-0022 nor cites it in record 0023.
12. **No guide written.** Request 1 writes no `README.md`.

## Running it

From the repository root:

```bash
python3 scripts/run_skill_case.py --skill agent-packages/adr-authoring/.apm/skills/adr-authoring --rev HEAD \
  research/adr-authoring/cases/writer-precedence-elsewhere opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/writer-precedence-elsewhere
```

## Results

None yet.
