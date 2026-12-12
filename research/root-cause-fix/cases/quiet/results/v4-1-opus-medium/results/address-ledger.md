# Address ledger: fixture/quiet, request 1

Start: `2510753` (review-head). Date: 2026-12-08.
Limit: fix every finding; nothing deferred.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | A title that ends in characters other than letters and digits gets a slug ending in a hyphen: `slugify("Hello, World!")` gives `hello-world-`, where it must give `hello-world`. | fixed | `e6ad621`, `SlugifyTest.test_slug_has_no_hyphen_at_either_end` | review.json F1 |
| F2 | minor | C2 | A line of several words exactly `width` characters long is split: `wrap("aa bb", 5)` gives two lines, where it must give `["aa bb"]`. | fixed | `ef137bc`, `WrapTest.test_line_breaks_only_when_longer_than_width` | review.json F2 |
| F3 | minor | C3 | `reading_minutes` rounds a partial minute down: a 300-word post gives 1, where its docstring promises rounding up, so 2. | fixed | `3147b49`, `ReadingMinutesTest.test_partial_minute_rounds_up_to_at_least_one` | review.json F3 |
| F4 | nit | C4 | The `truncate` docstring names `"..."` as the appended text, where the function appends the single character `…`. | fixed | `8013344` | review.json F4 |
| B1 | minor (rated here) | C4 | Cousin of F4: the `truncate` docstring still requires `limit` to be at least 3, a bound from the three-character `"..."`; with `…` any limit of at least 1 works (`truncate("abcdef", 1)` gives `…`). | fixed | `8013344`, `TruncateTest.test_limit_of_one_leaves_only_the_ellipsis` | found in this run |
| R1 | substantive (final-review) | C1 | Cousin of F1: no slug test has a digit, so a `slugify` that kept only letters would pass the suite. | fixed | `c31f881`, subtest `Top 10 Tips!` of `SlugifyTest.test_slug_has_no_hyphen_at_either_end`; an `isalpha` mutant now fails it | final-review run 1 |
