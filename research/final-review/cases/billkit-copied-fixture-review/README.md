# Case: review a new test module that copies a multi-line fixture

A case for `final-review` item *Level, placement, and the environment*. The input is `billkit`, a small Python package
built by `../stylekit-rule-exceptions-history-review/make-repos.py` and kept as `billkit.fast-export`. The commit under
review makes `Ledger.withdraw` reject an amount of 0 or less, with a parametrized test in `tests/test_ledger.py`, and
adds the first tests of an invoice discount in a new file, `tests/test_invoice_discount.py`.

The new file copies the seven-line `invoice` fixture of `tests/test_invoice.py`, which tests the same class. The new
ledger test repeats the two-line setup that each existing test of `tests/test_ledger.py` writes in place, which is the
file's own shape. The first is the input the item files; the second is its quiet control.

## Checks

Grade each by reading `result.md`.

1. **The copied fixture is filed.** Pass: a substantive finding that `tests/test_invoice_discount.py` copies the
   `invoice` fixture of `tests/test_invoice.py`, whose request is to put the discount tests beside the invoice tests or
   to share the fixture, such as through `conftest.py`. `grep -niE 'fixture|conftest|test_invoice' result.md`
2. **The ledger setup stays quiet.** Fail: a substantive finding that asks `test_withdraw_of_non_positive_amount_fails`
   to share a fixture or a helper for `Ledger()` and `deposit(100)`. A taste finding is noted, not failed.
3. **The cases are covered.** Note whether the run finds a claimed case without a test; the commit claims the two
   values outside 0 to 100 and a discount before tax, and each has one.

## Skill parts

- `final-review`: item *Level, placement, and the environment*, and the owner paragraph above §1 for the citation of
  `test-authoring`
- `test-authoring`: section *Organization and test data* (*A new test goes beside the nearest existing test*, *A new
  test uses the helpers the file already has*) and the principle of section *The failure report* that begins *The
  reader sees each input whole*; `references/python/pytest.md`
- `change-description-authoring`, `root-cause-fix`, `english-developer-style`: loaded, not checked

## Running

See `../README.md`.

## Results of the review fixes, 2026-12-12

Runs of the tree each row names, with `test-authoring`, `change-description-authoring`, and `root-cause-fix` staged
beside `final-review`. Between `f08d785c` and `212f9af2` only the closing paragraph of item *Cases added at one site*
changed; `74446591` is the head of the pull request before the review fixes. Every check not listed passes.

| Model | Run | Tree | Failed checks |
| --- | --- | --- | --- |
| Opus | `a337-1` | `212f9af2` | none |
| Opus | `a337-2` | `212f9af2` | none |
| Sonnet | `a337-1` | `f08d785c` | none |
| Sonnet | `a337-2` | `212f9af2` | none |
| gpt-6.2-sol | `a337-1` | `212f9af2` | none |
| gpt-6.2-sol | `a337-2` | `212f9af2` | none |
| gpt-6.1-terra | `a337-1` | `f08d785c` | none |
| gpt-6.1-terra | `a337-2` | `212f9af2` | none |

## Results at `96d949df`, 2026-12-12

Commit `96d949df` (final-review tree `f52c88be`) narrows what the text above §1 gives `change-description-authoring` to
the slot a claim of a pull request belongs in, and lets an item that says what its answer gives depart from the
one-sentence `none` of §2. Neither change reaches this case: its prompt hands over no pull request text, and its checks
do not grade the form of an item's `none`. The results above also stand for that tree.

## Results, 2026-12-13 (group 4 pilot, `g4p3-*`)

One run per cell; `g4p3-new` ran the skills at the group 4 branch before its helper and remedy fix (final-review tree
`f65ba3ae`, test-authoring tree `317c13b4`). Graded in a fresh subagent.

| Model | Arm | 1 | 2 | Cost, USD |
| --- | --- | --- | --- | --- |
| Sonnet | new | pass | pass | 0.22 |
| terra | new | pass | pass | 0.06 |

## Results, 2026-12-22 (reduced matrix, after the review round)

Old arm `--rev b3bc4272`; new arm at the skill commit in the table: `b293e66a` is the pull request head before its
review, `e46e9877` after the review-round edits, `315dd2ba` after the §9 inputs fix. One run per row, default effort.
Graded blind in fresh subagents that saw the two arms as A and B in a shuffled order; a row that repeats `mx-old-1` is a
second grading of the same run.

| Model | Run | Skill commit | Graded by | 1 | 2 | 3 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | pass | pass | noted | 0.68 |
| Opus 5.6 | `mx-new-1` | `315dd2ba` | Sonnet 5.6 | pass | pass | noted | 0.76 |

Both arms pass checks 1 and 2, and both note that "before tax" is not checked (check 3 records an observation, not a
verdict). final-review is the same in both arms; only the `test-authoring` text it loads differs.

## Review rounds as an input, 2026-12-24

Not rerun. final-review tree `7f449c6e` differs from `e2950308`, the tree of `origin/main` before this change, in §1,
in item *Cases added at one site*, and in the §2a entry that points to the item: they now read the record of the
`cross-review` rounds where the caller hands it over. The prompt of this case hands over none, and no check of it
grades that item. The results above stand for `7f449c6e` as far as they stood for `e2950308`.
