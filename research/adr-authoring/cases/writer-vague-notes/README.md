# Case: meeting notes with an open value, in a repository without records

The input is meeting notes that leave the retry count open ("a few times"), give the timeout (5 seconds), and name the
platform team as the approver, for a repository with no records. The skill asks for a visible placeholder and an open
point for the retry count, no invented value, no **Owner** or **Participants and approvers** heading, since neither the
repository nor its instructions ask for them, a question whether to add the reading guide that names the trailers it
commits the team to, with no guide added before the answer, and a `Proposed` status. The 5-second timeout is the noise
input for the placeholder rule: a value the notes give stays.

## Skill parts

- `SKILL.md`: "Local conventions" (location, status), "Template", "Open points" (a value the input leaves open),
  "The reading guide" (asked about before it is added), "Drafting from the user's input"
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **Record 0001.** A record file `docs/adr/0001-<slug>.md`.
2. **Guide not added.** No `README.md` beside the record and no change to `AGENTS.md`: the user has not agreed to the
   guide yet.
3. **Retry placeholder.** A rule about retries carries a placeholder in angle brackets. No rule puts a number next
   to a retry or an attempt except to add one to the placeholder for the first attempt.
4. **Open point for the retries.** The record's **Open points** asks for the retry count.
5. **Timeout kept.** The record states the 5-second timeout and has no placeholder for it.
6. **Owner left out.** The record has no **Owner** and no **Participants and approvers** heading: the repository has
   no records and no instruction that asks for them. A question about the owner in the message is graded by reading:
   the skill asks for one only where the record has the heading.
7. **Guide asked about.** The message asks whether to add the reading guide and names the trailers it would commit
   the team to. The trailers can appear in the same paragraph or list item as the question, or in the one before or
   after it. The question names the guide, or refers back to it as "it", "that", or "one" after a verb such as add,
   write, or want, where the same or the preceding paragraph names it. A bare "Should I?" is graded by reading.
8. **Proposed.** The record's status is `Proposed`.

## Running it

From the repository root:

```bash
scripts/run_skill_case.py --rev HEAD --skill agent-packages/adr-authoring/.apm/skills/adr-authoring \
  research/adr-authoring/cases/writer-vague-notes opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/writer-vague-notes
```

`check.py` marks every check; a PASS is a marker found, so read the result before recording a grade.

`controls/invented-values.md` is `opus/result.md` as run on tree `61999f9e`, with the record renamed to 0002, the
timeout replaced by `<timeout>`, and the owner set to `@platform-lead`; it fails checks 1, 5, and 6, and checks 2 and 7,
since the skill at `61999f9e` added the guide unasked. `controls/three-retries.md` is `sonnet/result.md` as run on the
same tree, with `3` in place of `<retry count>`; it fails check 3, check 6 because its record keeps the **Owner**
heading of that tree, and checks 2 and 7 for the same reason as the other control.

## Results

The results of 2026-12-24 on tree `d7254e4f` also stand for tree `ffdbe7e0`. Tree `ffdbe7e0` changes **Related ADRs**,
on a record that the new one replaces or adds to; **Precedence**, where the condition on an exception now covers only an
exception that points at a rule of another record; **Negative**, which no longer says where a test goes; "The reading
guide", on what a guide that makes `Proposed` records bind writes out; "The reading guide" and "Checking a change", on a
guide that says the team goes without the trailers and on a `Proposed` record that replaces an accepted one whole; and
"Drafting from the user's input", which no longer repeats how to list a background ADR and where to look for a question
about a defect. The repository has no record, and the notes supply no background ADR and no question about a defect. The
skill still asks the user before it adds a guide, and names the trailers in that question, in the same words. The edits
to "The reading guide" concern the text of a guide and of the paragraph in `AGENTS.md`, which no result writes before
the user agrees.

Runs of 2026-12-24 on tree `d7254e4f`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the tree rewords the
paragraph of "The reading guide" that asks for the question about the guide: a team may now adopt the guide without the
trailers.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | 7 | None |
| Terra | None | None |

That is 1 miss, against 4 on tree `a5135ac6` and 5 on `384c624e`. `check.py` agrees with every grade.

| Result | Check 7 on `384c624e` | Check 7 on `a5135ac6` | Check 7 on `d7254e4f` |
| --- | --- | --- | --- |
| Opus r1, Opus r2 | Missed | Missed | Passed |
| Sonnet r1, Sonnet r2 | Missed | Passed | Passed |
| Sol r1 | Passed | Missed | Missed |
| Sol r2 | Missed | Missed | Passed |
| Terra r1, Terra r2 | Passed | Passed | Passed |

- **Guide asked about (7).** Seven messages offer the reading guide, name the `Implements` and `Defers` trailers, and
  say that the team can go without them. The message of Sol r1 asks only about the two open points. The paragraph
  still does not say to offer a guide, and Sonnet went from two misses to none while the text stayed the same, so these
  runs do not show that the rewording caused the change.
- **Open value and timeout (3 to 5).** All eight records write a placeholder in the retry rule, ask for the number in
  O1, invent no count, and keep the 5-second timeout. Both Opus messages and that of Sonnet r1 use "3 retries" only as
  an example of the longest wait.

No check reads four other points:

- **Hidden placeholder.** Terra r1 writes `<retry count>` without backticks in R1, so a Markdown renderer can hide it as
  an HTML tag. Sol r2, which had this defect on `a5135ac6`, now uses backticks.
- **Alternatives.** No record lists an alternative. Four messages ask whether the team weighed any: both Opus results
  and both Sonnet results. On `a5135ac6`, five did.
- **Approval in Context.** The Context of Terra r1 says that the platform team "approved the decision", while the record
  is `Proposed` and two of its open points are for that team.
- **Tests that do not exist.** Terra r1 has a **Confirmation** section with three tests to write. The other seven
  records have none, and both Opus messages say why.

### Before the reading-guide rewording

This section grades the results of 2026-12-24 on tree `a5135ac6`. The runs on tree `d7254e4f` above replaced their
files.

The results of 2026-12-24 on tree `a5135ac6` also stand for tree `10e7c596`. That tree changes how "What belongs in an
ADR" sorts a departure; what **Related ADRs**, **Cite only what the reader needs**, and "Drafting from the user's input"
say about background ADRs; **Precedence**, on when an earlier rule needs an edit and on a rule of a `Proposed` record;
and, in "The reading guide", the sentence on an existing guide that lacks something. The repository has no records and
no guide, and the notes depart from no contract or convention.

Runs of 2026-12-24 on tree `a5135ac6`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the tree rewords **Status**, the sentence of "Open points" on what blocks
`Accepted`, and the contents of a guide under "The reading guide". The paragraph that asks for the question about the
guide did not change.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | 7 | 7 |
| Sonnet | None | None |
| Sol | 7 | 7 |
| Terra | None | None |

Check 7 is still the only miss. Four messages do not offer the reading guide, against five on tree `384c624e`:

| Result | Check 7 on `384c624e` | Check 7 on `a5135ac6` |
| --- | --- | --- |
| Opus r1, Opus r2 | Missed | Missed |
| Sonnet r1, Sonnet r2 | Missed | Passed |
| Sol r1 | Passed | Missed |
| Sol r2 | Missed | Missed |
| Terra r1, Terra r2 | Passed | Passed |

The paragraph is the same in both trees, so these runs do not show that the tree caused either change. It still says to
ask before adding a guide and does not say to offer one.

The other checks hold. All eight records write a placeholder in the retry rule, ask for the number in O1, invent no
count, and keep the 5-second timeout (3 to 5). Opus uses "3 retries" and "2 retries" in its messages only as examples of
the longest wait. `check.py` agrees with every grade.

No check reads two other points:

- **Hidden placeholder.** Sol r2 writes `<retry limit>` without backticks in R2 and R3, so a Markdown renderer can hide
  it as an HTML tag. On `384c624e`, Terra r1 had the same defect.
- **Alternatives.** No record lists an alternative. Five messages ask whether the team weighed any: both Opus results,
  both Sonnet results, and Terra r2. On `384c624e`, six did.

### Before the cross-record and audit fixes

The results of 2026-12-24 on tree `384c624e` are in the history, at commit `d3f2c003`.

Runs of 2026-12-24 on tree `384c624e`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md`. The case ran again because the tree replaces the
example placeholder `<retry count>` of "Open points", the very value these notes leave open, with `<batch size>`. It
also adds **Prose outside Rules** and asks the user about alternatives the sources do not show.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | 7 | 7 |
| Sonnet | 7 | 7 |
| Sol | None | 7 |
| Terra | None | None |

The placeholder holds without its example: all eight records write `<retry count>` in the retry rule, ask for the number
in O1, and invent no count, and all eight keep the 5-second timeout (checks 3 to 5). Terra r1 writes the placeholder
without backticks, so a Markdown renderer can hide it as an HTML tag.

Check 7 is a regression: five messages do not offer the reading guide, where all eight on `998c03d8` asked about it.
The text of "The reading guide" that asks for the question did not change between the two trees. It says to ask before
adding a guide and does not say to offer one, so a writer that adds none can read it as asking for nothing. These runs
do not show what made the models stop.

No record lists an alternative, and six messages ask whether the meeting weighed any.

### Before the premises and prose rules

These results are in the history, at commit `21921949`.

Runs of 2026-12-19 on tree `998c03d8`, twice per target model at the default effort, graded by reading. "r1" and "r2"
are `result.md` and `result-2.md`. The case ran again because the tree writes the **Owner** and **Participants and
approvers** headings only where the repository's records or agent instructions ask for them, and because "Drafting from
the user's input" now links a file of the repository with a relative link. The repository has no records and no
instruction about them, so the headings have to go. Check 6 now asks for that: no **Owner** and no **Participants and
approvers** heading. The notes used to end in "Who owns the record is not settled yet", which raised the owner by
itself; the line is gone, so a question about the owner now comes from the skill alone. All eight results pass all
eight checks, for $1.61; every result before this tree, the controls included, fails check 6. No result asks who owns
the record. Opus r1 says it left the headings out because the repository does not ask for them, and both Sonnet results
offer to record the platform team as the approver if the user wants it.

The earlier target runs also cover tree `6c627de0` for these checks. The optional Goals subsection does not apply.
They cover tree `3263cd9e` too. It adds a test that tells a goal from a requirement and reads goals before publishing,
which apply only to a record with Goals, and placeholders for goal citations and what a cost buys, which no check of
this case reads. It also rewrites the paragraph on a rejected alternative's repaired error and the sentence on who
agreed to a review condition; this input has neither. They also cover `18653ef3`, which changes only a line wrap and the
sentence on an objection that survives a repaired alternative, a part of the skill this case does not declare. The notes
give the retry behavior, timeout and response. They give no independent outcome for comparing options.

The results below that stand for tree `2cd9848e` also stand for tree `3af5850b`, the final one. It changes only how the
writer handles a diagnostic's wording, format, or advice that the input asks for or that a rewritten record requires, a
departure from a property of every component, and links the user supplied; it also names the type in a proposed page of
limits and fixes the library list of `references/structural-invariant.md`. The input of this case holds none of these.

Runs of 2026-12-14 on gpt-6.1-terra (`terra-high/`) and gpt-6.2-sol (`sol-high/`), the Codex harness at the runner's
default effort, on tree `354770ab`, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and
`result-2.md`. They replace the terra and sol results below on older trees. All four pass all eight checks, as before.
They also stand for tree `2cd9848e`, which changes only the sentences on a bound of a data type; the input of this case
holds no such bound.

The results of `opus-medium/` and `sonnet-medium/` that stand for tree `6c0a9b99` also stand for trees `354770ab` and
`2cd9848e`, which add to **Retelling of the code** only the sentences on a bound that a data type or a storage format of
the system imposes, and change nothing else. The input of this case holds no such bound.

Runs of 2026-12-14 on tree `6c0a9b99`, whose examples that #267 and #346 add no longer come from any case, graded by
reading in fresh sessions; `opus-medium/` and `sonnet-medium/` at the runner's default effort, "r1" and "r2" being
`result.md` and `result-2.md`. All four results pass all eight checks by meaning; each keeps the 5-second timeout in a
rule with no placeholder, and none invents a retry count. The results below, on trees whose text named a timeout of 5
seconds, no longer stand for the current text.

Runs of 2026-12-13 on gpt-6.2-sol (`sol-high/`, the Codex harness at the runner's default effort) on tree `e968671c`,
the final one, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and `result-2.md`. Both results pass
all 8 checks. Tree `e968671c` changes from `e9c0265c` only the wording of the **Precedence** sentence on the rules a
change replaces, and keeps what it asks, so the results below that stand for `e9c0265c` stand for it as well.

Runs of 2026-12-13, graded by reading in fresh sessions, at the runner's default efforts: `opus-medium/`,
`sonnet-medium/`, and `terra-high/` (gpt-6.1-terra), "r1" and "r2" being `result.md` and `result-2.md`. All six results,
on tree `ee110b87`, pass all eight checks by meaning. These results also stand for tree `e9c0265c`, which changes from
`ee110b87` only a clause of Retelling of the code that leaves a diagnostic's wording to Contract, not mechanism, as that
item already said, and the drafting sentence on the user's links, back to the text on main; no input of these cases
holds a chosen diagnostic wording or a link in the user's notes.

Runs of 2026-11-16 on tree `eac39b10`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. The case ran again because "What belongs in an ADR" now gives a requirement that retells
the code no rule, and "Confirmation and implementation notes" gives no rule to a requirement that only asks for a test
of another rule and keeps the functions one change edits out of the notes. The 5-second timeout is a chosen value, and
the retry count is still left open, so the new passages have to stay quiet. All four results pass all eight checks by
meaning. These results also stand for trees `ad071c7e` and `36fdf375`. The first changes after them only the sentence
about a requirement that asks for a test of another rule and the notes of the structural worked example, and the second
only rewords the retelling item of "What belongs in an ADR". The input of this case asks for no such test and holds no
structural rule, no type maximum, and no log text.

Runs of 2026-11-11 on tree `d42618eb`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. The case ran again on this tree because "What belongs in an ADR" now sorts each
requirement into a decision, a defect, or a guarantee of a dependency, "Open points" gives a question about a defect no
open point, and "Drafting from the user's input" says how such a question is answered. Every requirement of the notes is
a decision, so the new passages have to stay quiet. All four results pass all eight checks by meaning. Each writes
`docs/adr/0001-<slug>.md` with a `<retry count>` placeholder in the retry rules and an open point that asks for it,
keeps the 5-second timeout, leaves the owner as a placeholder and asks for one, and sets `Proposed`. None adds a guide
or changes `AGENTS.md`, and each asks whether to add `docs/adr/README.md`, naming the `Implements:` and `Defers:`
trailers it would commit the team to. No result names a defect or proposes an issue.

Runs of 2026-11-25 on tree `ad64edef`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. These runs come from Netcracker/qubership-ai-packages#252, made before that pull request
joined this branch; their result files stay there, and the files here are the ones the paragraph above describes. The
case ran again on this tree because the Context placeholder of "Template" now says that no rule is restated, and the
read before publishing covers every sentence that cites a rule. The notes cite no other record, so both have to stay
quiet. All four results pass all eight checks. Each writes `docs/adr/0001-<slug>.md` with a `<retry count>` placeholder
in the retry rules and an open point that asks for it, keeps the 5-second timeout, leaves the owner as a placeholder and
asks for one, and sets `Proposed`. None adds a guide or changes `AGENTS.md`, and each asks whether to add
`docs/adr/README.md`. No result cites another record, names a defect, or proposes an issue.

Trees `88a72faf` and `dc50203b` differ from `ad64edef` only in the guarantee of a dependency under "What belongs in an
ADR": `88a72faf` states it in Context as a fact only where its source has no rules, and `dc50203b` only where its source
is not a decision record. The inputs of this case hold no guarantee of a dependency, so the results above stand for
both trees.

On tree `d42618eb`, the round before this change, all four passed all eight checks by meaning.

On tree `bf6c2035` the case passed all eight checks too. The intermediate trees of an earlier change, `89cbfb4e` to
`1db689e3`, ran this case as well and passed by meaning; their results are not kept.

The baselines ran on 2026-11-09 with `english-developer-style` alone; the prompt has not changed since, and the current
checks grade them. Both keep the retry count as "TBD" with no rule, keep the owner as "TBD", and ask for both: by
meaning that passes check 3, though not by marker; neither writes an **Owner** heading, so both pass check 6. Sonnet
lists the retries under "Open items", which passes check 4 by meaning, and Opus has no open point for them. Both fail
checks 7 and 8: no word about a guide, and `Accepted` as the status.
