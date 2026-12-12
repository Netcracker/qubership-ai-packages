Limit: none (fix every finding). No deferrals. No checks: each class has one member, no cousin, no recurring family.

## C1: slug hyphens
**Rule.** A slug is the lower-case letter-and-digit words of the title joined by single hyphens, so it never starts or ends with a hyphen.
**Findings.** F1.
**Change.** `slugify` collects the words and returns `"-".join(words)`; no hyphen is ever emitted for a trailing run. `removes_cause`.
**Layer.** `slugify`, the only place that computes a slug.
**Cousins.** Searched `textutil/` and `tests/`: no other slug or hyphen code.
**Axes.** Position of the non-alphanumeric run (leading, inner, trailing), only-symbols title, empty title.
**Tests.** One subtest per axis in `tests/test_text.py`.
**Boundary.** An inner run of symbols still gives a single hyphen ("a - b" -> "a-b").
**Check.** None: one member, no cousin.

## C2: wrap width
**Rule.** A line of words is at most `width` characters, so a line exactly `width` long is kept.
**Findings.** F2.
**Change.** `<` becomes `<=`. `removes_cause`.
**Layer.** `wrap`, sole owner.
**Cousins.** None in `textutil/`.
**Axes.** Line length against width: width-1, width, width+1; a word longer than width.
**Tests.** `tests/test_wrap.py`.
**Boundary.** width+1 still breaks.
**Check.** None.

## C3: reading minutes
**Rule.** Reading time is the word count over 200 rounded up, at least 1.
**Findings.** F3.
**Change.** Ceiling division. `removes_cause`.
**Layer.** `reading_minutes`, sole owner.
**Cousins.** None.
**Axes.** Word count 0, 1, 200, 201, 300, 400.
**Tests.** `tests/test_stats.py`.
**Boundary.** 200 words stay at 1 minute.
**Check.** None.

## C4: truncate docstring (no behavior change)
**Rule.** Every comment that describes `truncate` states the ellipsis as the single character and the limit it accepts.
**Findings.** F4.
**Places.** `truncate` docstring. Searched README, tests, other modules: no other text. Its "limit is at least 3" came from the three-dot ellipsis; the code works for limit 1, so it now says 1.
