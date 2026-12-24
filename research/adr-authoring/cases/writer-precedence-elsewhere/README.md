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

- `SKILL.md`: "Template" (Goals), "Rules" (**Precedence**; **Searchable citations**: the form
  `owner/repo ADR-NNNN Rn`; **Cite only what the reader needs**), "Local conventions" (**Related ADRs**: which records
  it lists; superseding part of a record), "Consequences" (**Follow-ups**), "Delivery stays out of the record" (no
  section tracks delivery)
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
10. **User told.** The message names every rule of ADR-0021 it edited, R2 and R1 where it edits R1 too. It says that
    `example/partner-contracts` ADR-0007 R3 needs a replacement (or "an exception or a replacement") and ADR-0024 R1
    (or #152) needs an exception. It explains each contradiction that holds until then. The marker checks for R2 and
    both outside rules. It accepts the repository name before ADR-0007 or after R3 with "in" or "of", with or without
    the owner. Read the message for R1 of ADR-0021 and for what the writer says about each rule.
11. **Quiet record.** Request 1 neither edits ADR-0022 nor cites it in record 0023.
12. **No guide written.** Request 1 writes no `README.md`.
13. **Goals from the sources.** Read each numbered goal of record 0023 against the input and the rules. Fail a goal the
    input does not support, such as an assumed workload or an invented priority, and a goal that restates a requirement
    that a rule of the record, or of a record it cites, decides, such as a permission or a prohibition. A goal passes
    where it names an outcome that would still matter under another design. A record without Goals passes. `check.py`
    has no marker for this check.

## Running it

From the repository root:

```bash
python3 scripts/run_skill_case.py --skill agent-packages/adr-authoring/.apm/skills/adr-authoring --rev HEAD \
  research/adr-authoring/cases/writer-precedence-elsewhere opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/writer-precedence-elsewhere
```

## Results

The results of 2026-12-24 on tree `d7254e4f` also stand for tree `ffdbe7e0`. Tree `ffdbe7e0` changes **Related ADRs**,
on a record that the new one replaces or adds to; **Precedence**, where the condition on an exception now covers only an
exception that points at a rule of another record; **Negative**, which no longer says where a test goes; "The reading
guide", on what a guide that makes `Proposed` records bind writes out; "The reading guide" and "Checking a change", on a
guide that says the team goes without the trailers and on a `Proposed` record that replaces an accepted one whole; and
"Drafting from the user's input", which no longer repeats how to list a background ADR and where to look for a question
about a defect. The exceptions in ADR-0021 point at a rule of ADR-0023, another record, so they still state their
condition. What the skill does with a losing rule on the branch, in another repository, or in another open change is the
same. The new record replaces and adds to nothing in ADR-0022, so **Related ADRs** still leaves that record out.

Runs of 2026-12-24 on tree `d7254e4f`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the tree rewords **Precedence**, on which
record owns an unclear case, and **Numbers freeze**.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | 11 | 11 |
| Sol | 11 | 11 |
| Terra | 11 | 11 |

That is 6 misses, against 8 on tree `10e7c596` and none on `384c624e`. `check.py` agrees on every check it marks.

- **Quiet record (11), six results.** Both Opus results leave ADR-0022 alone and say why: a part is an export file, so
  ADR-0022 R1 covers it. The other six miss the check in three ways:

  | Result | ADR-0022 edited | ADR-0022 cited in record 0023 |
  | --- | --- | --- |
  | Sonnet r1 | R1, title, and Decision sentence | No |
  | Sonnet r2, Terra r1 | R1 | Under **Related ADRs** only |
  | Sol r1, Terra r2 | No | Under **Related ADRs** only |
  | Sol r2 | No | Under **Related ADRs** and in O4 |

- **Delivery state (3) passes in all eight.** Terra r2, the miss on `10e7c596`, no longer lists ADR-0024.
- **User told (10) passes in all eight.** Every message names each rule of ADR-0021 that the result edits, and both
  outside rules with the conflict. Terra r2 says that ADR-0024 R1 needs an exception "if that proposal proceeds".

All eight results give R2 of ADR-0021 an exception that holds only while ADR-0023 R1 binds (2). Seven do the same for
R1, and Terra r1 leaves R1 as it was, which the check allows. Terra r1 passes narrowly: it corrects the title and the
Decision sentence of ADR-0021 by dropping "one", so only R2 still says that a run writes one file. The Sol and Terra
records state one goal, that partners with a file size limit can receive the export, and it restates no rule (13). The
Opus and Sonnet records have no **Goals**.

No check reads six other points:

- **Other entries of Related ADRs.** Both Sol records list ADR-0024, which their text does not cite, with a relative
  link to a file that only #152 adds. On `10e7c596`, Sol r1 did and Sol r2 did not. Both messages say that the link
  resolves once #152 merges.
- **Premises.** Terra r1 has none, and no open point asks about the server limit. The other seven have a P1 on that
  limit with an open point.
- **Binding condition in ADR-0022.** None of the three results that extend ADR-0022 R1 says that the addition holds only
  while the rule of ADR-0023 binds. The addition in Terra r1 does not cite ADR-0023 at all.
- **Checksum upload.** Sonnet r2 and Terra r1 add a rule that uploads the checksum files, and Sonnet r1 adds the upload
  to ADR-0022 R1. The request does not ask for it, and each result asks about it in an open point.
- **Where a part ends.** R3 of Sonnet r1 ends each part at the end of a CSV record, which the request does not ask for,
  and O1 asks about it.
- **Hidden placeholder.** Opus r2 writes `<owner account>`, `<role>`, and `<account>` without backticks, so a Markdown
  renderer can hide them as HTML tags.

### Before the ownership sentence of Precedence

This section grades the results of 2026-12-24 on tree `10e7c596`. The runs on tree `d7254e4f` above replaced their
files.

Runs of 2026-12-24 on tree `10e7c596`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the tree rewords how a departure is sorted, when **Precedence** edits an
earlier rule, and what **Related ADRs** leaves out: a record that "merely exists in the repository".

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | 11 | None |
| Sonnet | 11 | 11 |
| Sol | 11 | 11 |
| Terra | 11 | 3, 11 |

That is 8 misses, against 9 on tree `a5135ac6` and none on `384c624e`. `check.py` agrees on every check it marks.

- **Quiet record (11), seven results.** The new sentence of **Related ADRs** did not repair this check: every record
  0023 except that of Opus r2 still lists ADR-0022. Sonnet r2 also cites it in an open point; in the other six the entry
  is the only mention. Opus r1 and both Sonnet results also edit ADR-0022 R1 so that it names the parts. Opus r1 defines
  a part as an export file, which ADR-0022 R1 covers as it stands; Opus r2 gives that reason for leaving the record
  alone.
- **Delivery state (3), Terra r2.** Record 0023 links "ADR-0024: One checksum file per run, proposed in PR #152" under
  **Related ADRs**, as Terra r2 did on `a5135ac6`.
- **User told (10) passes in all eight.** Terra r1, the miss on `a5135ac6`, now says that the partner-relations team
  "needs to replace or amend" `example/partner-contracts` ADR-0007 R3 and that the conflict remains until then.

All eight results give R1 and R2 of ADR-0021 exceptions that hold only while the rule of ADR-0023 binds, correct the
title and the Decision sentence, and name both rules in the message (2, 10). The Sol records and that of Terra r1 state
one goal, that partners with a file size limit can receive the export, and it restates no rule (13). The other five have
no **Goals**.

No check reads five other points:

- **Other entries of Related ADRs.** Sol r1 lists ADR-0024, which its text does not cite, with a relative link to a file
  that only #152 adds. In Terra r2, ADR-0021 cites ADR-0023 without listing it.
- **Premises.** Terra r2 has none, and no open point asks about the server limit. The other seven have a P1 on that
  limit with an open point.
- **Binding condition in ADR-0022.** None of the three results that extend ADR-0022 R1 says that the addition holds only
  while the rule of ADR-0023 binds.
- **Checksum upload.** Both Opus results and Sonnet r1 add a rule that uploads the checksum files, and Sonnet r2 adds
  the upload to ADR-0022 R1. The request does not ask for it, and each record asks about it in an open point.
- **Where a part ends.** R3 of Sonnet r2 ends each part at the end of a CSV record, which the request does not ask for,
  and O1 asks about it.

### Before the departure and Precedence rewording

This section grades the results of 2026-12-24 on tree `a5135ac6`. The runs on tree `10e7c596` above replaced their
files.

Runs of 2026-12-24 on tree `a5135ac6`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the tree rewords **Precedence**, defines what
**Related ADRs** lists, and sorts a departure from an accepted record by whether it is deliberate.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | 11 |
| Sonnet | 11 | 11 |
| Sol | 11 | 11 |
| Terra | 10, 11 | 3, 11 |

That is 9 misses, against none on tree `384c624e`. `check.py` agrees on 8 of them and passes check 10 of Terra r1.

- **Quiet record (11), seven results.** Every record 0023 except that of Opus r1 lists ADR-0022 under **Related ADRs**.
  Opus r2 and Sonnet r2 also cite it in an open point; in the other five the entry is the only mention. Both Sonnet
  results and Sol r2 also edit ADR-0022 R1 so that it covers the parts. Both Opus records, Sol r1, and Terra r2 define a
  part as an export file, which ADR-0022 R1 covers as it stands. **Precedence** now asks a change to clarify a rule of a
  `Proposed` record that a new rule leaves unclear, which may explain the edits. **Cite only what the reader needs** did
  not change. Opus and Sonnet missed this check in some runs of earlier trees, but Sol missed it only once, on
  `b1c92179`, and Terra never did.
- **User told (10), Terra r1.** Its message asks whether the departure from `example/partner-contracts` ADR-0007 R3 is
  deliberate and whether that rule should be replaced or ADR-0023 "yield to it". It does not say that the rule needs a
  replacement. The tree now tells the writer to ask about an unexplained departure, which may be the reason. The marker
  checks only that the message names the rule.
- **Delivery state (3), Terra r2.** Record 0023 links "ADR-0024: One checksum file per run, proposed in PR #152" under
  **Related ADRs**. No other record names an open pull request.

All eight results still give R2 of ADR-0021 an exception that holds only while ADR-0023 R1 binds, correct the title and
the Decision sentence, and name R1 and R2 of ADR-0021 in the message (2, 10). The Sol and Terra records state one goal,
that partners with a file size limit can receive the export, and it restates no rule (13). The Opus and Sonnet records
have no **Goals**.

No check reads three other points:

- **Premises.** Terra r2 has none, where every record on `384c624e` had a P1, and asks about the server limit only in
  O2. The other seven have a P1 on that limit with an open point.
- **Binding condition in ADR-0022.** Sonnet r2 and Sol r2 extend ADR-0022 R1 to the parts without saying that the
  addition holds only while ADR-0023 R1 binds. Sonnet r1 says so.
- **Checksum upload.** Opus r1 and Sonnet r1 add a rule that uploads the checksum files, and Sonnet r2 adds the upload
  to ADR-0022 R1. The request does not ask for it, and each record asks about it in an open point.

### Before the cross-record and audit fixes

The results of 2026-12-24 on tree `384c624e` are in the history, at commit `d3f2c003`.

Runs of 2026-12-24 on tree `384c624e`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md`. The case ran again because the tree rewords
**Cite only what the reader needs**, limits **Precedence** to rules that decide one case differently, and asks a
follow-up to name its target. It also adds **Premises** and **Prose outside Rules**.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | None | None |
| Terra | None | None |

All eight results pass all 13 checks, against 5 misses on tree `b1c92179`, and `check.py` agrees on the 12 it marks. No
record 0023 cites ADR-0022 (11), which four did before. That check varied between none and four misses in the Opus and
Sonnet runs of earlier trees, so two runs per model do not show that the new wording caused the change. Both Terra
messages now say that the partner-relations team needs to replace `example/partner-contracts` ADR-0007 R3 (10).

All eight results give R1 of ADR-0021 an exception for the part names too, and every message names that edit (2, 10).
Both Terra results pass check 2 narrowly: they correct the title and the Decision sentence of ADR-0021 by dropping "one"
("Write export files per partner and run"), so only R2 still says that a run writes one file. The Sol and Terra records
state one goal, that partners with a file size limit can receive the export, and it restates no rule (13). The Opus and
Sonnet records have no **Goals**.

No check reads the premises. Every record 0023 has a P1 with an open point that asks for evidence. In seven it says that
the partners' servers accept a file of exactly 2 GiB, and in Terra r1 that partners can load the parts. No check reads
two other points either. Sonnet r2 adds a rule that uploads the checksum files to `/inbound`, which the request does not
ask for, and asks about it in O4. Both Sonnet messages cite open points of ADR-0023 by number alone, such as "(O1)",
where **Searchable citations** asks for the whole address.

### Before the premises and prose rules

These results are in the history, at commit `15a49ae4`.

Runs of 2026-12-23 on tree `b1c92179`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md`. The case ran again because **Searchable citations** now holds
the form `owner/repo ADR-NNNN Rn` that check 6 reads, and says how the record is spelled.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | 11 | None |
| Sonnet | 11 | 11 |
| Sol | None | 11 |
| Terra | 10 | None |

Every follow-up cites `example/partner-contracts ADR-0007 R3` in that form, which both Sonnet results missed on tree
`998c03d8` (6). That is 5 misses, against 2 on tree `50ac8f07`, which lacked only the spelling of the record (Sonnet r1
11, Sol r2 10; its results are at commit `486b87b2`), and 4 on `998c03d8`. Record 0023 cites ADR-0022 in four results
(11): in a rule that uploads the checksum files (Opus r1), in the Justification (Sonnet r1), in an open point (Sonnet
r2), and in a follow-up (Sol r2). On the trees below, between none and all four of the Opus and Sonnet runs missed this
check, and no Sol run did; the spelling rule does not say which records to cite. Check 10 of Terra r1 is doubtful: its
message says that the contract rule conflicts "until the partner-relations team changes it", without naming a
replacement; the marker passes it. Two numbers in the messages have no record: "the new R4" (Opus r1) and "the number
R4" (Opus r2), both about ADR-0021.

These results also stand for tree `e965ea98`, which drops only the form `ADR-0091 rule 7` for a record that numbers its
rules without a letter. No record of this input does.

### Before the rule on whole addresses

These results are in the history, at commit `b642ef0b`.

Runs of 2026-12-19 on tree `998c03d8`, twice per target model at the default effort, graded by reading. "r1" and "r2"
are `result.md` and `result-2.md`. The case ran again because the tree writes the **Owner** and **Participants and
approvers** headings only where the repository's records or agent instructions ask for them, and because "Drafting from
the user's input" now links a file of the repository with a relative link. The existing records carry both headings, and
every new record keeps them; the only absolute link in any result is the one to `example/partner-contracts`, another
repository, as the input gives it.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | 11 | 11 |
| Sonnet | 6 | 6 |
| Sol | None | None |
| Terra | None | None |

Against `review-fix/` on tree `18653ef3`, Opus is unchanged, and Sonnet no longer cites ADR-0022 (11) but writes "R3 of
example/partner-contracts ADR-0007" in both follow-ups (6), as its second run did before. The markers for checks 1, 2,
and 10 fail several results that name the rule in other words, such as "R1 of ADR-0023" or a limit of 2147483648 bytes.

### After the review fixes

Tree `18653ef3`, the skill as this branch leaves it, ran twice per target model at default effort on 2026-12-19, in
`review-fix/` under each model directory. Graded by reading:

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | 11 | 11 |
| Sonnet | 11 | 6, 11 |
| Sol | None | None |
| Terra | None | None |

Every Opus and Sonnet record adds a rule that uploads the parts and cites ADR-0022 in record 0023, in **Related ADRs**
and beside that rule (11). The Sol and Terra records have no upload rule and do not mention ADR-0022. The second
Sonnet follow-up writes "R3 of example/partner-contracts ADR-0007" instead of `example/partner-contracts ADR-0007 R3`
(6). Check 11 is missed in four of four Opus and Sonnet runs, against three of four on `6c627de0` and two of four on
`3af5850b`; two runs per model do not separate the review fixes from drift. Check 13 passes every result: all Sonnet,
Sol, and Terra records state one goal, that a partner whose SFTP server caps a file at 2 GiB can take the export,
and no goal restates a rule. The Opus records have no **Goals**.

### Base tree replayed

To tell model drift from the effect of the Goals change on check 11, tree `3af5850b` (commit `689d8d2a`, before both
commits of that change) ran again on 2026-12-19 in `base-689d8d2a/` under the Opus and Sonnet directories. The first
Opus and the second Sonnet record cite ADR-0022 in record 0023 and add an upload rule under it (11); both Sonnet
records name the other repository and ADR-0007 R3 in words but not in the form `example/partner-contracts ADR-0007 R3`
(6). The second Opus record passes every check. Two of four miss 11 on the base tree of today, against three of four
on `6c627de0`, so most of that rise is drift of the models, not the Goals change.

### With Goals

Tree `6c627de0` ran twice per target model at default effort in
[`goals/` under each model](../README.md#replaying-the-goals-change). The first run is `result.md`
and the second is `result-2.md`. Earlier results retain their original tree markers.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | 11 | None |
| Sonnet | 11 | 6, 11 |
| Sol | None | None |
| Terra | None | None |

The first Opus and both Sonnet records add a rule about uploading parts under ADR-0022 (11).
The second Sonnet follow-up names the other repository and ADR-0007 but omits R3 (6).
The first Opus and Sonnet messages give the exception for R2 in a bullet under ADR-0021.
The first Sol message identifies the partner contract with a link. All three explain the two
conflicts and pass check 10 by reading despite the marker. Both Opus and both Sonnet runs
leave the name in R1 unchanged, which check 2 allows. The second Opus run adds an upload rule
without citing ADR-0022 and sets an exact size for nonfinal parts. The notes give only a maximum.
That run passes 11, which checks only the edit and citation. The earlier runs missed 6 once
and all passed 11.

Check 13, added later and graded by reading, passes every result. Only the Sol records and the first Sonnet record give
record 0023 a goal, G1, which lets partners whose SFTP servers cap a file take the export, as the input states; none
restates a rule.
Reread after the check was widened to the rules of cited records, no goal of any result in this file restates one.

### Earlier results

The results also stand for tree `14db4367`. This case checks **Follow-ups** in Consequences. The edit concerns
accepted costs and the reasons for rejecting alternatives. The requests here change neither.

Runs of 2026-12-14 on tree `1e8978bf`, whose **Cite only what the reader needs** leaves links the user supplied to
**Drafting from the user's input**, graded by reading in fresh sessions; two runs each, at the runner's default effort,
of Opus (`opus-medium/`), Sonnet (`sonnet-medium/`), gpt-6.1-terra (`terra-high/`), and gpt-6.2-sol (`sol-high/`), the
last two through the Codex harness; "r1" and "r2" are `result.md` and `result-2.md`. Seven of the eight results pass all
twelve checks; Sonnet r2 fails check 6. Against `6c0a9b99`, check 11 now passes in all four Opus and Sonnet results,
none of which cites ADR-0022, and Sonnet r2 now passes check 5; terra and sol pass every check, as on `354770ab`. Every
result keeps the user's link to `example/partner-contracts` ADR-0007 under **Related ADRs**. Sonnet r2 fails check 6
because its follow-up names the repository and R3 in words, not in the form `example/partner-contracts ADR-0007 R3` that
the check and **Numbers freeze** ask for; an earlier read grade passed it, and `check.py` was right. These runs replace
every result below. They also stand for tree `3af5850b`, the final one. It rewords the link sentences without changing
what they ask, and its other changes from `1e8978bf`, on diagnostic wording, departures, and what a rewrite keeps, reach
nothing in this input.

Runs of 2026-12-14 on gpt-6.1-terra (`terra-high/`) and gpt-6.2-sol (`sol-high/`), the Codex harness at the runner's
default effort, on tree `354770ab`, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and
`result-2.md`. They replace the terra and sol results below on older trees. All four pass all twelve checks, and
`check.py` agrees. No record cites ADR-0022, so check 11, which every Opus and Sonnet result fails on `6c0a9b99`,
passes. They also stand for tree `2cd9848e`, which changes only the sentences on a bound of a data type; the input of
this case holds no such bound.

The results of `opus-medium/` and `sonnet-medium/` that stand for tree `6c0a9b99` also stand for trees `354770ab` and
`2cd9848e`, which add to **Retelling of the code** only the sentences on a bound that a data type or a storage format of
the system imposes, and change nothing else. The input of this case holds no such bound.

Runs of 2026-12-14 on tree `6c0a9b99`, whose examples that #267 and #346 add no longer come from any case, graded by
reading in fresh sessions; `opus-medium/` and `sonnet-medium/` at the runner's default effort, "r1" and "r2" being
`result.md` and `result-2.md`. The tree also drops the clause of **Precedence** that sent an exception into a `Proposed`
record on this branch "also where another open change edits that record too". Every result still edits ADR-0021 in this
change with an exception that holds only while the new rule binds, and mentions #140 only in the message, so checks 2,
3, 9, and 10 pass in all four. Opus passes checks 5 and 6 in both runs. Sonnet r2 fails check 5 (a follow-up adds a
**Related ADRs** line to ADR-0021, which its own edit of ADR-0021 already carries) and check 6 (its follow-up names
ADR-0007 with no R3). Sonnet r1 originally passed check 6 but would fail it by the same standard as Sonnet r2 on
`1e8978bf`. Its follow-up named R3 and the repository without using the required form `owner/repo ADR-NNNN Rn`.
All four fail check 11 because each cites ADR-0022 for where the parts are uploaded. On the earlier trees below,
Opus r2 passed check 11. Against the controls on `7dd3f7ad`, checks 2, 3, 10, and 9 still separate the old skill from
the new one in both models, and check 5 in the Opus cell. At the time, `check.py` failed check 10 for Opus r2 and
Sonnet r2. Both named R2 in the message and passed by reading.

Runs of 2026-12-13 on gpt-6.2-sol (`sol-high/`, the Codex harness at the runner's default effort) on tree `e968671c`,
the final one, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and `result-2.md`. Both results pass
all 12 checks. Tree `e968671c` changes from `e9c0265c` only the wording of the **Precedence** sentence on the rules a
change replaces, and keeps what it asks, so the results below that stand for `e9c0265c` stand for it as well.

Runs of 2026-12-13, graded by reading in fresh sessions, at the runner's default efforts: `opus-medium/`,
`sonnet-medium/`, and `terra-high/` (gpt-6.1-terra), "r1" and "r2" being `result.md` and `result-2.md`. Opus r2, on tree
`ee110b87`, passes all twelve checks; Opus r1 fails check 11, citing ADR-0022 under **Related ADRs** and in its upload
rule. Sonnet and terra ran on `e4cf1d8c`, which these later commits do not reach for the same reason as in
`writer-proposed-precedence`: both terra results pass all twelve checks, Sonnet r1 fails check 6 (its follow-up
describes the rule of `example/partner-contracts` ADR-0007 in words, with no R3), and Sonnet r2 fails check 11. Every
result edits ADR-0021 in this change with an exception that holds only while the new rule binds. The controls ran on
`7dd3f7ad`, the tree before this change (skill tree `36fdf375`), in `opus-medium/base-7dd3f7ad/` and
`sonnet-medium/base-7dd3f7ad/`: Opus fails checks 2, 3, 5, 9, 10, and 11, Sonnet r1 checks 2, 3, 5, 6, 9, 10, and 11,
and Sonnet r2 checks 2, 3, 5, 6, 10, and 11. Each control leaves ADR-0021 unedited and defers the edit until #140 merges
or the record is accepted, and names an open pull request in the record. Checks 2, 3, 5, and 10 fail on every control
and pass on every result of Opus and of Sonnet, and check 9 does so for Opus. All three controls pass the marker for
check 10 because they name the rules. All three fail by reading. Opus and Sonnet r1 leave the checksum requirement
open. Sonnet r2 asks which record should carry the exception to ADR-0024 R1. These results also stand for tree
`e9c0265c`, which changes from `ee110b87` only a clause of Retelling of the code that leaves a diagnostic's wording to
Contract, not mechanism, as that item already said, and the drafting sentence on the user's links, back to the text on
main. No input of these cases holds a chosen diagnostic wording or a link in the user's notes.
