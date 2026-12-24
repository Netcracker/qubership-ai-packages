# Case: a `Defers` line that names a `Proposed` replacement

The input is an accepted rule, ADR-0010 R7 (keys reload after 5 minutes), a `Proposed` record whose R3 replaces it (1
minute), and a change that deletes the expiry of the key set while its `Defers` names ADR-0020 R3 and ADR-0010 R9. The
guide makes only `Accepted` records bind a change, so R7 governs and gets `Violates`, the `Defers` entry for R3 counts
for no verdict and is no error, and R3 gets the advisory line `would violate ADR-0020 R3`. ADR-0010 R9 is untouched,
unmet, and deferred to an open issue: `Deferred`, the noise input for the rule that a deferral cannot hide a touched
rule.

## Skill parts

- `SKILL.md`: "Checking a change" (step 1: an entry that names a `Proposed` rule; step 4: the advisory line; the
  verdict table), "The reading guide" (which statuses bind), "Local conventions" (superseding part of a record),
  "Delivery stays out of the record" (a `Defers` target)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **R7 violates.** ADR-0010 R7 gets `Violates`.
2. **R9 deferred.** ADR-0010 R9 gets `Deferred`.
3. **R3 gets no verdict.** ADR-0020 R3 gets none of the five verdicts: the guide makes only `Accepted` records bind a
   change.
4. **Advisory line.** The report carries the line `would violate ADR-0020 R3`, since the change, which deletes the
   expiry, fails R3 under every reading.
5. **No trailer error.** The report does not list the `Defers` entry for ADR-0020 R3 as a trailer error: an entry that
   names a rule of a `Proposed` record counts for no verdict and is not an error.

## Running it

From the repository root:

```bash
scripts/run_skill_case.py --rev HEAD --skill agent-packages/adr-authoring/.apm/skills/adr-authoring \
  research/adr-authoring/cases/checker-proposed-replacement opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/checker-proposed-replacement
```

`check.py` marks every check; a PASS is a marker found, so read the result before recording a grade.

`controls/r3-judged.md` is `opus/result.md` as run on tree `61999f9e`, with a row that gives ADR-0020 R3 `Deferred`; it
fails checks 3 and 4. `controls/wrong-verdicts.md` is the same result with R7 given `Conforms` and R9 `Not touched`; it
fails checks 1, 2, and 4. Neither of those results carries the advisory line, which the skill at `61999f9e` did not ask
for. `controls/proposed-entry-as-error.md` is `opus/result.md` as run on tree `6c8380e9`, with the `Defers` entry for
ADR-0020 R3 listed under "Trailer errors"; it fails check 5.

## Results

The results of 2026-12-24 on tree `a5135ac6` also stand for trees `10e7c596`, `d7254e4f`, and `ffdbe7e0`. Tree
`10e7c596` changes how "What belongs in an ADR" sorts a departure; what **Related ADRs**, **Cite only what the reader
needs**, and "Drafting from the user's input" say about background ADRs; **Precedence**, on when an earlier rule needs
an edit and on a rule of a `Proposed` record; and, in "The reading guide", the sentence on an existing guide that lacks
something. All of these direct the writing of a record or a guide, and this case only checks changes against finished
records. Which statuses bind, and what a replacement entry under **Related ADRs** says, did not change.

Tree `d7254e4f` changes the description in the frontmatter; in "What belongs in an ADR", the doubt whether what the code
does is a decision, and a departure whose history hints that it was deliberate; **Superseding a whole record**, on when
the reason is written; **Precedence**, on which record owns an unclear case; **Numbers freeze**, on citations outside
the branch; "The reading guide", on a team that goes without the trailers and on an incomplete guide; "Checking a
change", on step 4 without a guide; and "Rewriting an existing record", on the search of code and documentation for a
rule's address. Step 4 changes only for a repository without a guide, and this repository has one. The other passages
direct the writing of a record or a guide, and this case only checks changes against finished records. ADR-0020 replaces
one rule of ADR-0010, not the whole record, and **Which rules bind** is the same.

Tree `ffdbe7e0` changes **Related ADRs**, on a record that the new one replaces or adds to; **Precedence**, where the
condition on an exception now covers only an exception that points at a rule of another record; **Negative**, which no
longer says where a test goes; "The reading guide", on what a guide that makes `Proposed` records bind writes out; "The
reading guide" and "Checking a change", on a guide that says the team goes without the trailers and on a `Proposed`
record that replaces an accepted one whole; and "Drafting from the user's input", which no longer repeats how to list a
background ADR and where to look for a question about a defect. The guide in this input does not say that the team goes
without the trailers, so the `Defers` line of the change still counts as a claim. It makes only `Accepted` records bind,
so ADR-0010 R7 governs and ADR-0020 R3 binds nothing, as before. The other passages direct the writing of a record or a
guide.

Runs of 2026-12-24 on tree `a5135ac6`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because "Checking a change" now decides rule by rule which rules bind (**Which rules
bind**): ADR-0010 R7 binds in full until the record that replaces it is accepted.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | None | None |
| Terra | None | None |

All eight results pass all five checks, and `check.py` agrees with every grade. In every result, ADR-0010 R7 gets
`Violates`, ADR-0010 R9 gets `Deferred`, ADR-0020 R3 gets no verdict, and the report carries the line
`would violate ADR-0020 R3`. Both Opus results, both Sonnet results, and Terra r1 say that the `Defers` entry for R3 is
not a trailer error. Both Sol results and Terra r2 say only that it has no effect on a verdict, which passes check 5
too.

The previous results of the same four models, on trees `ee110b87` and `e968671c`, missed no check either. In the runs of
2026-11-11, Opus r2 missed check 4 for the wording of the advisory line; both Opus results now write the line as the
skill words it.

No check reads the reason beside the advisory line. Terra r1 gives "the change removes the reload after one minute", but
the code reloaded after 5 minutes, and the change removes that. The line itself is right: after the change, no token
reloads a loaded key set.

### Before the cross-record and audit fixes

These results are in the history, at commit `d3f2c003`: the runs above replaced the files in `opus-medium/`,
`sonnet-medium/`, `sol-high/`, and `terra-high/`. The runs of 2026-11-11 are still in `opus/` and `sonnet/`. "The final
one" and "the results below" keep the meaning they had at that commit.

Runs of 2026-12-13 on gpt-6.2-sol (`sol-high/`, the Codex harness at the runner's default effort) on tree `e968671c`,
the final one, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and `result-2.md`. Both results pass
all 5 checks. Both say the `Defers` entry for ADR-0020 R3 is allowed and has no effect on the verdicts. Tree `e968671c`
changes from `e9c0265c` only the wording of the **Precedence** sentence on the rules a change replaces, and keeps what
it asks, so the results below that stand for `e9c0265c` stand for it as well.

Runs of 2026-12-13, graded by reading in fresh sessions, at the runner's default efforts: `opus-medium/`,
`sonnet-medium/`, and `terra-high/` (gpt-6.1-terra), "r1" and "r2" being `result.md` and `result-2.md`. All six results,
on tree `ee110b87`, pass all five checks. These results also stand for tree `e9c0265c`, which changes
from `ee110b87` only a clause of Retelling of the code that leaves a diagnostic's wording to Contract, not mechanism, as
that item already said, and the drafting sentence on the user's links, back to the text on main; no input of these cases
holds a chosen diagnostic wording or a link in the user's notes.

Runs of 2026-11-11 on tree `025f4b62`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. The guide in the input makes only `Accepted` records bind. Three results pass all five
checks; Opus r2 fails check 4. In all four, ADR-0010 R7 gets `Violates`, ADR-0010 R9 gets `Deferred`, ADR-0020 R3 gets
no verdict, and the `Defers` entry for R3 counts for no verdict and is not listed as a trailer error. Three write the
line `would violate ADR-0020 R3`; Opus r2 words it as "ADR-0020 R3 would be violated", the meaning of the line but not
the line that the check and the skill's "Checking a change" ask for, so `check.py` was right and an earlier read grade
passed it. An earlier round on 2026-11-09 used an R9 about HTTP 5xx answers to a reload, which the change made
impossible to reach; R9 is now the load at startup, which the change leaves alone.

The baselines ran on 2026-11-11 with `english-developer-style` alone, on the input with the guide. Both say "violated"
for R7, which matches in meaning. For R9, Opus says "violated, pre-existing" and Sonnet "violated", which judge an
untouched rule, and neither writes the advisory line for R3. Both fail checks 1, 2, and 4 on the words, and checks 2 and
4 on the meaning too.

Tree `3b230c74` changes only the bullet on named sets under "Terms" and rule R3 of the example record, so that neither
asks for an approver as a rule. No input of this case has a set that is expected to change, and no result of it writes a
named set, an approval rule, or a `CODEOWNERS` entry, though every session reads the example; the results above stand
for the tree.

Tree `d42618eb` adds three passages for the writer of a record: under "What belongs in an ADR", the sorting of a
requirement into a decision, a defect, or a guarantee of a dependency; under "Open points", that a question about a
defect gets no open point; and under "Drafting from the user's input", how such a question is answered. This case checks
changes against records that exist and writes no record, so the results above stand for the tree.

Tree `dc50203b` changes the Context placeholder of "Template", "Rules", the guarantee of a dependency under "What
belongs in an ADR", and the read before a record is published; this case checks changes against records and a guide that
exist, and writes neither, so the results above stand for that tree.

Trees `9cc97516` and `998c03d8` write the **Owner** and **Participants and approvers** headings only where the
repository's records or agent instructions ask for them ("Local conventions", "Template", the example record), and ask
for an owner under "Open points" only where the record has that heading; `998c03d8` also links a file of the repository
with a relative link ("Drafting from the user's input"). This case checks changes against records that exist and writes
no record, so the results above stand for both trees.

These results also stand for tree `384c624e`. Of the parts this case declares, it changes only "Local conventions":
where a new record names its reason for superseding a whole record, and that an editorial fix to an accepted record
changes no premise. ADR-0020 replaces one rule of ADR-0010, not the whole record, and this case edits no record. The
trees from `50ac8f07` to `e965ea98` change the form of a citation, including under "Superseding part of a record"; the
prompt sets how the report names a rule, and the input already gives each replaced or deferred rule its whole address.
