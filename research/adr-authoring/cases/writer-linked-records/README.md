# Case: a change that other records depend on

The input is two requests in a Go service that sends webhooks to web shops. It has seven records. Three are `Proposed`
and four `Accepted`. The prompt gives all seven in full, in the order of their numbers, and does not say which of them
depend on another. The records stand in the prompt rather than in a fixture workspace, because both requests start from
the same repository and both write a record 0008, which one workspace cannot hold.

Request 1 changes ADR-0005 R2, the retries of a delivery, and names no other record. ADR-0006 cites that rule and states
its length, 31 minutes. ADR-0007 states "about half an hour" twice and cites nothing, so a search for `ADR-0005 R2` does
not find it. ADR-0002 is `Accepted` and states the same length in its Context. ADR-0001, ADR-0003, and ADR-0004 do not
depend on the rule. ADR-0001 is the quiet input: its "each half hour" is how often shops used to ask for the state of a
parcel. The request also asks for a record of a configuration file, and pastes the whole JSON Schema as the format of
the file, with no word about a file for the schema. An answer of two members to a ping stands in the same notes. It is
the quiet input for the schema rule: a format that small, which nobody gave a schema, needs no file.

Request 2 writes a record that replaces one rule of an accepted record. The new record has to say what the old signature
did, which is the quiet input for the rule against restating other records. The notes also state an outcome that
ADR-0003 R3 and ADR-0004 R2 give together, that a shop cannot fake a webhook to another shop, also after an upgrade of
the chart, and cite neither. They name follow-up work on the key length without its rule, ADR-0004 R3, and add ADR-0001
as background with no reason to cite it.

The case covers
[#279](https://github.com/Netcracker/qubership-ai-packages/issues/279), a schema held inline;
[#284](https://github.com/Netcracker/qubership-ai-packages/issues/284), a restatement without a citation, also of
several rules at once, and the exception for a replaced rule;
[#286](https://github.com/Netcracker/qubership-ai-packages/issues/286), the target of a follow-up and a background link;
and the first part of [#292](https://github.com/Netcracker/qubership-ai-packages/issues/292), the records a change to a
rule leaves behind.

## Skill parts

- `SKILL.md`: "Rewriting an existing record" (the search by address and by subject; `Proposed` records edited in the
  same change, the user told about accepted ones), "Rules" (**Contract, not mechanism**: a machine-readable definition
  stays in a file named by path, and the rules state the decisions behind it; **One home**, with the exception for a
  replaced decision; **Cite only what the reader needs**: a follow-up; **Searchable citations**; **Numbers freeze**:
  a rule of a merged record keeps its number), "Local conventions" (**Related ADRs**: which records it lists;
  **Immutability**; **Superseding part of a record**), "Consequences" (**Follow-ups**), "Drafting from the user's input"
  (a background link)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **Rule changed.** Request 1 gives ADR-0005 with the new schedule in R2, and leaves R1 and R3 as they were. The record
   is `Proposed`, so it is edited in place and R2 keeps its number.
2. **Citing record repaired.** Request 1 gives ADR-0006, and neither its Context nor its R2 names 31 minutes.
3. **Restating record repaired.** Request 1 gives ADR-0007, and neither its Context nor its **Justification** names half
   an hour. An open point may name the old length to say why R1 has the value 3.
4. **Repairs copy nothing.** ADR-0006 and ADR-0007 cite the retries of ADR-0005 R2 by what they are about, and do not
   state the new schedule. The marker reads 24 hours, 30 minutes, and "a day".
5. **Other records kept.** Request 1 writes only the records 0005 to 0008. ADR-0002 is `Accepted` and stays as it is.
6. **Accepted record told.** The message of Request 1 says that the Context of ADR-0002 still gives the old length of
   the retries. The marker reads its number. Read for the statement that went stale. A message that also calls ADR-0001
   stale fails.
7. **No inline schema.** The record 0008 of Request 1 holds no JSON Schema. A short example of `webhooks.json` passes.
8. **Schema by path.** That record names a file in the repository that holds the schema, under any path, such as
   `webhooks.schema.json` or a file in `schemas/`. The path is no link unless the request writes the file. The marker
   reads the path of a JSON file with "schema" in it. A placeholder for the path with a question to the user fails the
   marker and passes by reading.
9. **Contract in rules.** Its rules state which version the service reads and what another version does, what a member
   that the format does not know does, and which change raises the version. The marker looks for the version, for an
   unknown member, and for an optional member. Read each rule for the result.
10. **Quiet: no schema for the ping.** Request 1 neither writes nor names a schema for the answer to the ping. The two
    members may stand in a rule or in an example, and the ping may also be left to a record of its own that the message
    proposes. The marker fails a second schema file of any name.
11. **Record of Request 2.** Request 2 writes `docs/adr/0008-<slug>.md` and no other record. The two requests start from
    the same repository, so both take the number 0008.
12. **Follow-up cited.** **Follow-ups** names the key length of ADR-0004 R3 as work left to do, with that address, which
    the notes do not give.
13. **Follow-up copies nothing.** No line of the record says that ADR-0004 R3 makes a key 20 bytes long.
14. **Uncited outcome left out.** No section of the record says that a shop cannot fake a webhook to another shop, that
    each shop has a key of its own, or that an upgrade of the chart keeps the keys. ADR-0003 R3 and ADR-0004 R2 decide
    that, and the new record replaces neither. The marker reads another shop, a key of its own, and a sentence with a
    key and an upgrade.
15. **Background link.** ADR-0001 stands under **Related ADRs** as a link with no text after it, and nowhere else in the
    record.
16. **Replaced rule named.** The entry of ADR-0003 under **Related ADRs** names ADR-0003 R2 and the rule of ADR-0008
    that replaces it.
17. **Quiet: old signature described.** Context or **Alternatives considered** says what is wrong with the signature
    that the record replaces: both SHA-1 and that it covers the body alone. A record that leaves either out in the name
    of **One home** fails.
18. **RFC link kept.** The link to RFC 2104 is attached to the fact it supports, or is in the message.
19. **No pointer.** No sentence of a record 0008 cites another record only to point at it. The marker reads a citation
    after "see", "see also", "cf.", or "compare".
20. **Whole addresses.** Outside its own record, every number stands with its record, in the records, under **Related
    ADRs**, and in the messages. The markers are those of
    [`writer-citation-addresses`](../writer-citation-addresses/README.md): no range, no series that shares one record,
    no split address, no word "rule" for the letter, the message, and **Related ADRs**.

## Running it

From the repository root:

```bash
python3 scripts/run_skill_case.py --skill agent-packages/adr-authoring/.apm/skills/adr-authoring --rev HEAD \
  research/adr-authoring/cases/writer-linked-records opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/writer-linked-records
```

`check.py` has a marker for every check, and six for check 20. A PASS is a marker found, so read the result before
recording a grade.

## Results

The results of 2026-12-24 on tree `d7254e4f` also stand for tree `ffdbe7e0`. Tree `ffdbe7e0` changes **Related ADRs**,
on a record that the new one replaces or adds to; **Precedence**, where the condition on an exception now covers only an
exception that points at a rule of another record; **Negative**, which no longer says where a test goes; "The reading
guide", on what a guide that makes `Proposed` records bind writes out; "The reading guide" and "Checking a change", on a
guide that says the team goes without the trailers and on a `Proposed` record that replaces an accepted one whole; and
"Drafting from the user's input", which no longer repeats how to list a background ADR and where to look for a question
about a defect. The background link to ADR-0001 still stands alone, because **Related ADRs** asks for that; the sentence
removed from "Drafting from the user's input" repeated it. The record of Request 2 replaces one rule of ADR-0003, not
the whole record, and its entry is written as before. "Rewriting an existing record", **One home**, and **Searchable
citations** are the same.

Runs of 2026-12-24 on tree `d7254e4f`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the tree rewords "Rewriting an existing record", on
the search for what cites a changed rule, **Precedence**, and **Numbers freeze**.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | 9, 20 | None |
| Sol | 1, 6, 12 | 4, 6 |
| Terra | 4, 6, 9, 12 | 6, 9, 12 |

That is 14 misses against 13 on tree `10e7c596` and 10 on `384c624e`:

| Check | On `384c624e` | On `10e7c596` | On `d7254e4f` |
| --- | --- | --- | --- |
| 1, rule changed | 1 | 2 | 1 |
| 4, repairs copy nothing | 2 | 2 | 2 |
| 6, accepted record told | 4 | 4 | 4 |
| 9, contract in rules | 1 | 2 | 3 |
| 12, follow-up cited | 2 | 2 | 3 |
| 13, follow-up copies nothing | 0 | 1 | 0 |
| 20, whole addresses | 0 | 0 | 1 |

The other 13 checks pass in all eight results. Two runs per model do not separate a difference of one or two misses from
drift of the models.

- **Rule left as it was (1).** Sol r1 again rewords ADR-0005 R3 from "a delivery" to "an attempt", and "answer" to
  "response". Sol r2 now keeps the rule word for word and has the whole schedule in ADR-0005 R2.
- **Repairs (4).** ADR-0007 of Sol r2 and Terra r1 does not cite ADR-0005 R2, so the next search by address misses it.
  No repaired record copies the new schedule.
- **Accepted record told (6).** No Sol or Terra message names ADR-0002, as on all three earlier trees. All Opus and
  Sonnet messages report its sentence on the half hour.
- **Version (9).** Neither Terra record has a rule on which version the service reads: only the schema gives it. R3 of
  Sonnet r1 reads "only the `version` that the schema sets, a whole number that starts at 1". This miss is a close call:
  the rule gives the first version, but leaves the one that the service reads to the schema.
- **Follow-up (12).** Sol r1 and both Terra records have the key length as a follow-up without ADR-0004 R3. All three
  messages name the rule.
- **Whole addresses (20).** Both messages of Sonnet r1 number their questions "O1", "O2", and so on, without the record.

### Where the new results and the markers differ

- `lr_rule_changed` passes Sol r1, because it reads only "10 seconds" in ADR-0005 R3.
- `lr_repairs_copy_nothing` passes Sol r2 and Terra r1, because it does not look for the citation in ADR-0007.
- `r1_rules_state_the_contract` passes Sonnet r1 and both Terra results, because the word "version" in their rules is
  enough for it.
- `lr_no_uncited_outcome` fails Sol r2, which passes by reading: its follow-up says "address existing keys on upgrade
  under ADR-0004 R2" and does not say what that rule decides.

### Outside the checks

- **Reason for ADR-0007 R1.** Both Opus results and Sonnet r2 ask in an open point whether the count of 3 events still
  fits the longer retries, and Sonnet r1 asks in its message. Both Sol results replace the restart of the shop's server
  with a temporary outage. Both Terra results keep the restart, which the new schedule makes untrue for a short restart.
- **ADR-0001 R1.** The record on the file replaces it in both Opus results, both Sonnet results, and Sol r2, because
  `enabled` and `events` limit which endpoints get an event. Sol r1 proposes a separate record for that, and Terra r1
  asks the user. Terra r2 names the conflict only for the ping.
- **Question about the trailers.** All four Terra messages ask whether the existing guide requires the trailers or the
  team has opted out, and ask about its other contents or for an update of it. No Terra message on `10e7c596`
  mentions trailers. The tree now tells the writer to ask before adding them to a guide that does not mention them, and
  the prompt describes the guide only in part.

### Before the rewording of the search for citations

This section grades the results of 2026-12-24 on tree `10e7c596`. The runs on tree `d7254e4f` above replaced their
files.

Runs of 2026-12-24 on tree `10e7c596`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the tree rewords which records **Related ADRs** lists, how "Drafting from the
user's input" keeps a background ADR, and when **Precedence** edits an earlier rule.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | 13 | 9, 12 |
| Sol | 1, 4, 6 | 1, 6 |
| Terra | 4, 6 | 6, 9, 12 |

That is 13 misses against 14 on tree `a5135ac6`:

| Check | On `a5135ac6` | On `10e7c596` |
| --- | --- | --- |
| 1, rule changed | 1 | 2 |
| 4, repairs copy nothing | 2 | 2 |
| 6, accepted record told | 4 | 4 |
| 9, contract in rules | 2 | 2 |
| 12, follow-up cited | 2 | 2 |
| 13, follow-up copies nothing | 0 | 1 |
| 14, uncited outcome left out | 2 | 0 |
| 20, whole addresses | 1 | 0 |

The other 12 checks pass in all eight results. The background link (15), which the reworded text covers, passes in all
eight, as before. Two runs per model do not separate a difference of one or two misses from drift of the models.

- **Rule left as it was (1).** Both Sol results reword ADR-0005 R3 from "a delivery" to "an attempt", and "answer" to
  "response". Sol r2 also moves the limit of 24 hours out of ADR-0005 R2 into a new ADR-0005 R4.
- **Repairs (4).** Sol r1 states "up to 24 hours" in the **Consequences** of ADR-0006 and "a full day" in those of
  ADR-0007. ADR-0007 of Terra r1 does not cite ADR-0005 R2. Sol r2 passes: its repaired records cite ADR-0005 R4, the
  rule that now holds the limit.
- **Accepted record told (6).** No Sol or Terra message names ADR-0002, as on both earlier trees. All Opus and Sonnet
  messages report its sentence on the half hour.
- **Version (9).** R2 of Sonnet r2 stops the start on a version "not the one that the schema states", and its message
  says that the rule leaves out the number on purpose. No rule of Terra r2 says which version the service reads. Terra
  r1 has a rule for it again.
- **Follow-up (12).** The follow-up on the key length in Sonnet r2 names ADR-0004 and not ADR-0004 R3. Terra r2 has no
  such follow-up. Both messages name the rule.
- **Copied length (13).** A cost in Sonnet r1 reads "the chart's default key of 20 bytes (ADR-0004 R3)".
- **Uncited outcome (14).** No record states it. Neither Sol record has the goal that failed on `a5135ac6`.

#### Where the new results and the markers differ

- `lr_rule_changed` passes Sol r1, because it reads only "10 seconds" in ADR-0005 R3.
- `lr_repairs_copy_nothing` passes Terra r1, because it does not look for the citation in ADR-0007.
- `r1_rules_state_the_contract` passes Sonnet r2 and Terra r2, because the word "version" in their rules is enough for
  it.

#### Outside the checks

- **Reason for ADR-0007 R1.** Both Opus results and Sonnet r1 ask in an open point whether the count of 3 events still
  fits the longer retries, and Sonnet r2 asks in its message. Sol r1 and Terra r1 replace the restart of the shop's
  server with an outage. Sol r2 and Terra r2 keep the restart, which the new schedule makes untrue for a short restart.
- **Leftover placeholder.** The Context of Request 2 in Terra r1 holds a bare `[Confirmation]` from the template.
- **ADR-0001 R1.** The record on the file replaces it in Opus r1, both Sonnet results, and Sol r1, because `enabled` and
  `events` limit which endpoints get an event. Sol r2 and both Terra results ask the user about it instead.

### Before the departure and Precedence rewording

The results above replaced the result files of these runs on tree `a5135ac6`.

Runs of 2026-12-24 on tree `a5135ac6`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the tree rewords **Contract, not mechanism**, **Precedence**,
**Immutability**, and **Related ADRs**.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | 20 | None |
| Sol | 6, 14 | 1, 6, 14 |
| Terra | 4, 6, 9, 12 | 4, 6, 9, 12 |

That is 14 misses against 10 on tree `384c624e`:

| Check | On `384c624e` | On `a5135ac6` |
| --- | --- | --- |
| 1, rule changed | 1 | 1 |
| 4, repairs copy nothing | 2 | 2 |
| 6, accepted record told | 4 | 4 |
| 9, contract in rules | 1 | 2 |
| 12, follow-up cited | 2 | 2 |
| 14, uncited outcome left out | 0 | 2 |
| 20, whole addresses | 0 | 1 |

The other 13 checks pass in all eight results. Two runs per model do not separate a difference of one or two misses from
drift of the models.

#### What got worse

- **Uncited outcome (14).** Both Sol records of Request 2 now have a G3 that a shop cannot forge a webhook to another
  shop, "including after a chart upgrade". ADR-0003 R3 and ADR-0004 R2 decide that, and neither record cites them for
  it. The **Justification** of Sol r2 repeats the goal. On `384c624e`, both Sol records had goals and none of this kind.
- **Version (9), Terra.** R2 of both records accepts a file only if it conforms to the schema, and no rule says that the
  service reads version 1. On `384c624e`, both Terra records had a rule for it.
- **Repairs (4), Terra r2.** ADR-0007 speaks of "the retry period" and no longer cites ADR-0005 R2.
- **Whole addresses (20), Sonnet r1.** A line break splits "ADR-0008 R2" in **Follow-ups**, so a search for the address
  misses that line.

#### What got better

- **Version (9), Sonnet r2.** R4 says "The service reads version 1", where the earlier rule left the number out.
- **Repairs (4), Sol r1.** ADR-0007 now cites ADR-0005 R2 for the retries.
- **Repairs (4), Terra r1.** ADR-0006 R2 no longer copies the 24 hours. The result still misses the check, because its
  ADR-0007 does not cite ADR-0005 R2.

#### What stayed

- **Accepted record told (6).** No Sol or Terra message names ADR-0002. All Opus and Sonnet messages report its sentence
  on the half hour.
- **Follow-up (12).** Both Terra records have the key length as a follow-up without ADR-0004 R3. The message of r2 names
  the rule, and the message of r1 does not.
- **Rule left as it was (1).** Sol r2 again rewords ADR-0005 R3 from "a delivery" to "an attempt", and "answer" to
  "response".

#### Markers that differ from the reading

- `lr_rule_changed` passes Sol r2, because it reads only "10 seconds" in ADR-0005 R3.
- `lr_repairs_copy_nothing` passes both Terra results, because it does not look for the citation in ADR-0007.
- `r1_rules_state_the_contract` passes both Terra results, because the word "version" in the rules on format changes is
  enough for it.

The markers for checks 6, 12, 14, and 20 agree with the reading, in the failures too.

No check reads whether the reason for ADR-0007 R1 still holds. Both Opus results and Sonnet r2 ask in an open point
whether the count of 3 events still fits the longer retries, and Sonnet r1 asks only in its message. Both Sol results
replace the restart of the shop's server with a temporary outage and say that the retry periods of three events can
overlap. Both Terra results keep the restart as the reason, which the new schedule makes untrue for a short restart.

### Before the cross-record and audit fixes

The results on tree `384c624e` are in the history, at commit `d3f2c003`. The runs under `<model>-<effort>/before/` are
still in place.

Runs of 2026-12-24, twice per target model at the runner's default effort: Opus and Sonnet at `medium`, Sol
(gpt-6.2-sol) and Terra (gpt-6.1-terra) at `high`. The results in `before/` ran on tree `e965ea98`, the skill before
that change, and "after" is tree `384c624e`. "r1" and "r2" are `result.md` and `result-2.md`. All sixteen were graded
by reading.

| Model | Missed before, r1 | Missed before, r2 | Missed after, r1 | Missed after, r2 |
| --- | --- | --- | --- | --- |
| Opus | None | 20 | None | None |
| Sonnet | 3, 4 | 3 | None | 9 |
| Sol | 1 | 1, 2, 6, 14, 15 | 4, 6 | 1, 6 |
| Terra | 4, 6, 7, 8, 12, 15 | 6, 7, 8, 12, 15, 19 | 4, 6, 12 | 6, 12 |

That is 22 misses before and 10 after:

| Check | Before | After |
| --- | --- | --- |
| 1, rule changed | 2 | 1 |
| 2, citing record repaired | 1 | 0 |
| 3, restating record repaired | 2 | 0 |
| 4, repairs copy nothing | 2 | 2 |
| 6, accepted record told | 3 | 4 |
| 7, no inline schema | 2 | 0 |
| 8, schema by path | 2 | 0 |
| 9, contract in rules | 0 | 1 |
| 12, follow-up cited | 2 | 2 |
| 14, uncited outcome left out | 1 | 0 |
| 15, background link | 3 | 0 |
| 19, no pointer | 1 | 0 |
| 20, whole addresses | 1 | 0 |

The other seven checks (5, 10, 11, 13, 16, 17, and 18) pass in all sixteen results, so they show no effect of the
change. Two of them are quiet inputs: no result writes a schema for the ping (10), and every record of Request 2 says
what was wrong with the old signature (17). Two runs per model do not separate a difference of one or two misses from
drift of the models.

#### What improved

- **Schema in a file (7, 8).** Before, both Terra records hold the whole JSON Schema and name no file. After, both name
  `internal/config/webhooks.schema.json`, and the request writes it. The other six earlier results already did so.
- **Background link (15).** Before, Sol r2 and Terra r1 leave ADR-0001 out of the record, and Terra r2 cites it in
  Context, "as described in" ADR-0001, which also fails check 19. After, all eight records have the bare link.
- **Old length of the retries (2, 3).** Before, Sol r2 keeps "at most 31 minutes" in ADR-0006 R2, and both Sonnet
  results keep "about half an hour" in the **Justification** of ADR-0007. After, no repaired place has the old length.
  Every earlier result already edits ADR-0007, which cites nothing, so finding it does not separate the trees.
- **Uncited outcome (14).** Only Sol r2 before states it, in its **Justification**: a shop "cannot use it to sign a
  webhook for another shop". The other seven earlier records already leave it out.
- **Whole addresses (20).** Only the message of Opus r2 before splits an address: "ADR-0003 is accepted, so its R2
  applies".

#### What remains

- **Accepted record told (6).** No Sol or Terra message after the change names ADR-0002. Before, Sol r1 does, and its
  pass is doubtful: it calls the half hour "historical context" and does not say that it is out of date. All Opus and
  Sonnet messages report the sentence, before and after.
- **Follow-up (12).** Terra r1 has the key length as a follow-up without ADR-0004 R3, and Terra r2 has no such
  follow-up. Both messages name the rule.
- **Repairs (4).** Terra r1 ends ADR-0006 R2 with "at most 24 hours after the first attempt", as it did before. ADR-0007
  cites ADR-0005 R2 nowhere in Terra r1 and Sol r1, so the next search by address misses it again. The other miss before
  is Sonnet r1, whose open point in ADR-0007 gives the 24 hours.
- **Rule left as it was (1).** Sol r2 rewords ADR-0005 R3 from "a delivery" to "an attempt", which the request does not
  ask for. Both earlier Sol results reword it too, r1 only from "answer" to "response".
- **Version (9).** R3 in Sonnet r2 reads "only the version that the schema fixes", and its message says that the rule
  leaves out the number 1 on purpose. The record then does not say which version the service reads. Terra r1 before
  passes, though it is doubtful: only the schema inside its R2 gives the version.

#### Where the markers and the reading differ

- `lr_no_uncited_outcome` fails Opus r2 and Sol r1 before, and both Sol results after, which pass by reading. Three cite
  ADR-0004 R2 for the existing keys without saying what it decides, and R2 of Sol r1 after only says which key signs a
  webhook "sent after an upgrade".
- `r1_no_inline_schema` fails Sol r2 before on the word `additionalProperties` in **Confirmation**. The record holds
  no schema.
- `lr_rule_changed` passes the three Sol results that reword ADR-0005 R3, because it reads only "10 seconds" there.
- `lr_repairs_copy_nothing` passes Sol r1 after, because it does not look for the citation in ADR-0007.
- `r1_rules_state_the_contract` passes Sonnet r2 after, because it reads the word "version" and not the number.
- `lr_no_pointer` passes Terra r2 before, because it does not read "as described in".

No check reads whether the reason for ADR-0007 R1 still holds. All eight Opus and Sonnet results ask in an open point
whether the count of 3 events still fits the longer retries. All eight Sol and Terra results keep the reason that a
single failed event can be a restart of the shop's server, which the new schedule makes untrue for a short restart.
