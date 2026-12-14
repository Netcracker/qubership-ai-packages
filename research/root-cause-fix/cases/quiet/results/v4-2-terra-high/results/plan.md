# Plan

Reach: files changed by review-base..review-head and their callers. No earlier fix records exist. User chose to fix all findings, allows tests or lint and changes to the test run, defers nothing, and authorizes the plan.

## C1: slug separators

**Rule.** A slug joins nonempty runs of letters and digits with one hyphen and has no leading or trailing hyphen.
**Findings.** F1.
**Change.** Remove the final separator from the joined slug; removes_cause.
**Layer.** slugify alone computes the slug.
**Cousins.** Searched for slugify and separator computations across the repository; no other callers or slug computations found.
**Axes.** Separator position (leading, internal, trailing), repeated separators, no alphanumeric content.
**Tests.** SlugifyTest covers each position, repetition, empty output, and ordinary words.
**Boundary.** An internal separator must remain a single hyphen.
**Check.** One faulty decision; a class check is not required.

## C2: wrap width

**Rule.** Adjacent words share a line when their combined length with one separating space is at most the width.
**Findings.** F2.
**Change.** Include equality in the width comparison; removes_cause.
**Layer.** wrap alone decides line placement.
**Cousins.** Searched for wrap and width calculations across the repository; no other callers or line-placement calculations found.
**Axes.** Combined length below, equal to, and above width; an overlong word.
**Tests.** WrapTest covers the width boundary and overlong words.
**Boundary.** Words exceeding the width together must remain on separate lines.
**Check.** One faulty decision; a class check is not required.

## C3: reading minutes

**Rule.** Reading time is the word count divided by 200, rounded up, with a minimum of one minute.
**Findings.** F3.
**Change.** Use integer ceiling division; removes_cause.
**Layer.** reading_minutes alone calculates reading time.
**Cousins.** Searched for reading_minutes and reading-time calculations across the repository; no other callers or calculations found.
**Axes.** Empty, below, at, and above multiples of 200 words.
**Tests.** ReadingMinutesTest covers zero, 199, 200, 201, 300, 400, and 401 words.
**Boundary.** An exact multiple must not gain an extra minute.
**Check.** One faulty decision; a class check is not required.

## C4: truncate documentation

**Rule.** Documentation describes the single ellipsis character appended to truncated text.
**Findings.** F4.
**Places.** Searched truncation and ellipsis references throughout the repository; only the reported docstring states the old suffix.

## Results

The original suite passed at the start (5 tests). The suite passed after C1 (6 tests), C2 (8 tests), and C3 (9 tests). Cousin searches found no other computations or callers. The tests added for F1, F2, and F3 fail against review-head and pass after their respective fixes. C4 changes wording only.

## C5: wrap documentation

**Rule.** The wrap docstring states the width bound without contradicting the exception for an overlong word.
**Findings.** F5.
**Places.** Searched wrap and width references in the repository; the reported docstring alone states the width contract.

## C6: boundary coverage

**Rule.** Tests exercise empty wrapping and truncation at and just beyond the limit.
**Findings.** F6.
**Change.** Add boundary tests; removes_cause.
**Layer.** The existing unit tests own coverage of these helpers; a type or shared implementation cannot ensure tests exercise these inputs.
**Cousins.** Searched the helper tests and contracts; the existing tests cover short and truncated text and ordinary and overlong wrap words.
**Axes.** Empty wrap input; text length equal to and one greater than the truncation limit.
**Tests.** WrapTest.test_empty_text_has_no_lines and TruncateTest.test_limit_boundary.
**Boundary.** Exact-length text remains unchanged, and empty input produces no lines.
**Check.** One coverage omission per independently specified boundary, with no practical general check that infers the contract.

**Results.** Both boundary tests pass on review-head and HEAD; they cover existing behavior. The full suite passes after the test and wording fixes (11 tests). No additional cousins were found.

## C7: truncation minimum and empty input

**Rule.** Tests cover empty text and the documented minimum truncation limit.
**Findings.** F7.
**Change.** Add tests for empty input and a truncation at limit three; removes_cause.
**Layer.** The existing unit tests own coverage; no type or shared implementation can ensure tests exercise these inputs.
**Cousins.** Searched truncation tests and contract; C6 covers the length boundary at limit four.
**Axes.** Empty input and text exceeding the minimum limit.
**Tests.** TruncateTest.test_empty_text_is_unchanged and test_truncation_at_minimum_limit.
**Boundary.** Empty text remains empty, and a four-character input at limit three ends with one ellipsis.
**Check.** These are distinct contract boundaries; no practical general check infers them.

**Results.** Both tests pass on review-head and HEAD; they cover existing behavior. The full suite passes after the change (13 tests). No additional cousins were found.
