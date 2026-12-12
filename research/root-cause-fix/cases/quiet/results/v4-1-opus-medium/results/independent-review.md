# Independent review

## Round 1 (commits 2510753..8013344)

I found no defects in `2510753..HEAD`. All 10 tests pass at HEAD, and all five ledger rows hold beyond the reported inputs. I changed nothing in the repository, and the temporary worktree is removed (`git status` is clean).

**1. Findings on 2510753..HEAD**

- None substantive.
- Taste only, `textutil/text.py:5`: the docstring source writes the ellipsis as the escape `"…"`, not the character itself. It is a normal string, so `help()` and `__doc__` show `…` (checked), but someone reading the source sees the escape. This is not a request.

**2. Ledger rows**

I checked each rule against a reference version of the rule over every small input, not just the reported cases. There were 0 mismatches. For the "fails without the fix" column, I ran HEAD's tests against the code at `2510753` in a temporary worktree: 6 subtests failed.

| Row | Rule holds on all relevant inputs | Named test fails without the fix |
| --- | --- | --- |
| F1 / C1 | Yes. Checked all titles up to 5 characters built from `aZ1 -!_` against "lower-case letter/digit runs joined by single hyphens". The fix only emits a hyphen when a letter or digit follows a run of other characters (`text.py:14-22`). | Yes: `'Hello, World!'` gives `'hello-world-'` and `'Hi  !!'` gives `'hi-'`. The cases `--Hello`, `!!!`, `a -- b` and `Hello World` already pass at 2510753, so they guard against regressions rather than reproduce the bug. |
| F2 / C2 | Yes. Checked widths 1–7 and up to 4 words of length 1–4 against a reference version of the `<=` rule. Words longer than `width` still get a line of their own. | Yes: `wrap('aa bb', 5)` gives `['aa', 'bb']`. `aa b`, `aa bbb` and `one two three`/8 pass at 2510753. |
| F3 / C3 | Yes. Checked word counts 0–1000 against `max(1, ceil(n/200))`. | Yes, at 201, 300 and 401 (1≠2, 1≠2, 2≠3). |
| F4 / C4 | Yes. The docstring now names U+2026, which matches `text.py:8`. | Not applicable: this is a docstring-only fix, so no test can fail without it. |
| B1 / C4 | Yes. For limits 1–8 and texts of length 0–9, the result is at most `limit` long, ends in `…` when cut, and is unchanged otherwise. | No. `test_limit_of_one_leaves_only_the_ellipsis` also passes at 2510753, because the code already appended `…` there. It pins the behaviour the docstring now states. It does not reproduce a defect, which is expected for a docstring fix. |

One out-of-contract input: `truncate("abc", 0)` gives `"ab…"`, which is longer than the limit. The docstring now requires a limit of at least 1, so it doesn't break the stated contract.

**3. Other places deciding these properties**

None. `git grep` for `...`, `// 200`, `< width`, `isalnum` and `limit` finds only the lines above. `textutil/__init__.py` is empty, and `README.md` only describes the test command.

## Round 2 (commit c31f881, prompted by final-review run 1)

I found no substantive problems in `c31f881`. R1 is fixed, and the C1 rule now holds and is tested on the digit path.

**What the commit changes:** it adds one line, the subtest `("Top 10 Tips!", "top-10-tips")` at `tests/test_text.py:27`. It changes no code under `textutil/`. The full suite passes: 10 tests, OK.

**Does the new subtest catch an `isalpha` slug?** Yes. I extracted HEAD with `git archive` into a scratchpad copy outside the repo, replaced `isalnum` with `isalpha` at `textutil/text.py:16`, and ran the suite. Exactly one test failed, the new subtest:
```text
FAIL: test_slug_has_no_hyphen_at_either_end (tests.test_text.SlugifyTest) (title='Top 10 Tips!')
AssertionError: 'top-tips' != 'top-10-tips'
```
I then removed the copy and confirmed it was gone.

**Does the C1 rule hold?** Yes. `slugify` (`textutil/text.py:11-22`) keeps only characters that pass `isalnum` after lowercasing. It writes a hyphen only when it is about to add a letter or digit and something is already in the output, so a slug never starts or ends with a hyphen, and a run of separators between two words becomes one hyphen. The tests cover each part of the rule:
- **Separators at the end:** `Hello, World!`, `Hi  !!`
- **Separators at the start:** `--Hello`
- **No letters or digits:** `!!!`
- **Digits:** `Top 10 Tips!`
- **A run of separators inside:** `a -- b`
- **A plain title:** `Hello World`

**Other places deciding the property:** none. `slugify` is the only code that builds a slug. `textutil/wrap.py`, `textutil/stats.py` and the empty `textutil/__init__.py` contain no slug or letter-and-digit logic, and `README.md` only describes the test command. That matches C1's "Check: none (one member)".

**Taste only, not a request:** the digit subtest sits in a test named `test_slug_has_no_hyphen_at_either_end`, but what it checks is that digits are kept. A separate name such as `test_digits_are_kept` would make clearer what a failure means. The failure message names the title, so this does not hide anything.

The ledger's R1 row (`fixed`, `c31f881`, "an `isalpha` mutant now fails it") is accurate. The working tree was clean before and after the review.
