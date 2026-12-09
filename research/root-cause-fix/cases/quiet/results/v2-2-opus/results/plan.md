# Plan: local fixture/quiet #1

Task statement: add the slug, wrap, and reading-time helpers the blog export needs, and end a truncated text with a
single ellipsis character.

User's limit: none ("Fix every finding"). Nothing deferred. Open questions about intent: none.

Order: C1 (major), C2, C3 (minor), then C4 (no behavior change).
Waves: not run. Three classes change behavior, but none needs a check or a cousin fix, so section 12 does not apply.

## C1: what a slug starts and ends with

**Rule.** The slug of a title holds its letters and digits in lower case, each run of other characters between two of
them becomes one hyphen, and the slug never starts or ends with a hyphen.
**Findings.** F1.
**Change.** `slugify` strips trailing hyphens from the joined result (`"".join(out).rstrip("-")`). Only the separator
logic produces a hyphen, so the strip removes nothing else. `removes_cause`.
**Layer.** `slugify` is the only place that computes a slug.
**Cousins.** Searched `textutil/` and `tests/` for other slug or hyphen building: none.
**Axes.** Position of a non-alphanumeric run (leading, inner, trailing) by run length (one, several); a title with no
letter or digit.
**Tests.** `tests/test_text.py` `SlugifyTest`: one subTest per title: `Hello, World!`, `Hello World...`, `...Hello`,
`Hello  --  World`, `!!!`.
**Boundary.** An inner run still becomes one hyphen (`Hello  --  World` gives `hello-world`): a fix that dropped every
hyphen, or stripped before joining words, would get it wrong. `!!!` gives the empty string, as before.
**Later findings.** Final-review run 1: S1 (the docstring defined the slug through undefined "words"; it now states
this rule), S2 (leading run of one character, `!Hello`), S3 (empty title). They joined C1 and are fixed in a727899.
**Results.** No check (one member, no family). Reported inputs red on review-head, green after; no cousin found.

## C2: when a line is full

**Rule.** `wrap` puts a word on the current line exactly when the line with one space and the word is at most `width`
characters.
**Findings.** F2.
**Change.** Compare with `<=` instead of `<` in `wrap`. `removes_cause`.
**Layer.** `wrap` is the only place that computes line width.
**Cousins.** Searched for other width or limit comparisons: `truncate` compares `len(text) <= limit`, which is right
already and unrelated to wrapping. None.
**Axes.** Joined length against `width`: one less, equal, one more; a word longer than `width`.
**Tests.** `tests/test_wrap.py`: `aa bb` at width 6, 5, and 4; `abcdefg x` at width 5 (a long word on its own line).
**Boundary.** Width 4 for `aa bb` still breaks into two lines: a fix that compared with `< width + 1` plus slack, or
dropped the check, would join them.

## C3: how a partial minute counts

**Rule.** `reading_minutes` returns the word count divided by 200, rounded up, and at least 1.
**Findings.** F3.
**Change.** `max(1, -(-words // 200))` (ceiling division on integers). `removes_cause`.
**Layer.** `reading_minutes` is the only place that computes reading time.
**Cousins.** None: no other division by a rate.
**Axes.** Word count: 0, 1, 199, 200, 201, 300, 400.
**Tests.** `tests/test_stats.py`: one subTest per count.
**Boundary.** 200 and 400 words stay at 1 and 2 minutes: a fix that added a minute to every count (`// 200 + 1`) would
give 2 and 3.

## C4: the truncate docstring describes the ellipsis it appends

**Rule.** The docstring of `truncate` states the behavior with the single-character ellipsis: the character it appends
and the smallest limit it handles.
**Findings.** F4, B1.
**Places.** `textutil/text.py:5` names `"..."` (F4) and requires `limit` of at least 3, the length of the old
three-dot ellipsis (B1: with `…` a limit of 1 gives `…`). Searched `textutil/`, `tests/`, and `README.md` for `...`,
"ellipsis", and "at least 3": no other copy.

## Findings outside the classes

- R1 (independent review round 1): no test of `truncate` on a text exactly `limit` long. Test only, no behavior
  change; fixed in eb72345 (`test_text_exactly_limit_long_unchanged`, fails when `<=` becomes `<`).
- R2: `truncate(text, 0)` returns a text longer than 0 characters. Disputed: outside the documented precondition
  "limit is at least 1".
- R3: `slugify` accepts a non-ASCII title. Disputed: the docstring scopes the input to an ASCII title.

## Reviews

- Independent review: 2 rounds, fresh general-purpose subagent. Round 1 gave R1-R3; round 2 gave no findings.
- Final review: 2 runs. Run 1 gave S1-S3 (substantive); run 2 gave no findings.
