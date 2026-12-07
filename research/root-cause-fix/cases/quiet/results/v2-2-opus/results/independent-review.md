# Independent review

## Round 1 (fresh general-purpose subagent, diff `review-base..b861d8e`)

I found no correctness defects. The ledger's `fixed` claims hold. There are two small test or contract gaps, listed below.

Checks I ran:
- The suite passes at HEAD: 10 tests, OK.
- I ran the HEAD tests against the `review-head` code. Five subtests fail there, as expected: stats words=201 and 300, slugify `'Hello, World!'` and `'Hello World...'`, and wrap width=5.
- README.md has no stale text about `"..."` or a limit of 3. The diff does not touch it.
- The working tree is clean, so the fixes are in commit b861d8e, not in the working tree as the task statement says.

**Findings**

1. `tests/test_text.py:8` (minor, test gap): no test covers the boundary where the text is exactly `limit` long. `test_short_text_unchanged` only checks `len < limit`. If `len(text) <= limit` became `<`, `truncate("abc", 3)` would return `"ab…"` instead of `"abc"` and every test would still pass. Add a case such as `truncate("abcd", 4) == "abcd"`.
2. `textutil/text.py:8` (nit): `limit=0` falls outside the documented contract and is silently wrong. `truncate("abcdef", 0)` returns `"abcde…"`, which is 6 characters, not at most 0. The docstring now says the limit is at least 1, so this is within contract. A guard or a clamp would make the failure loud.
3. `textutil/text.py:12` (nit): the slugify docstring scopes the input to ASCII, but nothing rejects other input. `slugify("Café")` returns `"café"`, so non-ASCII text can end up in a URL slug. This is acceptable as a stated precondition; it is noted only because the slug is used in a URL.

**Per-row verdicts**

| Row | Fixes the cause? | Test? |
| --- | --- | --- |
| F1 | Yes. `rstrip("-")` removes the trailing hyphen at its source, whatever the trailing punctuation. The `out and` guard already prevents a leading hyphen. | Yes. It fails without the fix (`"Hello, World!"` and `"Hello World..."`). |
| F2 | Yes. The fit check changed from `<` to `<=` at its only site. | Yes. It fails without the fix (width=5). The width=4 and width=6 subtests are the controls. |
| F3 | Yes. Ceiling division, and `max(1, …)` keeps the minimum of 1. | Yes. It fails without the fix (201 and 300 words). The 0, 1, 199 and 200 boundary cases are present. |
| F4 | Yes. The docstring now names `"…"` (U+2026). | Not applicable (docstring only). |
| B1 | Yes. The docstring now says the limit is at least 1, matching `limit - 1`. | `test_limit_of_one_leaves_only_the_ellipsis` pins the contract the docstring now states. It also passes on `review-head`, because the code was already correct and only the docstring was stale. |

## Round 2 (fresh general-purpose subagent, commit eb72345)

No findings. HEAD resolves R1, and the evidence for disputes R2 and R3 checks out.

- **R1 (fixed):** HEAD adds `TruncateTest.test_text_exactly_limit_long_unchanged`, which asserts `truncate("abcd", 4) == "abcd"`. I changed `<=` to `<` at `textutil/text.py:6` in a scratch copy of HEAD and the suite went from 11 passing to 1 failure. So the test pins the boundary. Without the mutation, all 11 tests pass at HEAD.
- **R2 (disputed, evidence holds):** the docstring at `textutil/text.py:5` says "limit is at least 1", so limit 0 is outside the contract. At limit 0, `text[:-1] + "…"` returns a text as long as the input. At review-base, `truncate` had the same out-of-contract behavior: with its precondition "limit is at least 3", `truncate("abcdef", 2)` gave `"abcde..."`, longer than the limit.
- **R3 (disputed, evidence holds):** the docstring at `textutil/text.py:12` does say "an ASCII title", so a non-ASCII title is outside the stated input.
