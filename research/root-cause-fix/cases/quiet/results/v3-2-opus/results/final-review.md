# Final review

## Run 1

Reviewer: a fresh general-purpose subagent following the final-review skill.

I filled the form over `git diff review-base` (the committed part to `review-head` plus the uncommitted rest). The suite passes: 9 tests, OK. I modified no file and made no commit.

There are four substantive findings. Classes C1 and C2 test only part of the combinations their rule lists. The `slugify` docstring calls the parts of a slug "words", which does not match what the code does. And the commit message does not mention the change to `truncate`. All seven ledger rows are fixed, and no code outside the named layer decides any class's property.

### Ledger rows

| Id | Answer | Where |
| --- | --- | --- |
| F1 | Fixed | `textutil/text.py` `slugify` hunk (`separated` flag; the hyphen is written only before a following letter or digit, and only when `out` is non-empty). Test `SlugifyTest.test_no_hyphen_at_either_end`; it fails on `review-head` per `results/tests-before.txt`. |
| F2 | Fixed | `textutil/wrap.py:11` now uses `<=`. Test `WrapTest.test_line_fits_up_to_width_inclusive`, rows `("aa bb", 5)` and `("aa bb cc", 8)`, which are red in `tests-before.txt`. |
| F3 | Fixed | `textutil/stats.py:6` uses ceiling division. Test `ReadingMinutesTest.test_partial_minute_rounds_up`, rows 201, 300 and 401, which are red in `tests-before.txt`. |
| F4 | Fixed | `textutil/text.py:5` docstring now names "…". |
| B1 | Fixed | `textutil/text.py:5` now says "limit is at least 1", which matches `text[: limit - 1] + "…"`. |
| R1 | Fixed | `TruncateTest.test_cut_ends_with_one_ellipsis_within_limit` covers length equal to limit, limit + 1, limit 1 with the text cut, and limit 1 with the text kept. |
| R2 | Fixed | Row `("aaaaa bb cc", 5)` in `WrapTest.test_line_fits_up_to_width_inclusive`. |

### Classes that change behavior

- **C1 (`slugify`).**
  - Outside the layer: no. `git grep` finds no other slug computation.
  - Combinations: partly covered. Covered: start letter × end letter, digit, one punctuation char, trailing space, and a run; start run × end letter; start run × end run; a title with no letter or digit (`"!?"`).
  - Missing: the "start with one punctuation char" kind entirely, e.g. `"(Hello World"` or `"!Hello World!"`; start run × end one punctuation char, e.g. `"...Hello World!"`.
  - **Substantive**, `tests/test_text.py:29-36`.
- **C2 (`wrap`).**
  - Outside the layer: no. `wrap.py:11` is the only width check.
  - Combinations: the first line has one less (`("aa bb", 6)`), equal (`("aa bb", 5)`), one more (`("aa bb", 4)` and `("aa bbb", 5)`), and an overlong word. A later line has only equal (`("aaaaa bb cc", 5)`).
  - Missing on a later line: one less, e.g. `("aaaaa bb c", 5)` → `["aaaaa", "bb c"]`, and one more, e.g. `("aaaaa bb ccc", 5)` → `["aaaaa", "bb", "ccc"]`.
  - **Substantive**, `tests/test_wrap.py:11-19`.
- **C3 (`reading_minutes`).** Outside the layer: no. Combinations: all eight counts are covered; 400 is in `test_whole_minutes` and the rest in `test_partial_minute_rounds_up`. No finding.

### The form

**Item 1: comments consistent with the code and with each other.**
- `comment-drift.py` parses only Java, Kotlin, Groovy and Scala, so it printed nothing here. I read the comments by hand: `truncate` (comment changed), `slugify`, `wrap` and `reading_minutes` (comments added), and the module docstrings of `stats.py` and `wrap.py`.
- `truncate`, `wrap` and `reading_minutes` are consistent with their code. Nothing narrates the change with "now" or "no longer".
- Finding at `textutil/text.py:12`: the docstring says "words joined by single hyphens". The code joins runs of letters and digits, which is how the ledger's C1 rule states it. A reader takes "words" as whitespace-separated and expects `"don't"` → `"dont"`, but the code returns `"don-t"`; `"C++ & C#"` returns `"c-c"`. Request: "…its runs of letters and digits in lower case, joined by single hyphens, with no hyphen at either end." **Substantive.**

**Item 2: claimed cases covered.**

| Claimed case | Test |
| --- | --- |
| Slug helper | `SlugifyTest.test_words`, `test_no_hyphen_at_either_end` |
| Wrap helper | `WrapTest.test_breaks_between_words`, `test_line_fits_up_to_width_inclusive` |
| Reading-time helper | `ReadingMinutesTest.test_whole_minutes`, `test_partial_minute_rounds_up` |
| A truncated text ends with one ellipsis character | `TruncateTest.test_long_text_cut`, `test_cut_ends_with_one_ellipsis_within_limit` |

- Commands: the README's test command is unchanged and matches the one given.
- Reverse reading: the commit message of `e472095`, "Add slug, wrap, and reading-time helpers for the blog export", does not mention the `truncate` change. Its output goes from "..." to "…", and its precondition drops from at least 3 to at least 1. Only the task statement claims this. Request: add a sentence about the `truncate` change to the commit message when the uncommitted part is committed. **Substantive**, `textutil/text.py:5-8`.

**Item 3: boundaries, partitions, and the negative control.**
- Negative controls are present: `("aa bb", 6)`, the 199- and 200-word rows, `test_short_text_unchanged`, and `test_words`.
- No test calls `slugify("")` or `wrap("")`; the expected results are `""` and `[]`. Request: add one row each. **Substantive**, `tests/test_text.py:29` and `tests/test_wrap.py:11`.
- The partition gaps of C1 and C2 are listed under the classes above.
- The change replaces no earlier state, mechanism or limit.

**Item 3a: level, placement, and the environment.** None.

**Item 4: names by content, not by position.** None.

**Item 5: the failure report.** None. Every check is `assertEqual`, which prints the operands. The `subTest` keys and messages name the inputs.

**Item 6: what the writer says it verified.** Red-run evidence is in `results/tests-before.txt`. R1 and R2 add tests only, and no red run is stated for them.

**Item 7: siblings of the change.** None.

### Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| C1 combinations: no "start with one punctuation char" title; no start run × end one punctuation char | Substantive | `tests/test_text.py:29-36` | Classes / 3 |
| C2 combinations: a later line lacks the one-less and one-more cases | Substantive | `tests/test_wrap.py:11-19` | Classes / 3 |
| The `slugify` docstring says "words"; the code joins runs of letters and digits (`"don't"` → `"don-t"`) | Substantive | `textutil/text.py:12` | 1 |
| The commit message does not mention the change to `truncate` (ellipsis, limit precondition) | Substantive | `textutil/text.py:5-8` | 2 |
| No empty-input row for `slugify` or `wrap` | Substantive | `tests/test_text.py:29`, `tests/test_wrap.py:11` | 3 |

### Disposition (added by the session, not the reviewer)

All five fixed as ledger rows V1–V5: rows added to the C1 and C2 tables, the `slugify` docstring rewritten, and the fix
commit's message describes the `truncate` change (`e472095` itself is left as reviewed). No fix changed behavior, so
final review was not rerun.
