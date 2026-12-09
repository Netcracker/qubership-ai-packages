# Round 1

All four fixes match the ledger. All 17 tests pass at `1b28ebf`. Running the same tests against the three helper modules from `review-head` reproduced the eight assertion failures recorded in `results/tests-before.txt`.

## F1. Slug separators

The rule holds throughout the ASCII title scope. The loop adds one hyphen for a separator run after an alphanumeric run. Trimming the joined result removes a terminal hyphen and preserves interior hyphens. The loop already skips leading separators. All slug construction occurs in `slugify`. The tracked callers only assert its results. See `textutil/text.py:14` and `textutil/text.py:22`.

Both tests for the changed return path fail on `review-head`. A punctuation mark after a letter yields `hello-world-`, and a mixed separator run after a digit yields `release-2-`. The tests expect `hello-world` and `release-2`. Leading separators, internal separators, separator-only titles, and empty titles have controls. See `tests/test_text.py:15`, `tests/test_text.py:18`, and `tests/test_text.py:21`.

## F2. Exact-width wrapping

The rule holds at every word append. The candidate length includes the space that joins the words, and the same inclusive comparison applies after each line break. A word wider than the limit cannot share a line with another word, since adding either word to the other would exceed the limit. `wrap` owns the only width decision. See `textutil/wrap.py:9` and `textutil/wrap.py:11`.

Both changed paths have a regression test that fails on `review-head`. The first line splits at width 5 in one test, and a later line splits at width 5 in the other. The width-4 test confirms that the same two words still split one character below their combined width. The existing width-8 test accepts a line one character below the limit. Overlong words and empty input have controls. See `tests/test_wrap.py:7`, `tests/test_wrap.py:10`, `tests/test_wrap.py:13`, and `tests/test_wrap.py:16`.

## F3. Partial reading minutes

The rule holds for every nonnegative word count. Adding 199 before dividing by 200 preserves the quotient for exact multiples and increases it by one when there is a remainder. The lower bound gives empty text one minute. `reading_minutes` owns the only word-count conversion. See `textutil/stats.py:4` and `textutil/stats.py:8`.

The single changed path has four subtests that fail on `review-head`. Counts of 201, 300, and 399 return one minute instead of two, and 401 returns two minutes instead of three. The 0-, 199-, 200-, and 400-word tests cover the minimum and whole minutes and pass on both revisions. See `tests/test_stats.py:7`, `tests/test_stats.py:10`, and `tests/test_stats.py:16`.

## F4. Truncation docstring

The docstring correctly names the appended ellipsis as one character. It also retains the maximum result length and the input requirement of a limit of at least three characters. The existing test checks the full truncated result including U+2026 and passes on both revisions. See `textutil/text.py:5`, `textutil/text.py:11`, and `tests/test_text.py:10`.
