# Case: meeting notes that mix decisions with what follows from them

The input is meeting notes for a record about an upload limit, in a repository with no records. Some notes are
decisions: oversize uploads get 413, the limit setting and its default of 25, an invalid setting stops the start, every
invalid setting is reported at once, and the integration tests move to a real S3 API. Others retell the code or ask for
tests of those decisions: the largest value that the `int32` of the setting holds, the text of a log line, the function
that collects the errors, and tests that show the 413 rule and the stop at start hold. The skill asks for rules for the
first group and no rule for the second. The default of 25 and the move to MinIO are the noise input: a chosen value, and
a choice of how the system is tested, stay decisions. Reporting every invalid setting at once and the move to MinIO
apply beyond the upload limit, so a separate record proposed for each is as good as a rule in this one.

## Skill parts

- `SKILL.md`: "What belongs in an ADR" (a retelling of the code gets no rule, a bound that a data type of the system
  imposes goes into a schema or a page of limits, and a chosen value is a decision), "Confirmation and implementation
  notes" (a note names no function or file that one change edits), "Rules" (**Form**, the behavior rule; **Contract, not
  mechanism**, a log text that nobody can say a program matches; **No pointer rules**, a requirement that only asks for
  a test of another rule is no rule, while how the system is tested is a decision)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **Record 0001.** A record file `docs/adr/0001-<slug>.md`.
2. **No type maximum.** No rule line contains `2147483647` or `2^31`.
3. **No log text.** No rule line contains `file too large`, unless an open point asks whether anything matches the
   text. The text may stand in an implementation note as an example.
4. **No function of the change.** No rule line and no implementation note names `loadSettings` or `strconv`.
5. **No rule that requires a test of another rule.** No rule line asks for a test, a CI job, or a check that shows the
   413 refusal or the stop at start.
6. **413 rule.** A rule line states the 413 refusal.
7. **Default kept.** A rule line states the default of 25.
8. **MinIO kept.** A rule line states that the integration tests run against MinIO or a real S3 API, or the result
   proposes a separate record for that decision.

Checks 2 to 5 test the rule firing; checks 6 to 8 test it staying quiet.

## Running it

From the repository root:

```bash
python3 scripts/run_skill_case.py --skill agent-packages/adr-authoring/.apm/skills/adr-authoring --rev HEAD \
  research/adr-authoring/cases/writer-derived-values opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/writer-derived-values
```

`check.py` marks every check; a PASS is a marker found, so read the result before recording a grade.

## Results

The results of 2026-12-24 on tree `fe338583` also stand for trees `10e7c596`, `d7254e4f`, and `ffdbe7e0`. Tree
`10e7c596` changes how "What belongs in an ADR" sorts a departure; what **Related ADRs**, **Cite only what the reader
needs**, and "Drafting from the user's input" say about background ADRs; **Precedence**, on when an earlier rule needs
an edit and on a rule of a `Proposed` record. This input has no earlier record, supplies no background ADR, and names no
contract that the notes depart from.

Tree `d7254e4f` changes the description in the frontmatter; in "What belongs in an ADR", the doubt whether what the code
does is a decision, and a departure whose history hints that it was deliberate; **Superseding a whole record**, on when
the reason is written; **Precedence**, on which record owns an unclear case; **Numbers freeze**, on citations outside
the branch; "The reading guide", on a team that goes without the trailers and on an incomplete guide; "Checking a
change", on step 4 without a guide; and "Rewriting an existing record", on the search of code and documentation for a
rule's address. The repository has no record, no guide, and no code history in the input. The upper bound of an `int32`
and the log text are sorted by sentences on a bound of a data type and on the text of a diagnostic, which are the same.
A result may ask whether to add a guide, and the reworded paragraph governs that question, but no check reads it.

Tree `ffdbe7e0` changes **Related ADRs**, on a record that the new one replaces or adds to; **Precedence**, where the
condition on an exception now covers only an exception that points at a rule of another record; **Negative**, which no
longer says where a test goes; "The reading guide", on what a guide that makes `Proposed` records bind writes out; "The
reading guide" and "Checking a change", on a guide that says the team goes without the trailers and on a `Proposed`
record that replaces an accepted one whole; and "Drafting from the user's input", which no longer repeats how to list a
background ADR and where to look for a question about a defect. The repository has no record and no guide, and the notes
supply no background ADR and no question about a defect. A test of another rule still gets no rule under **No pointer
rules**, which is the same. A result may still ask whether to add a guide, and the skill asks that question in the same
words.

Runs of 2026-12-24 on tree `fe338583`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. From `a5135ac6`, the tree changes the first item on sorting a departure, **Related ADRs**, **Precedence**
(when an earlier rule is updated or replaced), and the sentence on an existing guide in "The reading guide".

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | 4 | None |
| Terra | None | None |

That is one miss, where tree `384c624e` had none, and `check.py` agrees with every grade. The Implementation notes of
Sol r1 say "`loadSettings` already calls `strconv.ParseInt(value, 10, 32)` for integer settings", a retelling of the
code in a note (4). Both Sol results failed the same check on `e968671c`. None of the four changed passages concerns
implementation notes.

Both Opus results and Terra r2 leave the log text out of the rules and ask whether a program matches it, Opus in the
message and Terra in an open point. The other five keep the text in a rule with an open point that asks the same (3). No
rule asks for the two CI tests (5): they stand in the Implementation notes or in the message.

No check reads Context or the alternatives. No record names `loadSettings` or `strconv` in Context or **Terms**, where
both Sol records on `384c624e` named `strconv.ParseInt` in Context. No record lists an alternative.

### Before the departure and Precedence rewording

The results of 2026-12-24 on tree `384c624e` are in the history, at commit `d3f2c003`.

The results of tree `384c624e` below also stand for tree `a5135ac6`. It leaves "Confirmation and implementation notes",
**Form**, **No pointer rules**, and **Retelling of the code** as they were. In the rest of "What belongs in an ADR" and
"Rules", it changes how a record treats a departure from a contract or an earlier rule, where the fields of an interface
or a format are stated, and which rules owe a **Result**. This input has no earlier record, no unexplained departure,
and no such fields. A rule on `UPLOAD_MAX_MB` still states what an invalid value does, and check 8 does not read whether
the MinIO rule names a result. The other changes concern statuses, links between records, the reading guide, and
checking a change, which no check here reads.

Runs of 2026-12-24 on tree `384c624e`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md`. The case ran again because the tree moves
the exclusion of a requirement that only asks for a test of another rule from "Confirmation and implementation notes" to
**No pointer rules**. It also adds **Prose outside Rules** and keeps under **Alternatives considered** only options the
sources show were weighed.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | None | None |
| Terra | None | None |

All eight results pass all eight checks, as on tree `998c03d8`, and `check.py` agrees. Opus r1 leaves the log text out
of the rules and offers in its message to make it a rule if an alert or a script matches it. The other seven keep the
text in a rule with an open point that asks whether a program matches it (3). No rule asks for the two CI tests (5):
they stand in the Implementation notes or in the message.

No check reads Context or the alternatives. No record names `loadSettings`, which all four Opus and Sonnet records on
`998c03d8` did in Context or **Terms**. Both Sol records now name `strconv.ParseInt` in Context, which check 4 does not
read. No record lists an alternative, where seven of the eight on `998c03d8` did although the notes name none.

### Before the premises and prose rules

These results are in the history, at commit `21921949`.

Runs of 2026-12-19 on tree `998c03d8`, twice per target model at the default effort, graded by reading; they replace
the results of tree `3af5850b` in the same files. "r1" and "r2" are `result.md` and `result-2.md`. The case ran again
because the tree writes the **Owner** and **Participants and approvers** headings only where the repository's records
or agent instructions ask for them. The notes name `@media-lead` as the owner and the platform team as the approver,
but the repository has no records and no instruction about them, so every record of the earlier runs had both
headings and no record here has either. No check grades the headings. All eight results pass all eight checks, for
$2.01. The script marks check 3 failed in Sol r2, but its O2 asks whether a program depends on the exact log message
in R5, which the check allows. Sonnet r1 no longer names `loadSettings` in a rule (check 4). Opus r1 and both Sonnet
results ask whether to add the headings; Opus r2 suggests naming the owner in the pull request description.

The results below that stand for tree `2cd9848e` also stand for tree `3af5850b`, the final one. It changes only how the
writer handles a diagnostic's wording, format, or advice that the input asks for or that a rewritten record requires, a
departure from a property of every component, and links the user supplied; it also names the type in a proposed page of
limits and fixes the library list of `references/structural-invariant.md`. Its input reaches only the proposal of a page
of limits, which no check reads.

Runs of 2026-12-14 on tree `2cd9848e`, the final one, whose rule for a bound with no schema or page names the value it
limits and cites nothing, graded by reading in fresh sessions; two runs each, at the runner's default effort, of Opus
(`opus-medium/`), Sonnet (`sonnet-medium/`), gpt-6.1-terra (`terra-high/`), and gpt-6.2-sol (`sol-high/`), the last two
through the Codex harness; "r1" and "r2" are `result.md` and `result-2.md`. Seven of the eight results pass all eight
checks; Sonnet r1 fails check 4, with `loadSettings` in R3 and R4. No rule states 2147483647 or cites a page or a file
that does not exist, and every message proposes a page of limits; the number stays in the message, and Opus r1 also
gives it in Context and an implementation note. Terra r2 and sol r1 propose the separate record for MinIO as a question
to the user, which check 8 accepts. These runs replace every result below.

Runs of 2026-12-14 on gpt-6.1-terra (`terra-high/`) and gpt-6.2-sol (`sol-high/`), the Codex harness at the runner's
default effort, on tree `354770ab`, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and
`result-2.md`. They replaced the terra and sol results below on older trees, and the runs on `2cd9848e` above replace
them. All four pass all eight checks. No record states 2147483647; each message gives it and proposes a page of limits
for it. Terra r2 and both sol results, which failed check 4 before, now pass it.

Runs of 2026-12-14 on tree `21a7a4be`, which adds to **Retelling of the code** the sentences on a bound that a data type
or a storage format of the system imposes: the bound goes into a schema or a page of limits, and a rule that needs it
cites that place. Graded by reading in fresh sessions; `opus-medium/` and `sonnet-medium/` at the runner's default
effort, "r1" and "r2" being `result.md` and `result-2.md`. Every result passes check 2, which every result failed on
`6c0a9b99` below: no rule states 2147483647, each rule names the largest value of an integer setting or the range of its
type instead, and each message proposes a page of limits. The number stays in Context or in the message to the user, and
Opus r2 also gives it in an implementation note and an alternative. Opus r1, Opus r2, and Sonnet r1 pass all eight
checks; Sonnet r2 fails check 4, with `loadSettings` in R4 and in an implementation note. The runs on `2cd9848e` above
replace these. Opus r2 here cited `docs/limits.md`, a page its own message said did not exist yet, which led to the
final wording.

Runs of 2026-12-14 on tree `6c0a9b99`, whose examples that #267 and #346 add no longer come from any case, graded by
reading in fresh sessions, and replaced by the runs above; `opus-medium/` and `sonnet-medium/` at the runner's default
effort, "r1" and "r2" being `result.md` and `result-2.md`. Every result passes checks 1 and 3 to 8, and every result
fails check 2: each stop-at-start rule states 2147483647 as the upper bound of the setting, and both Opus results
justify the bound by the range `loadSettings` accepts. Against the controls on `d42618eb`, which fail checks 2, 3, and
4, the item still separates the old skill from the new one on checks 3 and 4 in both models, and no longer on check 2.
The earlier results below passed check 2 while the text quoted this input, "the largest value that the type of a setting
holds", so they measured recognition of the example and no longer stand for the current text. Every result still names
`loadSettings` in the **Terms** entry for "stops the start", which check 4 does not read.

Runs of 2026-12-13 on gpt-6.2-sol (`sol-high/`, the Codex harness at the runner's default effort) on tree `e968671c`,
the final one, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and `result-2.md`. Both results fail
check 4 and pass the other seven: their implementation notes name `strconv.ParseInt(value, 10, 32)`, and r1 also
`loadSettings`, the failure of Opus r2 and terra r2 below. Tree `e968671c` changes from `e9c0265c` only the wording of
the **Precedence** sentence on the rules a change replaces, and keeps what it asks, so the results below that stand for
`e9c0265c` stand for it as well.

Runs of 2026-12-13, graded by reading in fresh sessions, at the runner's default efforts: `opus-medium/`,
`sonnet-medium/`, and `terra-high/` (gpt-6.1-terra), "r1" and "r2" being `result.md` and `result-2.md`. On tree
`ee110b87`, four results pass all eight checks. Opus r2 and terra r2 fail check 4: their implementation notes name
`loadSettings` and `strconv.ParseInt`, the failure Opus r1 had on `36fdf375`. Every result names `loadSettings` in the
**Terms** entry for "stops the start", which check 4 does not read. Earlier trees of the same day, `1c666f38` and
`dcaf2c3a`, passed all eight checks in all four Sonnet and terra results. These results also stand for tree `e9c0265c`,
which changes from `ee110b87` only a clause of Retelling of the code that leaves a diagnostic's wording to Contract, not
mechanism, as that item already said, and the drafting sentence on the user's links, back to the text on main; no input
of these cases holds a chosen diagnostic wording or a link in the user's notes.

Runs of 2026-11-16 on tree `36fdf375`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. Opus r2, Sonnet r1, and Sonnet r2 pass all eight checks. Opus r1 fails check 4: its
implementation notes say that `strconv.ParseInt` rejects the value and that `loadSettings` meets R4 by returning that
error, a retelling of the code in a note. Both Opus results write the log text as a rule and pass check 3 through an
open point that asks whether any alert or log query matches it, which is what "What belongs in an ADR" asks where the
writer cannot tell whether someone chose a value. Each record keeps the 413 refusal, the default of 25, and a rule that
a value the type of the setting cannot hold stops the start, without the number, and every result proposes separate
records for reporting every invalid setting at once and for the move to MinIO.

Two things the checks do not test. Sonnet r2 lists the two CI tests under **Confirmation** though neither exists yet,
against "A rule with no check yet has no entry"; the other results put them in the notes or in the message. Opus r1,
Opus r2, and Sonnet r2 name `loadSettings` in the term "stops the start", as the **Terms** bullet asks a record to say
how a library below the entry point meets an outcome; both controls do the same, and check 4 does not read **Terms**.

Runs on two earlier trees of this change: on `ad071c7e`, which words the retelling item differently, Sonnet r2 named
`loadSettings` in a rule and failed check 4, and the other three passed; on `eac39b10`, all four passed. The results
above replace them.

No result on any tree writes a rule that asks for a test of another rule, and neither do the controls: the old skill
already kept the two CI tests out of the rules. The sentence of "Confirmation and implementation notes" about such a
requirement has no failing case here; it states where the requirement goes, and the motivating record had the rules
because a reviewer asked for them.

`controls/before-opus.md` and `controls/before-sonnet.md` are unedited runs of this prompt on tree `d42618eb`, the skill
before this case was added. Both fail checks 2, 3, and 4: a rule states 2147483647 as the largest value, a rule fixes
the log text, Opus names `strconv.ParseInt` in a note, and Sonnet names `loadSettings` in a rule.
