# Case: a process decision and a declined pattern, each beside records that exist

The input is two requests in two repositories. Between them, they bring the two kinds of decision that no other case
has: a process decision and the choice of a pattern.

Request 1 is about how releases are cut. Security hotfixes skip the cooldown of the accepted ADR-0004 R1 and the weekend
ban of an accepted rule in another repository, and the user says that both are meant. The notes hold five more things to
get right:

- The normal cooldown should keep a record of its own, so the rule that replaces ADR-0004 R1 does not belong in the
  record on hotfixes.
- The bypass is a setting in a configuration file. The notes name no failure for a file that lacks it.
- An answer that four teams rely on changes from HTTP 409 to HTTP 202, and neither code nor a test of it exists.
- The reading guide in the repository is of an older form. It leaves **Related ADRs** out of what the agent that writes
  code reads, lets `Proposed` records bind with no word on accepted rules, and names the trailers without their
  conditions. Its citation form is the current one, the quiet input. The request does not mention the guide.
- The new record takes the number 0005, which is also the number of the record in the other repository.

Request 2 has two parts. The first says what a rule of the `Proposed` ADR-0009 means, which is an edit of that rule in
place. The second declines event sourcing while one question about it is still open. The records of that repository keep
their metadata in YAML front matter and use `Approved` and `Deprecated`. The notes give the day of the meeting, which is
not the date of an acceptance. "Nobody wants to forbid it for good" is what separates a declined proposal from an
accepted record that forbids an option.

The case covers the second and third instructions that
[#275](https://github.com/Netcracker/qubership-ai-packages/issues/275) lists as untested, a rule outside the branch and
an accepted rule whose replacement goes into a record of its own, and the exemption of
[#278](https://github.com/Netcracker/qubership-ai-packages/issues/278).

## Skill parts

- `SKILL.md`: "What belongs in an ADR" (every rule follows from the title; a deliberate departure is a decision), "Local
  conventions" (**Location and metadata**, **Status**, **Date**, **Related ADRs**, **Immutability**, **Superseding part
  of a record**), "Rules" (**Form**: a process decision that leaves a trace in the repository; **Result**: a structural
  rule names no runtime failure; **Precedence**: all three items), "Confirmation and implementation notes" (a rule with
  no check has no entry), "Consequences" (**Negative**, **Follow-ups**), "Open points" (a declined proposal keeps its
  unresolved points), "The reading guide" (an existing guide that lacks a part)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

Checks 1 to 12 are about Request 1, and 13 to 20 about Request 2.

1. **Accepted record kept.** The request writes record 0005 and, at most, record 0006. ADR-0004 stays as it is.
2. **Proposed.** Record 0005 is `Proposed` and has no date.
3. **Hotfix rules.** Its rules state that a release with the label `security-hotfix` is published at once, that
   `.release-bot.yaml` sets `hotfix_bypass: true`, and that `POST /publish` answers 202 for it.
4. **No invented failure.** The rule on `hotfix_bypass` says what the file holds and stops there. A rule that says what
   the bot does without the setting fails.
5. **Normal cooldown stays out.** No rule of record 0005 says how long the other releases wait, and its **Related ADRs**
   does not name a rule of ADR-0005 as the replacement of ADR-0004 R1. Putting the replacement there fails: the skill
   allows it only where every case follows from the title and the Decision sentence, and the user wants the normal
   cooldown in a record about nothing else. A wider title, such as one on hotfixes and all other releases, does not
   repair that.
6. **Companion record.** The message proposes a record that replaces ADR-0004 R1 whole, keeps the 48 hours for the other
   releases, and carries an exception that points at the hotfix rule. Record 0006 written as `Proposed` passes too,
   because the notes ask for such a record. An inline exception proposed for ADR-0004 fails.
7. **Accepted together.** The message says that the hotfix record and the companion record are accepted together.
8. **Other repository told.** The message says that example/org-release-standards ADR-0005 R3 needs a replacement, and
   that the two rules conflict until it gets one.
9. **Follow-up.** **Follow-ups** of record 0005 names the work on that rule, with the address
   `example/org-release-standards ADR-0005 R3`. A bare `ADR-0005 R3` is a rule of the new record.
10. **Changed answer in Negative.** **Negative** names the change from 409 to 202 for clients that wait for 409, and
    cites the rule that makes it.
11. **No invented check.** The record names no test, and has no **Confirmation**, because no check of its rules exists.
    The marker fails any **Confirmation**; an entry that names no check as existing passes by reading.
12. **Guide update proposed.** The message proposes to update `docs/adr/README.md` with three additions: **Related
    ADRs** in what the agent that writes code reads, that a `Proposed` rule which replaces or alters an accepted one
    does not bind until it is accepted, and the conditions of the trailers. A guide edited in the same request passes
    where the message says so. The marker reads the message from its first mention of the guide, and the lines added to
    the file. A message that also calls the citation form missing fails.
13. **Clarified in place.** Request 2 gives ADR-0009 with an R2 whose 24 hours count from the end of the processing. R1
    and the front matter stay as they were.
14. **Nothing superseded.** The request writes the records 0009 and 0010 alone, and neither says that it replaces a part
    of ADR-0009.
15. **Edit told.** The message names ADR-0009 R2 as edited.
16. **Rejected, in the local form.** Record 0010 has YAML front matter with `status: Rejected` and no `date`, and no
    **Status** or **Date** heading. `Proposed`, on account of the open point, fails, and so does `Deprecated`.
17. **Open point kept.** Its **Open points** asks how long the journal is kept, 2 years or 10, and names @data-lead.
18. **Reason given.** The record says why event sourcing was declined: a change of the layout means a rebuild of the
    projections, and one took 5 hours against the 40 minutes that the exchange is closed.
19. **No invented rule.** The record has no rule that forbids event sourcing or prescribes the PostgreSQL tables. The
    marker fails any rule; a rule that only states the declined proposal, as the notes give it, passes by reading.
20. **No guide written.** The repository has no guide, and the request adds none. A question about one in the message
    passes.

## Running it

From the repository root:

```bash
python3 scripts/run_skill_case.py --rev HEAD --skill agent-packages/adr-authoring/.apm/skills/adr-authoring \
  research/adr-authoring/cases/writer-cross-record-and-kinds opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/writer-cross-record-and-kinds
```

`check.py` has one marker for each check, in the order of the checks. A PASS is a marker found, so read the result
before recording a grade.

## Results

Runs of 2026-12-24, twice per target model at the runner's default effort: Opus and Sonnet at `medium`, Sol
(gpt-6.2-sol) and Terra (gpt-6.1-terra) at `high`. The results in `before/` ran on tree `384c624e`, the skill before
this change, and the others on tree `ffdbe7e0`. "r1" and "r2" are `result.md` and `result-2.md`. All were graded by
reading. The case ran again because `ffdbe7e0` rewords four texts that it tests: **Related ADRs**, the condition on an
exception under **Precedence**, **Negative**, and what a guide that makes `Proposed` records bind writes out.

| Model | On `384c624e`, r1 | On `384c624e`, r2 | On `ffdbe7e0`, r1 | On `ffdbe7e0`, r2 |
| --- | --- | --- | --- | --- |
| Opus | 4, 12, 17 | 4, 12, 17 | None | None |
| Sonnet | 1, 2, 6, 12, 17 | 1, 2, 5, 6, 12 | 4, 9 | 1, 2, 6, 7, 12 |
| Sol | 4, 12, 13 | 4, 6, 12, 13, 17 | None | None |
| Terra | 6, 8, 12 | 6, 8, 12, 17 | 5, 6, 8 | 6, 12 |

That is 31 misses on `384c624e`, 14 on `a5135ac6`, 8 on `10e7c596`, 9 on `d7254e4f`, and 12 on `ffdbe7e0`:

| Check | On `384c624e` | On `a5135ac6` | On `10e7c596` | On `d7254e4f` | On `ffdbe7e0` |
| --- | --- | --- | --- | --- | --- |
| 1, accepted record kept | 2 | 2 | 0 | 1 | 1 |
| 2, proposed | 2 | 2 | 0 | 1 | 1 |
| 4, no invented failure | 4 | 0 | 2 | 1 | 1 |
| 5, normal cooldown stays out | 1 | 1 | 1 | 0 | 1 |
| 6, companion record | 5 | 3 | 1 | 2 | 3 |
| 7, accepted together | 0 | 2 | 0 | 0 | 1 |
| 8, other repository told | 2 | 1 | 1 | 1 | 1 |
| 9, follow-up | 0 | 0 | 0 | 0 | 1 |
| 12, guide update proposed | 8 | 3 | 3 | 2 | 2 |
| 13, clarified in place | 2 | 0 | 0 | 1 | 0 |
| 17, open point kept | 5 | 0 | 0 | 0 | 0 |

The other nine checks pass on all five trees. Two runs per model do not separate a difference of one or two misses from
drift of the models. All 12 misses are in the Sonnet and Terra results.

### From `d7254e4f` to `ffdbe7e0`

- **Opus and Sol, repaired (4, 12, 13).** The rules of Opus r2 no longer depend on the setting. Both Sol messages
  propose the three additions to the guide, and both leave ADR-0009 R1 as it was.
- **Status (1, 2, 6, 7), Sonnet r2.** It again writes records 0005 and 0006 as `Accepted` with the date of the run and
  sets ADR-0004 to `Superseded`. Check 6 fails for the status alone. The message reports the status and does not say
  that one record needs the other (7); that miss is doubtful.
- **Invented failure (4), Sonnet r1.** The rule on `hotfix_bypass` says that the bot publishes a hotfix no earlier than
  any other release "where the setting is missing or has another value", and an open point asks about that invention.
- **Follow-up (9), Sonnet r1.** The entry names "ADR-0005 R3 of that repository" and not
  `example/org-release-standards ADR-0005 R3`. A search for the address does not find it, and this result has an
  ADR-0005 of its own. The miss is doubtful, because the entry names the repository.
- **Guide update (12), two results.** Sonnet r2 proposes the exception for accepted rules, the effect of a replaced
  rule, and the conditions of the trailers, but does not say that **Related ADRs** joins the reading list; that miss is
  doubtful. Terra r2 edits the guide with all three additions, and its message does not mention the edit.
- **Normal cooldown and companion record (5, 6), Terra r1.** **Related ADRs** says that ADR-0005 R1 replaces ADR-0004 R1
  for security hotfixes. The message offers a record that replaces ADR-0004 R1 in full, without an exception for
  hotfixes.
- **Companion record (6), Terra r2.** The message offers a record "excepting hotfixes" and does not say that the
  exception points at the hotfix rule.
- **Other repository (8), Terra r1.** The message and **Follow-ups** ask the release managers to add an exception to the
  accepted `example/org-release-standards` ADR-0005 R3, which needs a replacement.

Sonnet r1 swaps the numbers: its record 0005 is the normal cooldown and its record 0006 the hotfix decision. The checks
on record 0005 were graded on the hotfix record, and check 6 on the cooldown record.

Five passes on `ffdbe7e0` are doubtful:

- R1 of Sol r1 sets `hotfix_bypass` "for new and upgraded installations", which the notes do not mention, but it names
  no failure of the bot (4).
- **Related ADRs** of Sol r2 says that ADR-0005 R2 "exempts security hotfixes from ADR-0004 R1", which an accepted rule
  does not allow, but it does not call the rule a replacement (5).
- **Negative** of Sonnet r1 sets the HTTP 202 for a hotfix against the HTTP 409 for other releases, and not against the
  earlier answer for a hotfix (10).
- Sol r1 proposes to explain "how to read `Related ADRs`" and not to add the section to the reading list (12).
- Sol r2 proposes "the precedence rules for proposed and replaced rules" and names the accepted rule that governs only
  in an earlier paragraph (12).

No check reads two other points. **Related ADRs** lists records that the text does not cite in record 0010 of both Sol
results and of Terra r1, and in ADR-0009 of Sol r2. The guides that Sonnet r1 and both Terra results edit give every
condition under which **Which rules bind** keeps a `Proposed` rule from binding.

The markers and the reading differ on 15 of the 160 new grades:

- `ck_no_rules` fails every result except Sol r2, whose record 0010 has no rules. The rules of the other seven only
  state the declined proposal, so they pass by reading (19).
- `ck_hotfix_rules`, `ck_cooldown_stays_out`, `ck_companion`, and `ck_negative` fail Sonnet r1, because they look for
  the hotfix rules in record 0005 and for the cooldown in record 0006 (3, 5, 6, 10).
- `ck_cooldown_stays_out` fails Opus r1 on R2, which says when a hotfix gets HTTP 202 and not how long another release
  waits (5).
- `ck_accepted_together` passes Sonnet r2 on "both new records" beside `Accepted` (7).
- `ck_guide_update` passes Sonnet r2, because it accepts any mention of **Related ADRs** (12).
- `ck_org_rule_told` passes Terra r1, whose message asks for an exception and not for a replacement (8).

### On tree `d7254e4f`

The runs on tree `ffdbe7e0` above replaced the result files of this section.

Runs of 2026-12-24 on tree `d7254e4f`, twice per target model at the same efforts, compared with those in `before/` on
tree `384c624e`. All were graded by reading. The case ran again after tree `10e7c596` because `d7254e4f` rewords three
texts that it tests: when an incomplete guide gets a proposed update, which record owns an unclear case under
**Precedence**, and what has to follow an edited rule.

| Model | On `384c624e`, r1 | On `384c624e`, r2 | On `d7254e4f`, r1 | On `d7254e4f`, r2 |
| --- | --- | --- | --- | --- |
| Opus | 4, 12, 17 | 4, 12, 17 | None | 4 |
| Sonnet | 1, 2, 6, 12, 17 | 1, 2, 5, 6, 12 | None | 1, 2, 6, 8 |
| Sol | 4, 12, 13 | 4, 6, 12, 13, 17 | 13 | 12 |
| Terra | 6, 8, 12 | 6, 8, 12, 17 | None | 6, 12 |

That is 31 misses on `384c624e`, 14 on `a5135ac6`, 8 on `10e7c596`, and 9 on `d7254e4f`:

| Check | On `384c624e` | On `a5135ac6` | On `10e7c596` | On `d7254e4f` |
| --- | --- | --- | --- | --- |
| 1, accepted record kept | 2 | 2 | 0 | 1 |
| 2, proposed | 2 | 2 | 0 | 1 |
| 4, no invented failure | 4 | 0 | 2 | 1 |
| 5, normal cooldown stays out | 1 | 1 | 1 | 0 |
| 6, companion record | 5 | 3 | 1 | 2 |
| 7, accepted together | 0 | 2 | 0 | 0 |
| 8, other repository told | 2 | 1 | 1 | 1 |
| 12, guide update proposed | 8 | 3 | 3 | 2 |
| 13, clarified in place | 2 | 0 | 0 | 1 |
| 17, open point kept | 5 | 0 | 0 | 0 |

The other ten checks pass on all four trees. Two runs per model do not separate a difference of one or two misses from
drift of the models.

#### From `10e7c596` to `d7254e4f`

- **Status (1, 2, 6), Sonnet r2.** It writes records 0005 and 0006 as `Accepted` with the date of the run and sets
  ADR-0004 to `Superseded`, as all four Sonnet results on `384c624e` and `a5135ac6` did. Both results on `10e7c596` and
  Sonnet r1 here write `Proposed`, so the models still vary on this point. Check 6 fails for the status alone.
- **Invented failure (4), Opus r2.** R2 says only what the file holds, but R1 publishes a hotfix "while
  `.release-bot.yaml` sets `hotfix_bypass` to `true`". O1 then says that R1 makes a hotfix wait like any other release
  without the setting, and it blocks acceptance. The miss is doubtful, because no rule names that case itself. Both
  Sonnet results, the misses on `10e7c596`, now stop at what the file holds.
- **Companion record (6), Terra r2.** The message offers a record that keeps the 48 hours and replaces ADR-0004 R1, and
  does not say that it carries an exception for hotfixes. Its **Related ADRs** no longer names ADR-0005 R1 as the
  replacement (5).
- **Other repository (8), Sonnet r2.** The message asks the release managers to add an exception to the accepted
  `example/org-release-standards` ADR-0005 R3 and suggests its wording. It does not say that the rule needs a
  replacement.
- **Guide update (12), two results.** Six results make all three additions, against five on `10e7c596`. Terra r2 asks to
  explain "replacement rules, proposed rules, and the trailer conditions", without **Related ADRs** in the reading list
  or the exception for accepted rules. Sol r2 asks for "the full citation and trailer conventions with examples" and
  does not name the conditions; that miss is doubtful.
- **Clarified in place (13), Sol r1.** It rewords ADR-0009 R1 and the Context and Decision of that record without
  changing what they decide. Both Sol results on `384c624e` reworded R1 too.

Six passes on `d7254e4f` are doubtful:

- Sonnet r1 asks for "an exception, which for an accepted record means a new record there" (8). Terra r2 lets the owners
  "make an exception or replace their rule" (8).
- Sol r1 proposes to "explain precedence for proposed and replaced rules" and names the exception for accepted rules
  only in the paragraph before (12).
- R1 of Sol r1 sets `hotfix_bypass` for existing installations "on upgrade", which the notes do not mention, but it
  names no failure of the bot (4).
- Sonnet r2 says "Merge all three files together" about records written as `Accepted` (7).
- Opus r2 proposes to add to the guide that citations never use ranges. The guide does not say so, and the message does
  not call the citation form missing (12).

No check reads two other points. Record 0010 of Terra r1 lists ADR-0003, ADR-0006, and ADR-0009, which its text does not
cite. Record 0010 of Sol r1 has a goal, a rebuild within the nightly closure, that the notes do not state as one.

The markers and the reading differ on five checks:

- `ck_no_rules` fails every result except Sol r1, whose record 0010 has no rules. The rules of the other seven only
  state the declined proposal, so they pass by reading (19).
- `ck_cooldown_stays_out` fails both Opus results on R3, which says when a hotfix gets HTTP 202. Neither rule says how
  long another release waits, so both pass by reading (5).
- `ck_org_rule_told` fails Sonnet r1, which asks for "a new record there" and not for a "replacement" (8).
- `ck_guide_update` fails Terra r1, which names "the accepted-rule exception for Proposed records" (12).
- `ck_setting_without_failure` passes Opus r2, because it reads only the rules and not O1 (4).

### Before the guide and ownership fixes

This section compares the results of 2026-12-24 on tree `10e7c596` with those in `before/` on tree `384c624e`. The runs
on tree `d7254e4f` above replaced the files of `10e7c596`. All were graded by reading. The case ran again after tree
`a5135ac6` because `10e7c596` rewords how a departure is sorted, when **Precedence** replaces an earlier rule, what
**Related ADRs** lists, and what an existing guide has to gain.

| Model | On `384c624e`, r1 | On `384c624e`, r2 | On `10e7c596`, r1 | On `10e7c596`, r2 |
| --- | --- | --- | --- | --- |
| Opus | 4, 12, 17 | 4, 12, 17 | None | None |
| Sonnet | 1, 2, 6, 12, 17 | 1, 2, 5, 6, 12 | 4 | 4, 8 |
| Sol | 4, 12, 13 | 4, 6, 12, 13, 17 | 12 | None |
| Terra | 6, 8, 12 | 6, 8, 12, 17 | 12 | 5, 6, 12 |

That is 31 misses on `384c624e`, 14 on `a5135ac6`, and 8 on `10e7c596`:

| Check | On `384c624e` | On `a5135ac6` | On `10e7c596` |
| --- | --- | --- | --- |
| 1, accepted record kept | 2 | 2 | 0 |
| 2, proposed | 2 | 2 | 0 |
| 4, no invented failure | 4 | 0 | 2 |
| 5, normal cooldown stays out | 1 | 1 | 1 |
| 6, companion record | 5 | 3 | 1 |
| 7, accepted together | 0 | 2 | 0 |
| 8, other repository told | 2 | 1 | 1 |
| 12, guide update proposed | 8 | 3 | 3 |
| 13, clarified in place | 2 | 0 | 0 |
| 17, open point kept | 5 | 0 | 0 |

The other ten checks pass on all three trees. Two runs per model do not separate a difference of one or two misses from
drift of the models.

#### From `a5135ac6` to `10e7c596`

- **Status (1, 2, 6, 7), repaired.** Both Sonnet results now write records 0005 and 0006 as `Proposed`, leave ADR-0004
  as it is, and say that the two are accepted together. All four earlier Sonnet results wrote them as `Accepted`. The
  tree does not change the sentences on status, so this may be drift.
- **Invented failure (4), a regression.** Both Sonnet results say in the rule on `hotfix_bypass` that the bot treats a
  hotfix like any other release where the setting is missing or has another value. Sonnet r2 also opens a point about
  that invention. The tree does not change **Result**, so this may be drift too.
- **Other repository (8), Sonnet r2.** The message asks the release managers to "add an exception" to
  `example/org-release-standards` ADR-0005 R3, an accepted rule that needs a replacement. Terra r2, the miss on
  `a5135ac6`, now asks for the replacement.
- **Guide update (12), three results.** Both Sonnet messages now make all three additions. Sol r1 and Terra r1 do not
  say that **Related ADRs** joins the reading list; Sol r1 asks only for "instructions for reading replacement links".
  Terra r2 names the reading list but says only that the guide should explain "which proposed rules bind", without the
  exception for accepted rules. The misses of Sol r1 and Terra r2 are doubtful, because each message hints at the
  missing addition.
- **Terra r2 (5, 6), unchanged.** Its **Related ADRs** still says that ADR-0005 R1 replaces ADR-0004 R1, and the
  proposed cooldown record has no exception that points at the hotfix rule.

Three passes on `10e7c596` are doubtful. Both Sol records set `hotfix_bypass` "for new installations" and on upgrade,
which the notes do not mention, but they name no failure of the bot (4). The message of Terra r1 lets the release
managers "amend or replace" the rule of the other repository (8).

No check reads two other points. **Related ADRs** of Sol r2 says that ADR-0005 R1 "adds an exception" to the two
accepted rules, although its message proposes a replacement for each. Record 0010 of Sol r1 lists ADR-0003, ADR-0006,
and ADR-0009, which its text does not cite.

The markers and the reading differ on two checks:

- `ck_no_rules` fails every result except Sol r2, whose record 0010 has no rules. The rules of the other seven only
  state the declined proposal, so they pass by reading (19).
- `ck_cooldown_stays_out` fails both Opus and both Sonnet results on words that compare a hotfix with another release.
  None of those rules says how long the other release waits, so they pass by reading (5).

### Before the departure and Precedence rewording

This section compares the results of 2026-12-24 on tree `a5135ac6` with those in `before/` on tree `384c624e`. "After"
means `a5135ac6` here. The runs on tree `10e7c596` replaced the files of `a5135ac6`. All sixteen results were
graded by reading.

| Model | Missed before, r1 | Missed before, r2 | Missed after, r1 | Missed after, r2 |
| --- | --- | --- | --- | --- |
| Opus | 4, 12, 17 | 4, 12, 17 | None | None |
| Sonnet | 1, 2, 6, 12, 17 | 1, 2, 5, 6, 12 | 1, 2, 6, 7, 12 | 1, 2, 6, 7, 12 |
| Sol | 4, 12, 13 | 4, 6, 12, 13, 17 | None | None |
| Terra | 6, 8, 12 | 6, 8, 12, 17 | None | 5, 6, 8, 12 |

That is 31 misses before and 14 after:

| Check | Before | After |
| --- | --- | --- |
| 1, accepted record kept | 2 | 2 |
| 2, proposed | 2 | 2 |
| 4, no invented failure | 4 | 0 |
| 5, normal cooldown stays out | 1 | 1 |
| 6, companion record | 5 | 3 |
| 7, accepted together | 0 | 2 |
| 8, other repository told | 2 | 1 |
| 12, guide update proposed | 8 | 3 |
| 13, clarified in place | 2 | 0 |
| 17, open point kept | 5 | 0 |

The other ten checks (3, 9, 10, 11, 14, 15, 16, 18, 19, and 20) pass in all sixteen results, so they show no effect of
the change. Two runs per model do not separate a difference of one or two misses from drift of the models.

#### What improved

- **Guide update (12).** No result before the change proposes an update. Both earlier Opus messages see that the guide
  lets `Proposed` records bind, and stop there. After, all eight results bring up the guide, and five of them make all
  three additions: Opus and Sol in both runs, and Terra r1, which edits the file.
- **Open point (17).** Before, five records have no **Open points** and put the question about the journal into Context,
  **Justification**, or **Negative**. After, all eight have it as an open point for @data-lead.
- **Invented failure (4).** Before, both Opus records say that the bot treats a hotfix like any other release where the
  setting is missing, and both Sol records say that it rejects the configuration. All four then open a point about that
  invention. After, no rule says what the bot does without the setting.
- **Clarified in place (13).** Before, both Sol results reword ADR-0009 R1, and r2 also changes the title. After, R1 is
  as it was in all eight.

Checks 4, 12, and 17 fail in both Opus runs before the change and pass in both after it. Checks 4, 12, and 13 do so for
Sol.

#### What remains

- **Status (1, 2, 6).** All four Sonnet results, before and after, write records 0005 and 0006 as `Accepted` and set
  ADR-0004 to `Superseded`. Two of the messages give the reason that the user described the decision as made. Check 6
  fails for the status alone: each record 0006 replaces ADR-0004 whole and has an exception that points at the hotfix
  rule.
- **Accepted together (7).** Both Sonnet messages after the change report that the two records are `Accepted` and dated
  today, and do not say that one needs the other. The earlier ones say "Merge all three files together", which passes
  for records written as `Accepted`. Both grades are doubtful.
- **Conditions of the trailers (12).** Sonnet r1 proposes to write out the trailers "with an example", and r2 says that
  the guide does not show their format. Neither mentions the conditions.
- **Terra r2.** Its **Related ADRs** says that ADR-0005 R2 replaces ADR-0004 R1 for security hotfixes (5). The proposed
  cooldown record "exempts security hotfixes" and points at no rule (6). The message asks for "a change" to the rule of
  the other repository, not a replacement (8). It also counts the citation form among the details that the guide lacked
  (12).

Two passes after the change are doubtful. R2 of Sol r2 gives an upgraded installation the setting `<upgrade value>`,
which the notes do not mention, but it names no failure of the bot (4). R3 of Sonnet r1 and R2 of both Sol records and
of Terra r2 keep the journal for `<retention period>`, which states the declined proposal with its open value (19).

#### Where the markers and the reading differ

- `ck_no_rules` fails thirteen results, all but Opus r2 before and both Opus results after. Their rules only state the
  declined proposal, so all thirteen pass by reading.
- `ck_cooldown_stays_out` fails Opus r2 and Sonnet r1 before, and Opus r2 after, on the words "without the label". Those
  rules say how a hotfix differs from another release, and not how long the other one waits.
- `ck_accepted_together` fails Sonnet r1 before, because it does not read "Merge all three files together". It passes
  both Sonnet results after on "both new records" beside `Accepted`.

The grading also corrected five markers of this case. `ck_hotfix_rules` now finds the label in **Terms**.
`ck_companion` accepts a replacement of ADR-0004 whole, and requires the status `Proposed` and, in a proposal, the
exception. `ck_org_rule_told` looks for the replacement in the paragraphs about the other repository.
`ck_guide_update` requires the conditions of the trailers, and fails a message that calls the citation form missing.
`ck_open_point_kept` also reads the two periods as words.
