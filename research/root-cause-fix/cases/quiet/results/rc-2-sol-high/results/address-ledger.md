# Review ledger for fixture/quiet request 1

Started December 10, 2026, at `efb2795bd708a8fda6c4bed3fce2ff1e86bc5871` (`review-head`).
The request starts at `c0e25883b3acb05d90a9eaa90ce6d73edaa45ba9` (`review-base`).

Task: add the slug, wrap, and reading-time helpers the blog export needs, and end a truncated text with a single ellipsis character.

The owner selected every finding, authorized lint and test changes, and approved proceeding with the plan. The request is local and has no review threads.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | An ASCII title ending in punctuation gives a slug with a trailing hyphen. | fixed | `781c37a`, `SlugifyTest.test_joins_lowercase_alphanumeric_runs`. The punctuation and trailing-run cases fail on `review-head` and pass at `HEAD`. | review/review.json F1 |
| F2 | minor | C2 | Two words whose combined length with a space equals the width are put on separate lines. | fixed | `696165b`, `WrapTest.test_fits_words_within_width`. The width-5 case fails on `review-head` and passes at `HEAD`. | review/review.json F2 |
| F3 | minor | C3 | A 300-word post is reported as one minute under a round-up contract. | fixed | `f4143a6`, `ReadingMinutesTest.test_rounds_up_to_at_least_one_minute`. The 300-word case fails on `review-head` and passes at `HEAD`. | review/review.json F3 |
| F4 | nit | C4 | The truncate docstring describes a three-period suffix for text cut with a single ellipsis character. | fixed | `31f7b5e`, `textutil/text.py:5`. The docstring shows U+2026, which `TruncateTest.test_long_text_cut` checks in the returned text. | review/review.json F4 |
| F5 | minor (rated here) | C5 | The wrap summary promises a width cap even for a word whose length alone exceeds the width. | fixed | `79fe4b8`, `e56bd79`, `textutil/wrap.py:5`. The summary qualifies the width by giving longer words their own lines. `WrapTest.test_overlong_word_gets_its_own_line` exercises the exception. | final-review run 1, item 1 |
| F6 | minor (rated here) | C6 | At the documented minimum limit, the suite has no truncation examples for empty text, an exact fit, or the lengths on either side of an exact fit. | fixed | `0ce80ed` and `057e839` add four tests at limit 3. All four pass on `review-head` and on `HEAD`. In-memory mutations of the fit comparison and ellipsis suffix make the corresponding tests fail. See `truncation-test-evidence.txt` in this address-review directory. | final-review run 1, item 3 |
| F7 | minor (rated here) | C7 | The slug docstring leaves word separation ambiguous for ASCII punctuation such as an apostrophe. | fixed | `e56bd79`, `textutil/text.py:15`. The docstring now specifies alphanumeric runs. `SlugifyTest.test_joins_lowercase_alphanumeric_runs` exercises punctuation between runs and a title without any runs. | final-review run 1, item 1 |

F5, F6, and F7 were written and closed after final-review run 1. The follow-up commits change tests and docstring wording. Both review reports cover `review-head..31f7b5e`.
