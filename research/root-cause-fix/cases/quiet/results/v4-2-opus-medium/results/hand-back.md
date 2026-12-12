All four review findings are fixed and committed on `main`. Each behavior fix has a test that fails on `review-head` and passes now. Nothing was pushed and no one was replied to.

**What you told me at the start:** fix every finding, defer nothing, and go ahead without waiting for approval. I could add a lint rule or a test, or change how the tests run.

**What I did, by class.** Each class has one function that owns the behavior.

| Class | Finding | What changed | Where |
| --- | --- | --- | --- |
| C1 | F1 (major): a slug ended in a hyphen | `slugify` writes a hyphen only when the next letter or digit arrives, so a slug can't start or end with one. I didn't strip hyphens after the fact | `slugify` |
| C2 | F2 (minor): a line exactly `width` wide was split | `<` changed to `<=` | `wrap` |
| C3 | F3 (minor): a partial minute was rounded down | Division now rounds up; the result is still at least 1 | `reading_minutes` |
| C4 | F4 (nit, wording only): the docstring said `"..."` | The `truncate` docstring names `…` (U+2026). It now says the smallest `limit` is 1, not 3 | `truncate` docstring |

I searched for other code that computes the same things and found none. Nothing outside `tests/` calls these helpers.

**Commits** (`review-head..HEAD`):
- `de04629` Keep hyphens off the ends of a slug
- `4e588bf` Let a wrapped line reach the full width
- `67a403c` Round a partial minute of reading time up
- `f5ccbe5` Name the ellipsis character in the truncate docstring
- `a805e04` Test truncate at its smallest limit
- `03b8e65` Test truncate at the length of its limit

**Checks:** none added. Each class has one member and isn't a repeat of an earlier fix, so a lint rule or a structural check would have nothing further to find. There are no `check-before.txt` or `check-after.txt` files for the same reason.

**Tests** (`python3 -m unittest discover -s tests -t .`):
- At `review-head`, the 3 existing tests passed.
- At `review-head` with the new tests, 5 cases fail, all on the reported inputs: slugs of `Hello, World!` and `Hello World?!`, `wrap("aa bb", 5)`, and 201 and 300 words. The boundary cases pass.
- At `HEAD`, all 11 tests pass.

**Ledger:**

| Row | Status |
| --- | --- |
| F1–F4 | fixed |
| I1: no test covered `truncate` at `limit` 1 | fixed |
| I2: `de04629` replaced the `…` escape in a test with the literal character | fixed; escape restored |
| I3: `slugify` keeps non-ASCII letters | disputed: the docstring limits `slugify` to ASCII titles |
| R1: no test covered `truncate` at its length boundary | fixed |

Nothing was excluded, declined, or deferred, so there are no follow-up issues to file. The one source, `review/review.json`, was read in full.

**Independent review:** one round. The reviewer confirmed that each fix holds beyond the reported inputs, using random inputs, and that each new test fails without its fix. It raised I1 and I2, which `a805e04` fixes. That commit only changes tests, so no second round was needed.

**Final review:** two runs.
- Run 1 had one substantive finding: the untested length boundary of `truncate` (R1), fixed in `03b8e65`. It also made four suggestions I didn't take:
  - write the rounding as `math.ceil`;
  - say in `f5ccbe5`'s message that the lower bound of `limit` changed;
  - give `slugify("")` its own test;
  - handle `limit = 0`, which is outside the documented range.
- Run 2 found nothing.

Want me to rework the history? Only by your hand. `a805e04` partly repairs `de04629` by restoring the test's escape, and you could squash it into that commit before merging.
