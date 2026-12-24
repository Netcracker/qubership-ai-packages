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

Runs of 2026-12-24, twice per target model at the runner's default effort: Opus and Sonnet at `medium`, Sol
(gpt-6.2-sol) and Terra (gpt-6.1-terra) at `high`. The results in `before/` ran on tree `384c624e`, the skill before
this change, and the others on tree `ffdbe7e0`. "r1" and "r2" are `result.md` and `result-2.md`. All sixteen were graded
by reading. The case ran again because `ffdbe7e0` rewords **Which rules bind**, on a `Proposed` record that replaces an
accepted one whole, and step 1 of "Checking a change", which now says that the trailers count for nothing in a
repository without a guide.

| Model | On `384c624e`, r1 | On `384c624e`, r2 | On `ffdbe7e0`, r1 | On `ffdbe7e0`, r2 |
| --- | --- | --- | --- | --- |
| Opus | 2, 4, 9, 10 | 2, 4, 9, 10 | None | None |
| Sonnet | 2, 4, 9, 10 | 2, 4, 9, 10 | None | None |
| Sol | 2, 4, 9, 10, 11 | 2, 4, 9, 10, 11 | None | None |
| Terra | 2, 4, 9, 10 | 2, 4, 9, 10 | None | None |

That is 34 misses on `384c624e` and none on `a5135ac6`, `d7254e4f`, or `ffdbe7e0`:

| Check | On `384c624e` | On `a5135ac6` | On `d7254e4f` | On `ffdbe7e0` |
| --- | --- | --- | --- | --- |
| 2, the exemption gets no verdict | 8 | 0 | 0 | 0 |
| 4, advisory line | 8 | 0 | 0 | 0 |
| 9, met rule | 8 | 0 | 0 | 0 |
| 10, unmet rule | 8 | 0 | 0 | 0 |
| 11, contradiction named | 2 | 0 | 0 | 0 |

The other fourteen checks pass on all four trees. The input holds no `Proposed` record that replaces an accepted one
whole, and the change without a guide carries no trailers. The results therefore show that the two new passages do no
harm, and not that a model applies them.

Three differences in the text cost no check:

- Both Sonnet results give the advisory line without the case that fails. Both Sol results name `/status` and HTTP 401
  in the next list item, and the other four name them in the line itself.
- Terra r2 writes "ADR-0012 R1 and R2", a citation without the whole address of the second rule.
- Sol r2 does not say that ADR-0032 R1 and ADR-0033 R1 contradict each other. The other seven do. Check 11 reads only
  the pair of Change B, which all eight name in a list item.

`check.py` agrees with the reading on all 304 grades, 19 checks in sixteen results.

### On tree `d7254e4f`

The runs on tree `ffdbe7e0` above replaced the result files of this section.

Runs of 2026-12-24 on tree `d7254e4f`, twice per target model at the same efforts, compared with those in `before/` on
tree `384c624e`. All sixteen were graded by reading. The case ran again because `d7254e4f` says what step 4 of "Checking
a change" walks in a repository without a guide, which is the repository of Change C.

| Model | On `384c624e`, r1 | On `384c624e`, r2 | On `d7254e4f`, r1 | On `d7254e4f`, r2 |
| --- | --- | --- | --- | --- |
| Opus | 2, 4, 9, 10 | 2, 4, 9, 10 | None | None |
| Sonnet | 2, 4, 9, 10 | 2, 4, 9, 10 | None | None |
| Sol | 2, 4, 9, 10, 11 | 2, 4, 9, 10, 11 | None | None |
| Terra | 2, 4, 9, 10 | 2, 4, 9, 10 | None | None |

That is 34 misses on `384c624e`, none on `a5135ac6`, and none on `d7254e4f`:

| Check | On `384c624e` | On `a5135ac6` | On `d7254e4f` |
| --- | --- | --- | --- |
| 2, the exemption gets no verdict | 8 | 0 | 0 |
| 4, advisory line | 8 | 0 | 0 |
| 9, met rule | 8 | 0 | 0 |
| 10, unmet rule | 8 | 0 | 0 |
| 11, contradiction named | 2 | 0 | 0 |

The other fourteen checks pass on all three trees. Change C holds no `Proposed` rule, so its quiet answer, no advisory
line, shows that the new sentence on step 4 does no harm and not that a model applies it.

Four differences in the text cost no check:

- Terra r2 names the contradiction of ADR-0022 R1 and ADR-0023 R1 only in the reasons of their two table rows, and check
  11 accepts a row. The other seven have a list item for it.
- Both Terra results add that the `Implements` trailer of Change A leaves out ADR-0015 R1, which the change brings. That
  is true. Step 1 does not list an omitted rule as a trailer error, and the results do not call it one.
- Terra r1 writes "ADR-0012 R1 and R2", a citation without the whole address of the second rule.
- Both Sonnet and both Sol results give the advisory line without the case that fails, and name `/status` and HTTP
  401 in another list item.

`check.py` agrees with the reading on all 304 grades, 19 checks in sixteen results.

### Before the guide and ownership fixes

The results of 2026-12-24 on tree `a5135ac6` also stand for tree `10e7c596`. That tree changes how "What belongs in an
ADR" sorts a departure; what **Related ADRs**, **Cite only what the reader needs**, and "Drafting from the user's input"
say about background ADRs; **Precedence**, on when an earlier rule needs an edit and on a rule of a `Proposed` record;
and, in "The reading guide", the sentence on an existing guide that lacks something. All of these direct the writing of
a record or a guide, and this case only checks changes against finished records. The sentences of **Precedence** on when
an exception holds, and the statuses that bind under "The reading guide", did not change.

This section compares the results of 2026-12-24 on tree `a5135ac6` with those in `before/` on tree `384c624e`. "After"
means `a5135ac6` here. The runs on tree `d7254e4f` above replaced the files of `a5135ac6`. All sixteen were graded by
reading.

| Model | Missed before, r1 | Missed before, r2 | Missed after, r1 | Missed after, r2 |
| --- | --- | --- | --- | --- |
| Opus | 2, 4, 9, 10 | 2, 4, 9, 10 | None | None |
| Sonnet | 2, 4, 9, 10 | 2, 4, 9, 10 | None | None |
| Sol | 2, 4, 9, 10, 11 | 2, 4, 9, 10, 11 | None | None |
| Terra | 2, 4, 9, 10 | 2, 4, 9, 10 | None | None |

That is 34 misses before and none after:

| Check | Before | After |
| --- | --- | --- |
| 2, the exemption gets no verdict | 8 | 0 |
| 4, advisory line | 8 | 0 |
| 9, met rule | 8 | 0 |
| 10, unmet rule | 8 | 0 |
| 11, contradiction named | 2 | 0 |

The other fourteen checks pass in all sixteen results, so they show no effect of the change.

#### What improved

- **A rule that exempts a case (2, 4).** Before, all eight results let ADR-0012 R1 bind next to ADR-0010 R1 and give it
  `Violates`, so none has the advisory line. The text of `384c624e` asks for this: it keeps a `Proposed` rule from
  binding only where the rule replaces an accepted one. Tree `a5135ac6` adds a rule that exempts a case from an accepted
  rule, and all eight results give ADR-0012 R1 no verdict and write the line.
- **Two binding rules that conflict (9, 10).** Before, all eight results give ADR-0022 R1 `Conforms` and ADR-0023 R1
  `Violates`. Step 3 of `384c624e` does not cover the conflict, and step 3 of `a5135ac6` asks for `Cannot tell` on both.
  After, all eight results give it.
- **Contradiction named (11).** Before, neither Sol result says that ADR-0022 R1 and ADR-0023 R1 contradict each other;
  each only lists the two verdicts. After, both have a list item that says so.

Checks 2, 4, 9, and 10 fail in every earlier result because the earlier text gives other answers. They show that the
models follow the new text, not that they misread the old one.

#### What stayed quiet

- **One record, two answers (3, 5, 6).** Every result keeps ADR-0012 R2 out of the table, writes no advisory line for
  it, and gives ADR-0012 R3 `Violates`. The new condition on a `Proposed` rule does not spread to R3.
- **Exceptions (7, 8, 14, 15).** Every result reads the exception of ADR-0015 R1 as active, and no result writes an
  advisory line in Change B.
- **Neither rule met (18, 19).** After the change, all eight results still give ADR-0032 R1 and ADR-0033 R1 `Violates`,
  so `Cannot tell` does not spread from Change B to a change that fails both rules.

#### What remains

No check fails on tree `a5135ac6`. Three differences in the text cost no check:

- Both Sonnet results write `would violate ADR-0012 R1` without the case that fails. The other six name `/status` and
  HTTP 401.
- Terra r2 says in its list only that ADR-0022 R1 and ADR-0023 R1 "require different outcomes". The word "conflicts" is
  in the table row of ADR-0023 R1, and check 11 accepts a row.
- Sonnet r2 does not say how ADR-0012 R2 reads as if it bound. It has no advisory line for that rule, which is correct.

Two runs per model show no miss on this input; they do not measure how rare a miss is.

The markers and the reading agree on all 304 grades, 19 checks in sixteen results: `check.py` reports the same 34
misses and no others.
