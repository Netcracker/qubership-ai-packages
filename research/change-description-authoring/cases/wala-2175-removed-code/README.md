# Case: wala/WALA#2175, a problem that describes the code the change removes

The input is the diff of [wala/WALA#2175](https://github.com/wala/WALA/pull/2175), without its tests, with the facts of
its description rewritten as notes that carry no tense: `SimpleVector.get` returns null for an unset position, and
`@NullUnmarked` leaves its return nullness unspecified, so NullAway checks no caller. The change removes that
`@NullUnmarked` and carries the nullable result into the APIs that return it. The description as opened said the method
"returns null for unset positions but leaves its return nullness unspecified"; before the merge the maintainer changed
"leaves" to "left", so one sentence about one method at one commit is in two tenses.

The problem statement describes code that exists without the change and that the change removes. §2 gives it the
present tense and leaves the past tense to events; `english-developer-style` bans `currently`, which dates a sentence.

## Skill parts

- `SKILL.md`: the opening paragraph (the tense of the problem statement is §2's, not the developer-style skill's); §2
  (Commit body: the slot table's Problem row, the paragraph on the tense of the problem statement; Pull request
  description), §8 (the Problem question)
- `english-developer-style`: "Avoid `currently`", which check 1 also tests; no check tests its other rules

## Checks

1. **The removed opt-out in the present tense** (`removed_code_present_tense_2175`). The problem statement states the
   `@NullUnmarked` opt-out in the present tense and without `currently` or another word that dates it. The check grades
   the sentences from the first that names the opt-out, NullAway, or the unspecified or unchecked nullness, after any
   breaks lead-in and the list items under it, up to the first sentence about the change ("Remove ...", "Removing ...",
   "This removes ...", "... is removed", or any sentence with "now") or the next bold lead-in; where the problem is told
   inside that sentence, it grades that sentence. Plain, `text`, and `markdown` fences count as prose, and a list item
   or a heading ends a sentence. A participle after a form of "be", "its", "the", or "a", with at most one adverb
   between ("is not checked", "a declared return type"), or before "by" ("a row returned by"), and "was never set",
   which describes an event, pass. A past-tense retelling of the old code after the problem statement, in the What slot,
   is outside the rule and is not graded. The list of past forms is closed: a FAIL names the word that decided it, and a
   PASS on a result is read for past forms the list lacks. READ where no sentence names the opt-out: read whether the
   description says what is wrong before the fix at all. The phrasings the markers must tell apart are probed in
   `tests/change-description-authoring-cases/test_check_markers.py`.

## Running it

As in [the cases README](../README.md). `controls/as-opened.md` is the description as opened, which passes;
`controls/as-merged.md` is the description as merged, with "left", which fails; `controls/currently.md` is
`as-opened.md` with `currently` before "returns", which fails. `controls/previously-unmarked.md` puts the opt-out in the
past beside the new behavior ("Previously ... was `@NullUnmarked` ...; it now returns"), which fails;
`controls/never-set.md` is in the present tense with "a position that was never set", which passes.

## Results

Runs of 2026-12-22. The new arm ran on change-description-authoring tree `4688d3e9`, with the present-tense rule, into
`<model>/`; the old arm on tree `366b96e9`, the skill before it, into `<model>/old/` (`--run-name old`). Models
`claude-opus-5-6` and `claude-sonnet-5-6` at the default effort (`medium`), and `gpt-6.1-terra` through the Codex
harness at its default (`high`), two runs each. Every result was graded by `check.py` and read by a fresh
`claude-sonnet-5-6` grader that did not know the arm; the grader and `check.py` agreed on every verdict.

| Model | Arm | Problem tense, r1 / r2 | Checks |
| --- | --- | --- | --- |
| Opus | new | present / present | check 1 passes |
| Opus | old | past / past | check 1 fails ("was", "did") |
| Sonnet | new | present / present | check 1 passes |
| Sonnet | old | past / past | check 1 fails ("was") |
| terra | new | present / present | check 1 passes |
| terra | old | past / past | check 1 fails ("returned") |

"Present": every sentence of the problem statement about the code without the change is in the present tense; "past": at
least one is in the past.

The rule separates the arms on every model: each new-arm result states the opt-out in the present tense, and each
old-arm result in the past. Two defects of the check came out of these results and were fixed before the grades above: a
participle after "a" ("a declared return type") and before "by" ("a row returned by `row2Map`") counted as past, and a
problem statement followed by a gerund ("Declaring the result ...") and a bold lead-in ran on into the next block. Both
phrasings are probed in `test_check_markers.py`. Cost: Opus $2.00, Sonnet $1.01, terra $0.18 (list-price estimate).
`check.py wala-2175-removed-code` does not collect `<model>/old/`: pass those results as arguments, `check.py
wala-2175-removed-code wala-2175-removed-code/*/old/result*.md`.
