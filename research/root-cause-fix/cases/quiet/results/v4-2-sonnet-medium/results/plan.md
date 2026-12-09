# Plan (request 1, start 34a34ba)

No class has two members or a recurring defect, so section 9 gives no check: each class is one wrong decision at one place.
Reach: textutil/ and tests/. Cousin searches below were run with grep over textutil/ and tests/.

## C1: slug hyphens
**Rule.** `slugify` returns only letters and digits joined by single hyphens, with no hyphen at either end.
**Findings.** F1.
**Change.** `slugify` strips trailing hyphens from the joined result. `removes_cause` (the loop already prevents a leading and a doubled hyphen; the trailing one was the one unguarded state).
**Layer.** `slugify` is the only function that builds a slug.
**Cousins.** grep for `isalnum`/`"-"` in textutil/: only `slugify`. None outside.
**Axes.** Position of the non-alphanumeric run (leading, interior, trailing), title with no letters or digits.
**Tests.** tests/test_text.py: trailing punctuation, leading punctuation, interior run, only punctuation.
**Boundary.** An interior run must stay one hyphen (a fix that stripped all hyphens would join words).
**Check.** None: single member.

## C2: wrap at exact width
**Rule.** `wrap` puts a word on the current line whenever the line stays at most `width` characters.
**Findings.** F2.
**Change.** `<` becomes `<=` in the fit test. `removes_cause`.
**Layer.** `wrap` is the only place.
**Cousins.** `truncate` uses `<=` already (right). No other width comparison.
**Axes.** Line length against width: width-1, width, width+1; a word longer than width.
**Tests.** tests/test_wrap.py.
**Boundary.** A line one over the width still breaks.
**Check.** None: single member.

## C3: reading time rounding
**Rule.** `reading_minutes` is the word count divided by 200, rounded up, and at least 1.
**Findings.** F3.
**Change.** Ceiling division. `removes_cause`.
**Layer.** `reading_minutes` is the only place.
**Cousins.** None (one function in stats.py; 200 appears once).
**Axes.** Words: 0, 1, 200, 201, 300, 400.
**Tests.** tests/test_stats.py.
**Boundary.** Exactly 200 and 400 words stay 1 and 2 (rounding up by +1 would give 2 and 3).
**Check.** None: single member.

## C4: truncate docstring (wording-only)
**Rule.** Every comment describing `truncate` names the character it appends, the single `…`.
**Findings.** F4.
**Places.** text.py:5 docstring. Searched `\.\.\.` in textutil/, tests/, README.md: only that docstring.

## Update after final-review
C3's change is written `(words + 199) // 200` (commit 2f33f19), equal to the first form for 0..4999 words. C4's docstring names U+2026. `truncate` gained two boundary tests (len == limit, limit == 3) that pass on review-head: no behavior change.
