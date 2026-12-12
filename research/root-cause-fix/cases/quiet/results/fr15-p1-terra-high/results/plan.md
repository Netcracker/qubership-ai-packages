# Plan

Reach: files changed between review-base and review-head and their callers. No earlier fix records or relevant prior fixes exist. Starting suite: 5 tests pass with python3 -m unittest discover -s tests -t .

## C1: slug separators

**Rule.** An ASCII title's slug consists of lower-case letters and digits, with single hyphens only between words.
**Findings.** F1.
**Change.** Remove the trailing separator from the completed slug; removes_cause.
**Layer.** slugify is the sole owner of slug construction.
**Cousins.** Searched the repository for slug construction and callers; only slugify and its tests compute this property.
**Axes.** Separators at start, inside, and end; repeated separators; empty or separator-only title; letters and digits.
**Tests.** test_slug_separators covers each axis, including the reported title. Existing test_words covers a title without edge separators.
**Boundary.** Internal separators must remain hyphens.

## C2: line width

**Rule.** A word joins the current line when the resulting line fits within the width; a longer word occupies a line alone.
**Findings.** F2.
**Change.** Include equality in the fit comparison; removes_cause.
**Layer.** wrap alone owns line fitting.
**Cousins.** Searched the repository for wrap and width calculations; no other line-fitting computation or caller exists.
**Axes.** Combined length below, equal to, and above width; a word longer than width; empty text.
**Tests.** test_line_width_boundary covers below, equal, and above; existing test_breaks_between_words covers a break; test_long_word and test_empty_text cover remaining partitions.
**Boundary.** A combined line exceeding width still splits.

## C3: reading time

**Rule.** Reading time is the word count divided by 200, rounded up, with a minimum of one minute.
**Findings.** F3.
**Change.** Use integer ceiling division before applying the minimum; removes_cause.
**Layer.** reading_minutes alone owns the calculation.
**Cousins.** Searched the repository for reading-time and word-count computations; none besides reading_minutes and its tests.
**Axes.** Counts 0, below, at, and above 200 and 400, including the reported 300.
**Tests.** test_minute_boundaries covers the listed counts; existing test_whole_minutes covers 400.
**Boundary.** Exact multiples must not gain an extra minute.

## C4: truncation documentation

**Rule.** The truncation docstring names the character appended to cut text.
**Findings.** F4.
**Places.** Searched truncation and ellipsis references in the repository; the docstring is the only stale description.
