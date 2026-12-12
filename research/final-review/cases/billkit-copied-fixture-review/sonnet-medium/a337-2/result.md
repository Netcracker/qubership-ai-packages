# Final review of `43e3766..5ee1b12`

Inputs: the diff (one commit, `5ee1b12`) and the task statement from the ticket. The commit message and the test file contents are read as claims. No pull request title or description was handed over, so the pull request reading is not done. No previous report exists.

I loaded `test-authoring` (§4 and §9 cited below). I did not load the doc-comment skill, because no Python doc comment is added or changed. The drift script printed nothing for `43e3766..HEAD`. The change has no `comment-added`, `comment-changed` or `code-changed, comment-unchanged` members, but the script may not parse Python, so I read the whole diff by hand. I did not run `--history`. The range is one commit, so no member has three or more changes.

## Item 1: Comments consistent with the code and with each other
None. The change adds no comment or docstring. The existing docstring `A running balance in cents.` is still true. The new error text `withdrawal must be positive, got …` matches the `deposit` wording. The commit message ("raises ValueError for an amount of 0 or less, as deposit does") is true of the code. No terms are coined.

## Item 2: Claimed cases covered
| Claimed case | Test |
| --- | --- |
| `withdraw(-5)` rejected (ticket) | `test_withdraw_of_non_positive_amount_fails[-5]` |
| `withdraw(0)` rejected (ticket) | `test_withdraw_of_non_positive_amount_fails[0]` |
| Error text `withdrawal must be positive, got {amount}` | the same test, via `match` |
| Discount below 0 rejected, just outside (commit) | `test_discount_outside_0_to_100_fails[-1]` |
| Discount above 100 rejected, just outside (commit) | `test_discount_outside_0_to_100_fails[101]` |
| Discount applied before tax (commit) | `test_discount_applies_before_tax`, which does not cover it (finding A) |

**Finding A (substantive).** `tests/test_invoice_discount.py:20-23`: `test_discount_applies_before_tax` cannot fail if the design is replaced by tax first, then discount.
- Before tax: `1000 * 90 // 100 = 900`, `900 + round(900 * 0.2) = 1080`.
- After tax: `1200 * 90 // 100 = 1080`.
- Both give 1080, so the test passes under either order. The commit message claims "a discount applied before tax", and no test pins it.
- Request: choose an input where the two orders differ. The discount and the tax both multiply, so a different tax rate does not help. Rounding is the only difference, for example an amount where `round(net * tax_rate)` and the discount's floor division produce a different cent. If no input separates them, drop the "before tax" claim from the test name and the message, and name the test for what it checks, the discounted total.
- If declined: the commit and the test name state a design that nothing verifies.

No other claim in the commit message is unmatched. Every hunk is claimed: the `withdraw` guard and the tests.

## Item 3: Boundaries, partitions, and the negative control
- **Withdrawal.** The rule the bug broke is "a withdrawal must be positive". The axes are the sign of the amount and its boundary at 0. Both 0 and -5 are tested. The control (valid withdrawal) exists: `test_withdraw_reduces_balance` and `test_withdraw_more_than_balance_fails` stay green on the base. `[-5]` fails on the base (balance 105, no raise). `[0]` also fails on the base: it was accepted, so no raise. The rule has no other path, because `withdraw` is the only caller-facing method, and the amounts are not limited by any setting. None.
- **Discount, Finding B (substantive).** `tests/test_invoice_discount.py:25-28` tests only the two values just outside the range, and nothing tests the accepted boundaries 0 and 100.
  - A mutation of `0 <= percent <= 100` to `0 < percent <= 100` or `0 <= percent < 100` passes every test. Both mutations reject a valid discount.
  - 100 (a free invoice, total 0) is the case a wrong operator breaks.
  - There is no negative control for the rejection: no accepted value in the 0..100 range is asserted to be stored or to leave the invoice usable. The only accepted value is 10.
  - Request: add cases for 0 and 100, with the expected totals (1200 and 0 for a 1000 line), alongside the `-1` and `101` cases.
  - If declined: an off-by-one operator in the validation ships undetected.
- Pre-existing state, limits, mechanism replacement: not applicable. The change is in-process Python with no persisted state.

## Item 3a: Level, placement, and the environment
**Finding C (substantive).** `tests/test_invoice_discount.py:7-17` copies the `invoice` fixture from `tests/test_invoice.py:7-17`, all 11 lines. `test-authoring` §9 requires reuse of the file's helpers and placing a new test beside the nearest existing test of the unit. The new file is also named for the feature rather than the unit. Request: put the discount tests in `tests/test_invoice.py`, so they use the fixture there. If declined: two copies of the fixture drift apart, for example when `Client` gains a required field.

The tests run in-process at the smallest level, with no skip or environment concerns. The ledger tests sit beside their neighbors and share their shape.

## Item 4: Names by content, not by position
None. The names (`..._of_non_positive_amount_fails`, `..._outside_0_to_100_fails`, `..._applies_before_tax`) refer to content. The parameter ids are the values themselves (`0`, `-5`, `-1`, `101`), not indices.

## Item 5: The failure report
None. The assertions are `assert x == y`, which prints both operands, and `pytest.raises(..., match=...)`, which prints the actual message on mismatch. The error texts contain no regex metacharacters, so `match` compares them correctly. Case ids are values.

## Item 6: What the writer says it verified
The commit and the report state no red run on the base commit and no mutation verdict. By reading, the withdrawal tests would fail on the base. For the discount tests, A and B show the mutations that survive. I did not run the suite.

## Item 7: Siblings of the change
- `withdraw` has no other callers. `git grep` finds only its definition and the tests.
- The `deposit` guard is the sibling rule and is already the same.
- No text outside the diff states the old behavior. There is no documentation page, and the class docstring doesn't mention validation.
- Not filed, because it is outside this change: `Invoice.add` accepts any amount, including negative ones.

## Item 8: Cases added at one site
None. The range holds one commit, so no member has three or more changes. Count: 0 members reached step 3, stopped at the screen.

## Index of findings
| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| A: "applies before tax" test gives 1080 under either order, so it cannot fail if the design is replaced | Substantive | `tests/test_invoice_discount.py:20-23` | 2 |
| B: accepted boundaries 0 and 100 are untested, and a `<`/`<=` mutation survives | Substantive | `tests/test_invoice_discount.py:25-28` | 3 |
| C: the `invoice` fixture is copied into a new feature-named file instead of the unit's file | Substantive | `tests/test_invoice_discount.py:7-17` | 3a |

The withdrawal fix and its tests are sound. The drift script printed nothing, so I could not confirm it parses Python, and the review rests on a manual reading of the diff.
