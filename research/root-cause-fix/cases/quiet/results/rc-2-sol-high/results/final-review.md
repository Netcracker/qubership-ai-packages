## Run 1

Reviewed `review-head` (`efb2795`) through `31f7b5e`, including all four commit messages. The original request, `review-base..review-head`, and `review/review.json` supplied the expected behavior. `results/independent-review.md` supplied corroborating evidence. This is the first review using this form.

### Item 1 — Comments consistent with the code and with each other

I checked the changed `truncate` docstring and the unchanged `reading_minutes`, `slugify`, and `wrap` docstrings directly. `truncate` describes the U+2026 suffix at `textutil/text.py:11` and keeps the documented minimum. `reading_minutes` describes the rate, upward rounding, and one-minute minimum used at `textutil/stats.py:6`. The module docstrings agree with the helpers' roles. There are no added inline comments or coined terms.

- **Substantive.** The `wrap` summary promises “lines of at most width characters.” A reader of that sentence alone could use the function to enforce a hard line limit. The next paragraph and implementation allow a longer word on a line of its own. Include that exception in the summary, for example, “Wrap text to width characters, giving each longer word a line of its own.” `textutil/wrap.py:5`, `textutil/wrap.py:7`, `tests/test_wrap.py:20`. See `pythondoc-authoring` §3 and `english-developer-style` §4 on keeping a truth condition in the sentence it limits.
- **Substantive.** The `slugify` docstring says “words joined by single hyphens” without saying what separates them. For example, a caller who treats `O'Reilly` as one word could expect `oreilly`, while the helper produces `o-reilly`. State the criterion, for example, “Return the URL slug for an ASCII title by joining lowercase alphanumeric runs with single hyphens.” A second sentence can state the empty result for a title without letters or digits. `textutil/text.py:15`, `textutil/text.py:17`. See `pythondoc-authoring` §1 on a public contract that can be used without reading the code.

### Item 2 — Claimed cases covered

| Claim | Test evidence |
| --- | --- |
| An ASCII title yields lowercase alphanumeric groups joined by single hyphens. Leading and trailing separators yield no hyphen. A title with no alphanumeric characters yields an empty slug. | `SlugifyTest.test_joins_lowercase_alphanumeric_runs` names the title in each subtest. Cases cover `Hello World`, `Hello, World!`, `Hello, World! - `, `Part 2 / Draft`, `! Hello`, `! - `, `Blog2`, and the empty string. `tests/test_text.py:15`. |
| Wrap breaks between words, keeps an exact fit together, and breaks before a word that would exceed the width. | `WrapTest.test_fits_words_within_width` covers `aa bb` at widths 4, 5, and 6. `WrapTest.test_breaks_between_words` covers accumulation followed by a break with `one two three` at width 8. `tests/test_wrap.py:7`, `tests/test_wrap.py:10`. |
| A word wider than `width` gets its own line. Empty text yields no lines. | `WrapTest.test_overlong_word_gets_its_own_line` and `WrapTest.test_empty_text_yields_no_lines`. `tests/test_wrap.py:19`, `tests/test_wrap.py:22`. |
| At 200 words per minute, partial minutes round up and the minimum is one minute. | `ReadingMinutesTest.test_rounds_up_to_at_least_one_minute` covers 0, 1, 199, 200, 201, 300, 399, 400, and 401 words, including the reported 300-word input. `tests/test_stats.py:7`. |
| A cut string ends with one U+2026 and fits within `limit`. Short text stays intact. The documented minimum is 3 characters. | `TruncateTest.test_long_text_cut` expects `abc` plus U+2026 at limit 4, and `TruncateTest.test_short_text_unchanged` covers `abc` at limit 5. The minimum limit and exact-fit case have no named test. The request is filed under Item 3. `tests/test_text.py:7`, `tests/test_text.py:10`, `textutil/text.py:7`. |

There is no quoted error text, alternate mode, or unclaimed behavior hunk. The diff adds no instructions to run a command. The repository already documents `python3 -m unittest discover -s tests -t .` for test discovery. The writer's plan identifies that command, and `results/tests-after.txt` records a successful eight-test run.

### Item 3 — Boundaries, partitions, and the negative control

| Rule and axes | Boundaries and negative controls |
| --- | --- |
| Slugs place one hyphen between ASCII alphanumeric runs. The axes are the title content and separator position. | The title subtests cover leading, internal, trailing, and only separators, an empty title, and a mixed letter-and-digit run. The internal-only example `Hello World` passes on the base and guards against removing the hyphen between runs. Non-ASCII titles lie outside the documented domain. |
| Wrap appends a word when the combined line fits. The axis is combined length relative to width, with separate outcomes for no words and an overlong word. | Widths 4 and 6 pass on the base on either side of the width-5 failure. Separate tests cover empty text and the isolated overlong word, both green on the base. |
| Reading estimates round up partial minutes at 200 words per minute. The axis is word count around the one-minute floor and whole-minute boundaries. | The empty input and counts 1, 199, and 200 cover the floor. Cases 199/200/201 and 399/400/401 cover both neighbors of two thresholds. Exactly 200 and 400 words are base-green controls for rounding the 201- and 401-word cases. |
| Truncation appends one ellipsis when the input exceeds `limit`. The axes are input length relative to `limit` and the smallest documented limit. | The existing tests give a cut example and a short-text control. See the missing boundary cases below. |

- **Substantive.** The truncation tests use `limit=4` for a cut and `limit=5` for a short result. They leave the documented minimum, exact fit, and adjacent text lengths untested. At `limit=3`, add cases for `"ab"` yielding `"ab"`, `"abc"` yielding `"abc"`, `"abcd"` yielding `"ab…"`, and empty text yielding empty text. An exact-fit control would catch changing `<=` to `<`. The documented domain starts at limit 3 and supplies no result for limit 2. `textutil/text.py:7`, `textutil/text.py:9`, `tests/test_text.py:7`. See `test-authoring` §4 on stated boundaries, their neighbors, and testing the rule across its axes.

These helpers have no persisted state, alternate modes, or prior settings routed into a new consumer. There is no replaced retry or wait mechanism, moved limit, or other layer that enforces the same work limit in the tracked repository.

### Item 3a — Level, placement, and the environment

None. Each behavior test calls the public helper in-process with plain strings and integers. The tests live in the existing `SlugifyTest`, `WrapTest`, and `ReadingMinutesTest` classes, alongside the existing `TruncateTest`. The suite depends only on Python's standard library. No service, optional setting, or CI-specific prerequisite appears in the tracked tree. See `test-authoring` §3 and §9.

### Item 4 — Names by content, not by position

None. Test names name the outcome, and `title`, `width`, and `word_count` identify subtests by the actual input. The changed docstring has no positional reference. See `test-authoring` §7.

### Item 5 — The failure report

None. The assertions use `unittest.TestCase.assertEqual`, and the red output shows both operands, including the string and list diffs. The failing rows display the title, width, or word count. There are no boolean wrappers, redundant messages, or index-based case names. See `test-authoring` §7 and `results/tests-before.txt:5`.

### Item 6 — What the writer says it verified

`results/tests-before.txt` records seven subtest failures with the `review-head` implementation and the new tests. They comprise two slug titles, width 5, and reading counts 201, 300, 399, and 401. `results/tests-after.txt` records eight passing tests, with the command and revision identified by the plan and independent review. F4 changes a docstring, so the truncation behavior was already green at `review-head`. The evidence for the docstring correction is the recorded source comparison. The original suffix test would distinguish `review-base` by inspection of its three-period implementation. There is no recorded red run for that test on `review-base`.

### Item 7 — Siblings of the change

None. The pinned Git search agrees with the `sb callers` results. All call sites are tests, as listed below. A search for `isalnum`, slug and ellipsis terms, the wrap width calculation, `split`, and the reading-rate wording found no second decision site for any of the defects. Wrap and reading time each split text into words for their own calculation. No change adds a member to a documented setting or registration list.

| Helper | Call sites and applicability |
| --- | --- |
| `slugify` | One call in `tests/test_text.py:27`. The trailing-separator subtests reproduce F1 on `review-head`. The other titles are controls. |
| `wrap` | Four calls in `tests/test_wrap.py:8`, `tests/test_wrap.py:17`, `tests/test_wrap.py:20`, and `tests/test_wrap.py:23`. The width-5 fit case reproduces F2 on `review-head`. The multiline example, adjacent widths, overlong word, and empty text do not depend on that exact fit. |
| `reading_minutes` | One call in `tests/test_stats.py:21`. The partial-minute subtests above the floor reproduce F3 on `review-head`. The whole-minute cases and the floor agree across revisions. |
| `truncate` | Two calls in `tests/test_text.py:8` and `tests/test_text.py:11`. The cut case confirms U+2026 in the result. The short case confirms the unchanged-input outcome. Neither defines another suffix or another docstring. |

### Ledger evidence

| Row | Does the evidence support the status? |
| --- | --- |
| F1 / C1 — fixed | Yes. `781c37a` strips the pending trailing hyphen at the return in `textutil/text.py:22`. The two quoted titles fail with `hello-world-` at `results/tests-before.txt:5` and `results/tests-before.txt:17`. Both are in the final passing suite, and the internal-hyphen control remains in the same test. |
| F2 / C2 — fixed | Yes. `696165b` makes the width comparison inclusive in `textutil/wrap.py:11`. The old width-5 result is recorded at `results/tests-before.txt:29`. The final passing suite includes widths 4, 5, and 6 as independently reported subtests. The summary issue in Item 1 concerns the separate overlong-word guarantee. |
| F3 / C3 — fixed | Yes. `f4143a6` computes the ceiling at `textutil/stats.py:8` and retains the one-minute floor. The 300-word test returns 1 on `review-head` at `results/tests-before.txt:60`. The pinned test expects 2 and is included in the final passing suite. |
| F4 / C4 — fixed | Yes. `31f7b5e` updates `textutil/text.py:5` to show the same U+2026 that the unchanged body at `textutil/text.py:11` appends and `TruncateTest.test_long_text_cut` at `tests/test_text.py:10` expects. The test verifies the returned suffix. The source comparison verifies the corrected docstring. |

### Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The wrap summary promises a hard line limit even for overlong words | Substantive | `textutil/wrap.py:5` | 1 |
| The slug docstring leaves the alphanumeric run criterion unclear | Substantive | `textutil/text.py:15` | 1 |
| Truncation lacks tests at the documented minimum limit and exact-fit boundary | Substantive | `tests/test_text.py:7` | 3 |

The drift script ran but has no Python parser, so I checked Python docstrings directly. The semantic `sb search` index was unavailable because its model download failed, so I used pinned Git searches and read all matching call sites.
