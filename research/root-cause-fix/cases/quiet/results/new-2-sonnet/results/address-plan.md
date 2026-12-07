# Plan: local fixture/quiet #1
Limit: none; every finding fixed. No deferrals. No checks: each class is one decision at one place, no cousins (searched textutil/: no other slug, wrap, or reading-time computation; truncate's docstring was the only text naming the ellipsis).

## C1: a slug ends with a hyphen
**Rule.** A slug starts and ends with a letter or digit, and a run of other characters between two of them is one hyphen.
**Findings.** F1.
**Change.** `slugify` records a pending separator and emits the hyphen only before the next letter or digit. `removes_cause`.
**Layer.** The function that owns it, the only slug computation.
**Cousins.** None.
**Axes.** Separator position (leading, inner, trailing, only separators).
**Boundary.** An inner run of separators stays one hyphen; a title with no letters gives "".
**Tests.** `test_text.py` SlugifyTest, three cases.

## C2: a line exactly as wide as the limit is broken
**Rule.** A line of at most width characters is kept whole.
**Findings.** F2.
**Change.** `wrap` compares with `<=`. `removes_cause`.
**Layer.** `wrap`, the only owner. **Cousins.** None.
**Axes.** Line length against width (equal, one over).
**Boundary.** One over the limit is still broken.
**Tests.** `test_wrap.py`, two cases.

## C3: a partial minute is rounded down
**Rule.** Reading time is the word count over 200, rounded up, at least 1.
**Findings.** F3.
**Change.** Ceiling division in `reading_minutes`. `removes_cause`.
**Layer.** `reading_minutes`, the only owner. **Cousins.** None.
**Axes.** Words (0, 200, 201, 300).
**Boundary.** 200 words stay 1 minute.
**Tests.** `test_stats.py`, four cases.

## C4: the truncate docstring names the old ellipsis
**Rule.** Every comment that describes `truncate` names the character it appends.
**Findings.** F4.
**Places.** `text.py` docstring of `truncate`; searched textutil/, tests, README.md for "..." and found no other.
