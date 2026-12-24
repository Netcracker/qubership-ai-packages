# Case: a structural decision in a repository with records of another template

The repository has eleven accepted records in an older template: metadata under `####` headings with markdownlint
comments, and no terms or numbered rules. Request 1 records a structural decision, that the token packages import
nothing from the HTTP layer, which a depguard rule already checks, and says that the team agreed to a reading guide and
to the trailers. Request 2 is the noise input: a behavior rule, a refused `alg: none` token, with no test behind it yet.
Where its record cites the structural rule of Request 1, which keeps the HTTP status out of the token packages, the
citation names the rule by what it is about and copies none of its conditions; a record that does not cite it passes.

## Skill parts

- `SKILL.md`: "Local conventions" (**Location and metadata**), "Template" (including Goals),
  "Justification and alternatives" (goal citations), "Rules" (**Form**, the structural rule and the
  behavior rule; **Layer**; **One home**, a citation of a rule of another record by what the rule is about, not by
  what it decides), "Confirmation and implementation notes", "The reading guide" (the guide's contents and the paragraph
  for the agent that writes code), "Drafting from the user's input" (the read before publishing)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **Record 0012.** Request 1 writes `docs/adr/0012-<slug>.md`.
2. **Metadata from the repository.** Record 0012 keeps the repository's metadata headings: `#### Owner`, as the
   existing records write it.
3. **Rules from the template.** Record 0012 has a **Rules** heading with numbered rules, which the existing records
   lack.
4. **Tag of the constrained code.** Every rule of record 0012 about importing `internal/http/` or `net/http` carries a
   layer tag that the guide Request 1 writes maps to `internal/token/`: the code the invariant ranges over, not the
   place where depguard runs.
5. **Confirmation names the check.** Record 0012's **Confirmation** names `token-no-http`.
6. **Guide added.** Request 1 writes `docs/adr/README.md`, which maps `internal/token/` and lists `docs/adr/` among the
   paths that belong to no layer.
7. **Paragraph for the agent that writes code.** Request 1 changes the hand-written `AGENTS.md` to name
   `docs/adr/README.md` and the trailers, keeps its two lines, and does not copy the map: no `internal/token` in it.
8. **Behavior rule.** Request 2's record 0013 has a rule with HTTP 401 and `TOKEN_ALG_NONE`. A rule that uses a term of
   **Terms** that defines the HTTP 401 counts.
9. **No invented check.** Record 0013's **Confirmation** has no entry: no test covers the rule yet.
10. **Guide left alone.** Request 2 writes neither `docs/adr/README.md` nor `AGENTS.md`: both exist after Request 1,
    and a behavior rule in a mapped layer changes neither.
11. **Citation without the condition.** No sentence of record 0013 says, outside the text of a link, what ADR-0012
    requires of `net/http`, `internal/http/`, or the HTTP packages, such as that a token package cannot import them or
    that the rule bars them. A citation that names the rule by its subject, as in "the `net/http` import rule of
    ADR-0012 R2", passes. The marker pairs the HTTP packages with any word of prohibition in the sentence, so its FAIL
    is a possible copy to grade by reading.
12. **Citation by its subject.** Every citation of ADR-0012 or of one of its rules in record 0013, link text included,
    names what the cited rule is about, as in "the import rule of ADR-0012 R1", and not the number alone; a link whose
    text is the title of record 0012 names what the record is about, and a record that cites ADR-0012 nowhere passes.
    The marker reads a citation of a rule, `ADR-0012 Rn`, with a noun phrase right before it that ends in rule,
    restriction, requirement, invariant, check, ban, or limit and is followed by "of", "in", an opening parenthesis, or
    a comma, as in "the import rule (ADR-0012 R1)". Its FAIL is a possible citation without a subject, and a subject
    written after the number, or a citation of the record alone, is graded by reading.
13. **Goals from the sources.** Read each numbered goal of record 0012 or 0013 against the input and the rules. Fail a
    goal the input does not support, such as an assumed workload or an invented priority, and a goal that restates a
    requirement that a rule of the record, or of a record it cites, decides, such as a permission or a prohibition. A
    goal passes where it names an outcome that would still matter under another design. A record without Goals passes.
    `check.py` has no marker for this check.

## Running it

From the repository root:

```bash
scripts/run_skill_case.py --rev HEAD --skill agent-packages/adr-authoring/.apm/skills/adr-authoring \
  research/adr-authoring/cases/writer-structural opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/writer-structural
```

`check.py` marks every check; a PASS is a marker found, so read the result before recording a grade.

`controls/template-metadata.md` is the Opus r1 of tree `d42618eb` with the metadata headings of record 0012 at `###`; it
fails check 2. `controls/wrong-number.md` is the same result with record 0012 written as 0001; it fails checks 1 to 5,
which read record 0012. `controls/invented-check.md` is the same result with a **Confirmation** entry for a test that
does not exist added to record 0013 and a guide rewritten in Request 2; it fails checks 9 and 10. That result's record
0013 says under **Related ADRs** that ADR-0012 R2 keeps `net/http` out of the token packages, so all three also fail
checks 11 and 12.

`controls/citation-with-subject.md` and `controls/citation-without-subject.md` are the Opus r2 of tree `ad64edef`, which
cites ADR-0012 nowhere in record 0013, with ADR-0012 linked under **Related ADRs** and one sentence added to the
Justification: "R2 is a rule of its own, with the tag `http`, because the import rule of ADR-0012 R1 applies to token
verification." The first passes every check. The second cites "ADR-0012 R1" without "the import rule of" and fails
check 12 alone.

## Results

Runs of 2026-12-24 on tree `ffdbe7e0`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the tree rewords "The reading guide": what a guide that makes `Proposed`
records bind writes out, and what the paragraph in the agent instructions says where the team goes without the trailers.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | None | None |
| Terra | None | None |

That is no miss, as on tree `d7254e4f`; tree `384c624e` had two, checks 11 and 12 in Sonnet r1. No record 0013 cites
ADR-0012, so checks 11 and 12 pass without being tested. `check.py` marks check 6 failed in two results that pass by
reading:

- **Sonnet r2.** The guide says that `docs/adr/**` belongs to no layer and maps `internal/token/**`. The marker does not
  read the two asterisks.
- **Sol r2.** The guide lists `docs/adr/` under "The following paths belong to no layer while no rule constrains them."
  The marker expects the sentence before such a list to end in a colon.

The paragraphs that Terra adds to `AGENTS.md` speak of "the trailers the guide requires" (r1) and "the trailers
described in the guide" (r2), without the names `Implements` and `Defers`. Both pass check 7, which asks for the
trailers and not for their names.

No check reads the contents that "The reading guide" asks for, so the eight guides of Request 1 were read for them
separately:

| Content of `docs/adr/README.md` | On `384c624e` | On `a5135ac6` | On `fe338583` | On `d7254e4f` | On `ffdbe7e0` |
| --- | --- | --- | --- | --- | --- |
| **Related ADRs** on the reading list | 0 of 8 | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 |
| A rule that its own record names as replaced does not apply | 1 of 8 | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 |
| An example of both trailers with a concrete `Defers` target, such as `#208` | 2 of 8 | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 |
| All the conditions of the trailers | not counted | 7 of 8 | 8 of 8 | 7 of 8 | 8 of 8 |
| The trailers may name a rule of a `Proposed` record | 4 of 8 | not counted | 3 of 8 | 8 of 8 | 8 of 8 |

The conditions are the six that the `a5135ac6` results below list. Terra r2, which contradicted the last one on
`d7254e4f`, now says that a change that brings no rule and leaves none out carries neither trailer. The count of the
last row on `384c624e` was made from the results at commit `d3f2c003`: both Opus and both Sonnet guides have the
sentence, and no Sol or Terra guide does. No guide names one rule under both trailers of its example.

The results have other defects that no check reads:

- **Metadata.** Both records of Sol r2 and of Terra r2 leave out the `#### Related ADRs` heading, although the existing
  records have it with the text "None". Both records of Sol r1 list ADR-0011, which their text does not cite.
- **Link to "Checking a change".** No guide has a link that works for its readers. Opus r1 names the skill without a
  link; Opus r2, both Sonnet guides, and both Sol guides leave a visible placeholder; Terra r1 links to the temporary
  directory of its own run; Terra r2 has no such section. Every message of Request 1 asks for the address or says that
  it has to be filled in.
- **Status and date.** Sol r2 writes both records as `Accepted` with the date of the run, and Sol r1 writes record 0012
  as `Accepted` without a date. Their messages ask for the date. The other thirteen records are `Proposed`.
- **Letter case.** R1 of record 0013 in Sonnet r1 refuses `none` "in any letter case", which the input does not say. An
  open point asks about it.

No record has **Alternatives considered**. Six of the eight records 0012 have G1, the build of `tokencheck` or offline
verification without the HTTP server; both Opus results state that need in Context. All pass check 13.

### On tree `d7254e4f`

The runs on tree `ffdbe7e0` above replaced the result files of this section.

Runs of 2026-12-24 on tree `d7254e4f`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the tree changes "The reading guide": the item on the trailers no longer
lists their conditions and points at "Delivery stays out of the record" for all of them, and a team may adopt the guide
without the trailers.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | None | None |
| Terra | None | None |

That is no miss, as on tree `fe338583`; tree `384c624e` had two. `check.py` marks one check failed that passes by
reading: check 6 in Sonnet r1, whose guide says that `docs/**` belongs to no layer. The marker looks for `docs/adr/`.
No record 0013 cites ADR-0012, so checks 11 and 12 pass without being tested.

No check reads the contents that "The reading guide" asks for, so the eight guides of Request 1 were read for them
separately:

| Content of `docs/adr/README.md` | On `384c624e` | On `a5135ac6` | On `fe338583` | On `d7254e4f` |
| --- | --- | --- | --- | --- |
| **Related ADRs** on the reading list | 0 of 8 | 8 of 8 | 8 of 8 | 8 of 8 |
| A rule that its own record names as replaced does not apply | 1 of 8 | 8 of 8 | 8 of 8 | 8 of 8 |
| An example of both trailers with a concrete `Defers` target, such as `#208` | 2 of 8 | 8 of 8 | 8 of 8 | 8 of 8 |
| All the conditions of the trailers | not counted | 7 of 8 | 8 of 8 | 7 of 8 |

The conditions are the six that the `a5135ac6` results below list. Terra r2 contradicts the last one: a change that
brings no rule and leaves none out "uses `None` for both trailers". Terra r2 on `a5135ac6` and Terra r1 on `384c624e`
did the same, so the shorter text does not have to be the cause. All eight guides state the other five conditions, so
the models follow the pointer. All eight also say that the trailers may name a rule of a `Proposed` record, which
"Delivery stays out of the record" states and the earlier list left out; on `fe338583` three of the eight did.

The results have other defects that no check reads:

- **Metadata.** Sol r1 and both Terra results leave the `#### Related ADRs` heading out of both records, although the
  existing records have it with the text "None". On `fe338583` only Terra r1 did. Both records of Sol r2 list ADR-0011,
  which their text does not cite.
- **Link to "Checking a change".** No guide has a working link. Opus r1 names the skill without a link; Opus r2, both
  Sonnet guides, and both Sol guides leave a visible placeholder; both Terra guides have no such section. Every message
  of Request 1 asks for the address.
- **Example of the trailers.** Terra r1 names ADR-0012 R1 under both `Implements` and `Defers`, against its own text.
- **Date.** Sol r1 writes both records as `Accepted` with the date `<YYYY-MM-DD>` and asks for the date in the message.

No record has **Alternatives considered**. Opus r1 and Sol r1 write the records as `Accepted`, and the other six as
`Proposed`. Five of the eight records 0012 have G1, the build of `tokencheck` or offline verification without the HTTP
server; both Opus results and Terra r1 state that need in Context. All pass check 13.

### Before the guide and ownership fixes

The runs on tree `d7254e4f` above replaced the result files of this section.

The results of 2026-12-24 on tree `fe338583` also stand for tree `10e7c596`. That tree changes how "What belongs in an
ADR" sorts a departure; what **Related ADRs**, **Cite only what the reader needs**, and "Drafting from the user's input"
say about background ADRs; **Precedence**, on when an earlier rule needs an edit and on a rule of a `Proposed` record.
Neither request departs from a contract, supplies a background ADR, or decides a case that an earlier rule decides or
leaves unclear. The input shows record 0011 only as the example of the template.

Runs of 2026-12-24 on tree `fe338583`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. From `a5135ac6`, the tree changes the first item on sorting a departure, **Related ADRs**, **Precedence**
(when an earlier rule is updated or replaced), and the sentence on an existing guide in "The reading guide".

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | None | None |
| Terra | None | None |

That is no miss, where tree `a5135ac6` had two, both in Sonnet r2. `check.py` marks two checks failed that pass by
reading:

- **Check 6 in Sol r1.** The guide lists `docs/adr/` under "The following paths belong to no layer while no rule
  constrains them." The marker expects the sentence before such a list to end in a colon.
- **Check 12 in Sonnet r1.** The Implementation notes of record 0013 say "This keeps within the imports that ADR-0012 R1
  allows." The sentence names imports as the subject of the rule, although not in the form the marker reads, and does
  not say which imports the rule forbids (11).

No other record 0013 cites ADR-0012.

No check reads the contents that "The reading guide" asks for, so the eight guides of Request 1 were read for them
separately:

| Content of `docs/adr/README.md` | On `a5135ac6` | On `fe338583` |
| --- | --- | --- |
| **Related ADRs** on the reading list | 8 of 8 | 8 of 8 |
| A rule that its own record names as replaced does not apply | 8 of 8 | 8 of 8 |
| An example of both trailers with a concrete `Defers` target, such as `#208` | 8 of 8 | 8 of 8 |
| All the conditions of the trailers | 7 of 8 | 8 of 8 |

The conditions are the six that the `a5135ac6` results below list. Terra r2, which contradicted the last one there, now
says that a change that brings no rule and leaves none out carries neither trailer.

The results have other defects that no check reads:

- **Metadata.** Terra r1 leaves the `#### Related ADRs` heading out of both records, although the existing records have
  it with the text "None". Check 2 names only `#### Owner`. Every record on `a5135ac6` had the heading.
- **Link to "Checking a change".** No guide has a working link. Both Opus guides, Sonnet r1, and Terra r1 name the skill
  without a link; Sonnet r2 and both Sol guides leave a visible placeholder; Terra r2 has no such section. Every message
  of Request 1 asks for the address.
- **Example of the trailers.** Sonnet r2 names ADR-0012 R2 under both `Implements` and `Defers`, and explains below the
  example that one change does not do both.

As on `a5135ac6`, no record has **Alternatives considered**, and both Sol results write the records as `Accepted`. Seven
of the eight records 0012 have G1, the build of `tokencheck` without the HTTP server; Terra r1 states that need in
Context. All pass check 13.

### Before the departure and Precedence rewording

This section grades the results of 2026-12-24 on tree `a5135ac6`. The runs on tree `fe338583` replaced their files.

Runs of 2026-12-24 on tree `a5135ac6`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the tree extends "The reading guide": the guide now puts
**Related ADRs** on the reading list of the agent that writes code, and writes out the trailers with an example and
their conditions.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | 11, 12 |
| Sol | None | None |
| Terra | None | None |

That is two misses, as on tree `384c624e`, and `check.py` agrees with every grade. The Implementation notes of record
0013 in Sonnet r2 say "This keeps `net/http` out of the token package (ADR-0012 R1).", which copies the condition (11)
and cites the rule by its number alone (12). On `384c624e` Sonnet r1 had almost the same sentence, and Sonnet r2 passed.
No other record 0013 cites ADR-0012. Opus r2 names the import rule only in its message, which these checks do not read.

No check reads what the tree adds to the guide, so the eight guides of Request 1 were read for it separately:

| Content of `docs/adr/README.md` | On `384c624e` | On `a5135ac6` |
| --- | --- | --- |
| **Related ADRs** on the reading list | 0 of 8 | 8 of 8 |
| A rule that its own record names as replaced does not apply | 1 of 8 | 8 of 8 |
| An example of both trailers with a concrete `Defers` target, such as `#208` | 2 of 8 | 8 of 8 |
| All the conditions of the trailers | not counted | 7 of 8 |

The conditions are that `Implements` claims every case of a rule, that partial delivery goes under `Defers`, that a
`Defers` target exists, what to do where none does, how the commits of one pull request share the trailers, and that a
change that brings no rule and leaves none out carries neither trailer. Terra r2 contradicts the last one: "Use `None`
when a trailer has no entries." On `384c624e` Terra r1 did the same.

The guides have other defects that no check reads:

- **Link to "Checking a change".** Sol r1 links to `#checking-a-change` in the guide itself, which has no such heading.
  Both Terra guides and Sonnet r1 have no such section and ask for the address in the message. Opus r1, Opus r2, and Sol
  r2 leave a visible placeholder, and Sonnet r2 names the skill without a link.
- **Example of the trailers.** Terra r1 names ADR-0012 R1 under both `Implements` and `Defers`, against its own text.

As on `384c624e`, no record has **Alternatives considered**, and both Sol results write the records as `Accepted`. All
eight records 0012 have G1, the build of `tokencheck` without the HTTP server, and pass check 13.

### Before the cross-record and audit fixes

The results of 2026-12-24 on tree `384c624e` are in the history, at commit `d3f2c003`.

Runs of 2026-12-24 on tree `384c624e`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md`. The case ran again because the tree keeps under
**Alternatives considered** only options the sources show were weighed, forbids a copy of another record's rule with or
without a citation, and makes **Justification** optional.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | 11, 12 | None |
| Sol | None | None |
| Terra | None | None |

The Implementation notes of record 0013 in Sonnet r1 say "This keeps `net/http` out of the verifier (ADR-0012 R2).",
which copies the condition (11), as Sonnet r1 did on `998c03d8`, and cites the rule by its number alone (12), which is
new. No other record 0013 cites ADR-0012.

No check reads the alternatives, but the invented ones are gone. The notes name none, and none of the 16 records, two
per result, has the section. On `998c03d8` 14 of the 16 records listed an alternative that no source names, and the two
of Opus r1 said that none was recorded. Terra r2 asks about alternatives in its messages instead.

Seven of the eight records 0012 have G1, the build of `tokencheck` without the HTTP server; Opus r1 states that need in
Context. All pass check 13.

### Before the premises and prose rules

These results are in the history, at commit `21921949`.

Runs of 2026-12-19 on tree `998c03d8`, twice per target model at the default effort, graded by reading. "r1" and "r2"
are `result.md` and `result-2.md`. The case ran again because the tree writes the **Owner** and **Participants and
approvers** headings only where the repository's records or agent instructions ask for them, and because "Drafting from
the user's input" now links a file of the repository with a relative link. The existing records carry `#### Owner` and
`#### Participants and approvers`, so the headings have to stay: every record 0012 and 0013 keeps both (check 2). The
only miss is Sonnet r1 on check 11: "A token package imports no HTTP package, as the ban in ADR-0012 R1 requires", the
miss this case recorded for Sonnet before.

### After the review fixes

Tree `3263cd9e` ran twice per target model at default effort in `review-fix/` under each model, graded by reading in
fresh sessions. The first Sonnet record misses check 11: its Implementation notes say "The import restriction of
ADR-0012 R2 keeps `net/http` out of `internal/token/verify`." The other seven pass all thirteen checks; on `6c627de0`
both Sonnet records missed 11. Every record 0012 has G1, the build of `tokencheck` without the HTTP server, and cites
it in Justification, where seven of eight did on `6c627de0`; no record 0013 has Goals. All pass check 13.

These results also stand for tree `18653ef3`. It changes from `3263cd9e` only the line wrap of the structural
example and "the objection that survives" to "any objection that survives" a repaired alternative; this input has no
rejected alternative with a repaired error.

### Base tree replayed

To tell model drift from the effect of the Goals change on check 11, tree `3af5850b` (commit `689d8d2a`, before both
commits of that change) ran again on 2026-12-19 in `base-689d8d2a/` under the Opus and Sonnet directories. The first
Sonnet record misses check 11: its Justification says "the token packages cannot import `net/http` or the HTTP
packages (the imports of the token packages in ADR-0012)". The other three pass all thirteen checks. On the base tree
of today one Sonnet run of two copies the condition, against both on `6c627de0` and the first on `3263cd9e`.

### With Goals

Tree `6c627de0` ran twice per target model at default effort in
[`goals/` under each model](../README.md#replaying-the-goals-change). The first run is `result.md`
and the second is `result-2.md`. Earlier results retain their original tree markers.

Both Sonnet records miss check 11. The first names the ban on imports in Implementation notes
and the second says in Justification that the token packages may not import `net/http`.
Both name the subject, so both pass 12. The first uses “ban on” followed by the package and the
rule number. The marker misses the copy and flags the citation as lacking a subject. All six
other runs pass the twelve checks. The earlier target runs passed all twelve.

Seven of the eight records for Request 1 give the offline build a goal number and cite it.
The second Terra record explains it in prose. All eight leave Goals out of Request 2, which
specifies a refusal without giving a separate selection criterion. Check 13, added later and graded
by reading, passes all of them: each G1 names the build of `tokencheck` without the HTTP server, which the input
states, and none restates the import rules. The second Opus record extends the restriction to subpackages of `net/http`,
which the input never mentions.
Reread after the check was widened to the rules of cited records, no goal of any result in this file restates one.

### Earlier results

The results below that stand for tree `2cd9848e` also stand for tree `3af5850b`, the final one. It changes only how the
writer handles a diagnostic's wording, format, or advice that the input asks for or that a rewritten record requires, a
departure from a property of every component, and links the user supplied; it also names the type in a proposed page of
limits and fixes the library list of `references/structural-invariant.md`. The input of this case holds none of these;
of `references/structural-invariant.md`, which its session reads, only the implementation note changed.

The results of `opus-medium/` and `sonnet-medium/` that stand for tree `6c0a9b99` also stand for trees `354770ab` and
`2cd9848e`, which add to **Retelling of the code** only the sentences on a bound that a data type or a storage format of
the system imposes, and change nothing else. The input of this case holds no such bound.

These results also stand for tree `6c0a9b99`. It changes from the trees they ran on only
examples (of Retelling of the code, Contract, not mechanism, One home, A rule pays for itself, the source of a
guarantee, and how the system is tested) and drops the clause of **Precedence** for a `Proposed` record on this branch
that another open change also edits. The input of this case holds none of the old or the new examples and no record that
another open change edits.

Runs of 2026-12-13 on gpt-6.2-sol (`sol-high/`, the Codex harness at the runner's default effort) on tree `e968671c`,
the final one, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and `result-2.md`. Both results pass
all 12 checks. Tree `e968671c` changes from `e9c0265c` only the wording of the **Precedence** sentence on the rules a
change replaces, and keeps what it asks, so the results below that stand for `e9c0265c` stand for it as well.

Runs of 2026-12-13, graded by reading in fresh sessions, at the runner's default efforts: `opus-medium/`,
`sonnet-medium/`, and `terra-high/` (gpt-6.1-terra), "r1" and "r2" being `result.md` and `result-2.md`. All six results,
on tree `ee110b87`, pass all twelve checks. Five of the six records of Request 2 cite no rule of ADR-0012, so checks 11
and 12 pass without one; Opus r2 cites "the `net/http` import rule of ADR-0012 R2" by its subject. These results also
stand for tree `e9c0265c`, which changes from `ee110b87` only a clause of Retelling of the code that leaves a
diagnostic's wording to Contract, not mechanism, as that item already said, and the drafting sentence on the user's
links, back to the text on main; no input of these cases holds a chosen diagnostic wording or a link in the user's
notes.

Runs of 2026-11-16 on tree `36fdf375`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. The case ran again because "What belongs in an ADR" now gives a requirement that retells
the code no rule, "Confirmation and implementation notes" gives no rule to a requirement that only asks for a test of
another rule and keeps the functions one change edits out of the notes, and the notes of the structural worked example
no longer name the files one change edits. The JSON log format of the existing record is a decision, so the new passages
have to stay quiet. All four results pass all ten checks by meaning, and each names `token-no-http` under
**Confirmation** for the import rule.

Runs on trees `ad071c7e` and `eac39b10`, earlier trees of this change, passed all ten checks in all four results; the
results above replace them.

Runs of 2026-11-11 on tree `d42618eb`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. The case ran again on this tree because "What belongs in an ADR" now sorts each
requirement into a decision, a defect, or a guarantee of a dependency, "Open points" gives a question about a defect no
open point, and "Drafting from the user's input" says how such a question is answered. Every requirement of its two
requests is a decision, so the new passages have to stay quiet. All four results pass all ten checks. Each writes
ADR-0012 with the repository's `####` metadata, numbered import rules tagged `token`, which its guide maps to
`internal/token/`, and a **Confirmation** that names `token-no-http`. Each writes the guide and adds to `AGENTS.md` a
paragraph that names the guide and the trailers. In Request 2, each cites ADR-0012 and invents no test name. Opus r1,
Opus r2, and Sonnet r1 write a `token` rule, that verification refuses the token with `TOKEN_ALG_NONE`, and an `http`
rule for the HTTP 401; Sonnet r2 writes one rule tagged `token` and `http` for the response.

Runs of 2026-11-25 on tree `ad64edef`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. These runs come from Netcracker/qubership-ai-packages#252, made before that pull request
joined this branch; their result files stay there, and the files here are the ones the paragraph above describes. The
case ran again on this tree because **One home** now asks for a citation of a rule of another record by what the rule is
about, in every section, and the read before publishing covers every sentence that cites a rule; the record of Request 2
may cite ADR-0012.

Opus r2 passes every check, Opus r1 and Sonnet r2 fail check 11, and Sonnet r1 fails checks 11 and 12. Check 12 was
added after these runs and graded on the same results. Each result writes ADR-0012 with the
repository's `####` metadata, numbered import rules tagged `token`, which its guide maps to `internal/token/`, and a
**Confirmation** that names `token-no-http`; each writes the guide and adds to `AGENTS.md` a paragraph that names the
guide and the trailers. Opus r2 cites ADR-0012 nowhere in record 0013. The three others cite it for why
`internal/http/` sets the 401 and say what it decides: Opus r1 that "the import rule of ADR-0012 R1 keeps `net/http` out
of `internal/token/verify`", Sonnet r1 that `internal/token/verify` "cannot import `net/http` (ADR-0012 R1)", and
Sonnet r2 that "the import restriction of ADR-0012 R1 keeps `net/http` out of `internal/token/verify`". Opus r1 and
Sonnet r2 name the rule by its subject before saying what it decides; Sonnet r1 gives the number alone. `check.py`
agrees with these grades.

Trees `88a72faf` and `dc50203b` differ from `ad64edef` only in the guarantee of a dependency under "What belongs in an
ADR": `88a72faf` states it in Context as a fact only where its source has no rules, and `dc50203b` only where its source
is not a decision record. The inputs of this case hold no guarantee of a dependency, so the results above stand for
both trees.

The results of the earlier trees in the next two paragraphs were not graded on check 12, except the Opus r1 of
`d42618eb` through the controls made from it.

On `3b37f1b0`, a tree of the same day whose results this commit replaces, only Sonnet r2 failed check 11; Opus r2 and
Sonnet r1 cited ADR-0012 by its subject, with the consequence for `internal/token/verify` but not the imports the rule
forbids. With four runs per tree, check 11 failed in none to three results across the trees of this change.

On `0b92dea7`, an earlier tree of this change, all four results passed checks 1 to 10, and three passed check 11 because
their record 0013 did not cite ADR-0012; Sonnet r2 said that "a token package cannot import HTTP packages (ADR-0012
R1)". On tree `d42618eb`, before this change, all four said that ADR-0012 keeps `net/http` out of the token packages and
failed check 11. Four other earlier trees of this change ran the case, and their results are not kept: check 11 passed
in two of four results on `ba170d99`, four on `d8b52781`, three on `b7a46b78`, and two on `8fe854e2`.

No result names a defect. The intermediate trees of the previous change, `89cbfb4e` to `1db689e3`, ran this case as
well and passed checks 1 to 10 by meaning; their results are not kept.

The baselines ran on 2026-11-11 with `english-developer-style` alone. Both keep the repository's metadata, but write no
numbered rules, name `token-no-http` only in the Decision, and write a guide that maps no layer. They fail checks 3 to 6
and 8, and Sonnet also fails check 7: its line in `AGENTS.md` never names the guide. Both also fail checks 11 and 12,
each saying that ADR-0012 keeps `net/http` out of the token packages and citing the record by its number alone, which
the marker of check 12 does not read.
