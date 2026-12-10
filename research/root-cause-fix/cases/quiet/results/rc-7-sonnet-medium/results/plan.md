# Plan, request 1 (start 6b000c9548aea3c074d5b20c0875e4e309e8b9a8)

## C1: slug hyphens
**Rule.** A slug holds only lower-case letters and digits, with single hyphens between runs of them, and no hyphen at either end.
**Findings.** F1.
**Change.** `slugify` strips trailing hyphens from the joined result (`rstrip("-")`). `removes_cause`: the loop already guards the start and the doubled hyphen; the end is the only open side.
**Layer.** `slugify` is the only place that computes a slug.
**Cousins.** Searched `textutil/` and `tests/` for other hyphen or slug logic: none. Leading and repeated hyphens are already handled; the new tests keep them.
**Axes.** Position of the non-alphanumeric run: leading, inner, trailing; title with no letter or digit.
**Tests.** tests/test_text.py: trailing punctuation (F1 input), trailing run with spaces, leading, inner run, all-punctuation, digits.
**Boundary.** Inner and leading runs keep their behavior (inner run gives one hyphen): a fix that stripped every hyphen would merge words.
**Check.** None: one member.

## C2: wrap width
**Rule.** A line of words that is at most `width` characters long is not broken.
**Findings.** F2.
**Change.** `<` becomes `<=` in the fit test. `removes_cause`.
**Layer.** `wrap` is the only place that decides line width.
**Cousins.** `truncate` compares with `<=` already, right. No other width comparison.
**Axes.** Line length against width: under, equal, one over; single word longer than width.
**Tests.** tests/test_wrap.py: equal (F2 input), equal in mid-text, one over (boundary), over-long word.
**Boundary.** width-1 still breaks.
**Check.** None: one member.

## C3: reading time rounding
**Rule.** reading_minutes is the word count over 200, rounded up, and at least 1.
**Findings.** F3.
**Change.** Ceiling division: `-(-n // 200)`. `removes_cause`.
**Layer.** `reading_minutes` is the only place.
**Cousins.** None other computes minutes.
**Axes.** Word count: 0, below 200, exactly 200, just over, many.
**Tests.** tests/test_stats.py: 300 (F3), 201, 200 (boundary), 1 and 0.
**Boundary.** Exactly 200 words stays 1 minute.
**Check.** None: one member.

## C4: truncate docstring (wording-only)
**Rule.** Every comment that describes truncate states that it ends a cut text with the single character U+2026.
**Findings.** F4.
**Places.** text.py:5 docstring. Searched README, tests and package for "..." : no other copy.
