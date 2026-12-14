Limit: none (every finding fixed). No finding has a family, a cousin class, or a check; each class has one member, so section 9 gives no check.

## C1: slug hyphens
**Rule.** A slug has hyphens only between runs of letters and digits.
**Findings.** F1.
**Change.** `slugify` strips trailing hyphens from its result. `removes_cause`.
**Layer.** `slugify` is the only place that computes a slug.
**Cousins.** Searched `textutil/` for other slug or hyphen code: none.
**Axes.** Title ends with punctuation, with whitespace, with a letter; inner punctuation runs; no alphanumerics.
**Tests.** `tests/test_text.py` SlugifyTest, three new cases.
**Boundary.** Inner punctuation still gives one hyphen; a title with no letters gives "".
**Check.** None: one member.

## C2: wrap width
**Rule.** A line of at most `width` characters is not broken.
**Findings.** F2.
**Change.** `<` to `<=` in `wrap`. `removes_cause`.
**Layer.** `wrap`, the only line-width computation.
**Cousins.** None in `textutil/`.
**Axes.** Line length below, at, one over the width; word longer than width.
**Tests.** `tests/test_wrap.py`, three new cases.
**Boundary.** One over the width is still broken.
**Check.** None: one member.

## C3: reading time rounding
**Rule.** Reading minutes are the word count over 200, rounded up, at least 1.
**Findings.** F3.
**Change.** Ceiling division in `reading_minutes`. `removes_cause`.
**Layer.** `reading_minutes`, the only place.
**Cousins.** None.
**Axes.** Word count 0, 1, 199, 200, 201, 300, 401.
**Tests.** `tests/test_stats.py`, two new cases.
**Boundary.** Exactly 200 words stays 1 minute.
**Check.** None: one member.

## C4: truncate docstring
**Rule.** Every comment that describes `truncate` names the single character it appends.
**Findings.** F4.
**Places.** `truncate` docstring; searched `textutil/`, `tests/`, `README.md` for "...": no other copy.

Round 1 of the independent review added two findings, both in the truncate change: R1 (docstring says "limit is at least 3", joins C4: the docstring now says 1) and R2 (no test at the limit boundary; tests added).
