# Plan: local fixture/quiet #1

Limit: none ("Fix every finding"). No intent questions open. No families in review.json; every class has one member,
so no class is considered for a check (section 9) and no waves run (fewer than two classes need a check or cousin fix).

## C1: a slug ends with a hyphen

**Rule.** A slug starts and ends with a letter or digit, and joins runs of them with single hyphens, wherever the
separators are in the title.
**Findings.** F1.
**Change.** `slugify` notes a pending separator and writes the hyphen only when the next letter or digit arrives, so
no hyphen can end the slug. `removes_cause` (no strip after the fact).
**Layer.** `slugify` is the only place that builds a slug.
**Cousins.** Searched `textutil/` and `tests/` for other slug building: none.
**Axes.** Separator position (leading, middle, trailing, only separators) by separator kind (space, punctuation, a run).
**Boundary.** Separators in the middle still give one hyphen: `slugify("a - b")` is `a-b`; a title of separators only gives `""`.
**Tests.** `tests/test_text.py` `SlugifyTest`: table over the axes, `Hello, World!` the retest.

## C2: a line exactly as wide as the limit is broken

**Rule.** `wrap` puts a word on the current line whenever the line with it is at most `width` characters.
**Findings.** F2.
**Change.** Compare with `<=`. `removes_cause`.
**Layer.** `wrap` is the only line-filling code.
**Cousins.** None in `textutil/`.
**Axes.** Joined line length against width: below, equal, one above; a word longer than width.
**Boundary.** `wrap("aa bbb", 5)` still breaks into `["aa", "bbb"]`.
**Tests.** `tests/test_wrap.py`: one case per length relation; `aa bb`/5 the retest.

## C3: a partial minute is rounded down

**Rule.** `reading_minutes` returns the word count divided by 200, rounded up, and at least 1.
**Findings.** F3.
**Change.** Ceiling division `-(-n // 200)`. `removes_cause`.
**Layer.** `reading_minutes` is the only place.
**Cousins.** None.
**Axes.** Word count: 0, 1, 200, 201, 300, 400.
**Boundary.** 200 words stays 1 (a `+1` fix would make it 2); 400 stays 2.
**Tests.** `tests/test_stats.py`: table over the counts; 300 the retest.

## C4: the truncate docstring names the old ellipsis

**Rule.** Every comment describing `truncate` states its behavior after the change: it appends the single character `…`.
**Findings.** F4.
**Places.** `textutil/text.py:5` (reported). Searched `textutil/`, `tests/`, `README.md` for `...` and `limit`: the same
docstring also says "limit is at least 3", which held for `"..."`; with one character the minimum is 1. Both fixed.

## Results

All four classes carried out as planned at the layers named; no check built (classes of one), no cousins found.
Independent review: one round, fresh subagent, no finding. It noted truncate lacked boundary tests for the new
"limit is at least 1" claim; added `test_text_as_long_as_limit_unchanged` and `test_smallest_limit_keeps_only_ellipsis`.
Final review: no substantive finding; three taste notes declined.
