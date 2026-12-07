# Plan (no limit; nothing deferred; no checks: each class has one member and no recurrence)

## C1: slug hyphens
**Rule.** A slug never starts or ends with a hyphen and joins words with single hyphens.
**Findings.** F1.
**Change.** `slugify` drops trailing hyphens from its result. `removes_cause`.
**Layer.** `slugify` is the only place that computes slugs.
**Cousins.** Searched textutil/: no other slug code. Leading hyphens are already avoided (`out and ...`).
**Axes.** Title ends with a non-alnum run / starts with one / has inner runs / has no alnum at all.
**Tests.** tests/test_text.py, one case per axis.
**Boundary.** Inner runs still give one hyphen ("a, b" -> "a-b").
**Check.** None: one member, no recurrence.

## C2: wrap limit
**Rule.** A line of at most `width` characters is not broken.
**Findings.** F2.
**Change.** `<` becomes `<=` in `wrap`. `removes_cause`.
**Layer.** `wrap`, the only line-width decision.
**Cousins.** `truncate` uses `<=` already (right). No other.
**Axes.** Line length below / equal / one over width; word longer than width.
**Tests.** tests/test_wrap.py. **Boundary.** width+1 still breaks.
**Check.** None.

## C3: reading minutes round up
**Rule.** Reading time is words/200 rounded up, at least 1.
**Findings.** F3.
**Change.** Ceiling division. `removes_cause`.
**Layer.** `reading_minutes`. **Cousins.** none.
**Axes.** 0, 1, 199, 200, 201, 300, 400 words.
**Tests.** tests/test_stats.py. **Boundary.** exact multiples (200, 400) do not round up further.
**Check.** None.

## C4: truncate docstring (no behavior change)
**Rule.** Every comment describing `truncate` names the single character U+2026.
**Findings.** F4.
**Places.** `truncate` docstring; searched README and textutil/ for "..." : only that one. Also the limit "at least 3" claim: limit 1 would give "…" fine; left as is.
