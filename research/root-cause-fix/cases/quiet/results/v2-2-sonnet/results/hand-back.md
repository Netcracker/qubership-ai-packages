All four findings are fixed, in two commits on `main`. Nothing was pushed and nobody was replied to. The suite passes (11 tests).

Limit: none. You said to fix every finding, defer nothing, and go on without waiting for approval.

| Finding | Fix |
| --- | --- |
| F1 (major): `slugify` ended with a hyphen. | `slugify` now collects the words and joins them with `-`, so no hyphen is emitted for a leading or trailing run. |
| F2 (minor): `wrap` broke a line exactly `width` long. | `<` became `<=` at `wrap.py:11`. |
| F3 (minor): `reading_minutes` rounded down. | It now rounds up (ceiling division), with a floor of 1. |
| F4 (nit): the `truncate` docstring still said `...`. | It now names the single `…` character. I also changed "limit is at least 3" to "at least 1", because the code works for limit 1 and the 3 came from the three-dot ellipsis. |

- **Checks:** none built. Each class had one member and no cousins, so I added no lint rule and left the test setup alone.
- **Tests:** table-driven cases per class, with controls (inner symbol run, width plus one, 200 words). Run against the `review-head` code, the new tests give 7 failures (`results/tests-before.txt`).
- **Independent review:** 1 round by a fresh subagent. It found nothing, and its fixes changed no behavior, so the step ended.
- **Final review:** 2 runs by a fresh subagent. Run 1 asked for a `truncate` boundary test (len == limit) and a `slugify` digit test, and I added both. Run 2 found nothing substantive.
- **Left as taste, untested:** `truncate` with limit 0, `wrap("")`, and `slugify` with non-ASCII input. The `slugify` docstring says "ASCII", but `isalnum` keeps Unicode letters.

The plan and ledger are in `results/`, with the diff and review notes.
