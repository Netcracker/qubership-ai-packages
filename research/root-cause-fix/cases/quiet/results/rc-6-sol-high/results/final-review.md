# Final review, run 1

Reviewed `f088925..e237f0f` against the task statement, the fix commits, the request diff, and the writer’s test records. The request adds slug, wrap, and reading-time helpers for the blog export and uses one ellipsis character when truncating text. There is no separate pull request description.

## Item 1. Comments consistent with the code and with each other

**Substantive.** The `wrap` summary promises “lines of at most width characters,” but an overlong word gets a line of its own. Someone relying on the summary alone could use `width` as a guaranteed maximum for a downstream field. Qualify the summary itself, for example “Wrap text to the given width, leaving overlong words intact.” Keep the detail that each overlong word gets its own line. `textutil/wrap.py:5–7`, `tests/test_wrap.py:19–20`, `pythondoc-authoring` §§1 and 8.

The `truncate` docstring identifies U+2026 and preserves the documented minimum limit. Its two return paths agree with the docstring. The `slugify` and `reading_minutes` docstrings agree with the changed bodies. There are no added inline comments or coined terms, and the named operands and the rounding contract explain the integer ceiling expression.

## Item 2. Claimed cases covered

| Claimed case | Named test |
| --- | --- |
| An ASCII title produces a lowercase slug with single hyphens between alphanumeric runs. | `SlugifyTest.test_words`, `SlugifyTest.test_joins_alphanumeric_runs_with_one_hyphen` |
| Trailing punctuation or whitespace leaves no separator at the end of the slug. | `SlugifyTest.test_discards_trailing_punctuation`, `SlugifyTest.test_discards_trailing_separator_runs` |
| A title without alphanumerics produces an empty slug. | `SlugifyTest.test_returns_empty_slug_without_alphanumerics` |
| Line width includes the separating space. Two words stay together at exact width and split when they exceed it. | `WrapTest.test_respects_line_width` at widths 4, 5, and 6, and `WrapTest.test_breaks_between_words` |
| An overlong word gets its own line. | `WrapTest.test_puts_an_overlong_word_on_its_own_line` |
| Reading time rounds up at 200 words per minute and preserves exact whole minutes. | `ReadingMinutesTest.test_rounds_partial_minutes_up`, `ReadingMinutesTest.test_counts_exactly_200_words_as_one_minute`, `ReadingMinutesTest.test_whole_minutes` |
| Reading time has a one-minute minimum. | `ReadingMinutesTest.test_returns_at_least_one_minute` |
| Truncation stays within the limit and reserves one character for `…` only when it cuts. | `TruncateTest.test_long_text_cut`, `TruncateTest.test_short_text_unchanged` |

**Substantive.** The wrap class evidence claims that whitespace between words becomes a single separator. The wrap width examples use a single input space, and `test_returns_no_lines_for_whitespace_only` exercises text without any words. Use a tab or a run of spaces between `aa` and `bb` in an exact-width case and assert `['aa bb']`. This checks that the normalized separator counts toward the width. `tests/test_wrap.py:10–23`, `test-authoring` §4.

No added or edited commands, error messages, version requirements, dependency changes, or unclaimed behavior hunks. The discovery command in `README.md:3` predates the change.

## Item 3. Boundaries, partitions, and the negative control

- Slug separators can join alphanumeric runs, or precede and follow them. The tests cover a single internal separator, a repeated internal run with digits, leading separators, one trailing punctuation character, a trailing mixed run, and empty and punctuation-only titles. The writer’s red-run record shows that the leading/internal and no-alphanumerics tests pass on `review-head`. The documented domain is ASCII. `tests/test_text.py:14–31`, `results/tests-before.txt:1–4`.
- Wrapping permits a word to join the current line when the resulting length, including the space, is at or below the width. The rows at widths 4 and 6 surround width 5 and stay green on `review-head`. The overlong word case also stays green there. The whitespace-normalization coverage gap is in item 2. `tests/test_wrap.py:10–23`, `results/tests-before.txt:5–6,35–54`.
- Reading time rounds up with a one-minute minimum. The tests cover 0 and its first positive neighbor, the 199/200/201 and 399/400/401 boundaries, and the reported 300 words. The recorded 0, 1, 199, and 200 cases pass on `review-head`. Negative word counts cannot arise from text. `tests/test_stats.py:6–23`, `results/tests-before.txt:7–8,58–87`.
- The truncation fix in this range changes the docstring only. The two existing tests distinguish cutting and returning the input unchanged. The truncation limit was inherited. The fixes introduce no persisted data, replacement mechanism, forwarded settings, or competing limit.

**Substantive.** The wrap test checks a nonempty string without words. Add `wrap('', 5) == []` alongside it to cover an empty input explicitly. `tests/test_wrap.py:22–23`, `final-review` §2 item 3.

## Item 3a. Level, placement, and the environment

None. The new tests sit beside the existing tests of each helper and call the functions directly with in-memory inputs. The repository uses `unittest` discovery and the writer’s full run found all 15 tests. The repository has no CI configuration or optional test prerequisite.

## Item 4. Names by content, not by position

None. New method names describe the behavior. Subtests identify the input by `title`, `width`, or `word_count`.

## Item 5. The failure report

None. The assertions use `unittest.TestCase.assertEqual`, and the recorded failures display both values. Subtest reports display the width or word count. The message for the mixed trailing separator test supplies the input title.

## Item 6. What the writer says it verified

| Ledger row | Verification |
| --- | --- |
| F1 | Supported. `5a283a0` strips the final hyphen. The reported input failed with `hello-world-` on `review-head` and the fixed suite passed the assertion for `hello-world`. `textutil/text.py:22`, `tests/test_text.py:18–19`, `results/tests-before.txt:11–19`. |
| F2 | Supported. `f6b327b` uses an inclusive comparison. The width-5 row failed with two lines on `review-head` and the fixed suite passed the assertion for one line. `textutil/wrap.py:11`, `tests/test_wrap.py:10–17`, `results/tests-before.txt:35–54`. |
| F3 | Supported. `123056b` implements ceiling division. The 300-word row failed with one minute on `review-head` and the fixed suite passed the assertion for two minutes. `textutil/stats.py:6–9`, `tests/test_stats.py:10–14`, `results/tests-before.txt:66–71`. |
| F4 | Supported. `e237f0f` documents `…`, the existing implementation returns `\u2026`, and `test_long_text_cut` checks the entire result. The change is documentation only. `textutil/text.py:5–11`, `tests/test_text.py:10–11`. |

The writer ran the 10 added tests against `review-head` and recorded seven assertion failures across the slug, wrap, and reading-time fixes. The fixed suite passed all 15 tests. The ledger contains no open or unsupported rows. `results/address-ledger.md:7–12`, `results/tests-before.txt:89–92`, `results/tests-after.txt:1–5`.

## Item 7. Siblings of the change

None. `sb callers`, `git grep`, and a read of all tracked source found only the test callers below, with no separate implementation of any of the four rules.

| Helper | Other call sites and result |
| --- | --- |
| `slugify` | `tests/test_text.py:16,19,23,26,31`. The two suffix cases reproduced the defect. The ordinary internal separator, leading separators, and no-alphanumeric inputs already worked. |
| `wrap` | `tests/test_wrap.py:8,17,20,23`. Only the exact-width row reproduced the defect. The other line breaks, the overlong word, and the no-word input already worked. |
| `reading_minutes` | `tests/test_stats.py:8,14,20,23`. The four above-minimum partial-minute rows reproduced the defect. Whole minutes and the one-minute minimum already worked. |
| `truncate` | `tests/test_text.py:8,11`. The unchanged and cut results both agree with the corrected documentation. |

## Findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Wrap summary overstates the width guarantee. | Substantive | `textutil/wrap.py:5` | 1 |
| Wrap cases miss normalization between words. | Substantive | `tests/test_wrap.py:10` | 2 |
| Wrap cases omit an empty string. | Substantive | `tests/test_wrap.py:22` | 3 |

The comment-drift script emitted no rows for Python, so I inspected the comments directly. The semantic search index could not download its model in this environment, so I used the caller lookup and inspected the complete tracked source for siblings.
