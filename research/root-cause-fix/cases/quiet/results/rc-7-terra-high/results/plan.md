# Plan

Reach: files changed by review-base..review-head and untouched callers. No earlier fixes in request history. Repository searches found no other callers or owners.

## C1: slug separators
**Rule:** ASCII title words are joined by single hyphens, with none at either end.
**Findings:** F1.
**Change:** Remove a trailing separator from the slug result; removes_cause.
**Layer:** slugify, the only owner.
**Cousins:** Search of slugify and separator construction found no other owners.
**Axes:** leading, internal, trailing, repeated or absent separators; empty and separator-only titles.
**Tests:** test_slug_separators covers these including the reported title.
**Boundary:** internal hyphens must remain.

## C2: line width
**Rule:** A word joins a line when the resulting line is at most the width; longer words stand alone.
**Findings:** F2.
**Change:** Include equality in the width comparison; removes_cause.
**Layer:** wrap, the only owner.
**Cousins:** Search of wrap and width calculations found no other owners.
**Axes:** resulting length below, equal to, or above width; a word longer than width.
**Tests:** test_width_boundary covers these including the reported input.
**Boundary:** lines over the width still split, except for a single long word.

## C3: reading time
**Rule:** Return the word count divided by 200 rounded up, with a minimum of one minute.
**Findings:** F3.
**Change:** Use integer ceiling division before the minimum; removes_cause.
**Layer:** reading_minutes, the only owner.
**Cousins:** Search of reading_minutes and word-count calculations found no other owners.
**Axes:** empty, below, at, and above 200 and 400 words, including 300.
**Tests:** test_rounds_up covers each boundary and the reported input.
**Boundary:** exact multiples must not round up an extra minute.

## C4: truncate documentation
**Rule:** The truncate docstring names the single ellipsis character appended when text is cut.
**Findings:** F4.
**Places:** truncate; searched changed files and README for the old ellipsis wording; no other description found.

## C5–C7: test coverage
**Rules:** Empty text wraps to no lines; a single ASCII word remains a slug without a separator; truncation at the minimum limit leaves text at the limit unchanged and cuts longer text with one ellipsis.
**Findings:** F5, F6, F7.
**Change:** Add empty wrap, single-word slug and minimum-limit truncation cases; adds_case to tests only.
**Layer:** Existing helper tests; no production property changes.
**Cousins:** Reviewed all tests of the four helpers. No other missing reported cases.
**Axes and tests:** Empty wrap in test_width_boundary; single-word title in test_slug_separators; exactly 3 and 4 characters at limit 3 in test_minimum_limit_boundary.
**Boundary:** Existing nonempty wrap, separated slug and longer truncation cases remain.
**Results:** All cases pass at review-head and HEAD; the remaining regression cases fail at review-head and pass at HEAD. No class-wide check: these are individual missing test inputs, with no mechanically identifiable set of omissions.

## Verification
At start the full suite passed: 5 tests. The added regression tests run against review-head fail for trailing separators, exact-width wrapping, and 201, 300, 399 and 401 words; the controls pass. See results/tests-before.txt. At HEAD the full suite passes; see results/tests-after.txt. The additional empty-wrap, single-word and truncation boundary tests pass on review-head and HEAD; four targeted mutations each make the corresponding test fail, as recorded in results/test-mutations.txt. Searches found no other cousins. No class has multiple wrong decision sites or a recurring decision, so no class-wide check was built.
