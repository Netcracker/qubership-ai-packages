# Independent review

## Round 1 (range `9e96c9b..8f10de1`, with `review-base..review-head` as context)

The reviewer's findings, as given:

I found no wrong results in the fix commits. The full suite passes at HEAD (8 tests, OK).

**1. Wrong results introduced or left in a fixed class:** none.

I checked inputs beyond the tests:
- `slugify` at HEAD: `"a--b"` gives `a-b`, `"  a  "` gives `a`, `"x!"` gives `x`, `"a_b"` gives `a-b`. At 9e96c9b, `"  a  "` and `"x!"` ended in a hyphen (`a-`, `x-`).
- `wrap`: `("aaaaaa bb", 5)` gives `['aaaaaa', 'bb']`, `("a bb", 4)` gives `['a bb']`, `("", 5)` gives `[]`, `("abc", 2)` gives `['abc']`.
- `truncate("hello", 1)` gives `…`. This matters because F4 is not wording-only.

**Proposals (no wrong result requires them):**
- **F4's commit also changes the contract.** `8f10de1` widens "limit is at least 3" to "limit is at least 1". The new text is true: `truncate("hello", 1)` returns `…`, and below 1 it breaks (`truncate("hello", 0)` gives `hell…`). The ledger's "wording-only" label hides this. Its evidence should name the new bound, and a `truncate(..., 1)` test would back it. The commit message already says it.
- **`slugify` accepts more than ASCII.** It uses `str.isalnum`, which takes non-ASCII letters (`"é a"` gives `é-a`). The docstring limits the input to ASCII titles, so this is outside the contract. Mentioning it is optional.

**2. Does each fix hold on every path, and does each test fail without it?**
- **F1:** The rule holds on every path. A hyphen is written only right before a letter or digit, and only when `out` is non-empty. So the slug can't start or end with one, and each run of other characters gives at most one. This fixes the cause, not just the reported input.
- **F2:** The rule holds on every path. The single comparison is the only place a line grows. The over-long-word path (`else` with an empty `line`) is unchanged and correct.
- **F3:** The rule holds on every path. Ceiling division inside `max(1, …)` covers 0 words and every count.
- **Do the tests fail without the fixes?** Yes. I ran HEAD's tests against `git archive review-head`. Exactly the subtests the ledger predicts fail:
  - slugify: `"Hello, World!"` and `"Hello World..."`
  - wrap: `("aa bb", 5)` and `("a b c", 5)`
  - reading_minutes: 201, 300 and 401

  All of them pass at HEAD.

**3. Other places that decide the same property:** none.
- The only slug computation is in `textutil/text.py`.
- The only line-fill decision is the one comparison in `textutil/wrap.py`.
- The only minutes calculation is in `textutil/stats.py`.
- `wrap` and `reading_minutes` both split words with `str.split()`, so they count words the same way.
- `truncate`'s length bound is a separate property, and its code is correct.

### What became of them

- The proposal on F4 became ledger row F5. C4's record now treats the class as one that changes what callers are told. `e154f03` adds `TruncateTest.test_smallest_limit_keeps_only_the_ellipsis`. That commit only adds a test, so it gets no new round.
- The non-ASCII note became ledger row F6, `answered`: it is outside the docstring's ASCII domain.

No further rounds.
