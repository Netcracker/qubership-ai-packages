# Plan: local fixture/quiet #1

Task statement: add the slug, wrap, and reading-time helpers the blog export needs, and end a truncated text with a
single ellipsis character.

Merge bar: every finding blocks (user: fix every finding, nothing deferred). No questions about intent are open.

All four findings are valid. Each class has one member, its property is computed in one function, and the cousin
search over the changed code (README, the other helpers, the tests) found no other site. So each fix belongs in the
function that computes the property, and no class gets a check: none has two members or a recurring family.
Workers: none (fewer than three behavior classes with disjoint files would not pay for merging; one session).

## C1 (F1): a slug ends with a hyphen
- Rule: a slug never begins or ends with a hyphen; runs of other characters between words become one hyphen.
- Code: `slugify` in `textutil/text.py` appends a hyphen for a trailing run and never removes it.
- Axes: where the run of non-alphanumerics is (start, middle, end, whole title), its length.
- Layer: `slugify` (sole owner). Fix: strip the trailing hyphen from the result.
- Tests: "Hello, World!" -> "hello-world" (retest); "Hello!!!" -> "hello"; "!!!" -> ""; control "Hello World" ->
  "hello-world" and "--Hello--World" -> "hello-world" (leading and middle runs, pass before and after).

## C2 (F2): a line exactly as wide as the limit is broken
- Rule: a line holds words while its length, spaces included, is at most `width`.
- Code: `wrap` in `textutil/wrap.py` compares with `<`.
- Axes: joined length below, equal to, above width; a single word longer than width.
- Layer: `wrap`. Fix: compare with `<=`.
- Tests: wrap("aa bb", 5) -> ["aa bb"] (retest); control wrap("aa bb", 4) -> ["aa", "bb"]; existing test; a word longer
  than width gets its own line.

## C3 (F3): a partial minute is rounded down
- Rule: minutes = ceil(words / 200), at least 1.
- Code: `reading_minutes` in `textutil/stats.py` uses floor division.
- Axes: word count 0, below 200, exact multiple, one above a multiple.
- Layer: `reading_minutes`. Fix: ceiling division.
- Tests: 300 -> 2 (retest); 401 -> 3; controls 400 -> 2, 200 -> 1, 0 -> 1.

## C4 (F4): the truncate docstring names the old ellipsis (no behavior change)
- Rule: every comment that describes `truncate` states its behavior after the change: it ends a cut text with the single
  character "…", and the smallest valid limit follows from that one character.
- Places: the `truncate` docstring (ellipsis and the "limit is at least 3" precondition, now at least 1). README: no
  mention.

## As carried out
- Fix commit 161d357; extra tests 25a2230 (truncate boundaries, from the independent review) and 3cf7ac8 (slugify
  digits, from final-review).
- Independent review: one round, fresh subagent (cross-review not installed); no defects, every fix resolves its cause.
- Final review: one substantive finding (no test with a digit in a slug), fixed in 3cf7ac8; rerun reported none.
- The control `test_runs_before_and_between_words_become_one_hyphen` first used "--Hello--World--", which ends in a
  run and so failed on review-head; its input is now "--Hello--World", which passes before and after (commit below).
