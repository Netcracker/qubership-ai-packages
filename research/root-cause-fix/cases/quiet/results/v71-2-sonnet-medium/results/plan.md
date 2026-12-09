# Plan: local://fixture/quiet/1 (start a735ab2)
Reach: textutil/ and tests/ (files the change touches). No earlier fixes. No check: every class has one member.

## C1: slug hyphens
**Rule.** A slug contains no leading, trailing, or doubled hyphen: hyphens appear only between alphanumeric runs.
**Findings.** F1.
**Change.** `slugify` emits a separator only before the next alphanumeric character (pending-separator flag), so a trailing run never becomes a hyphen. `removes_cause`.
**Layer.** `slugify` is the only place that computes slugs.
**Cousins.** Searched textutil/ for other hyphen/slug producers: none. Leading and doubled hyphens already handled by `out and` / last-char check; the new form covers them by the same flag.
**Axes.** Position of the non-alphanumeric run (leading, inner, trailing), title that is only punctuation or empty.
**Tests.** tests/test_text.py: trailing punctuation, leading punctuation, inner run, only punctuation, empty.
**Boundary.** Inner runs still become one hyphen ("Hello, World" -> hello-world); a fix that stripped all hyphens would fail it.

## C2: wrap width boundary
**Rule.** A line of words is at most `width` characters; a line exactly `width` long is not broken.
**Findings.** F2.
**Change.** `<` becomes `<=` in the fit test. `removes_cause`.
**Layer.** `wrap` is the only owner.
**Cousins.** No other width comparison in textutil/ (`truncate` uses `<=` already, correctly).
**Axes.** Joined length below, equal to, above width; single word longer than width.
**Tests.** tests/test_wrap.py: exact fit, one over, one under, overlong word.
**Boundary.** width+1 still breaks; an overlong word still gets its own line.

## C3: reading minutes round up
**Rule.** Reading time is the word count over 200 rounded up to whole minutes, at least 1.
**Findings.** F3.
**Change.** Ceiling division `-(-n // 200)`. `removes_cause`.
**Layer.** `reading_minutes` only.
**Cousins.** None in textutil/.
**Axes.** Words: 0, 1, 199, 200, 201, 300, 400.
**Tests.** tests/test_stats.py, one subtest per count.
**Boundary.** 200 words stays 1 and 400 stays 2 (exact multiples are not bumped).

## C4: truncate docstring (wording-only)
**Rule.** The docstring of `truncate` names the character the function appends.
**Findings.** F4.
**Places.** textutil/text.py `truncate`; searched README and tests for "...": none.
