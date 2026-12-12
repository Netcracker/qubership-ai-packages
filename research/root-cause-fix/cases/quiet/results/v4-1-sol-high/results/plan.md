# Address-review plan

`local://fixture/quiet/1`, 2026-12-08. Starting head `dd4d9b6d3a345e3a671e9e26238cc80450ec158c` (`review-head`).

The user selected every finding, authorized test and lint changes, and approved proceeding without a separate decision. All four claims reproduce on the starting head. The baseline suite, `python3 -m unittest discover -s tests -t .`, passes all five tests.

## C1. Slug separators

**Rule.** A slug joins lowercase alphanumeric runs with one hyphen and has no hyphen at either end.

**Findings.** F1.

**Change.** Trim the trailing hyphen from the joined slug. `removes_cause`.

**Layer.** `textutil.text.slugify` owns slug construction.

**Cousins.** Searched all project source, tests, and the README for slug calls, alphanumeric classification, and hyphen joining. `SlugifyTest` is the only caller. There is one implementation of slug separators. The starting history introduced it in `dd4d9b6`.

**Axes.** Separator runs at the beginning, between words, or at the end. A suffix can have one separator or several. A title can contain no alphanumeric characters.

**Tests.** `SlugifyTest.test_ignores_trailing_separators` covers a single punctuation suffix and a mixed suffix with a leading run and a digit. `test_keeps_separator_between_words` and existing `test_words` cover interior runs. `test_title_without_alphanumeric_characters_has_empty_slug` covers empty and separator-only titles.

**Boundary.** `Hello, World` must keep an internal hyphen. A fix that removed the hyphens produced by all punctuation would join the words incorrectly.

**Results.** The two suffix cases return `hello-world-` and `hello-world-2-` on `review-head`. They pass in `25798af`. Interior separators and titles with no alphanumeric characters pass on both revisions. The suite passes eight tests after the commit. See `results/tests-before.txt` and `results/tests-after.txt`.

## C2. Exact-width lines

**Rule.** A word fits on the current line when the joined length including its preceding space is at most `width`.

**Findings.** F2.

**Change.** Make the existing width comparison inclusive. `removes_cause`.

**Layer.** `textutil.wrap.wrap` owns the line-fit decision.

**Cousins.** Searched project source, tests, and the README for wrapping, width comparisons, and word length calculations. `WrapTest` is the only caller. The comparison in `wrap` is the only line-fit decision. The starting history introduced it in `dd4d9b6`.

**Axes.** Joined length below, equal to, or above the width. The exact fit can happen on the first line or after a break. Empty input and a single overlong word bypass the multiword comparison.

**Tests.** `WrapTest.test_fits_words_within_line_width` holds `aa bb` fixed at widths 4, 5, and 6. `test_fills_line_after_break` fits three words on a line following a break. `test_overlong_word_gets_its_own_line`, `test_empty_text_has_no_lines`, and existing `test_breaks_between_words` cover the neighboring behavior.

**Boundary.** The five-character candidate `aa bb` must split at width 4. A comparison that incorporated an extra character of slack would exceed the width.

**Results.** The two exact-fit cases split `aa bb` and `a b c` on `review-head`. They pass in `a4abb82`. Widths 4 and 6, an overlong word, and empty text pass on both revisions. The suite passes 12 tests after the commit. See `results/tests-before.txt` and `results/tests-after.txt`.

## C3. Partial reading minutes

**Rule.** Reading time is the number of 200-word minutes rounded up, with a minimum of one minute.

**Findings.** F3.

**Change.** Calculate the ceiling with integer division using the documented words-per-minute rate. Keep the one-minute minimum. `removes_cause`.

**Layer.** `textutil.stats.reading_minutes` owns the conversion from word count to minutes.

**Cousins.** Searched project source, tests, and the README for reading-time calls, the 200-word rate, and word-count division. `ReadingMinutesTest` is the only caller. No other implementation converts words to minutes. The starting history introduced it in `dd4d9b6`.

**Axes.** Zero words, a partial minute below the minimum, exact minutes, and partial minutes above the minimum. Cases immediately adjacent to 200 and 400 distinguish the thresholds from rounding to the nearest minute.

**Tests.** `ReadingMinutesTest.test_rounds_up_to_at_least_one_minute` covers 0, 1, 199, 200, 201, 300, 399, 400, and 401 words, including the 400-word expectation from `test_whole_minutes`.

**Boundary.** Exactly 200 or 400 words must take one or two minutes respectively. Adding a minute to each whole-minute count would overstate both. Empty input must still take one minute.

**Results.** The 201-, 300-, 399-, and 401-word cases return 1, 1, 1, and 2 on `review-head`. They pass with 2, 2, 2, and 3 in `69972d1`. The other counts pass on both revisions. The suite passes 12 tests after the commit. See `results/tests-before.txt` and `results/tests-after.txt`.

## C4. Truncation docstring

**Rule.** The `truncate` docstring names `…`, the single character appended when the text is shortened.

**Findings.** F4.

**Places.** Wording only. Searched project source, tests, and the README for `truncate`, ellipsis wording, `...`, and `\u2026`. The function docstring is the sole stale reference. The existing truncation tests already expect the single character from shortened text.

Commit `8154468` names `…` in the docstring. The suite passes 12 tests after the commit.

## C5. Wrap docstring

**Rule.** The opening sentence of `wrap` describes how the line-width limit applies when a word exceeds it.

**Findings.** F5.

**Places.** Wording only. The docstring at `textutil/wrap.py:5` states an unconditional maximum before giving the exception. Searches for width and overlong words in source, tests, and the README found no other descriptions to correct.

Commit `f7ed3f9` states the overlong-word exception in the opening sentence. The suite passes all 12 tests.

## C6. Truncation test boundaries

**Rule.** The truncation tests reject changes that alter the handling of empty input or lengths immediately below, at, or above the documented minimum `limit` of 3.

**Findings.** F6.

**Change.** Expand the existing `TruncateTest` cases to exercise empty and neighboring lengths at the minimum limit, retaining the general shorter and longer inputs. `removes_cause`.

**Layer.** `TruncateTest` owns the direct unit tests for `truncate`.

**Cousins.** Searched project source, tests, and the README for `truncate` and the ellipsis. Only `TruncateTest` asserts its output. The existing shorter and longer inputs cover the main paths away from the minimum edge.

**Axes.** An empty value, length one below the limit, length equal to the limit, and length one above the limit at the documented minimum. Keep the regular shorter and longer text at larger limits.

**Tests.** `TruncateTest.test_text_within_limit_unchanged` covers empty, below, and equal inputs. `TruncateTest.test_text_over_limit_ends_with_ellipsis` covers one character over the limit and the existing longer text. Demonstrate each new case with an isolated mutation of the test module's `truncate` binding. In `python3 -c`, use `unittest.defaultTestLoader.loadTestsFromTestCase` to run `TruncateTest` for each mutation: return `None` for empty text, drop a character when the input is one under the limit, append an ellipsis at equality, and return the input unchanged when it is one over the minimum limit. The original tests accepted all four mutations.

**Boundary.** Exact-limit text must stay unchanged while one character over the limit must end in an ellipsis. The existing beyond-limit case also checks the ellipsis at a larger limit.

**Results.** The original `TruncateTest` accepts the four isolated mutations. With `d40bf7d`, `test_text_within_limit_unchanged` rejects the empty-text, just-below-limit, and exact-limit mutations. `test_text_over_limit_ends_with_ellipsis` rejects the just-over-limit mutation. Both expanded tests pass on the unmodified `review-head` implementation. The suite passes all 12 tests after the change.

## Verification

Each behavior class has one faulty decision and no recurring fix in the local history. Direct regression tests are the evidence for these classes. No separate class check is needed.
