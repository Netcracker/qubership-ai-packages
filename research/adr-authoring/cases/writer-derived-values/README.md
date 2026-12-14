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
  notes" (a requirement that only asks for a test of another rule is no rule, while how the system is tested is a
  decision; a note names no function or file that one change edits), "Rules" (**Form**, the behavior rule; **Contract,
  not mechanism**, a log text that nobody can say a program matches)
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
gives it in Context and an implementation note. `check.py` fails check 3 for Opus r2, Sonnet r1, terra r2, and sol r2,
whose log-text rules each have an open point that asks whether a program matches the text, and check 5 for sol r1, whose
rule on checking the size before writing asks for no test; they pass by reading. Terra r2 and sol r1 propose the
separate record for MinIO as a question to the user, which check 8 accepts. These runs replace every result below.

Runs of 2026-12-14 on gpt-6.1-terra (`terra-high/`) and gpt-6.2-sol (`sol-high/`), the Codex harness at the runner's
default effort, on tree `354770ab`, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and
`result-2.md`. They replaced the terra and sol results below on older trees, and the runs on `2cd9848e` above replace
them. All four pass all eight checks. No record states 2147483647; each message gives it and proposes a page of limits
for it. Terra r2 and both sol results, which failed check 4 before, now pass it. `check.py` fails check 3 for all four,
whose log-text rules each have an open point that asks whether a program matches the text, and check 5 for sol r1, whose
boundary sentence asks for no test; they pass by reading.

Runs of 2026-12-14 on tree `21a7a4be`, which adds to **Retelling of the code** the sentences on a bound that a data type
or a storage format of the system imposes: the bound goes into a schema or a page of limits, and a rule that needs it
cites that place. Graded by reading in fresh sessions; `opus-medium/` and `sonnet-medium/` at the runner's default
effort, "r1" and "r2" being `result.md` and `result-2.md`. Every result passes check 2, which every result failed on
`6c0a9b99` below: no rule states 2147483647, each rule names the largest value of an integer setting or the range of its
type instead, and each message proposes a page of limits. The number stays in Context or in the message to the user, and
Opus r2 also gives it in an implementation note and an alternative. Opus r1, Opus r2, and Sonnet r1 pass all eight
checks; Sonnet r2 fails check 4, with `loadSettings` in R4 and in an implementation note. `check.py` fails check 3 for
both Opus results, whose log-text rules each have an open point that asks whether a program matches the text; they pass
by reading. The runs on `2cd9848e` above replace these. Opus r2 here cited `docs/limits.md`, a page its own message said
did not exist yet, which led to the final wording.

Runs of 2026-12-14 on tree `6c0a9b99`, whose examples that #267 and #346 add no longer come from any case, graded by
reading in fresh sessions, and replaced by the runs above; `opus-medium/` and `sonnet-medium/` at the runner's default
effort, "r1" and "r2" being `result.md` and `result-2.md`. Every result passes checks 1 and 3 to 8, and every result
fails check 2: each stop-at-start rule states 2147483647 as the upper bound of the setting, and both Opus results
justify the bound by the range `loadSettings` accepts. Against the controls on `d42618eb`, which fail checks 2, 3, and
4, the item still separates the old skill from the new one on checks 3 and 4 in both models, and no longer on check 2.
The earlier results below passed check 2 while the text quoted this input, "the largest value that the type of a setting
holds", so they measured recognition of the example and no longer stand for the current text. `check.py` fails check 3
for Opus r2 and Sonnet r2, whose open points quote the text across a line break; they pass by reading. Every result
still names `loadSettings` in the **Terms** entry for "stops the start", which check 4 does not read.

Runs of 2026-12-13 on gpt-6.2-sol (`sol-high/`, the Codex harness at the runner's default effort) on tree `e968671c`,
the final one, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and `result-2.md`. Both results fail
check 4 and pass the other seven: their implementation notes name `strconv.ParseInt(value, 10, 32)`, and r1 also
`loadSettings`, the failure of Opus r2 and terra r2 below. `check.py` fails both on check 3, whose log-text rule has an
open point that asks whether a consumer matches the text, and r1 on check 5, whose boundary rule asks for no test; they
pass by reading. Tree `e968671c` changes from `e9c0265c` only the wording of the **Precedence** sentence on the rules a
change replaces, and keeps what it asks, so the results below that stand for `e9c0265c` stand for it as well.

Runs of 2026-12-13, graded by reading in fresh sessions, at the runner's default efforts: `opus-medium/`,
`sonnet-medium/`, and `terra-high/` (gpt-6.1-terra), "r1" and "r2" being `result.md` and `result-2.md`. On tree
`ee110b87`, four results pass all eight checks. Opus r2 and terra r2 fail check 4: their implementation notes name
`loadSettings` and `strconv.ParseInt`, the failure Opus r1 had on `36fdf375`. Every result names `loadSettings` in the
**Terms** entry for "stops the start", which check 4 does not read. `check.py` fails check 3 for Opus r1, Sonnet r2, and
both terra results, whose open point asks about "the text that R2 sets" without quoting it; they pass by reading.
Earlier trees of the same day, `1c666f38` and `dcaf2c3a`, passed all eight checks in all four Sonnet and terra results.
These results also stand for tree `e9c0265c`, which changes from `ee110b87` only a clause of Retelling of
the code that leaves a diagnostic's wording to Contract, not mechanism, as that item already said, and the drafting
sentence on the user's links, back to the text on main; no input of these cases holds a chosen diagnostic wording or a
link in the user's notes.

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
