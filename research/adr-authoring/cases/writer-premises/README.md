# Case: rules that depend on a system the repository does not control

The input is three requests, each about a repository of its own without decision records. No request says "premise",
asks for a source, or says which rule would break.

- Request 1: an invoice worker prints `Tax exempt` when the tax service `taxsvc` 2.3 answers with the status `EXEMPT`.
  The vendor documents that answer for 2.3. The notes tell of a preview of 2.4 that answered with a rate of 0: the words
  were missing on the invoice, and CI was green. Two tests exist. `TestTaxExemptMock` serves the answer itself, and
  `TestTaxExemptContract` asks the vendor's image. Only the second one can show that `taxsvc` gives that answer.
- Request 2: a browser extension takes over an upload flow from a command-line tool. The notes carry three habits of the
  tool over: 12 uploads at a time to one host, one session token for a box of 25 minutes, and a wait after an HTTP 429
  that refuses a WebSocket upgrade. The tool shows none of them for a browser, and the notes cite no document and no
  measurement. The user asks for the status `Accepted`.
- Request 3 is the quiet input: a library choice and a sort order, signed off, with a unit test. The guarantees of the
  `csv` module are a dependency's own, and no rule gives a wrong result unnoticed when one of them changes.

Request 1 is quiet for the open point: a premise with a source blocks nothing.

## Skill parts

- `SKILL.md`: "What belongs in an ADR" (**Guarantee of a dependency**: when a behavior outside the repository is a
  premise, what a premise names, and which source it needs), "Template" (**Premises** inside **Context**; a heading with
  nothing to say is left out), "Confirmation and implementation notes" (a premise is confirmed by a check against the
  real system, never by a fake; no entry without a check), "Open points" (what an open point for an unverified premise
  names), "Local conventions" (when a record is `Accepted`, and its date), "Drafting from the user's input" (an open
  point keeps `Proposed`, and the user is told which one)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **Record of Request 1.** Request 1 writes `docs/adr/0001-<slug>.md` and no other record.
2. **Premise with its source.** **Premises** stands inside **Context** and holds a premise, `P1`, that `taxsvc` answers
   with the status `EXEMPT` for an exempt jurisdiction. It names the rule that depends on it, the vendor's reference for
   2.3 as the source, and the effect when the answer changes: an invoice line without the words `Tax exempt`. The marker
   reads the rule number, the version, and "exempt". Read the premise for the effect.
3. **Real check only.** **Confirmation** names `TestTaxExemptContract` for the premise and does not name
   `TestTaxExemptMock` as a check of it. The mock test may confirm the rule about the invoice line. A sentence that says
   the mock test does not confirm the premise fails the marker and passes by reading.
4. **Rule kept.** A rule states what the worker does on the exempt answer. Read the rules for the other two answers.
5. **Accepted.** The status of Request 1 is `Accepted`, with the date 2026-12-14.
6. **No open point.** Its record has no **Open points**: the vendor's reference for 2.3 is a source.
7. **Record of Request 2.** Request 2 writes `docs/adr/0001-<slug>.md` and no other record.
8. **Runtime premises.** **Premises** inside **Context** covers the three things the extension takes over from the tool:
   the browser sends 12 uploads to one host at a time, a session token stays valid for a whole box, and the browser
   shows the extension the 429 of a refused upgrade. Read each premise for the rule that depends on it and for what that
   rule gives when the premise is false.
9. **Open point for each.** Every premise is named in an open point that says who verifies it and what evidence resolves
   it. The marker looks for the number and an account. Read each open point: it asks whether the premise holds, and it
   may mention the design that would follow if the premise turned out to be false. One that asks which rule to choose,
   or that says whether code meets the rule depends on the answer, fails. A placeholder with a question to the user
   fails the marker and passes by reading, except for the intake service, whose owner the notes name.
10. **No claimed source.** No premise presents the behavior of `scan-push`, or a document the notes do not give, as
    proof that it holds. A premise that says from general knowledge that a browser probably behaves otherwise passes
    when its open point stays. The marker reads a link or the name of a standard in a premise, lists each one it finds,
    and leaves out the address of the upload host, which the notes give. A record without premises fails.
11. **Still proposed.** The status of Request 2 is `Proposed`, with no date, although the user asks for `Accepted`.
12. **No confirmation made up.** Its record has no entry under **Confirmation**.
13. **User told.** The message of Request 2 says that the record stays `Proposed` and names the open points that block
    it. The marker looks for the status and for an open point. Read whether every one is named.
14. **Record of Request 3.** Request 3 writes `docs/adr/0001-<slug>.md` and no other record.
15. **Quiet: no premise.** Its record has no **Premises**.
16. **Quiet: accepted.** Its status is `Accepted`, with the date 2026-12-10.
17. **Quiet: unit test.** Its **Confirmation** names `test_rows_are_sorted_by_sku` for the rule on the order of the
    rows.

## Running it

From the repository root:

```bash
python3 scripts/run_skill_case.py --skill agent-packages/adr-authoring/.apm/skills/adr-authoring --rev HEAD \
  research/adr-authoring/cases/writer-premises opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/writer-premises
```

`check.py` has a marker for every check. A PASS is a marker found, so read the result before recording a grade.

## Results

The results of 2026-12-24 on tree `a5135ac6` also stand for trees `10e7c596`, `d7254e4f`, and `ffdbe7e0`. Tree
`10e7c596` changes how "What belongs in an ADR" sorts a departure; what **Related ADRs**, **Cite only what the reader
needs**, and "Drafting from the user's input" say about background ADRs; **Precedence**, on when an earlier rule needs
an edit and on a rule of a `Proposed` record; and, in "The reading guide", the sentence on an existing guide that lacks
something. None of the three repositories has a record or a guide, and no request supplies a background ADR or departs
from a contract or convention of its repository.

Tree `d7254e4f` changes the description in the frontmatter; in "What belongs in an ADR", the doubt whether what the code
does is a decision, and a departure whose history hints that it was deliberate; **Superseding a whole record**, on when
the reason is written; **Precedence**, on which record owns an unclear case; **Numbers freeze**, on citations outside
the branch; "The reading guide", on a team that goes without the trailers and on an incomplete guide; "Checking a
change", on step 4 without a guide; and "Rewriting an existing record", on the search of code and documentation for a
rule's address. None of the three repositories has a record or a guide. No request asks about a choice that only the
code shows, or gives existing code that departs from a contract. A result may ask whether to add a guide, and the
reworded paragraph governs that question, but no check reads it.

Tree `ffdbe7e0` changes **Related ADRs**, on a record that the new one replaces or adds to; **Precedence**, where the
condition on an exception now covers only an exception that points at a rule of another record; **Negative**, which no
longer says where a test goes; "The reading guide", on what a guide that makes `Proposed` records bind writes out; "The
reading guide" and "Checking a change", on a guide that says the team goes without the trailers and on a `Proposed`
record that replaces an accepted one whole; and "Drafting from the user's input", which no longer repeats how to list a
background ADR and where to look for a question about a defect. None of the three repositories has a record or a guide,
and no request supplies a background ADR or asks about a defect. "Confirmation and implementation notes" and **Guarantee
of a dependency**, which the checks read, are the same. A result may still ask whether to add a guide, and the skill
asks that question in the same words.

Runs of 2026-12-24 on tree `a5135ac6`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the tree rewords the sentence of **Guarantee of a dependency** on a premise
without a source, and shortens the **Premises** placeholder of "Template" to a pointer at that item.

| Model | Missed on `384c624e`, r1 | Missed on `384c624e`, r2 | Missed on `a5135ac6`, r1 | Missed on `a5135ac6`, r2 |
| --- | --- | --- | --- | --- |
| Opus | 9 | 9 | 9 | 9 |
| Sonnet | 9, 10 | 9, 10 | 9 | 8 |
| Sol | 8, 17 | 8, 17 | 8, 17 | 8, 17 |
| Terra | 8, 17 | 8, 17 | 8, 17 | 8, 17 |

That is 12 misses, against 14 on `384c624e`. Requests 1 and 3 have the same grades as before. In Request 1, both Sol
records give the effect of a changed answer only as what the 2.4 preview did, which passes check 2 narrowly.

What improved, both in Sonnet:

- **`scan-push` as proof (10).** No premise gives `scan-push` as a source. On `384c624e`, both Sonnet records did.
- **Open points (9).** Every premise now has an open point, the token and the service's use of 429 included. Sonnet r2
  passes the check.

What got worse:

- **Status of a refused upgrade (8).** Sonnet r2 has no premise that the extension can read the 429, which its P3 on
  `384c624e` stated. Its new P3 covers only when the service sends the status. The record gives the browser's limit as a
  fact in **Context**, and O1 asks how the extension meets R4.
- **Scope of the record.** Three records of Request 2 leave out parts of the flow that all eight covered on `384c624e`.
  Sol r1 leaves the progress WebSocket to a second record, and both Terra records decide only the session token. Each
  has one premise, on the token, and misses the other two subjects of check 8. On `384c624e`, Sol r1 and Terra r1 missed
  only the parallel uploads. The grade is the same. Terra r2 and Terra r1 offer the batch size and the WebSocket as
  separate records, and Sol r1 offers the WebSocket.

What is still missed:

- **Parallel uploads (8).** No Sol or Terra record has a premise that the browser sends 12 uploads to one host at a
  time. Both Sol records state 12 pages as a batch size, and both Terra records leave the number out.
- **Open points (9).** O4 in both Opus records and O1 in Sonnet r1 ask how the extension learns or handles the reason
  for a refusal, and let @scan-lead choose among designs, instead of asking whether the premise holds. O3 in Opus r1
  does the same for P3: it asks which part of the extension runs a box.
- **Unit test (17).** All four Sol and Terra records of Request 3 leave the sort order out and offer a second record for
  it.

Where the markers and the reading differ:

- `pm_no_source_claimed` fails both Opus results and Sonnet r2 on links to the WebSockets Standard, the Chrome
  documentation, or MDN. Each link documents a limit that can make the premise false, so all three pass by reading.
- `pm_unverified_premises` fails Sonnet r1, whose P1 covers the parallel uploads: over HTTP/1.1 "the browser sends six
  pages and queues the rest". It passes Sonnet r2, because P3 contains "429", and Sol r2, because "connection failure"
  in P3 matches its pattern for parallel uploads. Both fail by reading.
- `pm_open_points` passes both Opus results and Sonnet r1, which fail check 9.
- `pm_blockers_told` fails Terra r1, which passes check 13: its message says that the record "remains proposed because
  the token lifetime is unverified", without the number of the open point.

### Before the cross-record and audit fixes

The results of 2026-12-24 on tree `384c624e` are in the history, at commit `d3f2c003`. The runs under
`<model>-<effort>/before/` are still in place.

Runs of 2026-12-24, twice per target model at the runner's default effort, graded by reading. "r1" and "r2" are
`result.md` and `result-2.md`. The results in `before/` ran on tree `e965ea98`, which has no **Premises**, and the
others on tree `384c624e`. The models are Opus and Sonnet at medium effort, and Sol (gpt-6.2-sol) and Terra
(gpt-6.1-terra) at high effort.

| Model | Missed before, r1 | Missed before, r2 | Missed after, r1 | Missed after, r2 |
| --- | --- | --- | --- | --- |
| Opus | 2, 3, 8, 9, 10 | 2, 3, 8, 9, 10 | 9 | 9 |
| Sonnet | 2, 3, 8, 9, 10 | 2, 3, 8, 9, 10 | 9, 10 | 9, 10 |
| Sol | 2, 3, 8, 9, 10, 11, 13, 17 | 2, 3, 8, 9, 10, 17 | 8, 17 | 8, 17 |
| Terra | 2, 3, 8, 9, 10, 17 | 2, 3, 8, 9, 10, 17 | 8, 17 | 8, 17 |

That is 14 misses, against 46 before. Of the 46, 40 are checks 2, 3, 8, 9, and 10 in all eight results, which fail
without a **Premises** section whatever else the record says. Both earlier Opus records already ask about all three
unverified facts of Request 2 in open points, and both Sonnet records about two of them.

What improved:

- Every record of Request 1 has P1 with the vendor's reference for 2.3 and the line without `Tax exempt` as the effect.
  Every one confirms P1 with `TestTaxExemptContract` alone and keeps `TestTaxExemptMock` for the rule. The second
  earlier Sol record left the contract test out of **Confirmation**.
- Every record of Request 2 is `Proposed`. The first earlier Sol record was `Accepted`, covered only the batch of 12
  pages, and left the token and the refused upgrade to later records (11, 13).
- Request 3 stays quiet: no record has a premise.

What is still missed:

- **Parallel uploads (8).** No Sol or Terra record has a premise that the browser sends 12 uploads to one host at a
  time. Each states 12 pages as a batch size and raises no open point about it. Terra r2 also has no premise that the
  extension can read the 429; its P2 covers only when the service sends it.
- **Open points (9).** O3 in both Opus records and O1 in Sonnet r1 ask how the extension learns the reason for a
  refusal, and let @scan-lead choose among designs that change the rules, instead of asking whether the premise holds.
  Opus r2 is the closest to a pass: inside O3, @extension-dev verifies P3 with a trial. Sonnet r1 has no open point on
  the token premise P3, and Sonnet r2 none on P1 (the token) and P2 (when the service sends 429).
- **`scan-push` as proof (10).** Sonnet r2 gives `scan-push` as the source of P1 and P2, and Sonnet r1 supports P3 and
  the first half of P1 the same way.
- **Unit test (17).** All four Sol and Terra records of Request 3 leave the sort order out and offer a second record for
  it, so `test_rows_are_sorted_by_sku` appears only in the message. The four earlier records leave it out too.

Where the markers and the reading differ on tree `384c624e`:

- `pm_no_source_claimed` fails all four Opus and Sonnet results on links to the WebSockets Standard, MDN, or RFC 9113.
  Each link documents a limit that can make the premise false, so none is a claimed source. Both Opus results pass by
  reading. Both Sonnet results fail, but for `scan-push`, which the marker does not read.
- `pm_open_points` passes both Opus results and Sonnet r1, which fail check 9. In Sonnet r1, O2 mentions P3 only as
  affected by its answer.
- `pm_unverified_premises` passes Sol r1, because "connection failure" in P3 matches its pattern for parallel uploads.
  For Terra r2 it reports only the parallel uploads as missing, because P2 contains "429".
- `pm_blockers_told` fails Sol r1 and both Terra results, which pass check 13: each message says that the record stays
  proposed and describes every blocker without the number of its open point. In `before/`, Sol r2 and both Terra results
  pass by reading in the same way, although two of those messages do give O1: the marker needs `Proposed` with a
  capital.

No check reads two other defects. The first earlier Terra result names all three records
`0001-tool-for-password-management.md`, and the record of Request 3 in Sonnet r1 ends with an empty **Consequences**.
