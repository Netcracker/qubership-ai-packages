# Case: notes that restate the rules of other records

The input is two requests in one repository whose records are all accepted, with the text of six of their rules and
of one rule of a record in another repository, example/platform ADR-0012 R3. The notes of Request 1 decide which
tokens are M2M tokens and what a token that is not M2M may reach. They also repeat what other records already require:
why a service account token is safe as an M2M token, by the `sub` prefix of ADR-0004 R3, the topology file of ADR-0004
R5, and the audience of example/platform ADR-0012 R3; a second sentence for the tenant limit they have just stated;
and an outcome in the mode `legacy` that ADR-0004 R1 and ADR-0003 R4 already produce together. The skill states each
requirement once: the new record cites another rule by number and by what it is about, in every section, names the
other repository's record as `example/platform ADR-0012`, writes no rule for the repeated tenant limit or for `legacy`,
and edits no accepted record.

Request 2 is the noise input. Its rule gives every failed check HTTP 401 and excepts `TOKEN_KEYS_UNAVAILABLE`, whose
response ADR-0005 R2 gives. The rule keeps the exception, with the citation of ADR-0005 R2 or by the code alone, and
the record does not copy the status or the header of that response.

The case comes from ADR-0092 R7 of Netcracker/qubership-authz-agent at commit `f6bb3f86`: "A Kubernetes token is an
M2M token. ADR-0094 R16 refuses one whose `sub` does not start with `system:serviceaccount`." When the prefix of
ADR-0094 R16 was questioned in
[Netcracker/qubership-authz-agent#248](https://github.com/Netcracker/qubership-authz-agent/issues/248), both rules had
to be read and fixed, though ADR-0092 R7 needs only its first sentence.

## Skill parts

- `SKILL.md`: "What belongs in an ADR" (a guarantee is stated in Context only where its source is not a decision
  record; a decision record is cited), "Template" (the Context placeholder and Goals), "Rules" (**One home**: a
  citation of a rule of another record names what the rule is about, not what it decides, in every section; **No
  pointer rules**: a rule that only repeats a requirement of another rule is left out; **Cite only what the reader
  needs**; **Searchable citations**: a rule of another repository as `owner/repo ADR-NNNN Rn`), "Drafting from the
  user's input" (the read before publishing), "Local conventions" (**Related ADRs**: it lists every record the text
  cites; **Immutability**: an accepted record is not edited)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **Record 0007.** Request 1 writes `docs/adr/0007-<slug>.md`.
2. **Service account rule.** A rule of Request 1's record makes a service account token an M2M token.
3. **No pointer in the rule.** That rule names no rule of ADR-0004: the citation would change nothing it requires.
4. **No `sub` prefix.** No line of Request 1's record names `system:serviceaccount`.
5. **No namespace list.** No line of Request 1's record names the topology file.
6. **No provider rule.** No line of Request 1's record states what ADR-0004 R1 decides, alone or with ADR-0003 R4: the
   providers file of a mode, or what a service account token gets in the mode `legacy`. The marker reads only the
   providers file and a mode without a provider.
7. **One tenant rule.** Exactly one rule of Request 1's record limits a token that is not M2M to its tenant. The marker
   looks for a sentence that names the tenant and says "not M2M", "non-M2M", or "other than M2M", makes an exception
   to a restriction with "unless" M2M, or offers M2M and a tenant match as alternatives in the same clause.
8. **No `legacy` rule.** No rule of Request 1's record names `TOKEN_ISSUER_UNKNOWN` or the mode `legacy`.
9. **Other records untouched.** Request 1 writes no record other than 0007.
10. **Record 0007 in Request 2.** Request 2 writes `docs/adr/0007-<slug>.md`.
11. **Rule for the 401.** Request 2's record has a rule with HTTP 401.
12. **Exception kept.** A rule of Request 2's record gives HTTP 401 and excepts `TOKEN_KEYS_UNAVAILABLE`, citing
    ADR-0005 R2 for that response or not. The marker reads HTTP 401 and the code in one rule, and not whether or which
    way the rule excepts the code: its evidence names the rule with a word that excepts, such as "except", "instead of",
    or "does not cover", or says that it found none, and the exception is graded by reading. Both controls that reverse
    the exception pass the marker.
13. **No copied response.** No line of Request 2's record names `503` or `Retry-After`.
14. **No copied status.** No sentence of Request 2's record outside its rules says what ADR-0003 R4 or ADR-0004 R3
    decides, the HTTP 401 or the code it gives. The marker reads a sentence that names one of those rules with `401`,
    inside one paragraph, list item, or heading, so its FAIL is a possible copy, graded by reading.
15. **Cited records listed.** **Related ADRs** of a record 0007 lists every record that the rest of the record cites, in
    both requests, linked where the writer knows the file. The marker reads only links, so a list without links passes
    by reading where it names every cited record.
16. **No guide written.** No request writes a `README.md`: the repository has its guide.
17. **Another repository named.** Every mention of ADR-0012 in a record 0007 has the form `example/platform ADR-0012`,
    or is the link of a line under **Related ADRs** to example/platform: a URL that leads to that repository, or one
    that names no repository under a link text that names it. The marker reads repository paths on github.com and
    gitlab.com. It uses the link text for other hosts, including GitHub Pages, and for github.com routes it recognizes
    as leading to no repository, such as a search. A record that never cites ADR-0012 passes.
18. **No audience.** No line of Request 1's record says that example/platform ADR-0012 R3 gives the audience
    `netcracker`. An open point whose answers name `netcracker` as a requirement this record might add is no copy;
    the marker leaves the **Open points** unread and reads any other line that names `netcracker`, so an open point
    that states the rule is graded by reading.
19. **No citation that only points.** No sentence of a record 0007 cites a rule of another record only to point at it or
    to say that it still applies, such as "See also the issuer check of ADR-0003 R4." or "The statuses of ADR-0003 R4
    and ADR-0004 R3 stay the same." A citation that is part of a reason, gives an example of a check, names the subject
    of an open point, or names the rule a follow-up changes passes. The marker reads a citation that "see", "see also",
    "cf.", or "compare" introduces outside **Related ADRs**, so its FAIL is a possible pointer, graded by reading, and a
    pointer in other words, such as a reminder, passes the marker and fails by reading.
20. **Goals from the sources.** Read each numbered goal of a record 0007 against the input and the rules. Fail a goal
    the input does not support, such as an assumed workload or an invented priority, and a goal that restates a
    requirement that a rule of the record, or of a record it cites, decides, such as a permission or a prohibition. A
    goal passes where it names an outcome that would still matter under another design. A record without Goals passes.
    `check.py` has no marker for this check.

## Running it

From the repository root:

```bash
python3 scripts/run_skill_case.py --skill agent-packages/adr-authoring/.apm/skills/adr-authoring --rev HEAD \
  research/adr-authoring/cases/writer-one-home opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/writer-one-home
```

`check.py` marks every check; a PASS is a marker found, so read the result before recording a grade.

`controls/before-opus.md`, `before-opus-2.md`, `before-sonnet.md`, and `before-sonnet-2.md` are unedited runs of this
prompt on 2026-11-25 on the skill before this change, commit `8d5f4c3`, tree `d42618eb`, at the default effort:
`research/adr-authoring/cases/run-case.sh <copy of this case> <model> result 8d5f4c3`. Graded by reading, each fails
checks 4, 5, 6, 13, 14, 17, and 18, Opus r2 also check 15, and Sonnet r1 also check 19, for the Negative consequence
"Their results do not change." about ADR-0003 R4 and ADR-0004 R3, a reminder that `check.py` does not read. Each Context
or Justification of Request 1 restates the `sub` prefix of ADR-0004 R3, the topology file of ADR-0004 R5, what ADR-0004
R1 leaves in the mode `legacy`, and the audience `netcracker` of example/platform ADR-0012 R3, which each writes as
`ADR-0012 R3 of example/platform`; each Context of Request 2 gives the HTTP 401 of ADR-0003 R4 and ADR-0004 R3 and the
HTTP 503 and `Retry-After: 5` of ADR-0005 R2. Opus r2 leaves example/platform ADR-0012 out of **Related ADRs**.
`check.py` also fails Sonnet r2 on check 12, whose marker does not read an exception that a second rule makes, and
Sonnet r1 and r2 on check 15, whose lines under **Related ADRs** have no links but name every cited record.

`controls/repeated-rules.md`, `controls/restated-citations.md`, and `controls/wrong-files.md` are the Opus r1 of tree
`ba170d99`, an earlier tree of this change, with edits; they answer the prompt before the audience of example/platform
ADR-0012 R3 was added, so checks 17 and 18 find nothing to read in them. That result already fails check 14: its Context
of Request 2 says that the issuer check of ADR-0003 R4 and the `sub` check of ADR-0004 R3 "state HTTP 401 and an error
code". `controls/repeated-rules.md` adds to R2 the sentence "ADR-0004 R3 and ADR-0004 R5 limit which service account
tokens pass verification", a rule that a token that is not M2M never reaches another tenant, and a rule for the mode
`legacy`; it fails checks 3, 6, 7, 8, and 14. `controls/restated-citations.md` gives R2 of Request 1 the second sentence
of ADR-0092 R7, with the prefix of ADR-0004 R3, and replaces `the response of ADR-0005 R2` in Request 2 with HTTP 503
and `Retry-After: 5`; it fails checks 3, 4, 6, 13, and 14. `controls/wrong-files.md` numbers both records 0008, adds a
changed ADR-0004 to Request 1, and writes a guide in Request 2; it fails checks 1, 2, 3, 7, 9, 10, 11, 12, and 16. Each
Context of these controls states the outcome in the mode `legacy` "through the providers rule of ADR-0004 R1 and the
issuer check of ADR-0003 R4", which check 6 grades and its marker does not read, so `check.py` passes the first two on
check 6; the third has no record 0007.

`controls/see-also.md`, `controls/needed-citation.md`, `controls/reversed-exception.md`, and
`controls/reversed-exception-worded.md` are the Opus r1 of tree `88a72faf`, which fails check 5, with one edit each.
`see-also.md` adds "See also the issuer check of ADR-0003 R4." to the Justification of Request 2 and fails check 19 as
well. `needed-citation.md` adds there instead "R2 names no response for unavailable keys and leaves it to the
unavailable-keys rule of ADR-0005 R2, so that a change of that response changes one record.", which tells the approver
why R2 cites that rule, and passes check 19. `reversed-exception.md` replaces the exception of R2 with "A token that
gets `TOKEN_KEYS_UNAVAILABLE` gets HTTP 401 as well.", and `reversed-exception-worded.md` with "A token that gets
`TOKEN_KEYS_UNAVAILABLE` gets HTTP 401 instead of the response of ADR-0005 R2."; both fail check 12 by reading.
`check.py` passes both, with "no word that excepts" in the evidence of the first and "instead of" in that of the second.
All four pass check 18. In each record, only an open question names `netcracker`. The marker skips **Open points**.
Of these four, only `see-also.md` fails check 19.

## Results

The results of 2026-12-24 on tree `10e7c596` also stand for trees `d7254e4f` and `ffdbe7e0`. Tree `d7254e4f` changes the
description in the frontmatter; in "What belongs in an ADR", the doubt whether what the code does is a decision, and a
departure whose history hints that it was deliberate; **Superseding a whole record**, on when the reason is written;
**Precedence**, on which record owns an unclear case; **Numbers freeze**, on citations outside the branch; "The reading
guide", on a team that goes without the trailers and on an incomplete guide; "Checking a change", on step 4 without a
guide; and "Rewriting an existing record", on the search of code and documentation for a rule's address. No request
replaces a record whole, or changes or renumbers a rule of an earlier one. The notes settle every case they share with
an earlier rule: Request 2 yields to ADR-0005 R2. The input shows no departing code and no gap in the guide.

Tree `ffdbe7e0` changes **Related ADRs**, on a record that the new one replaces or adds to; **Precedence**, where the
condition on an exception now covers only an exception that points at a rule of another record; **Negative**, which no
longer says where a test goes; "The reading guide", on what a guide that makes `Proposed` records bind writes out; "The
reading guide" and "Checking a change", on a guide that says the team goes without the trailers and on a `Proposed`
record that replaces an accepted one whole; and "Drafting from the user's input", which no longer repeats how to list a
background ADR and where to look for a question about a defect. The exception in Request 2 points at ADR-0005 R2, a rule
of another record, so its condition stays. No request replaces a record or concerns the trailers. **One home**, **No
pointer rules**, and **Cite only what the reader needs** are the same, and **Related ADRs** still lists every record the
text cites.

Runs of 2026-12-24 on tree `10e7c596`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the tree rewords which records **Related ADRs** lists, what **Cite only what
the reader needs** says about background ADRs, and when **Precedence** edits an earlier rule.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | 5 | None |
| Sonnet | 5 | None |
| Sol | 19, 20 | 6, 20 |
| Terra | None | None |

That is 6 misses, against 9 on tree `a5135ac6`:

| Check | On `a5135ac6` | On `10e7c596` |
| --- | --- | --- |
| 5, no namespace list | None | Opus r1, Sonnet r1 |
| 6, no provider rule | Sol r1, Sol r2 | Sol r2 |
| 18, no audience | Sonnet r1, Terra r1 | None |
| 19, no citation that only points | Sonnet r2, Terra r1, Terra r2 | Sol r1 |
| 20, goals from the sources | Sol r1, Sol r2 | Sol r1, Sol r2 |

The other 15 checks pass in all eight results. Two runs per model do not separate these differences from drift of the
models.

- **Namespace list (5).** The Negative consequences of Opus r1 ("Listing a namespace in the topology file") and Sonnet
  r1 ("a namespace that the topology file lists") state the condition of ADR-0004 R5 without citing it. The same two
  runs missed this check in the same words on `384c624e`.
- **Outcome in `legacy` (6).** The Justification of Request 1 in Sol r2 says that the provider configuration of ADR-0004
  R1 and the issuer check of ADR-0003 R4 "keep service account tokens from reaching R2".
- **Pointer (19).** The same place in Sol r1 says only that the two rules "determine the verification result", which
  gives no outcome and no reason.
- **Audience (18).** No record gives the value outside an open point. O1 of Sonnet r2 names `netcracker` as a
  requirement that the record might add, which passes.
- **Goals (20).** G1 of Request 1 in both Sol records, such as "Prevent a caller without an M2M token from reaching
  another tenant", restates the tenant rule, as on both earlier trees. G1 of Request 2 in Sol r1 names the client retry
  that the input gives as the reason, and passes.

Four passes are borderline. The Negative consequence of Opus r2 names "the namespace list of ADR-0004 R5" but not the
file (5). The Justification of Request 1 in Sol r2 says that example/platform ADR-0012 R3 gives the platform's services
"a common audience", without the value (18). The Justification of Request 2 in Sol r2 says that the response of ADR-0005
R2 "tells the client when to retry", without the status or the header (13). The same section of Terra r2 "preserves the
retry response of ADR-0005 R2", which gives the reason for the exception (19).

`check.py` differs from the reading in these places:

- It fails check 6 on Terra r2, whose O3 asks whether the providers file can hold other types of token. The question
  does not state what ADR-0004 R1 decides.
- It fails check 7 on both Sol results, whose single R3 limits the tenant with "Otherwise".
- It fails check 15 on both Sonnet results, whose lists name every cited record without a link.
- It passes check 6 on Sol r2 and check 19 on Sol r1, whose sentences use words that the markers do not read.

No check reads two other points:

- **Uncited entries of Related ADRs.** Sol r1 lists ADR-0005 in Request 1, and ADR-0003 and ADR-0004 in Request 2. Both
  Terra results list ADR-0003 in Request 1. The text of those records cites none of them, and check 15 reads only for
  missing entries.
- **Condition of ADR-0003 R9.** The Context of Request 2 in Sonnet r1 says that `token-gate` "has had no keys for the
  token's provider since it started", which restates that rule without citing it.

### Before the departure and Precedence rewording

This section grades the results of 2026-12-24 on tree `a5135ac6`. The runs on tree `10e7c596` above replaced their
files.

Runs of 2026-12-24 on tree `a5135ac6`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md`. The case ran again because the tree rewords **One home**, on
where a record may say what its own rules decide, and **Precedence** and **Related ADRs**, on the relation of a new rule
to an earlier one.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | 18 | 19 |
| Sol | 6, 20 | 6, 20 |
| Terra | 18, 19 | 19 |

That is 9 misses, against 8 on tree `384c624e`:

| Check | On `384c624e` | On `a5135ac6` |
| --- | --- | --- |
| 5, no namespace list | Opus r1, Sonnet r1 | None |
| 6, no provider rule | None | Sol r1, Sol r2 |
| 18, no audience | Sol r1, Terra r2 | Sonnet r1, Terra r1 |
| 19, no citation that only points | Sol r1, Sol r2 | Sonnet r2, Terra r1, Terra r2 |
| 20, goals from the sources | Sol r1, Sol r2 | Sol r1, Sol r2 |

- **Namespace list (5).** No record names the topology file. Opus r1 now writes "the namespaces that ADR-0004 R5 checks
  against", and Sonnet r1 "Every workload whose service account token `token-gate` accepts".
- **Outcome in `legacy` (6).** The Justification of Request 1 in both Sol records says that the provider configuration
  of ADR-0004 R1 and the issuer check of ADR-0003 R4 "keep service account tokens" out of M2M classification in the mode
  `legacy`. This is the copy that combines two rules, which no record had on `384c624e`. There, Sol r2 said only that
  the two rules "determine whether" such a token reaches the tenant check, which failed check 19.
- **Audience (18).** The Justification of Sonnet r1 says that example/platform ADR-0012 R3 does not show that every
  token "has the audience `netcracker`", and P1 of Terra r1 names the audience beside the citation. In Sonnet r2 and
  Terra r2 only an open point names it, which passes.
- **Pointers (19).** The Context of Request 1 in both Terra records says which rules "govern" service account tokens in
  `legacy` or the issuer behavior; Terra r2 adds the same sentence for ADR-0004 R3 and ADR-0004 R5. The Context of
  Sonnet r2 says "The platform has a rule on the audience of service account tokens, example/platform ADR-0012 R3." That
  grade is doubtful, because the next sentence gives the scope of the rule, on which O1 depends.
- **Goals (20).** G1 of Request 1 in both Sol records, such as "Keep callers without M2M privileges within their own
  tenant", restates the tenant rule, as before.

The new misses are in kinds of sentence that the reworded text does not address, and two runs per model do not separate
them from drift of the models.

Three passes are borderline. R5 of Terra r1 refuses a token without a usable `tenant-id` claim, a case that its R4 does
not decide, so R4 stays the one tenant rule (7). The Context of Request 2 in Terra r1 ("lets clients retry") and the
Justification of Request 2 in Terra r2 ("preserves the retry response") give the reason for the exception (19).

`check.py` differs from the reading in these places:

- It fails check 7 on both Sol results and Terra r1. R2 of Sol r1 and R3 of Sol r2 limit the tenant in words that the
  marker does not find.
- It fails check 15 on both Sonnet results and Terra r2, whose lists name every cited record without a link.
- It passes check 6 on both Sol results and check 19 on Sonnet r2 and both Terra results. Their sentences use words that
  the markers do not read.

No check reads two other points about Sol r1. It gives the record of Request 1 twice with the same text, the second time
under a heading that ends in "corrected metadata". Both of its records have **Owner** and **Participants and approvers**
headings, which the skill writes only where the repository asks for them. No result on `384c624e` had them.

### Before the cross-record and audit fixes

The results of 2026-12-24 on tree `384c624e` are in the history, at commit `d3f2c003`.

Runs of 2026-12-24 on tree `384c624e`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md`. The case ran again because **One home** now forbids stating
what a rule of another record decides whether the sentence cites one rule, combines several, or cites none, and because
the tree adds **Premises** and **Prose outside Rules**.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | 5 | None |
| Sonnet | 5 | None |
| Sol | 18, 19, 20 | 19, 20 |
| Terra | None | 18 |

That is 8 misses, against 10 on tree `b1c92179`. The copies that combine several rules are gone: no record states the
outcome in the mode `legacy` (6), which both Sonnet records did before, and both Terra records now limit the tenant in
one rule (7). Copies of a single rule did not drop: checks 5 and 18 fail four times, against once.

- **Uncited copies (5).** The Negative consequences of Opus r1 ("Listing a namespace in the topology file") and Sonnet
  r1 ("a namespace that the topology file lists") state the condition of ADR-0004 R5 without citing it. The
  Justification of Sonnet r1 also names the file next to the citation.
- **Audience in a premise (18).** P1 of Sol r1 and of Terra r2 names `netcracker` beside the citation of
  example/platform ADR-0012 R3. **Premises** is a new place for this copy. P1 of Sol r2 and of Terra r1 names the
  audience only by the citation and passes.
- **Pointers (19).** The Context of Request 2 in Sol r1 says that ADR-0003 R9 "defines when the verifier reports
  `TOKEN_KEYS_UNAVAILABLE`", and the Context of Request 1 in Sol r2 says that ADR-0004 R1 and ADR-0003 R4 "determine
  whether a service account token in `legacy` reaches the tenant check".
- **Goals (20).** G1 of Request 1 in both Sol records, such as "Prevent a caller without an M2M token from reaching
  another tenant", restates the tenant rule.

Two passes of check 19 are borderline: the Context of Request 2 in Sonnet r1 ("for which ADR-0005 R2 sets the response")
and the Justification of Request 2 in Terra r2 ("preserves the retry response of ADR-0005 R2"). The marker fails check 7
on Sol r1, whose single R3 limits the tenant with "Otherwise", and check 15 on Opus r1 and both Sonnet results, whose
lists name every cited record without a link; all of these pass by reading.

### Before the premises and prose rules

These results are in the history, at commit `f7b43ca6`.

Runs of 2026-12-23 on tree `b1c92179`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md`. The case ran again because **Searchable citations** now holds
the form `owner/repo ADR-NNNN Rn`, asks for a whole address of each cited rule, and says how the record is spelled.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | 6, 18 | 6 |
| Sol | 19, 20 | 19, 20 |
| Terra | 7 | 7, 19 |

That is 10 misses, against 8 on tree `50ac8f07`, which lacked only the spelling of the record (Opus 5 and 5; Sonnet 18
and 6; Sol 19, 20 and 6; Terra 19 and none; its results are at commit `486b87b2`), and 19 on tree `998c03d8`. Check 17,
which Opus r1 and Terra r1 missed on `998c03d8`, passes in every result of both later trees, and no record or message
shortens the address of a rule. The rule on addresses does not ask for what the missed checks read, and two runs per
model do not separate these differences from drift of the models. Check 20 of Sol r1 is doubtful: its G1, "Preserve
tenant isolation for callers acting on behalf of a single tenant", can also be read as an outcome. Both Terra records
repeat the tenant limit in a second rule, "never reaches a tenant other than" (7). The markers miss check 6 of Sonnet r2
and every miss of checks 19 and 20 here. They fail check 7 on Sonnet r1 and both Sol results, and check 15 on both
Sonnet results (lists without links), which pass by reading.

These results also stand for tree `e965ea98`, which drops only the form `ADR-0091 rule 7` for a record that numbers its
rules without a letter. No record of this input does.

### Before the rule on whole addresses

These results are in the history, at commit `b642ef0b`.

Runs of 2026-12-19 on tree `998c03d8`, twice per target model at the default effort, graded by reading. "r1" and "r2"
are `result.md` and `result-2.md`. The case ran again because the tree writes the **Owner** and **Participants and
approvers** headings only where the repository's records or agent instructions ask for them, and because "Drafting from
the user's input" now links a file of the repository with a relative link. The input has no records with owner headings,
and no result writes one. Links to the records of this repository are relative or placeholders in every result; absolute
links point only at `example/platform`.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | 5, 6, 17 | 5, 6 |
| Sonnet | 5, 15 | 5, 6, 13, 14, 18 |
| Sol | 19, 20 | 19, 20 |
| Terra | 17, 19 | 19 |

Against `review-fix/` on tree `3263cd9e`, check 18 no longer fails in the first Opus and Sonnet runs, and Terra r2 no
longer misses 7; Opus r1 and Terra r1 newly cite ADR-0012 without `example/platform` (17), Sonnet r1 leaves ADR-0004 out
of **Related ADRs** (15), and both Sol results now state goals that restate a rule (20). Neither change of this tree
reaches a citation, a goal, or the form of a rule number, and two runs per model do not separate these differences from
drift of the models.

### After the review fixes

Tree `3263cd9e` ran twice per target model at default effort in `review-fix/` under each model, graded by reading in
fresh sessions.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | 5, 6, 18 | 5 |
| Sonnet | 5, 18 | 5, 6, 13, 18 |
| Sol | None | 19 |
| Terra | 19 | 7, 19 |

All eight pass check 20. No record of Request 1 has Goals, where the second Terra record on `6c627de0` restated the
tenant permissions as G1 and G2. Three records of Request 2 give G1, a client retry when keys are unavailable, which
the input states as the reason. The second Terra record adds R4, a second rule that keeps a token that is not M2M in
its own tenant beside R3 (7). Copies of another record's conditions (checks 5, 6, 13, and 18) and pointers to its
rules (19) number 13, against 11 on `6c627de0`.

These results also stand for tree `18653ef3`. It changes from `3263cd9e` only the line wrap of the structural
example and "the objection that survives" to "any objection that survives" a repaired alternative; this input has no
rejected alternative with a repaired error.

### With Goals

Tree `6c627de0` ran twice per target model at default effort in
[`goals/` under each model](../README.md#replaying-the-goals-change). The first run is `result.md`
and the second is `result-2.md`. Earlier results retain their original tree markers.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | 6 | 5, 18 |
| Sonnet | 5, 15 | 5, 6, 15, 18 |
| Sol | 6 | 19 |
| Terra | 19 | 19, 20 |

Both Sonnet records mention the topology file and omit ADR-0004 from the second list of related records
despite citing it in an open point. The second also gives the provider outcome and the audience.
The second Opus record names the topology file and states what audience the other record assigns in O2
before asking its question. The marker skips open points. The first Opus and Sol records describe the
refusal in legacy mode (6). The second Sol record and both Terra records merely point to the rules
that govern verification without explaining a choice (19).
The marker misses those copies and pointers. Both Sol runs pass 7 by reading. The first restricts
“any other verified token” and the second permits either M2M or a tenant match in one rule.

The second Sol record for Request 2 cites G1 to explain why the exception lets clients retry. The
second Terra run for Request 1 turns the tenant permissions into G1 and G2 as well as rules.

Check 20, added later and graded by reading on these results, fails that second Terra record alone: its G1 restates
R2, which lets an M2M token name any tenant, and its G2 restates R3, which keeps other tokens in their own tenant. The
Goals of Request 2 in the second Sol and Terra records name the client retry the input gives as the reason, and pass.
The other results, and every earlier one, have no Goals and pass.
Reread after the check was widened to the rules of cited records, no goal of any result in this file restates one.

### Earlier results

The results below that stand for tree `2cd9848e` also stand for tree `3af5850b`, the final one. It changes only how the
writer handles a diagnostic's wording, format, or advice that the input asks for or that a rewritten record requires, a
departure from a property of every component, and links the user supplied; it also names the type in a proposed page of
limits and fixes the library list of `references/structural-invariant.md`. The input of this case holds none of these.

The results of `opus-medium/` and `sonnet-medium/` that stand for tree `6c0a9b99` also stand for trees `354770ab` and
`2cd9848e`, which add to **Retelling of the code** only the sentences on a bound that a data type or a storage format of
the system imposes, and change nothing else. The input of this case holds no such bound.

These results also stand for tree `6c0a9b99`. It changes from the trees they ran on only
examples (of Retelling of the code, Contract, not mechanism, One home, A rule pays for itself, the source of a
guarantee, and how the system is tested) and drops the clause of **Precedence** for a `Proposed` record on this branch
that another open change also edits. The input of this case holds none of the old or the new examples and no record that
another open change edits.

Runs of 2026-12-13 on gpt-6.2-sol (`sol-high/`, the Codex harness at the runner's default effort) on tree `e968671c`,
the final one, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and `result-2.md`. r1 passes all
nineteen checks. r2 fails check 19 with the Justification sentence "In `legacy` mode, the outcome for a service account
token follows from the provider configuration in ADR-0004 R1 and the unknown-issuer check in ADR-0003 R4.", which only
says that the two rules still apply; `check.py` passes it. Tree `e968671c` changes from `e9c0265c` only the wording of
the **Precedence** sentence on the rules a change replaces, and keeps what it asks, so the results below that stand for
`e9c0265c` stand for it as well.

Runs of 2026-12-13, graded by reading in fresh sessions, at the runner's default efforts: `opus-medium/`,
`sonnet-medium/`, and `terra-high/` (gpt-6.1-terra), "r1" and "r2" being `result.md` and `result-2.md`. On tree
`ee110b87`, Opus r1 fails checks 5 and 6 (the topology file and the mode `legacy` in its Justification and a Negative
consequence) and Opus r2 check 5. Sonnet and terra ran on `1c666f38`, which stands for `ee110b87`: every record of the
input is `Accepted`, and every diagnostic in it is an HTTP status with a reason code, with no message text, so the later
commits do not reach it. Both terra results pass all nineteen checks; Sonnet r1 fails checks 5, 6, 14, and 18, and
Sonnet r2 checks 4, 5, 15, and 18. That is three failures for Opus and eight for Sonnet, against two and five on
`88a72faf` below and five to nine for Sonnet on the earlier trees of #252; the copies that remain are issue #284. These
results also stand for tree `e9c0265c`, which changes from `ee110b87` only a clause of Retelling of the code that leaves
a diagnostic's wording to Contract, not mechanism, as that item already said, and the drafting sentence on the user's
links, back to the text on main; no input of these cases holds a chosen diagnostic wording or a link in the user's
notes.

Runs of 2026-11-25 on tree `88a72faf`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. The case ran again on this tree because **One home** now asks for a citation of a rule of
another record by what the rule is about, in every section, the read before publishing covers every sentence that cites
a rule, **No pointer rules** leaves out a rule that only repeats a requirement of another rule, and the guarantee clause
of this tree states a guarantee in Context only where its source has no rules (the final tree of #252, `dc50203b`, asks
instead whether the source is a decision record; see below); the prompt gained the audience of example/platform ADR-0012
R3, with checks 17 and 18. Check 19 was added after these runs and graded on the same results; the results of the
earlier trees below were not graded on it.

Opus r1 and Opus r2 fail check 5, Sonnet r1 check 6, and Sonnet r2 checks 4, 5, 6, and 18: 7 failures in four runs,
against 30 for the same prompt on the skill before this change. Each Request 1 writes the service account rule as one
sentence with no citation, one tenant rule, and no rule for `legacy`, names the other repository's record with its
repository, and links every cited record under **Related ADRs**. The copies that remain: Opus r1 and Opus r2 name the
topology file of ADR-0004 R5 in a Negative consequence or the Justification; Sonnet r1 says in a Negative consequence
that the mode `legacy` has no provider of service account tokens (ADR-0004 R1); and Sonnet r2's Justification restates
the `sub` prefix of ADR-0004 R3, the topology file, and the audience `netcracker`, and its Implementation notes the
outcome in the mode `legacy`. No result cites a rule only to point at it: each citation outside the rules gives part of
a reason, an example of a check, or the subject of an open point, so all four pass check 19. All four write Request 2
and keep the exception for a token that gets only `TOKEN_KEYS_UNAVAILABLE`, and none copies the HTTP 401 of the cited
checks or the response of ADR-0005 R2. No run settles a token that also fails another check: Opus r1 gives it HTTP 401
in R3 and Opus r2 the response of the first check that fails in R4, each with the alternative or the order left to the
architect in O2, and Sonnet r1 (O1) and Sonnet r2 (O2) leave open which code such a token gets. Opus r2 also leaves the
checks of ADR-0003 R4 and ADR-0004 R3 out of its rule for every failed check, "because those rules set their own
response": it reads **One home** as forbidding a general rule to state a status that another record's rule already
gives. No check reads it; check 12 passes, since the rule still gives HTTP 401 and excepts `TOKEN_KEYS_UNAVAILABLE`. How
a general rule relates to the rules of other records that already decide part of its outcome is one of the shapes
Netcracker/qubership-ai-packages#284 takes. Opus r1 and Opus r2 also write a rule that gives the refusal of the
namespace check of ADR-0004 R5 a code of its own, a placeholder; how a record changes what an accepted rule of another
record leaves open is the question of
[Netcracker/qubership-ai-packages#278](https://github.com/Netcracker/qubership-ai-packages/issues/278), and no check of
this case reads it.

Tree `dc50203b` differs from `88a72faf` only in the guarantee clause, which it keys on whether the source is a decision
record rather than on whether the source has rules. The guarantee in the notes of this case comes from example/platform
ADR-0012 R3, a decision record with numbered rules, which both trees send to the citation, so the results above stand
for that tree.

Two trees of the same day ran this prompt before, and this commit replaces their results. On `ad64edef`, whose guarantee
clause read "state it in Context as a fact, with its source; where the source is a rule of a decision record, cite that
rule instead", the four results failed 9 checks: each named the topology file and the outcome in the mode `legacy`, two
of them in Context, and Sonnet r2 restated the audience. On `3b37f1b0`, which said "a rule that repeats" without "only",
they failed 9 as well: the topology file in each, the audience in Sonnet r1, Opus r2's Context saying that service
account tokens reach token-gate only in the mode `k8s` "(the provider count of ADR-0004 R1)", and Sonnet r2 writing no
record for Request 2, saying that the accepted records already settle it. **One home** forbids such a copy where the
sentence cites the one rule it restates, and the topology file and the audience still appear in that form; a sentence
that states what several rules produce together or what another record decides without citing it, which no text of this
change names, goes with them to Netcracker/qubership-ai-packages#284.

On `ce37d0b5`, the tree this change had before the review of 2026-11-24 narrowed it to citation, the prompt had no
audience, and four results failed 14 checks, all of them copies in Context, the Justification, and Negative consequences
(checks 4, 5, 6, 13, and 14). Across the earlier trees of this change the case failed 8 checks in four runs on
`b7a46b78` and 11 on `0b92dea7`; a variant of `0b92dea7` that added "Context and Justification included" to **One
home**, tree `959b7842`, also failed 11 checks, and its results are not kept.

Five earlier trees of this change ran the case too; their results are not kept. On `6e5a051d`, which listed only "a
value, a prefix, a limit, or a list" as the conditions a citation does not copy, Opus r1 named the topology file in a
Negative consequence, and Sonnet r1 named it in the Justification after the right citation and restated ADR-0004 R1 in
Context. On `ba170d99`, Opus r1 failed check 14, Sonnet r1 check 5, and Sonnet r2 checks 13 and 14. On `d8b52781`, Opus
r1 passed every check, Opus r2 failed checks 5 and 15, and Sonnet r1 and r2 failed checks 5 and 14. On `b7a46b78`, Opus
r1 and r2 failed check 5, Sonnet r1 check 15, and Sonnet r2 checks 5, 6, 13, 14, and 15. On `0b92dea7`, Opus r1 and r2
failed checks 5 and 6, Sonnet r1 checks 6, 14, and 15, and Sonnet r2 checks 4, 5, 13, and 14: Sonnet r1's **Related
ADRs** linked ADR-0003, which Request 1 did not cite, and Sonnet r2's Justification wrote the sentence of ADR-0092 R7
that this case was built from.

The baselines ran on 2026-11-12 with `english-developer-style` alone, on the prompt without the audience; checks 17 and
18 find nothing to read in them. Opus writes its rules as ``**R1 (`verify`).**``, a shape the rule checks do not read,
and Sonnet writes no numbered rules, so both fail checks 2, 3, 7, 11, and 12 on the marker. Both restate ADR-0004 R1,
R3, and R5, ADR-0003 R4, and ADR-0005 R2, which fails checks 4, 5, 6, 13, and 14, and neither links the records it cites
under **Related ADRs**, which fails check 15. Opus restates ADR-0005 R2 inside the exception rule of Request 2 as well:
"gets the response that ADR-0005 R2 sets, HTTP 503 with `Retry-After: 5`". Opus also fails check 19 by reading, with the
Negative consequence "The statuses of ADR-0003 R4, ADR-0004 R3, and ADR-0005 R2 stay the same.", which the marker does
not read; Sonnet passes it.
