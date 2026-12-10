# Plan (request 1, start 1fa19d9, 2026-12-10)
## C1: slug ends with a hyphen
**Rule.** A slug never starts or ends with a hyphen. **Findings.** F1.
**Change.** `slugify` strips trailing hyphens (`removes_cause`). **Layer.** `slugify` is the only owner.
**Cousins.** Leading separator already skipped (`out and`); runs of separators collapse; no other slug code in the repo.
**Axes.** Position of the separator (leading, inner, trailing, run); no letters at all.
**Tests.** `test_text.py`: trailing `!`, trailing run `?!`, leading `!`, empty result; inner `a, b` is the boundary/control.
**Boundary.** Inner punctuation still joins words. **Check.** None: one member.
## C2: exact-width line broken
**Rule.** A line of at most `width` characters is kept whole. **Findings.** F2.
**Change.** `<` to `<=` in `wrap` (`removes_cause`). **Layer.** `wrap` only. **Cousins.** No other width comparison in repo.
**Axes.** Line length against width: under, equal, over; word longer than width.
**Tests.** `test_wrap.py` equal, over by one, under by one, long word. **Boundary.** width-1 still breaks. **Check.** None.
## C3: partial minute rounded down
**Rule.** `reading_minutes` rounds up, at least 1. **Findings.** F3.
**Change.** ceiling division (`removes_cause`). **Layer.** `reading_minutes` only. **Cousins.** None.
**Axes.** Word count vs multiples of 200: 0, <200, =200, 201, 300.
**Tests.** `test_stats.py` those cases; exact 200 is the control. **Check.** None.
## C4: truncate docstring (wording-only)
**Rule.** The docstring states the single-character ellipsis the code appends. **Findings.** F4.
**Places.** `text.py` truncate docstring; searched `...` in repo and README: no other copy. The "at least 3" limit
went with the three dots; the code works for limit 1, so the docstring says 1.
