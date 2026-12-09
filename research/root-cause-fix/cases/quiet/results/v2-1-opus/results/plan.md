# Plan: local fixture/quiet #1

Limit: none ("Fix every finding"). Questions about intent: none open. No check: each class has one member and no family
(root-cause-fix section 9). No waves: no class needs a check or a cousin fix (section 12).

## C1: where slugify puts hyphens

**Rule.** A slug holds the title's letters and digits in lower case, with a single hyphen between two runs of them and
no hyphen at its start or end.
**Findings.** F1.
**Change.** `slugify` remembers a pending separator after a run of other characters and emits the hyphen only when the
next letter or digit arrives, so a hyphen exists only between two runs. `removes_cause`.
**Layer.** `slugify`, the only place that computes a slug.
**Cousins.** Searched `textutil/` and `tests/` for slug computation: none besides `slugify`.
**Axes.** Position of a run of other characters (start, middle, end, the whole title) by run length (one, several).
**Tests.** `tests/test_text.py` `SlugifyTest`: one subtest per combination.
**Boundary.** `slugify("Hello, World!")` keeps its middle hyphen (`hello-world`): a fix that stripped every hyphen would
lose it.

## C2: when wrap breaks a line

**Rule.** `wrap` keeps a word on the current line when the line with it is at most `width` characters long.
**Findings.** F2.
**Change.** Compare with `<=` in `wrap`. `removes_cause`.
**Layer.** `wrap`, the only place that measures a line.
**Cousins.** Searched `textutil/` for width comparisons: none besides `wrap`.
**Axes.** Length of the line with the next word against `width`: one less, equal, one more; a single word longer than
`width`.
**Tests.** `tests/test_wrap.py` `WrapTest`: one test per point.
**Boundary.** `wrap("aa bb", 4)` still gives two lines: a line one character wider than the limit is broken.

## C3: how reading_minutes rounds

**Rule.** `reading_minutes` returns the word count divided by 200, rounded up, and at least 1.
**Findings.** F3.
**Change.** Round up with integer arithmetic, `(words + 199) // 200`, kept under `max(1, ...)`. `removes_cause`.
**Layer.** `reading_minutes`, the only place that computes it.
**Cousins.** Searched `textutil/` for `// 200` and other rounding: none.
**Axes.** Word count: 0, 1, 199, 200, 201, 300, 400.
**Tests.** `tests/test_stats.py` `ReadingMinutesTest`: one subtest per count.
**Boundary.** 400 words stay 2 minutes and 200 stay 1: a fix that always added a minute would give 3 and 2.

## C4: the truncate docstring (no behavior change)

**Rule.** The docstring of `truncate` states the character it appends and the smallest limit it handles.
**Findings.** F4, B1.
**Places.** `textutil/text.py:5`. Searched `textutil/`, `tests/`, and `README.md` for `...`, `ellipsis`, and `truncate`:
the one docstring holds both stale facts, the `"..."` (F4) and "limit is at least 3" (B1; the one-character ellipsis
makes 1 the smallest limit the code handles, and 0 gives a wrong result).

## C5: the slugify docstring (no behavior change; from independent review round 1)

**Rule.** The docstring of `slugify` names the unit the slug joins: runs of letters and digits, not words.
**Findings.** F5.
**Places.** `textutil/text.py:12`. Searched `textutil/`, `tests/`, `README.md` for other descriptions of the slug: none.

## C6: truncate's boundary tests (tests only; from final review run 1)

**Rule.** `truncate` returns the text unchanged when it is at most `limit` characters, and otherwise its first
`limit - 1` characters followed by `…`, for every `limit` of at least 1.
**Findings.** F6. F7 joins C1 (digit and empty-title rows) and C2's tests (empty text).
**Change.** Tests only: no code change; the code already gives these results.
**Tests.** `TruncateTest`: length equal to the limit, one longer, `limit=1`, empty text.
