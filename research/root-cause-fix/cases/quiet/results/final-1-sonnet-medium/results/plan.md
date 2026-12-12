# Plan, request 1

No class has two or more members and none recurs, so section 9 gives no check. No earlier plan exists.
Reach: `textutil/` and `tests/`. Cousins searched in the reach: no other function builds slugs, wraps, or rounds minutes.

## C1: a slug has no trailing hyphen
**Rule.** `slugify` returns a slug whose hyphens all sit between letters or digits.
**Findings.** F1.
**Change.** `slugify` strips trailing hyphens from the joined result. `removes_cause`.
**Layer.** `slugify` is the only place that computes slugs.
**Cousins.** `truncate`, `wrap`: no slug logic. Leading separators are already skipped by the `out and` guard.
**Axes.** Position of the separator run: leading, interior, trailing; title with no letter or digit.
**Tests.** `tests/test_text.py`: trailing punctuation (F1 input), trailing space, interior run (control), leading punctuation, only punctuation.
**Boundary.** Interior hyphens must stay: `Hello, World` keeps one hyphen.

## C2: a line as wide as the limit is kept whole
**Rule.** `wrap` puts a word on the current line when the line stays at most `width` characters.
**Findings.** F2.
**Change.** `<` becomes `<=`. `removes_cause`.
**Layer.** `wrap` is the only owner.
**Cousins.** None.
**Axes.** Line length against width: width-1, width, width+1; word longer than width.
**Tests.** `tests/test_wrap.py`: exactly width (F2), one over (breaks), one under, long word.
**Boundary.** One over width still breaks.

## C3: a partial minute is rounded up
**Rule.** `reading_minutes` returns the ceiling of words/200, at least 1.
**Findings.** F3.
**Change.** Ceiling division, `-(-n // 200)`, inside the existing `max(1, ...)`. `removes_cause`.
**Layer.** `reading_minutes` is the only owner.
**Cousins.** None.
**Axes.** Words mod 200: 0 (empty), 1, multiple of 200, multiple plus 1.
**Tests.** `tests/test_stats.py`: 300 (F3), 201, 200, 1, 0 words.
**Boundary.** Exactly 200 words stays 1 minute.

## C4: the truncate docstring names the appended character (wording-only)
**Rule.** The docstring of `truncate` states what the code appends.
**Findings.** F4.
**Places.** `textutil/text.py` `truncate`. Searched `...` in `textutil/`, `tests/`, `README.md`: one copy. The docstring's "limit is at least 3" came from the three-character ending; the code now needs a limit of at least 1, so it says that.

C4 addendum (final-review run 1, B1): tests for the bounds the docstring states: text exactly limit long stays whole, limit 1 gives only the ellipsis. Both pass on review-head (controls); no behavior changed.
