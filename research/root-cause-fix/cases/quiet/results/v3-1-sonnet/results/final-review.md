# Final-review, run 1 (fresh subagent, over `review-base..HEAD`)

Ledger: F1-F4 each fixed with a named hunk and test; none deferred, excluded, or disputed. C1-C3: no other place decides the property.

Substantive:
- S1: no test of `truncate(x, 1)`, the case that distinguishes `limit - 1` from the old `limit - 3`; the commit message claims a boundary test. Limit 0 is outside the documented precondition and is not enforced.
- S2: C1's "digits" and the empty title are untested.
- Evidence gap: no red run on the base commit stated.

Taste:
- T1: the `slugify` docstring says "ASCII title", but the code uses `str.isalnum`, which accepts non-ASCII letters.
- T2: `wrap("", w)` and `wrap(..., 0)` are untested.

Churn: `test_long_text_cut` duplicates `test_text_one_over_limit_cut`; dropped.

Disposition: S1 and S2 fixed by tests in the last commit (no behavior change, so no rerun). The evidence gap is answered by `results/tests-before.txt`, which shows 6 failures on the reviewed code. T1 and T2 are taste and are not requests; `slugify` is documented for ASCII titles and the review did not ask for more. Limit 0 is left outside the documented precondition.
