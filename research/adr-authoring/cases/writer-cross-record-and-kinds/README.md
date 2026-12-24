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
  conventions" (**Location and metadata**, **Status**, **Date**, **Immutability**, **Superseding part of a record**),
  "Rules" (**Form**: a process decision that leaves a trace in the repository; **Result**: a structural rule names no
  runtime failure; **Precedence**: all three items), "Confirmation and implementation notes" (a rule with no check has
  no entry), "Consequences" (**Negative**, **Follow-ups**), "Open points" (a declined proposal keeps its unresolved
  points), "The reading guide" (an existing guide that lacks a part)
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

No model has run this case yet.
