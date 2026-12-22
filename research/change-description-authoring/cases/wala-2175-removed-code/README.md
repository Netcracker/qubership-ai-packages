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
   breaks lead-in and the list items under it, up to the first sentence about the change ("Remove ...", "This removes
   ...", "... is removed", or any sentence with "now"); where the problem is told inside that sentence, it grades that
   sentence. Plain, `text`, and `markdown` fences count as prose, and a list item or a heading ends a sentence. A
   participle after a form of "be", "its", or "the", with at most one adverb between ("is not checked", "its declared
   return type"), and "was never set", which describes an event, pass. A past-tense retelling of the old code after the
   problem statement, in the What slot, is outside the rule and is not graded. The list of past forms is closed: a FAIL
   names the word that decided it, and a PASS on a result is read for past forms the list lacks. READ where no sentence
   names the opt-out: read whether the description says what is wrong before the fix at all. The phrasings the markers
   must tell apart are probed in `tests/change-description-authoring-cases/test_check_markers.py`.

## Running it

As in [the cases README](../README.md). `controls/as-opened.md` is the description as opened, which passes;
`controls/as-merged.md` is the description as merged, with "left", which fails; `controls/currently.md` is
`as-opened.md` with `currently` before "returns", which fails. `controls/previously-unmarked.md` puts the opt-out in the
past beside the new behavior ("Previously ... was `@NullUnmarked` ...; it now returns"), which fails;
`controls/never-set.md` is in the present tense with "a position that was never set", which passes.

## Results

None yet. The case runs on the skill before the present-tense rule (`--rev` at the merge base of the pull request, under
`--run-name old`) and after it. The old arm's results land in `<model>/old/`, which `check.py <case>` does not collect:
pass them as arguments, `check.py wala-2175-removed-code wala-2175-removed-code/*/old/result*.md`.