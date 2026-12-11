# Address review plan: fixture/quiet #1

Start: `4cedaf12bf8438b9aa0c8bc1bfa38561f45fe7b4` (`review-head`). Fix every finding; test and lint changes are allowed; defer nothing. Proceed without another approval, push, or reply. The reach is the six files changed from `review-base` and their callers. A repository-wide search found no callers beyond the tests. History shows the three helpers were introduced at the start; there are no earlier fixes of their decisions.

Run `python3 -m unittest discover -s tests -t .` at the start and after each class. Commit each behavior class separately and the wording class last. Run an independent review and then final review in fresh contexts.

Baseline: all 5 original tests passed. No standalone check was built: each behavior class is a nonrecurring singleton at its owner.

## C1: Slug separators

**Rule.** For an ASCII title, a slug contains lowercased runs of letters and digits separated by single hyphens, with no separator outside those runs.
**Findings.** F1.
**Change.** Keep a separator pending after a run and emit it only when another alphanumeric character arrives. Leave the current character classification intact. `removes_cause`.
**Layer.** `slugify` is the sole owner of slug generation.
**Cousins.** Searched `slug`, hyphen handling, and alphanumeric classification in the changed files and repository callers. `tests/test_text.py` calls `slugify`; no duplicate calculation or outside caller was found.
**Axes.** Runs of alphanumeric characters: none, one, or several; separator position: leading, interior, or trailing; existing lowercase and digit handling stay intact. No invalid-input behavior is specified; non-ASCII titles are outside the documented domain.
**Tests.** `test_trailing_punctuation_does_not_add_hyphen` reproduces F1. `test_single_word_ignores_trailing_separators` covers one word followed by several separators. `test_leading_punctuation_is_ignored_and_words_are_joined` covers a leading run, an interior run, and a digit. `test_empty_title` and `test_title_without_letters_or_digits` cover no runs; existing `test_words` covers unadorned multiple words.
**Boundary.** The internal run in `"!? Version__2"` must still produce the hyphen in `"version-2"`; removing all punctuation without preserving word breaks would fail.
**Results.** Before: two slug tests fail with an extra trailing hyphen; the interior-hyphen control passes. After `881cf47`: all 10 tests pass.

## C2: Inclusive wrap width

**Rule.** Append the next word to a nonempty line if the resulting line including its space is at most `width`; a word longer than `width` has its own line.
**Findings.** F2.
**Change.** Include equality in the candidate-width comparison. `removes_cause`.
**Layer.** `wrap` is the sole owner of the width comparison.
**Cousins.** Searched `wrap`, `width`, line lengths, and whitespace splitting in the changed files and callers. `tests/test_wrap.py` calls `wrap`; `truncate` has a separate character limit, not a feed-line width decision. No other wrap calculation was found.
**Axes.** Candidate length below, at, or above the width; empty line versus a line with words; a word that fits on its own versus an overlong word. No rejection rule is documented for width or text arguments.
**Tests.** `test_joined_words_at_width_stay_together` reproduces F2; `test_joined_words_over_width_break` covers one character above it. The existing `test_breaks_between_words` covers a candidate one character below width and advancing to another line. `test_overlong_word_gets_its_own_line` and `test_blank_text_has_no_lines` cover the long-word and no-word paths.
**Boundary.** `wrap("aa bb", 4)` still splits the words; increasing the allowed width by one would incorrectly keep them together.
**Results.** Before: the exact-width test gets `["aa", "bb"]` rather than `["aa bb"]`; the above-width control passes. After `3af8c22`: all 14 tests pass.

## C3: Reading-time rounding

**Rule.** Return the smallest integer at least the whitespace-delimited word count divided by 200, with a minimum of one minute.
**Findings.** F3.
**Change.** Compute the ceiling with integer division after adding one less than the words-per-minute rate; retain the minimum. `removes_cause`.
**Layer.** `reading_minutes` is the sole owner of reading-time conversion.
**Cousins.** Searched `reading`, `minutes`, `200`, word splitting, and integer division in the changed files and callers. `tests/test_stats.py` calls `reading_minutes`; `wrap` splits words for a different purpose. No duplicate rate or conversion was found.
**Axes.** Word count at zero and one; just below, at, and just above a whole-minute boundary; a partial minute above the minimum. Text has no documented invalid partition.
**Tests.** `test_partial_minute_rounds_up` reproduces F3 at 300 words. `test_empty_post_takes_one_minute` covers zero. `test_up_to_two_hundred_words_take_one_minute` covers 1, 199, and 200 words. `test_just_over_two_hundred_words_take_two_minutes`, `test_just_under_four_hundred_words_take_two_minutes`, existing `test_whole_minutes`, and `test_just_over_four_hundred_words_take_three_minutes` cover 201, 399, 400, and 401.
**Boundary.** 400 words still take two minutes; rounding every quotient up by one would incorrectly return three.
**Results.** Before: the 201-, 300-, 399-, and 401-word tests each report one minute too few; the 400-word control passes. After `e2b147f`: all 20 tests pass.

## C4: Truncation wording only

**Rule.** The `truncate` summary describes both return outcomes: unchanged when the text fits, or cut to the limit with a single ellipsis at the end.
**Findings.** F4, FR1.
**Places.** Update the `truncate` docstring in `textutil/text.py`. Searched for `truncate`, three periods, and ellipsis references through the changed files and repository callers. No other description uses the old marker; `test_long_text_cut` already expects the new character. After final review, put both outcomes in the summary and keep the minimum limit in the body.

## C5: Wrap width wording only

**Rule.** The `wrap` summary states that fitting lines break between words and that a single overlong word can exceed the width on its own line.
**Findings.** FR2.
**Places.** Update the `wrap` docstring in `textutil/wrap.py`; the exception moves from the body to the summary. The `wrap` and `width` search for C2 found no other description to update.

## C6: Reading-time delimiter coverage

**Rule.** The reading-time tests reject counting only space-separated words instead of all whitespace-delimited words.
**Findings.** FR3.
**Change.** Add a post of 400 words joined by tabs and newlines. Its expected result is exactly two minutes, so it isolates delimiter handling from rounding. `removes_cause`.
**Layer.** `ReadingMinutesTest` owns tests of this helper; verify through the public function.
**Cousins.** The reading-time cases all live in `tests/test_stats.py`. Ordinary spaces are already covered. `WrapTest` has a separate contract; its whitespace-only case already includes a tab.
**Axes.** Separator representation: space or non-space whitespace. Keep the word count fixed to a whole-minute example that exercises the split above the minimum.
**Tests.** `test_tabs_and_newlines_separate_words`; demonstrate that the prior suite misses a `split(" ")` mutation and the new case rejects it. The unchanged production implementation passes.
**Boundary.** Existing `test_whole_minutes` uses spaces and still yields two minutes; handling non-space delimiters must not stop splitting on spaces.
**Results.** The old 7-test reading-time suite passes with the `split(" ")` mutant. The new case alone fails on the mutant (`1 != 2`); all 21 unmutated tests pass after `be6cc21`.

## C7: Empty input wrap coverage

**Rule.** Wrap tests require an empty result for both an empty string and a string made only of whitespace.
**Findings.** FR4.
**Change.** Add a direct test of an empty string at the width used by the blank-text test. `removes_cause`.
**Layer.** `WrapTest` owns coverage of `wrap` output.
**Cousins.** All direct `wrap` tests are in `tests/test_wrap.py`; the existing blank-text test covers whitespace without words, not the empty representation.
**Axes.** No words: empty and whitespace-only; words present: existing helper cases.
**Tests.** `test_empty_text_has_no_lines`; demonstrate that an empty-only mutation returning a blank line passes the old suite and fails the new case.
**Boundary.** `test_blank_text_has_no_lines` stays green, and `test_breaks_between_words` still returns lines for nonempty words.
**Results.** The old 5-test wrap suite passes with the empty-only `['']` mutant. The new case alone fails on the mutant (`['']` instead of `[]`); all 22 unmutated tests pass after `9edc577`.

## C8: Truncation boundary coverage

**Rule.** The truncation tests distinguish text that fits from text that needs cutting, including the boundary at the minimum supported limit of three.
**Findings.** FR5.
**Change.** Add exact-fit, adjacent length, and empty examples at limit three. `removes_cause`.
**Layer.** `TruncateTest` owns coverage of `truncate` output.
**Cousins.** All direct truncation tests are in `tests/test_text.py`; its two original examples cover lengths farther from the limit. No other automatic boundary checks were found.
**Axes.** Empty, just below, at, and just above the limit, with the minimum allowed limit as the parameter boundary. Below three is outside the documented domain.
**Tests.** `test_empty_text_unchanged_at_minimum_limit`, `test_text_just_under_minimum_limit_unchanged`, `test_text_at_minimum_limit_unchanged`, and `test_text_over_minimum_limit_ends_in_ellipsis`. Demonstrate that a strict less-than cutoff passes the old tests but fails the new exact-fit case.
**Boundary.** `"ab"` and `"abc"` still pass through at limit three; `"abcd"` must become `"ab…"`.
**Results.** The old text suite passes with the `<` mutant. The new exact-fit case alone fails on the mutant (`"ab…"` instead of `"abc"`); all 26 unmutated tests pass after `797a560`.

## Review outcome

The independent review of `4cedaf1..49c496e` found no wrong results or proposals. Final review of the same range confirmed F1–F4 and raised FR1–FR5. The follow-up changes only docstring wording and test coverage, so no new deliverable-behavior review round runs. For FR1 and FR2, the summaries state the cited conditions, and an AST comparison confirms the two modules are unchanged apart from those docstrings. For FR3–FR5, the targeted in-memory mutation runs show that each old suite misses the defect and its new case detects it. No persistent class check was added.

At `225f715`, 7 of the final 26 tests fail against archived `review-head` code, and all 26 pass on the unmodified `HEAD`. The before and after suite outputs are in `results/`.
