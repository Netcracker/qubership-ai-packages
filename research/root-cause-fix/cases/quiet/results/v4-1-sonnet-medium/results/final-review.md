# Final review, run 1 (range 2510753..HEAD at ad9cebe)

Final review of `2510753..HEAD`. The suite passes (13 tests, OK) and the repo is unchanged.

## Ledger rows: does the evidence support the status?
- **F1:** supported.
- **F2:** supported.
- **F3:** supported.
- **F4:** partly supported. The docstring now matches the code and `test_long_text_cut` covers the single "…". The change of "limit is at least 3" to "at least 1" has no test. See finding 1.

## Items 1-7
- Item 1 (comments): none substantive. `slugify` "ASCII title" scope is from the base; not reported.
- Item 2 (claimed cases): all covered except the documented limit of at least 1 (finding 1).
- Item 3 (boundaries): `truncate` boundaries untested: `len == limit`, `len == limit + 1`, `limit == 1`. wrap on empty text untested, minor.
- Item 3a: none.
- Item 4: none.
- Item 5: taste only; two assertions in `test_no_letters_or_digits_gives_empty_slug`.
- Item 6: no red-run or mutation evidence stated for the four fixes.
- Item 7: no callers in the repo; `truncate` is the only helper whose boundaries went untested.

## Findings
| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The docstring's "limit is at least 1" is untested. Add `truncate("abc", 3) == "abc"`, `truncate("abcd", 3) == "ab…"`, `truncate("ab", 1) == "…"`. | Substantive | `textutil/text.py:5`, `tests/test_text.py:6-11` | 2, 3 (F4 evidence) |
| Split the two assertions in `test_no_letters_or_digits_gives_empty_slug`. | Taste | `tests/test_text.py:27-29` | 5 |

## What became of them
Both taken in the commit "Test the truncate boundaries and split the empty-slug cases" (tests only, no behavior change, so no new independent round and no rerun of this review). Item 6 is answered by `results/tests-before.txt` (5 failures on review-head code) and `results/tests-after.txt`.
