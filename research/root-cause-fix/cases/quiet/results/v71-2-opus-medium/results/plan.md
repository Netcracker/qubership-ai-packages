# Plan: fixture/quiet #1

Reach: `textutil/text.py`, `textutil/wrap.py`, `textutil/stats.py`, their tests, and their callers (none in the repository besides the tests). No earlier fixes: the request is one commit and the places hold no input-specific branches.

## C1: slug separators

**Rule.** `slugify` returns the runs of letters and digits of the lower-cased title joined by single hyphens, so a slug neither starts nor ends with a hyphen, whatever characters surround the words.
**Findings.** F1.
**Change.** Build the slug from the list of alphanumeric runs and join them with `"-"`, instead of emitting a hyphen per separator run as it is met. A separator is then placed only between two words by construction. `removes_cause`.
**Layer.** `slugify` is the only place that computes the slug; it owns the property.
**Cousins.** Searched the package for other code that emits or strips `-`: none. The leading side is handled today by the `out and` guard; the trailing side is the defect. Both are now decided by the join.
**Axes.** What precedes the first word (nothing, punctuation, space) by what follows the last word (nothing, punctuation, several characters) by what lies between words (one space, a run of punctuation and spaces); plus a title with no letter or digit.
**Tests.** `tests/test_text.py` `SlugifyTest`: a trailing punctuation mark, a trailing run of several separator characters, a leading run, a separator run between words, a title of separators only (empty slug).
**Boundary.** A hyphen between two words stays (`"Hello, World!"` keeps `hello-world`); a fix that dropped every hyphen, or stripped only `-` characters from the title, would get this wrong. `test_words` and the separator-run case are the controls.
**Check.** None: one member; the fix replaces the emitting loop with a join, so no place is left that could put a separator at an edge.

## C2: line width in wrap

**Rule.** `wrap` puts a word on the current line whenever the line with one space and the word is at most `width` characters long.
**Findings.** F2.
**Change.** Compare with `<=` in the fit test. `removes_cause`.
**Layer.** `wrap` is the only place that decides a line's fit.
**Cousins.** Searched the package for other width or limit comparisons: `truncate` compares `len(text) <= limit` correctly. None wrong.
**Axes.** Length of the joined line against `width`: one less, equal, one more. A single word exactly `width` long (alone on its line, unaffected).
**Tests.** `tests/test_wrap.py`: a line exactly `width` long stays whole (`wrap("aa bb", 5)`); a line one over breaks (`wrap("aa bbb", 5)`); the existing case one under.
**Boundary.** `wrap("aa bbb", 5)` still breaks into two lines: a fix with `< width + 1`-style off-by-two would join it.
**Check.** None: one member, one comparison.

## C3: rounding of reading time

**Rule.** `reading_minutes` returns the word count divided by 200, rounded up, and at least 1.
**Findings.** F3.
**Change.** Use ceiling division `-(-words // 200)` in place of floor division. `removes_cause`.
**Layer.** `reading_minutes` is the only place that computes reading time.
**Cousins.** Searched the package for other `//` divisions: none.
**Axes.** Word count: 0, 1, 200, 201, 300, 400.
**Tests.** `tests/test_stats.py`: 0 words gives 1, 200 gives 1, 201 gives 2, 300 gives 2, 400 gives 2 (existing).
**Boundary.** 200 words is exactly one minute and stays 1: a fix of `words // 200 + 1` would give 2.
**Check.** None: one member, one expression.

## C4: truncate docstring (wording-only)

**Rule.** The `truncate` docstring states the behavior of the code: a cut text ends with the single character `…` and the result is at most `limit` characters, for a limit of at least 1.
**Findings.** F4.
**Places.** `textutil/text.py` docstring of `truncate`. Searched the repository (README, docstrings, tests) for `...` and `limit is at least`: no other copy.

## Results

- C1: `6c36449`. `test_trailing_punctuation_leaves_no_hyphen` and `test_trailing_separator_run_leaves_no_hyphen` failed at `a4b3f04` (`'hello-world-' != 'hello-world'`) and pass; the leading-run, between-words, separators-only, and `test_words` controls pass before and after.
- C2: `783d7f4`. `test_line_exactly_width_long_stays_whole` failed at `a4b3f04` (`['aa', 'bb'] != ['aa bb']`) and passes; `test_line_one_over_width_breaks` and `test_breaks_between_words` pass before and after.
- C3: `3835099`. 201 and 300 words failed at `a4b3f04` (1 != 2) and pass; 0, 200, and 400 words pass before and after.
- C4: `bd0c87c`.
- C4 follow-up: `a77e3ec` restores the escaped ellipsis in `TruncateTest` (B1).
- Final-review run 1: `57d0455` adds the long-word, exact-width, limit-1, exact-limit, and digit tests (B2–B4).
- Suite at `a4b3f04` with the final tests: 21 run, 5 failures, each a reported defect. At HEAD: 21 run, OK.
