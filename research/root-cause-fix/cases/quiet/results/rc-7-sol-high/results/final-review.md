# Final review

## Run 1

Reviewed `review-head..98a32be` against the original request in `review-base..review-head`. The request adds slug, wrap, and reading-time helpers for the blog export and uses a single ellipsis character when truncating text. I checked the four fix commits and the tests against the original review, ledger, plan, and recorded runs.

### Comments consistent with the code and with each other

- **Substantive.** `textutil/text.py:7` says “Return text of at most limit characters.” A caller reading the summary misses the U+2026 marker. The body at `textutil/text.py:9` says “Truncated text ends with a single ellipsis (…).” A caller could read that as a guarantee about the terminal run of ellipsis characters. For example, `truncate("ab…de", 4)` returns `"ab……"` because the retained prefix already ends with an ellipsis. Put the length-triggered shortening and the addition of one `…` character in the summary. State that text at or below the limit passes through and retain the minimum limit in the body. See `pythondoc-authoring` §§1 and 3.
- **Substantive.** `textutil/wrap.py:5` says “Split text into lines of at most width characters, breaking only between words.” A caller reading that sentence could treat `width` as a strict maximum, but the body allows a longer line for an oversized word. `wrap("a abcd b", 3)` returns a four-character line for `"abcd"`. Qualify the width promise in the summary with the oversized-word exception. See `pythondoc-authoring` §§1 and 3 and `english-developer-style` §4, “Keep a truth condition in the sentence it limits.”

The `slugify` and `reading_minutes` docstrings agree with the revised bodies. The changes add no inline comments or terms that require a definition.

### Claimed cases covered

| Claim | Named test |
| --- | --- |
| An ASCII title becomes lowercase alphanumeric words joined by single hyphens. Title-boundary separators contribute no hyphen. | `SlugifyTest.test_words` and `SlugifyTest.test_joins_only_alphanumeric_words` |
| Wrapping breaks between words. A line can reach the width exactly, and an oversized word gets a line of its own. | `WrapTest.test_breaks_between_words` and `WrapTest.test_respects_width_at_word_boundaries` |
| Reading time uses 200 words per minute, counts each partial minute as a whole one, and returns at least one minute. | `ReadingMinutesTest.test_counts_partial_minutes_as_whole` and `ReadingMinutesTest.test_whole_minutes` |
| Truncation adds U+2026 within the limit. Short text passes through. | `TruncateTest.test_long_text_cut` and `TruncateTest.test_short_text_unchanged` |

The commits add no commands, error messages, settings, dependency changes, or behavior outside these claims. The repository's existing discovery command is recorded in the plan with its successful outcome.

### Boundaries, partitions, and the negative control

None. The behavior changes exercise each axis recorded in the plan as required by `test-authoring` §4.

| Class | Rule, axes, and coverage | Base-passing control |
| --- | --- | --- |
| C1 | Join lowercase alphanumeric runs with single hyphens. `test_joins_only_alphanumeric_words` covers leading, trailing, both-end, and interior separators, a mixed-case word with a digit, a separator-only title, and an empty title. `test_words` covers an ordinary two-word title. The plan restricts the documented domain to ASCII titles. | `"Hello, World"` produces `"hello-world"`. The reported input adds `!` at the end. |
| C2 | Keep a word on the current line when it and its separating space fit. `test_respects_width_at_word_boundaries` covers candidate lengths under, at, and over the width, multiple exact-width lines, an exact-width starting word, an oversized word, and empty or whitespace-only text. The plan leaves minimum width and invalid-type handling unspecified. | `"aa bb"` splits at width 4 and stays on one line at width 6. |
| C3 | Round up at 200 words per minute with a one-minute minimum. `test_counts_partial_minutes_as_whole` covers zero, a partial first minute, and both sides of 200 and 400 words. `test_whole_minutes` covers 400 words. The plan leaves the maximum and non-string results unspecified. | Exactly 200 words stay at one minute, and exactly 400 stay at two. |

C4 changes the docstring and preserves the existing truncation behavior and precondition. The change set has no persisted state, inherited settings, retry mechanism, or enclosing limits to exercise.

### Level, placement, and the environment

None. Each new test invokes its helper directly in the existing `unittest.TestCase` class and needs no service, file, or optional dependency.

### Names by content, not by position

None. The slug and wrap subtests identify the input by its content or its relation to the limit. Reading-time subtests report the word count as an input value.

### The failure report

None. All three changed test methods use `assertEqual` to print the result and expectation, and `subTest` identifies the failing input by condition or word count. The recorded failures display both operands.

### What the writer says it verified

The recorded run in `results/tests-before.txt` applies the final regression tests to `review-head` production code. It shows three slug failures, two wrap failures, and four reading-time failures with the reported wrong results. The other subtests in those three methods pass on `review-head`. The full suite in `results/tests-after.txt` reports eight passing methods. The plan ties the passing run to `98a32be`. No red behavior test is owed for the C4 docstring edit under `test-authoring` §3.

### Siblings of the change

None. `git grep` found two direct test call sites each for `slugify`, `wrap`, `reading_minutes`, and `truncate`, in `tests/test_text.py`, `tests/test_wrap.py`, and `tests/test_stats.py`. No other source calls the helpers. Repository searches for slug separators, line width, reading-time rounding, and ellipsis output found no parallel implementation. The text-splitting calls in wrapping and reading time serve distinct rules. The repository has no helper registry or exhaustive list to update.

### Ledger evidence

| Row | Status supported | Evidence |
| --- | --- | --- |
| F1 | Fixed | `c90d62c` groups alphanumeric runs before joining them. The reported title fails with `'hello-world-'` on the starting implementation in `results/tests-before.txt:6`. `tests/test_text.py:20` expects `'hello-world'`, and the final suite passes. |
| F2 | Fixed | `33c818e` accepts a candidate line of exactly `width` characters. The width-5 example fails with two lines in `results/tests-before.txt:42`. `tests/test_wrap.py:13` expects a single line, and the final suite passes. |
| F3 | Fixed | `8e11583` adds a minute for remaining words. The 300-word example returns 1 on the starting implementation in `results/tests-before.txt:96`. `tests/test_stats.py:17` expects 2, and the final suite passes. |
| F4 | Fixed | `98a32be` replaces the reference to three periods with the ellipsis character in `textutil/text.py:9`, matching the marker appended at line 13 and asserted in `tests/test_text.py:11`. The comment finding above concerns the scope and placement of that corrected description. |

### Findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The truncation summary omits the marker, and the body can be read to guarantee exactly one terminal ellipsis. | Substantive | `textutil/text.py:7` | 1 |
| The wrap summary gives an unconditional maximum width. | Substantive | `textutil/wrap.py:5` | 1 |

The comment drift script ran on both ranges and produced no entries because it has no Python parser, so I checked the Python files directly. The optional `sb` semantic search could not download its indexing model, so I used tracked-file and repository text searches for the sibling check.
