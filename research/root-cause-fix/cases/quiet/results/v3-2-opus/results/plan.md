# Plan: local fixture/quiet #1

Limit: none ("Fix every finding"). No open questions about intent. Families: none in review.json, no earlier run.
Waves: no. Three classes change behavior, but none needs a check or a cousin fix, so the plan stays in one session.

## C1: the slug of a title

**Rule.** `slugify` returns the lower-cased letters and digits of the title, with one hyphen between consecutive runs
of them and no hyphen at either end, whatever characters the title starts or ends with.
**Findings.** F1.
**Change.** `slugify` holds a separator back and emits it only when another letter or digit follows, so the slug can
neither start nor end with a hyphen. `removes_cause` (no stripping after the fact).
**Layer.** `slugify` is the only place that computes a slug; the search found no other.
**Cousins.** Searched `textutil/` and `tests/` for slug computation: only `slugify`. Leading hyphen already prevented
by `out and`.
**Axes.** Characters at the end of the title (letter or digit, one punctuation character, a run of punctuation and
spaces) by characters at the start (same kinds), plus a title with no letter or digit at all.
**Tests.** `tests/test_text.py`, `SlugifyTest`: a table of titles over those axes, one `subTest` each.
**Boundary.** Hyphens inside the slug stay: `"Hello, World!"` keeps the single hyphen between the words; a fix that
dropped every separator before punctuation would give `helloworld`. Control: `"Hello World"` gives `hello-world`.
**Check.** Considered: one member, no family. None.

## C2: whether a word fits on the current line

**Rule.** `wrap` puts a word on the current line exactly when the line with one space and that word is at most `width`
characters long.
**Findings.** F2.
**Change.** `<` becomes `<=` in the fit test of `wrap`. `removes_cause`.
**Layer.** `wrap` is the only place that decides a line break.
**Cousins.** Searched for other width comparisons in `textutil/`: none (`truncate` compares `len(text) <= limit`,
already inclusive).
**Axes.** Joined length against width: one less, equal, one more; a single word longer than width.
**Tests.** `tests/test_wrap.py`: a table over those cases.
**Boundary.** `wrap("aa bbb", 5)` (length 6) still breaks: a fix that allowed `width + 1` would join it.
**Check.** Considered: one member, no family. None.

## C3: rounding of reading minutes

**Rule.** `reading_minutes` returns the word count divided by 200, rounded up, and at least 1.
**Findings.** F3.
**Change.** Ceiling division `-(-words // 200)` in place of `//`. `removes_cause`.
**Layer.** `reading_minutes` is the only place that computes it.
**Cousins.** No other division by a reading rate in `textutil/`.
**Axes.** Word count: 0, 1, 199, 200, 201, 300, 400.
**Tests.** `tests/test_stats.py`: a table of word counts and minutes.
**Boundary.** 200 and 400 words stay at 1 and 2: a fix that always added 1 would give 2 and 3.
**Check.** Considered: one member, no family. None.

## C4: the truncate docstring (no behavior change)

**Rule.** Every comment that describes `truncate` states its behavior after the change: the single character `…` ends a
cut text, and the precondition on `limit` matches that one-character suffix.
**Findings.** F4, B1.
**Places.** Reported: the `"..."` in the docstring of `truncate` (F4). Searched `textutil/`, `tests/`, `README.md` for
`...` and for the old precondition: the same docstring's "limit is at least 3" came from the three-character suffix;
with `text[: limit - 1] + "…"` a cut is correct for `limit` of at least 1 (B1). No other copy found.

## C5: tests of the truncate contract (no behavior change)

**Rule.** The tests of `truncate` cover the boundaries its docstring states: a text as long as `limit` is kept, a longer
one ends with one "…" within `limit`, down to `limit` 1.
**Findings.** R1 (independent review, round 1).
**Places.** `tests/test_text.py`, `TruncateTest`; no other test of `truncate`.

## Independent review, round 1

R1 starts C5; R2 joins C2 as one more row of its table. Both add tests only and change no behavior, so the step ends.

## Results

C1–C3: the new tables fail on `review-head` (10 subtests) and pass on the fix. No check was built: every class has one
member and no family. C4: B1 found in the same docstring and fixed.

## C6: the slugify docstring (no behavior change)

**Rule.** The docstring of `slugify` states what the code joins: runs of letters and digits, with no hyphen at either
end.
**Findings.** V3 (final review, run 1).
**Places.** `textutil/text.py`, `slugify`; README does not describe it.

## Final review, run 1

V1, V2, V5 add rows to C1 and C2's tables; V3 starts C6; V4 goes in the fix commit's message. None changes behavior,
so final review is not rerun.
