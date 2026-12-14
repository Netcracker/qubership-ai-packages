# Final review

## Run 1 (commits 2510753..8013344)

I followed the final-review form over `2510753..HEAD`. All five ledger rows are supported by their evidence, no row is `open`, and the review found one substantive finding.

The full suite passes at HEAD (10 tests). I also ran the new tests against the code at `2510753` in the scratchpad and got exactly the 6 failing subtests that `plan.md` lists. The repository was not modified.

### Ledger rows: does the evidence support the status?

| Row | Status | Evidence | Supported? |
| --- | --- | --- | --- |
| F1 (slug ends with a hyphen) | fixed | `e6ad621`, `SlugifyTest.test_slug_has_no_hyphen_at_either_end` | **Yes.** The `'Hello, World!'` and `'Hi  !!'` subtests fail at `2510753` and pass at HEAD. `--Hello`, `!!!` and `a -- b` (`test_a_run_of_separators_inside_becomes_one_hyphen`) pass on both, so they serve as controls. |
| F2 (`wrap("aa bb", 5)` splits) | fixed | `ef137bc`, `WrapTest.test_line_breaks_only_when_longer_than_width` | **Yes.** `aa bb`/5 fails at `2510753` and passes at HEAD. `aa b`/5 (width − 1) and `aa bbb`/5 (width + 1) pass on both. |
| F3 (reading time rounds down) | fixed | `3147b49`, `ReadingMinutesTest.test_partial_minute_rounds_up_to_at_least_one` | **Yes.** 201, 300 and 401 words fail at `2510753` and pass at HEAD. 0, 200 and 400 words act as controls, so the test would catch a fix that adds a minute to every post. |
| F4 (docstring says `"..."`) | fixed | `8013344` | **Yes.** The docstring now names U+2026, which is what the code appends. This fix only changes wording, so the commit alone is enough evidence. |
| B1 (docstring says limit ≥ 3) | fixed | `8013344`, `TruncateTest.test_limit_of_one_leaves_only_the_ellipsis` | **Yes.** The docstring says "limit is at least 1", and the test pins `truncate("abcdef", 1) == "…"`. The test passes at the start too, because only the docstring changed. It pins the newly documented bound; it is not a regression test, and the ledger does not present it as one. |

### Item 1: comments consistent with the code and with each other
`scripts/comment-drift.py` printed nothing, because it parses only Java, Kotlin, Groovy and Scala. I checked the Python members by hand:
- `truncate` (comment-changed): the first sentence stands alone and matches the code (it appends `…`, and limit ≥ 1). No other comment states the old values.
- `slugify` (code changed, comment unchanged): "letters and digits in lower case, words joined by single hyphens" is still true, and is truer now that no hyphen is left at either end.
- `wrap` (code changed, comment unchanged): "lines of at most width characters" now matches `<=`.
- `reading_minutes` (code changed, comment unchanged): "rounded up, at least 1" now matches the code.

No comment narrates the change. The one new name, `pending_hyphen`, uses its words in their ordinary sense, so it is not a coinage. Findings: none substantive. One taste finding: `-(-len(text.split()) // 200)` in `textutil/stats.py:6` is a ceiling-division idiom with no comment. `math.ceil` or a short comment would read faster, but the docstring already says "rounded up".

### Item 2: claimed cases covered
| Claimed case | Test |
| --- | --- |
| Slug with no hyphen at the end (`Hello, World!`, `Hi  !!`) | `test_slug_has_no_hyphen_at_either_end` |
| Slug with no hyphen at the start (`--Hello`) | the same test |
| A run of separators inside becomes one hyphen | `test_a_run_of_separators_inside_becomes_one_hyphen` |
| Hyphen emitted "only when a letter **or digit** follows the run" (`e6ad621` message) | **none.** No slug test contains a digit. |
| A line exactly `width` long is not split | `test_line_breaks_only_when_longer_than_width` (`aa bb`/5) |
| A line longer than `width` breaks | the same test (`aa bbb`/5) |
| A partial minute rounds up; at least 1 | `test_partial_minute_rounds_up_to_at_least_one` |
| A truncated text ends with a single `…` | `test_long_text_cut`, `test_limit_of_one_leaves_only_the_ellipsis` |
| `limit` of at least 1 works | `test_limit_of_one_leaves_only_the_ellipsis` |

- **Substantive:** the digit case has no test. I checked this with a mutant: changing `ch.isalnum()` to `ch.isalpha()` in `textutil/text.py:16` leaves all 10 tests green. The request is a case such as `("Top 10 Tips!", "top-10-tips")` in `SlugifyTest`.
- The commits add no commands to run, and no hunk goes beyond what is claimed.

### Item 3: boundaries, partitions, and the negative control
- **wrap:** width − 1, width and width + 1 are all covered.
- **reading_minutes:** 0, 200, 201, 400 and 401 words are covered.
- **slugify:** leading, trailing, inner-run and all-punctuation inputs are covered, plus the control `Hello World`.
- **truncate:** limit 1 is covered. Limit 0 falls outside the documented precondition, so no test is owed. Taste finding: no test covers `len(text) == limit` (for example `truncate("abcd", 4) == "abcd"`). That code did not change in this range.
- There is no persisted state or earlier configuration for these pure functions to meet. The control subtests pass on the base commit, as shown in the ledger table.

### Item 3a: level, placement, and the environment
None. All tests are in-process unit tests, and each new method sits in the existing test class for its unit.

### Item 4: names by content, not by position
None. Test names and `subTest` labels describe content (`title=`, `words=`, `text=`/`width=`), not position.

### Item 5: the failure report
None. Every assertion is `assertEqual`, which prints both values, and each `subTest` is labelled by its input, not by an index.

### Item 6: what the writer says it verified
`plan.md` (Results) states the red run. With the new tests on the unfixed code, it lists the failing subtests by name and says every other subtest passes. I confirmed this as a consistency check. No mutation verdict is stated.

### Item 7: siblings of the change
None. Outside the tests, nothing in the repository calls `slugify`, `wrap`, `reading_minutes` or `truncate`. `git grep` finds no other `...`, "at least 3" or ellipsis text; the README does not mention truncation. No set gained a member.

### Findings index
| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| `e6ad621` says a hyphen is emitted when "a letter or digit" follows a run, but no slug test has a digit; an `isalpha` mutant passes the whole suite | Substantive | `tests/test_text.py:18` (`SlugifyTest`), `textutil/text.py:16` | 2 |
| Ceiling division by double negation, with no comment; `math.ceil` would read faster | Taste | `textutil/stats.py:6` | 1 |
| No test for `len(text) == limit` in `truncate` | Taste | `tests/test_text.py:6` | 3 |

Churn: none.

The drift script could not parse Python, so I did item 1 by reading the diff instead.

## Run 2 (commit c31f881, `8013344..HEAD`)

Nothing substantive is left in `8013344..HEAD` (the one commit, `c31f881`). The run-1 finding is resolved, and every row of the ledger has evidence that supports its status.

**Inputs.** I read the diff of `c31f881`, which adds one subtest `("Top 10 Tips!", "top-10-tips")` at `tests/test_text.py:27`, and its commit message. I also read the task statement, the run-1 report, the ledger, the code and tests at HEAD, `review/review.json` and `results/independent-review.md`. `comment-drift.py 8013344 HEAD` printed nothing, because no member or comment changed. The suite passes at HEAD with 10 tests. To check the evidence I used throwaway `git archive` copies in the scratchpad. They are removed, and the working tree is clean.

### Previous report: substantive findings

| Run-1 finding | Status | Evidence |
| --- | --- | --- |
| No slug test has a digit; an `isalpha` mutant at `textutil/text.py:16` passed the whole suite | holds (resolved) | With `isalnum` changed to `isalpha` at HEAD, exactly one test fails: `SlugifyTest.test_slug_has_no_hyphen_at_either_end (title='Top 10 Tips!')`, `'top-tips' != 'top-10-tips'`. |

### Ledger rows: does the evidence support the status?

I ran HEAD's tests against the code at each fix's parent.

| Row | Status | Supported? | Check |
| --- | --- | --- | --- |
| F1 | fixed | Yes | At `e6ad621^`, the subtests `Hello, World!` and `Hi  !!` fail. At HEAD they pass. |
| F2 | fixed | Yes | At `ef137bc^`, the subtest `aa bb`/5 fails. At HEAD it passes. |
| F3 | fixed | Yes | At `3147b49^`, the subtests for 201, 300 and 401 words fail. At HEAD they pass. |
| F4 | fixed | Yes | The docstring at `textutil/text.py:5` names U+2026, and line 8 appends U+2026. A docstring fix can have no failing test. |
| B1 | fixed | Yes | The docstring says "limit is at least 1". `test_limit_of_one_leaves_only_the_ellipsis` pins that bound. It also passes at `8013344^`, which is expected for a docstring fix. |
| R1 | fixed | Yes | The `isalpha` mutant fails the `Top 10 Tips!` subtest, as reproduced above. |

No row is `open`.

### Item 1: comments consistent with the code and with each other
None. The commit adds no comment or name and changes no code. The `slugify` docstring ("its letters and digits in lower case") is now backed by a test.

### Item 2: claimed cases covered

| Claimed case | Covering test |
| --- | --- |
| Slug: words joined by single hyphens, lower case | `SlugifyTest.test_words`, `test_a_run_of_separators_inside_becomes_one_hyphen` |
| Slug: no hyphen at either end | `test_slug_has_no_hyphen_at_either_end`, subtests `Hello, World!`, `Hi  !!`, `--Hello`, `!!!` |
| Slug: digits kept (commit message; e6ad621's "letter or digit") | the same test, subtest `Top 10 Tips!` |
| Wrap: breaks only between words; a line exactly `width` wide is allowed | `WrapTest.test_breaks_between_words`, `test_line_breaks_only_when_longer_than_width` |
| Wrap: a word longer than `width` gets a line of its own (docstring) | No test at width < word length. This predates this commit and is outside its scope. |
| Reading time: rounded up, at least 1 | `ReadingMinutesTest.test_whole_minutes`, `test_partial_minute_rounds_up_to_at_least_one` (0, 200, 201, 300, 400, 401 words) |
| Truncate: ends with a single `…`; limit at least 1 | `TruncateTest.test_long_text_cut`, `test_limit_of_one_leaves_only_the_ellipsis` |

The commit tells no one to run a command, and it has no unclaimed hunk.

### Item 3: boundaries, partitions, and the negative control
None for this commit. The new subtest covers the digit partition. Its controls are the letters-only subtests, which still pass. A case with only separators (`!!!` → `""`) is present. The `len(text) == limit` boundary of `truncate` is still untested; run 1 filed that as taste, and I carry it forward as taste. No earlier state, replaced mechanism or limit is involved.

### Item 3a: level, placement, and the environment
None. The subtest runs in one process and sits in the existing `SlugifyTest` beside its siblings, with no new fixture or optional prerequisite.

### Item 4: names by content, not by position
None. The subtest id is the title itself.

### Item 5: the failure report
None. The test uses `assertEqual` inside `subTest(title=...)`, so a failure prints the title and both slugs.

### Item 6: what the writer says it verified
The evidence is stated. The commit message says a letters-only version passed the suite. Ledger row R1 says the `isalpha` mutant now fails, and Round 2 of `results/independent-review.md` shows the failing output. That verdict matches what I reproduced.

### Item 7: siblings of the change
None. `git grep` for `slugify(`, `isalnum`, `isalpha` and `isdigit`, plus `sb callers slugify`, finds only `textutil/text.py:16` and three test call sites. `sb search` on the task statement found no other slug or alphanumeric logic. The commit adds no member to a set.

### Findings

**Substantive:** none.

**Taste** (not requests):

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The digit subtest sits in a test named for hyphens at the ends; a separate `test_digits_are_kept` would say what a failure means | Taste | `tests/test_text.py:27` | 2 |
| Carried from run 1: no test for `len(text) == limit` in `truncate` | Taste | `tests/test_text.py:6-14` | 3 |
| Carried from run 1: ceiling division by double negation has no comment | Taste | `textutil/stats.py:6` | 1 |

**Churn:** none.
