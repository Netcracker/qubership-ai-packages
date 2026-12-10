# Final review — run 1

Reviewed `78849d7..59b8cda` for fixture/quiet #1, with `review-base..review-head` as context. The task adds slug, wrapping, and reading-time helpers for the blog export and specifies a single ellipsis character at the end of truncated text. The local request title and the five commit messages are the other sources of claims. No test class has a docstring.

## Comments consistent with the code and with each other

**Substantive.** The opening sentence of `wrap` promises “lines of at most width characters” in `textutil/wrap.py:5`. A caller relying on that sentence could treat the width as an output bound. `wrap("aa longer bb", 5)` returns a six-character line, as the next paragraph and `test_gives_an_overlong_word_its_own_line` correctly describe. Put the exception in the summary, for example, “Wrap text to the given width unless a word needs a wider line.” Keep the explanation that an overlong word occupies its own line. See `pythondoc-authoring` §§1, 3, and 8 and `english-developer-style` §4 on keeping a truth condition with its claim.

The revised `truncate` docstring agrees with the return value in `textutil/text.py:14` and preserves the stated minimum. The unchanged `slugify` and `reading_minutes` docstrings describe the fixed outcomes. I checked the module summaries, the changed expressions, and the names and terms against the base. There are no added inline comments or coined terms to flag.

## Claimed cases covered

| Claim | Named tests |
| --- | --- |
| Lowercase ASCII letters and digits and join slug words with single hyphens | `SlugifyTest.test_words`, `test_joins_words_with_single_hyphens` |
| Omit trailing separators after letters or digits and return an empty slug for titles without words | `SlugifyTest.test_omits_trailing_separators`, `test_returns_empty_slug_without_words` |
| Wrap between words when a candidate exceeds the requested width and keep a line together when it fits exactly | `WrapTest.test_breaks_between_words`, `test_wraps_when_words_exceed_width`, `test_keeps_full_lines_together_before_more_words` |
| Put an overlong word on its own line and return no lines for text without words | `WrapTest.test_gives_an_overlong_word_its_own_line`, `test_returns_no_lines_without_words` |
| Estimate at 200 words per minute, round partial minutes up, and report at least one minute | `ReadingMinutesTest.test_whole_minutes`, `test_rounds_up_partial_minutes`, `test_uses_one_minute_minimum` |
| Leave text below the limit as supplied and end truncated text with one U+2026 within the given limit | `TruncateTest.test_short_text_unchanged`, `test_long_text_cut`. The minimum and equality cases are in the boundary finding below. |

**Substantive.** `tests/test_wrap.py:10` names the threshold test `test_wraps_when_words_exceed_width`, but the failing width-5 case is an exact fit and tests that the two words stay on one line. The width-6 row also expects a single line. Name the shared rule `test_wraps_only_when_candidate_exceeds_width` so a width-5 failure reports the expected behavior. See `test-authoring` §7 on naming a rule with its controls.

The diff adds no command, configuration, dependency, or behavior beyond the stated changes. The README's test command predates both ranges.

## Boundaries, partitions, and the negative control

- **Slug separators (C1).** An ASCII title yields lowercase runs of letters and digits joined by single hyphens. The axes are the position and multiplicity of separators, titles with and without alphanumeric runs, and letters or digits next to trailing punctuation. The tests cover leading and internal separator runs, trailing punctuation after letters or digits, empty and punctuation-only titles, and the ordinary spaced title. The separator checks without trailing punctuation passed in the author's red run.
- **Wrapping (C2).** A candidate fits when its words and intervening space together use at most the requested width. The width-4/5/6 rows cover either side of the boundary and equality. The width-4 and width-6 controls stayed green on the starting head. The multiline test covers an exact fit before another line and at the end. The empty and whitespace-only rows and the overlong middle word passed on the starting head.
- **Reading time (C3).** Divide the word count by 200, round up, and return at least one minute. The word-count axis covers 0 and 1, counts at and around 200 and 400, and the reported fractional case at 300 words. The minimum controls stayed green on the starting head. `test_whole_minutes` was already present at the starting head and expects two minutes for 400 words.
- **Truncation (C4 and request context).** `test_short_text_unchanged` covers a result below the limit. `test_long_text_cut` covers a cut at a limit of four and demands one U+2026. Both exercise behavior that was already present at the starting head of this review run.

**Substantive.** The C2 plan names an overlong first word as an axis in `.git/address-review/1/plan.md:37`. The test at `tests/test_wrap.py:19` puts the overlong word after a pending line, so it never tests initializing an empty line with a word wider than the width. Add `wrap("longer aa", 5) == ["longer", "aa"]` to the overlong-word coverage. See `test-authoring` §4 on paths and partitions.

**Substantive.** The revised docstring retains a minimum limit of three, and the truncation rule depends on whether the text length exceeds the limit. The existing tests at `tests/test_text.py:7` and `:10` miss equality and never call with the minimum limit. Add a boundary example where `truncate("abc", 3)` returns `"abc"` and another where `truncate("abcd", 3)` returns `"ab…"`. A length-two row at the same limit would also pin the immediate inside neighbor. The documented precondition supplies no behavior for a limit below three. See `test-authoring` §4 on boundaries and neighbors.

The changed helpers are stateless. There are no inherited files or settings, replacements of waiting mechanisms, or separate enclosing limits on their calculations.

## Level, placement, and the environment

None. Each test calls its helper in-process beside the existing tests of the same unit. The repository has no CI matrix or optional test prerequisite, and these tests need no service, filesystem fixture, or network.

## Names by content, not by position

None. Subtests identify their title, width, text, or word count, and the test and comment names contain no ordinal references. The threshold test's name is addressed under claimed cases.

## The failure report

None. The new assertions use `unittest.TestCase.assertEqual` with the actual result and literal expected value. The red report shows the differing string, list, and integer operands and names the subtests by input.

## What the writer says it verified

The author recorded eight assertion failures among the nine new test methods transplanted onto `review-head`. The failures cover the two trailing slug separators, the single- and multiline exact-width wraps, and the four partial reading times. The post-fix discovery run reports all 14 tests passing. The truncation docstring change is verified by comparing the text with the return expression and the value asserted in `test_long_text_cut`. I used the author's runs as the red and green evidence.

### Ledger evidence

| Row | Recorded status | Evidence check |
| --- | --- | --- |
| F1 | Fixed | Supported. `632ed9b` joins only alphanumeric runs, so a separator after either trailing word produces no final hyphen. Both named subtests failed in the red run and are in the green suite. |
| F2 | Fixed | Supported. `ffb4323` uses `<=` at the only candidate comparison. Both named exact-width checks failed in the red run and are in the green suite. The extra planned path missing from test coverage is recorded under boundaries. |
| F3 | Fixed | Supported. `67f4ad3` implements integer ceiling before applying the minimum. All four named partial-minute subtests failed in the red run and are in the green suite. |
| F4 | Fixed | Supported. `59b8cda` changes the docstring to a single U+2026, which agrees with the return expression and the expected value in `test_long_text_cut`. |

Evidence is in `.git/address-review/1/address-ledger.md:9` through `:12`, `results/tests-before.txt`, and `results/tests-after.txt`.

## Siblings of the change

None. `sb callers` and tracked-source searches found only test callers. I read all of them.

| Helper | Call sites | Reach of the defect |
| --- | --- | --- |
| `slugify` | `tests/test_text.py:16`, `:21`, `:24`, `:29` | Only `:21` has a trailing separator after an alphanumeric run. The other calls cover plain words, leading and internal separators, or an input without words. |
| `wrap` | `tests/test_wrap.py:8`, `:13`, `:16`, `:19`, `:24` | The equality defect reaches the width-5 row at `:13` and the exact-width lines at `:16`. The other calls or rows exercise strict fit, overflow, an overlong word, or no words. |
| `reading_minutes` | `tests/test_stats.py:8`, `:13`, `:18` | Fractional minutes beyond the minimum occur only at `:13`. The other calls cover a whole-minute result or the minimum. |
| `truncate` | `tests/test_text.py:8`, `:11` | Only the latter truncates. Both tests use the one implementation, and neither duplicates the marker's documentation. |

Tracked-source searches found no other slug grouping, candidate width comparison, reading-time calculation, ellipsis rule, or registry listing these helpers. The other use of `text.split()` is wrapping's word segmentation, to which reading-time rounding does not apply.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The wrapping summary promises a maximum for an overlong word | Substantive | `textutil/wrap.py:5` | 1 |
| The threshold test gives the wrong expectation for the red exact-fit row | Substantive | `tests/test_wrap.py:10` | 2 |
| The planned overlong-first-word path has no named test | Substantive | `tests/test_wrap.py:19` | 3 |
| Truncation lacks an exact fit and a cut at the documented minimum | Substantive | `tests/test_text.py:10` | 3 |

The drift script excludes Python, so I checked the comments manually. I used tracked-source searches for sibling symptoms because I could not verify that the semantic search command would run offline.
