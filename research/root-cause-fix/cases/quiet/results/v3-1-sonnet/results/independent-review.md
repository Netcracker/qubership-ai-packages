# Independent review, round 1 (fresh subagent)

1. `textutil/text.py:5` (truncate docstring, F4), minor: the docstring still says "limit is at least 3", the precondition of the old "..." ending. The code cuts at `limit - 1`, so the minimum is 1. `truncate("abcdef", 0)` returns a 6-character string. Change it to "limit is at least 1".
2. `tests/test_text.py` (truncate tests), minor: no boundary test for `len(text) == limit` (unchanged) or `limit == len(text) - 1`. Only `truncate("abcdef", 4)` cuts.

Ledger rows: F1, F2, F3 resolve the cause. F4 resolved only the reported place (finding 1).

Disposition: both valid, fixed in the follow-up commit. Neither changes behavior (a comment and tests), so no second round.
