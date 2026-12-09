# Plan

Reach: files changed in `review-base..review-head` and their untouched callers. Search of Python and Markdown files for the helper names, corresponding computations, and ellipsis found only the helpers and their tests; no other callers or competing computations. History contains no earlier fixes to these decisions.

## C1: Slug boundaries

**Rule.** A slug contains lower-case letters and digits separated by single hyphens, with no leading or trailing hyphen.
**Findings.** F1.
**Change.** Remove the trailing separator from the result in `slugify`; `removes_cause`.
**Layer.** `slugify` is the sole owner of slug construction.
**Cousins.** Searched `slugify`, `isalnum`, and hyphen construction in the reach; no other slug computation or callers.
**Axes.** Separators at the start, between words, or at the end; empty and separator-only titles.
**Tests.** `SlugifyTest` covers trailing punctuation, repeated separators, leading separators, and empty and separator-only inputs.
**Boundary.** Internal separators must still produce a hyphen.

**Results.** No cousins found. The reported and repeated trailing separators fail at `review-head` and pass after f136290; controls pass.

## C2: Line width

**Rule.** Adjacent words share a line when their combined length including the space does not exceed the width.
**Findings.** F2.
**Change.** Include equality in the fit comparison in `wrap`; `removes_cause`.
**Layer.** `wrap` is the sole owner of line fitting.
**Cousins.** Searched `wrap` and width comparisons; no other fitting computation or callers.
**Axes.** Combined length below, equal to, and above width; an overlong word.
**Tests.** `WrapTest` covers each width boundary and a long word.
**Boundary.** A combination one character wider than the limit must still break.

**Results.** No cousins found. The equality case fails at `review-head` and passes after 98c6ebc; controls pass.

## C3: Reading time

**Rule.** Reading time is the word count divided by 200, rounded up to a whole minute, with a minimum of one minute.
**Findings.** F3.
**Change.** Use integer ceiling division in `reading_minutes`; `removes_cause`.
**Layer.** `reading_minutes` is the sole owner of reading-time calculation.
**Cousins.** Searched `reading_minutes` and 200; no other computation or callers.
**Axes.** Counts zero, below, at, and above whole-minute boundaries including 300 words.
**Tests.** `ReadingMinutesTest` covers counts 0, 199, 200, 201, 300, 400, and 401.
**Boundary.** Exact multiples remain whole minutes and empty text remains one minute.

**Results.** No cousins found. Counts 201, 300, and 401 fail at `review-head` and pass after a69225c; controls pass.

## C4: Truncation wording

**Rule.** The truncate docstring names the single ellipsis character appended to cut text.
**Findings.** F4.
**Places.** Searched Python and Markdown for ellipsis text and truncate; the docstring is the only stale description.

## C5: Empty wrap input coverage

**Rule.** Wrapping empty text returns no lines.
**Findings.** F5.
**Change.** Add an empty-input test; `adds_case` for missing coverage.
**Layer.** The existing `WrapTest` exercises the public helper directly.
**Cousins.** Searched wrap tests; none covers an empty input.
**Axes.** Empty and nonempty text.
**Tests.** `WrapTest.test_empty_text_has_no_lines` and existing nonempty tests.
**Boundary.** Nonempty text still yields a line.

## C6: Truncation limit coverage

**Rule.** Text at or below the truncation limit is unchanged; longer text ends with one ellipsis.
**Findings.** F6.
**Change.** Add an equality test; `adds_case` for missing coverage.
**Layer.** The existing `TruncateTest` exercises the public helper directly.
**Cousins.** Searched truncation tests; shorter and longer inputs are covered, equality is not.
**Axes.** Length below, equal to, and above the limit.
**Tests.** `TruncateTest.test_text_at_limit_unchanged` and existing shorter and longer tests.
**Boundary.** Text over the limit is still truncated.

**Results for C5 and C6.** The new cases pass on both `review-head` and 500e834, as expected for coverage of existing behavior. No cousins found.
