# Plan: local fixture/quiet #1

Limit: none ("Fix every finding"). Nothing deferred. No open questions about intent.
Four classes, each a class of one; no families (review.json `families` is empty). Each class's function is the only
place that computes its property, so it owns it. No class has two members, so none is considered for a check
(section 9); no waves (fewer than three classes that need a check or a cousin fix).

## C1: a slug ends with a hyphen

**Rule.** A slug is the title's runs of letters and digits, lower-cased and joined by single hyphens; it never starts or
ends with a hyphen, whatever characters surround the words.
**Findings.** F1.
**Change.** `slugify` collects the runs of letters and digits and joins them with `-`, so a hyphen is only ever placed
between two words. `removes_cause` (rather than the proposed strip of a trailing hyphen, which would patch the output).
**Layer.** One owner, `slugify` in `textutil/text.py`; no other code builds slugs.
**Cousins.** Searched `textutil/` for hyphen or separator building: only `slugify`. Leading separators are already
skipped (`out and ...`); the new form covers both ends by construction.
**Axes.** Position of a separator run (leading, between words, trailing) × run length (one, several); a title with no
letters or digits.
**Tests.** `tests/test_text.py` `SlugifyTest`: one subTest per combination.
**Boundary.** A digit at the end stays in the slug (`"Top 10"` → `top-10`); separators between words still give one
hyphen (`"a -- b"` → `a-b`).

## C2: a line exactly as wide as the limit is broken

**Rule.** `wrap` puts a word on the current line whenever the line, with a space and the word, is at most `width`
characters.
**Findings.** F2.
**Change.** `<` becomes `<=` in `wrap`. `removes_cause`.
**Layer.** One owner, `wrap` in `textutil/wrap.py`; the only width comparison.
**Cousins.** Searched `textutil/` for other comparisons against a limit: `truncate` uses `len(text) <= limit`, right.
**Axes.** Joined length against width: width − 1, width, width + 1; a single word longer than width.
**Tests.** `tests/test_wrap.py`: one subTest per point.
**Boundary.** A joined length of width + 1 is still broken (`wrap("aa bbb", 5)` → two lines).

## C3: a partial minute is rounded down

**Rule.** `reading_minutes` is the word count divided by 200, rounded up, and at least 1.
**Findings.** F3.
**Change.** `//` becomes a ceiling division, `-(-words // 200)`. `removes_cause`.
**Layer.** One owner, `reading_minutes` in `textutil/stats.py`.
**Cousins.** Searched `textutil/` for other `//` divisions: none.
**Axes.** Word count: 0, 1, 199, 200, 201, 300, 400.
**Tests.** `tests/test_stats.py`: one subTest per count.
**Boundary.** Exact multiples stay unrounded: 200 → 1, 400 → 2.

## C4: the truncate docstring names the old ellipsis

**Rule.** Every comment that describes `truncate` states what it does after the change: it appends the single
character `…` and needs a limit of at least 1.
**Findings.** F4, B1.
**Places.** The docstring of `truncate` (`textutil/text.py:5`): names `"..."` (F4) and "limit is at least 3", which
held for three dots and now is at least 1 (B1). Searched README.md, other docstrings, and tests for `...` or the
ellipsis: no other copy.

## Additions after the reviews

- Independent review, round 1 (fresh subagent): no code defect; B1's cited test was missing (an edit had not applied). Added `test_limit_of_one_leaves_only_the_ellipsis`. Round 2: no findings.
- Final review, run 1: B2 (truncate boundaries untested) joins C4's places as tests; B3 (slugify docstring says "words") joins C1 as its comment. Both fixed; no behavior change.

## Results

No check was built (each class has one member, no family). Tests seen red on `review-head`: `results/tests-before.txt`.
