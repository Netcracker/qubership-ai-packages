# Final review — run 1

# Final review

First review of `review-head..HEAD` (`4cedaf1..49c496e`) for local fixture `quiet` #1. I used `review-base..review-head` as request context. The task was to add slug, wrap, and reading-time helpers for the blog export and end truncated text with a single ellipsis character. I reviewed the commits and writer’s evidence read-only.

## Item 1. Comments consistent with the code and with each other

- **FR1 · Substantive.** The `truncate` summary, “Return text cut to at most limit characters,” omits the ellipsis and leaves the unchanged result implicit. A reader who sees only the summary misses the output format of the truncated result. Put both outcomes in the summary. “Return text unchanged if it fits, or shorten it to limit characters with a final ellipsis (`…`).” Keep the minimum limit in the body. (`pythondoc-authoring` §§1, 3.) [textutil/text.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-xk8c73ik/session/textutil/text.py:5)
- **FR2 · Substantive.** The unchanged `wrap` summary promises lines “of at most width characters,” but `wrap("aa bbbbb cc", 4)` returns a five-character line. The next paragraph gives the exception. Put it in the summary so a caller can tell whether the result fits a fixed-width field. “Wrap text at word boundaries, allowing a line to exceed width only for a single overlong word.” (`pythondoc-authoring` §§1, 3 and `english-developer-style` §4.) [textutil/wrap.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-xk8c73ik/session/textutil/wrap.py:5)

## Item 2. Claimed cases covered

| Claim | Named test or case |
| --- | --- |
| ASCII slug with lowercase letters, retained digits, and single hyphens between words | `test_words`, `test_leading_punctuation_is_ignored_and_words_are_joined` |
| Slug ignores trailing separators after one or several words | `test_single_word_ignores_trailing_separators`, `test_trailing_punctuation_does_not_add_hyphen` |
| Slug is empty for a title with no alphanumeric runs | `test_empty_title`, `test_title_without_letters_or_digits` |
| Wrap breaks between words and keeps a line that exactly fits | `test_breaks_between_words`, `test_joined_words_at_width_stay_together`, `test_joined_words_over_width_break` |
| An overlong word gets its own line, and blank text produces no lines | `test_overlong_word_gets_its_own_line`, `test_blank_text_has_no_lines` |
| Reading time uses 200 words per minute, rounds up, and has a one-minute minimum | `test_whole_minutes`, `test_partial_minute_rounds_up`, `test_empty_post_takes_one_minute`, `test_up_to_two_hundred_words_take_one_minute` (`word_count=1, 199, 200`), `test_just_over_two_hundred_words_take_two_minutes`, `test_just_under_four_hundred_words_take_two_minutes`, `test_just_over_four_hundred_words_take_three_minutes` |
| Reading time counts whitespace-delimited words, as specified in C3 | Ordinary spaces are covered by the count tests. Other whitespace between words has no named case. See FR3. |
| Truncation keeps fitting text and ends cut text with one `…` within the limit | `test_short_text_unchanged`, `test_long_text_cut`. See FR5 for the untested boundaries. |

- **FR3 · Substantive.** The reading-time suite constructs every nonempty post with ordinary spaces. An implementation that splits only on literal spaces could pass the suite and undercount words separated by tabs or newlines. Add a named case such as `reading_minutes("\t\n".join(["word"] * 201)) == 2`. (`test-authoring` §4.) [tests/test_stats.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-xk8c73ik/session/tests/test_stats.py:18)

The behavior hunks match the task and commit subjects. The change introduces no documented command, setting, dependency, or error text. There is no PR or MR for this fixture.

## Item 3. Boundaries, partitions, and the negative control

| Class | Rule, axes, and controls checked |
| --- | --- |
| C1 · Slug separators | Emit a hyphen only between ASCII alphanumeric runs. The tests cover zero, one, and several runs, with leading, interior, and trailing separators. The interior-separator control still produces `version-2` at `review-head`. |
| C2 · Inclusive wrap width | Append a word when the joined length, including the space, fits within `width`. The tests cover below, at, and above width, a new line, and an overlong word on its own line. `wrap("aa bb", 4)` still returns two lines at `review-head`. See FR4 for empty input. |
| C3 · Reading-time rounding | Use the ceiling of the whitespace-delimited word count divided by 200, with a minimum of one. The tests cover 0, 1, 199, 200, 201, 300, 399, 400, and 401 words. The 400-word control still returns two at `review-head`. See FR3 for the delimiter partition. |
| C4 · Truncation wording | Fitting text passes through and cut text ends in one ellipsis within the character limit. The existing short and long examples both pass at `review-head`. See FR5 for the boundaries. |

- **FR4 · Substantive.** `test_blank_text_has_no_lines` uses `" \t"`. The form also calls for the empty string. Add a named case asserting `wrap("", 4) == []`. (`test-authoring` §4.) [tests/test_wrap.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-xk8c73ik/session/tests/test_wrap.py:19)
- **FR5 · Substantive.** The short and long truncation tests leave the exact-fit branch, its immediate neighbors, the documented minimum `limit=3`, and empty text untested. A change from `<=` to `<` would still pass both tests. Add named cases at limit 3 for `"" → ""`, `"ab" → "ab"`, `"abc" → "abc"`, and `"abcd" → "ab…"`. The contract assigns no result below limit 3. (`test-authoring` §4.) [tests/test_text.py](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-xk8c73ik/session/tests/test_text.py:6)

The helpers have no persisted state, pass-through settings, external mechanisms, or enclosing limits in the repository. The slug contract is scoped to ASCII, and the wrap and reading-time contracts specify no invalid-input behavior.

## Item 3a. Level, placement, and the environment

none. The tests call the public helpers directly in process, sit beside the existing tests for each helper, and require no external service or optional prerequisite.

## Item 4. Names by content, not by position

none. The changed test names describe inputs or outcomes, and the subtest ID uses `word_count`, the input value.

## Item 5. The failure report

none. The changed assertions use `assertEqual` to print actual and expected operands, the writer’s red log shows the mismatched strings, lists, and integers, and no redundant messages or index-based IDs were added.

## Item 6. What the writer says it verified

none. The writer ran the 20 `HEAD` tests against archived `review-head` code and recorded seven expected failures, two for slug separators, one for exact-width wrapping, and four for partial reading minutes. All 20 passed at `HEAD`, and `test_long_text_cut` was green on both revisions. [tests-before.txt](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-xk8c73ik/session/results/tests-before.txt) · [tests-after.txt](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-xk8c73ik/session/results/tests-after.txt)

## Item 7. Siblings of the change

none. In the tracked tree, `git grep` found only test call sites for `slugify` (6), `wrap` (5), `reading_minutes` (7), and `truncate` (2), and the source and documentation search found no second implementation or out-of-diff text stating the old behavior.

## Item 8. Cases added at one site

none. Manual per-file history shows one commit per production member in the review range: `881cf47` for `slugify`, `3af8c22` for `wrap`, `e2b147f` for `reading_minutes`, and `49c496e` for `truncate`’s docstring. Each member is below the three-change threshold.

## Additional ledger check

All four rows have evidence that supports `fixed`. There are no open or unsupported rows. [address-ledger.md](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-xk8c73ik/session/.git/address-review/1/address-ledger.md:9)

| Ledger row | Status supported | Evidence |
| --- | --- | --- |
| F1 / C1 | Yes | `881cf47` emits the pending hyphen only when another alphanumeric character arrives. The two named regressions fail with the extra hyphen at `review-head` and pass at `HEAD`. |
| F2 / C2 | Yes | `3af8c22` makes the width comparison inclusive. The named exact-fit test fails with two lines at `review-head` and passes at `HEAD`. |
| F3 / C3 | Yes | `e2b147f` computes the ceiling and preserves the one-minute minimum. The 201-, 300-, 399-, and 401-word tests fail at `review-head` and pass at `HEAD`. |
| F4 / C4 | Yes | `49c496e` replaces the reference to three periods with `…`. The truncation body is identical across the review range, and `test_long_text_cut` passes on both revisions. FR1 concerns the summary’s completeness. |

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| FR1 · Truncation summary omits the two return outcomes | Substantive | `textutil/text.py:5` | 1 |
| FR2 · Wrap summary overstates the width guarantee | Substantive | `textutil/wrap.py:5` | 1 |
| FR3 · Reading-time cases omit non-space word delimiters | Substantive | `tests/test_stats.py:18` | 2 |
| FR4 · Wrap suite omits the empty string | Substantive | `tests/test_wrap.py:19` | 3 |
| FR5 · Truncation suite omits the exact-fit and minimum-limit boundaries | Substantive | `tests/test_text.py:6` | 3 |

Both writer drift commands exited 0 with empty output. I checked the Python comments and per-member history manually because the script parses JVM sources, and used `git grep` for the sibling check because the read-only `sb` invocation was blocked.
