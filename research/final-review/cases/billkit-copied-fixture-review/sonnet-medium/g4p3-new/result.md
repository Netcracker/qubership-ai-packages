# Final review of `43e3766..HEAD` (commit 5ee1b12)

Skills read: `final-review`, plus the sections of `test-authoring` that items 3, 3a and 8 cite (§4, §9). This is a Python change, so no doc-comment skill applies. The change adds no doc comments or comments.

Not available or not run:
- The drift script printed nothing, for the range and for `--history`. It does not appear to parse Python. Members were read by hand.
- The task statement was handed over, so item 2 is answered from it.
- No pull request title or description was handed over, so there is no pull request reading.
- No previous report exists.
- I did not run the tests, so the claims below about what each test can detect come from reading the code.

## Item 1: Comments consistent with the code and with each other
`none`. The diff adds no comment or doc comment. `Ledger` still says "A running balance in cents", which holds. The commit message says the discount tests cover "a discount applied before tax", and that is a finding under item 2. The change coins no terms.

## Item 2: Claimed cases covered
Claimed cases:
- Task statement: `withdraw(-5)` is rejected, covered by `test_withdraw_of_non_positive_amount_fails[-5]`.
- Task statement: `withdraw(0)` is rejected, covered by `[0]`.
- Task statement: "as `deposit` rejects one" means the same message shape, `... must be positive, got N`. This holds in the code and the tests match the text.
- Task statement: the discount of an invoice gets tests. See below.
- Commit message: "a discount applied before tax" is claimed, and it has no test that can tell.
- Commit message: "the two values just outside 0 to 100" are covered by `test_discount_outside_0_to_100_fails[-1]` and `[101]`.

Finding (substantive): `test_discount_applies_before_tax` in `tests/test_invoice_discount.py:19` cannot tell a discount before tax from one after tax.
- The input is 1000, a 10% discount and a 20% tax rate.
- Before tax: 1000 → 900, then 900 + 180 = 1080.
- After tax: 1000 → 1200, then 1200 × 0.9 = 1080.
- Both orders give 1080. If `total()` were changed to discount after tax, the test would still pass.
- The commit message and the test name claim a case the body does not exercise.
- Request: use inputs where the two orders differ. With integer cents and `round`, that needs rounding to bite. For example, a subtotal and percent where `net * (100 - d) // 100` and the after-tax order differ by at least 1.
- If the writer declines: the one claimed behavior is untested, and a reorder of the two steps ships green.

No command is told to anyone, so there is nothing to list.

## Item 3: Boundaries, partitions, and the negative control
- **Ledger.** The rule is that a withdrawal is positive and does not exceed the balance. The tests cover 0, the boundary just outside the valid side, and -5, the reported input, each alone. Valid withdrawals are covered by the existing `test_withdraw_reduces_balance`, which is the control. A withdrawal of exactly the balance and a withdrawal of 1 are not tested, but the change did not touch that branch. `none` beyond that.
- **Discount.** Finding (substantive): `0` and `100` are not tested, and they are the valid boundaries.
  - `-1` and `101` are the values just outside, but nothing tests the inside edge of either bound.
  - `not 0 <= percent <= 100` could become `not 0 < percent < 100` and every test in the file would still pass. Both bounds would be wrongly rejected.
  - Request: add `0` and `100` as accepting cases. For example, `apply_discount(100)` gives a total of 0, and `apply_discount(0)` leaves the total unchanged. The second is also the negative control for the discounted total.
  - If the writer declines: an off-by-one at either end of the range goes unnoticed. The task's only ask here was "add tests", so these are the tests that carry the ask.
- No state from an earlier version, no setting reaching a new consumer, no replaced mechanism and no limit is involved.
- No decision to reuse a result is involved.

## Item 3a: Level, placement, and the environment
- **Level.** Both areas are tested in-process through the unit's interface. `none`.
- **Placement and shared setup.** Finding (substantive): `tests/test_invoice_discount.py:7-16` copies the whole `invoice` fixture from `tests/test_invoice.py:7-16`. It is the same Client construction, field for field.
  - `test-authoring` §9 says a new test goes beside the nearest existing test of the unit, "in the file or directory named for the code under test, not in a file named for the ticket", and that a long setup is not copied into every test. §7 says the same.
  - The new file is named for the feature of `Invoice`, not for a unit, and the nearest existing file is `tests/test_invoice.py`.
  - Request: move the two tests into `tests/test_invoice.py` and use its fixture. If a separate file is wanted, move the fixture to a `conftest.py`.
  - If the writer declines: the two copies of the Client construction drift apart when one changes, for example when `Client` gains a required field.
- **Ledger tests.** They are placed in `tests/test_ledger.py`, beside the sibling tests, and each builds its own `Ledger()` in the same way as the neighbors. The ledger's setup is two lines, so repeating it is fine.
- **Timeouts and optional services.** None apply.

## Item 4: Names by content, not by position
`none`. The names are `test_withdraw_of_non_positive_amount_fails`, `test_discount_outside_0_to_100_fails`, and `test_discount_applies_before_tax`. No ordinals and no position words.

## Item 5: The failure report
`none`.
- Every check is `pytest.raises` with a `match` on the full message, so a wrong message and a wrong exception type both show the operands.
- The equality assertions print both sides.
- The parameter ids are the values, `0` and `-5` and `-1` and `101`, not indexes.
- The regex in `match` contains `-` and digits only, so it is not misread as a pattern.

## Item 6: What the writer says it verified
Finding (taste): the commit message states no red run on the base commit and no mutation result. For `Ledger.withdraw`, the parametrized test would clearly fail on the base, since the guard is the only new line. For the discount tests the item 2 and item 3 findings show that two mutations survive, so the evidence is missing and also would have been negative. Request: say what was run.

## Item 7: Siblings of the change
- `Ledger.deposit` already has the same guard, with the same message shape. No change needed.
- `Ledger.withdraw` is called nowhere in the repository except in `tests/test_ledger.py` (`git grep -n 'withdraw'`). There are no other call sites.
- `Invoice.apply_discount` is called only by the new tests.
- The sibling check on stated old behavior found no text that says `withdraw` accepts any amount, and no docs page in the repository.
- Possible sibling: `Invoice.add` accepts a zero or negative amount. The task asks for nothing about it, so it is not filed, but it is the same kind of defect.

Findings: none beyond the ones above.

## Item 8: Cases added at one site
`none`. The drift `--history` printed nothing, as the script appears not to parse Python. By hand, over the range `43e3766..HEAD` (one commit), no member has three or more changes. Step *Find the pattern* stops every member, because there is only one commit to read.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `test_discount_applies_before_tax` gives 1080 in either order, so "before tax" is not tested | Substantive | `tests/test_invoice_discount.py:19` | 2 |
| Valid boundaries `0` and `100` of the discount are untested; a `<` for `<=` mutation survives | Substantive | `tests/test_invoice_discount.py:25-28`, `billkit/invoice.py:13` | 3 |
| The `invoice` fixture is copied into a new ticket-named file instead of sitting beside `tests/test_invoice.py` | Substantive | `tests/test_invoice_discount.py:7-16` | 3a |
| No red run or mutation evidence is stated | Taste | commit 5ee1b12 message | 6 |

The ledger half of the change (the guard, the message and both tests) has no findings. The discount tests are the part to change.
