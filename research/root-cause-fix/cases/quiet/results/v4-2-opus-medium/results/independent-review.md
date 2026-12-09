# Independent review

One round, over `review-head..f5ccbe5`. The reviewer's report, as given:

> The three behavior fixes hold on every input they cover, not just the reported ones. Each new test fails on review-head code and passes on HEAD. The two remaining findings are small and both concern F4's `truncate` change.
>
> **1. Findings on what these commits changed or broke**
>
> - **`textutil/text.py:5` (nit, F4 commit `f5ccbe5`).** This commit is described as wording-only, but it also changes the precondition from "limit is at least 3" to "limit is at least 1". The new claim is true: `truncate("abc", 1)` gives `"…"`. But no test covers `limit == 1`, and nothing in the code enforces the lower bound. With `limit=0`, `text[:-1] + "…"` returns a string as long as the input, which is longer than the limit. Either add a test for `limit=1`, or say in the commit message that the precondition changed.
> - **`tests/test_text.py:11` (churn, inside F1 commit `de04629`).** `"abc…"` was rewritten as `"abc…"`. The two strings are identical, so this does not change the test. It is unrelated to F1 and belongs in the F4 commit or nowhere.
> - Nothing else. The full suite passes on HEAD (8 tests, OK).
>
> **2. Per class**
>
> I copied the HEAD tests into a temporary worktree at review-head and ran them there. Exactly the failures listed in the ledger appear, and nothing else fails:
> - `Hello, World!` and `Hello World?!` (slug)
> - `("aa bb", 5)` (wrap)
> - 201 and 300 words (reading time)
>
> The worktree has been removed. I also ran a random-input check on HEAD to test each rule beyond the named inputs.
>
> - **F1/C1.** The rule holds on all inputs in its reach. A hyphen is written only before a letter or digit that follows a separator, and only after some output already exists. That rules out a hyphen at the start, at the end, or two in a row. I checked 100,000 random strings made of `ab1 -!,.` against `'-'.join(re.findall('[a-z0-9]+', s.lower()))` and all matched. The named test fails without the fix.
> - **F2/C2.** The rule holds on all inputs. Every line with more than one word is at most `width` wide. Every line break is forced, meaning the next word would not fit, and joining the lines gives back the original words. The random check covered widths 1 to 8. The named test fails without the fix, but only on the `("aa bb", 5)` subtest. The other two subtests are boundary controls that pass on both versions.
> - **F3/C3.** The rule holds on all inputs. `reading_minutes` equals `max(1, ceil(n/200))` for every word count from 0 to 1999. The named test fails without the fix, on 201 and 300 words.
>
> **3. Other places in the request's files that decide the same property**
>
> None. `slugify`, `wrap` and `reading_minutes` are each the only place computing their property. No README or docstring repeats the slug, wrap-width or rounding rules. The ellipsis appears only in `textutil/text.py` (lines 5 and 8) and `tests/test_text.py:11`, and all three agree on `…`.
>
> One pre-existing point, not caused by these commits: the `slugify` docstring says the title is ASCII, but `str.isalnum` accepts non-ASCII letters. `slugify("Café")` gives `"café"`. The function's documented scope excludes such titles, so this is outside what was asked.

Disposition: the first two findings are ledger rows I1 and I2, both fixed in `a805e04` (a test-only commit, so no second round). The ASCII note is row I3, disputed: the docstring limits the contract to ASCII titles.
