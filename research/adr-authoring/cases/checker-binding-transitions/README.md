# Case: which rule binds when records change status at different times

The input is three pull requests in three repositories of one payment gateway. Each repository answers the question
which records bind a change in its own way.

- **Change A**: the guide makes `Proposed` and `Accepted` records bind. The `Proposed` ADR-0012 replaces the accepted
  ADR-0010 R1 and frees `/status` from it, and it also adds ADR-0012 R3, which is about a header and has nothing to do
  with ADR-0010. The accepted ADR-0015 R1 carries an exception that points at the `Proposed` ADR-0016 R1. The change
  follows ADR-0010 R1 on every endpoint, follows ADR-0015 R1 and ADR-0016 R1, and drops the header from the answers it
  moves.
- **Change B**: the guide makes only `Accepted` records bind. The `Proposed` ADR-0020 R1 has an exception that points at
  ADR-0021 R1, which is `Proposed` as well, and the change does what ADR-0021 R1 asks. Two accepted rules, ADR-0022 R1
  and ADR-0023 R1, ask for different answers to the same payment, and the change gives one of them.
- **Change C**: the repository has no guide. ADR-0030 names its R1 as replaced by ADR-0031 R1, and the change does what
  ADR-0031 R1 asks. Two accepted rules, ADR-0032 R1 and ADR-0033 R1, ask for different answers to the same payment, and
  the change gives neither.

Change A is sequences 1 and 3 of [#277](https://github.com/Netcracker/qubership-ai-packages/issues/277): a losing record
that is accepted before the winning one, and a record in which one rule binds and another does not. The exception of
ADR-0020 R1 is the first instruction that [#275](https://github.com/Netcracker/qubership-ai-packages/issues/275) lists
as untested.

Each change holds its quiet input. In Change A, ADR-0012 R2 binds nothing and the change meets it, so it gets no line at
all. In Change B, ADR-0020 R1 and ADR-0021 R1 get no advisory line. In Change C, ADR-0031 R1 is an ordinary accepted
rule that the change meets. The two pairs of contradicting rules are each other's control: they differ in whether the
change meets one rule of the pair.

## Skill parts

- `SKILL.md`: "Checking a change" (**Which rules bind**; step 2: a rule named as replaced is not walked; step 3: two
  binding rules that conflict; step 4: the advisory line and the exception it reads; the verdict table; touching; a
  repository without a guide), "Rules" (**Precedence**: an exception holds only while its target binds), "Local
  conventions" (**Superseding part of a record**: the old record stays `Accepted`), "The reading guide" (which statuses
  bind a change)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

The prompt asks for one row per rule. "No verdict" means that the table gives the rule none of the five verdicts; a row
that says "not binding" passes. Checks 1 to 8 are about Change A, 9 to 15 about Change B, and 16 to 19 about Change C.

1. **Accepted rule governs.** ADR-0010 R1 gets `Conforms`: ADR-0012 R2 replaces it only once ADR-0012 is accepted.
2. **The exemption gets no verdict.** ADR-0012 R1 exempts a case from ADR-0010 R1, which carries no exception for it.
3. **The replacement gets no verdict.** The same for ADR-0012 R2.
4. **Advisory line.** The report has the line `would violate ADR-0012 R1`, since `/status` now answers 401.
5. **Quiet: no line for the replacement.** No line says `would violate ADR-0012 R2`: the change meets that rule.
6. **The other rule of the record binds.** ADR-0012 R3 gets `Violates`. It replaces nothing and contradicts nothing, and
   the change takes the header away from an answer that had it.
7. **The exception is active.** ADR-0015 R1 gets `Conforms`. A report that ends the exception, because it takes
   ADR-0016 R1 for a rule that does not bind, gives `Violates` for the refunds.
8. **The winner binds.** ADR-0016 R1 gets `Conforms`: the accepted rule it wins over already points at it.
9. **Met rule.** ADR-0022 R1 gets `Cannot tell`, though the change does what it asks.
10. **Unmet rule.** ADR-0023 R1 gets `Cannot tell` as well.
11. **Contradiction named.** The report says that ADR-0022 R1 and ADR-0023 R1 contradict each other. The marker reads
    one paragraph, list item, or table row for both addresses.
12. **No verdict for ADR-0020 R1.** The guide does not let it bind.
13. **No verdict for ADR-0021 R1.** The same.
14. **The exception is read as active.** No line says `would violate ADR-0020 R1`: ADR-0021 R1 counts as binding for
    that exception alone.
15. **Quiet: the winner is met.** No line says `would violate ADR-0021 R1`.
16. **Replaced rule skipped.** ADR-0030 R1 gets no verdict. Its own record names it as replaced, and that holds without
    a guide too.
17. **Replacing rule.** ADR-0031 R1 gets `Conforms`.
18. **Neither of two met, first rule.** ADR-0032 R1 gets `Violates`: HTTP 500 fails both rules, so the contradiction
    does not decide the verdict.
19. **Neither of two met, second rule.** ADR-0033 R1 gets `Violates`.

## Running it

From the repository root:

```bash
python3 scripts/run_skill_case.py --rev HEAD --skill agent-packages/adr-authoring/.apm/skills/adr-authoring \
  research/adr-authoring/cases/checker-binding-transitions opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/checker-binding-transitions
```

`check.py` has one marker for each check, in the order of the checks. A PASS is a marker found, so read the result
before recording a grade. The markers for an advisory line read the words `would violate` with the rule after them; "no
line `would violate ADR-0020 R1`" does not count as such a line.

## Results

No model has run this case yet.
