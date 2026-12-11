I've finished going through the change, and the report follows.

# Final review: `43e3766..HEAD` (5ee1b12, "Reject a non-positive withdrawal, and test invoice discounts")

**Inputs.** I had the diff (3 files), the ticket, and the commit message. No pull request title, description or merge base was handed over, so the PR paragraph of item 2 is skipped. There is no earlier report. I loaded `test-authoring` and `root-cause-fix`. No Python doc-comment skill is installed. `comment-drift.py` printed nothing in both modes because it only parses `.java`, `.kt`, `.kts`, `.groovy` and `.scala` files (`EXT`, line 39), so I found the members by reading the diff.

## Item 1: comments consistent with the code and with each other
none. The change adds no comments. The only comment above changed code is `Ledger`'s class docstring, "A running balance in cents." (`billkit/ledger.py:2`), and it is still true. The one new expression, `amount <= 0`, matches `deposit` and needs no comment. No new terms are coined.

## Item 2: claimed cases covered

| Claimed case | Source | Test |
| --- | --- | --- |
| `withdraw(-5)` is rejected | ticket | `test_withdraw_of_non_positive_amount_fails[-5]` |
| `withdraw(0)` is rejected | ticket, commit | `test_withdraw_of_non_positive_amount_fails[0]` |
| Rejected "as `deposit` rejects one" (`ValueError`, same message shape) | ticket | same test, `match="withdrawal must be positive, got {amount}"` |
| A negative amount no longer raises the balance | commit | **no test asserts the balance** (see the finding under item 3) |
| The discount is applied before tax | commit | `test_discount_applies_before_tax`: **the name promises more than the body checks** |
| Discounts −1 and 101 (just outside 0–100) are rejected | commit | `test_discount_outside_0_to_100_fails[-1]`, `[101]` |

**Finding (substantive):** `tests/test_invoice_discount.py:19`, `test_discount_applies_before_tax`.
- Subtotal 1000 with a 10% discount and 20% tax gives 1080 in either order: (1000·0.9)·1.2 = (1000·1.2)·0.9. A percentage discount and a percentage tax commute.
- So the test would still pass if `total()` applied the discount after tax. The claim in the commit message and the test name has no test.
- The two orders differ only through the rounding in `total()` (`//` for the discount, `round` for the tax). I checked this with plain arithmetic, not by running the project.
  - Subtotal 5 with a 50% discount: before tax gives 2 (net 2, tax `round(0.4)` = 0). After tax gives 3 (5 + 1 = 6, then 6·50//100 = 3).
  - Subtotal 8 with a 10% discount: before tax gives 8, after tax gives 9.
- **Request:** use an input where the order changes the result, with a comment on why the value was chosen. Alternatively, rename the test to what it does check (the discount reduces the total).
- **If declined:** a later change that moves the discount after tax keeps this test green.

Reverse direction: every hunk is claimed by the commit message.

## Item 3: boundaries, partitions, and the negative control

**Finding (substantive):** `tests/test_invoice_discount.py:25–28`.
- The valid boundaries of `apply_discount`, 0 and 100, are not tested. Only the values just outside them (−1 and 101) are.
- `test-authoring` §4, *Each boundary and its neighbors*, asks for the minimum, the maximum, and the value just outside each.
- With the current tests, `if not 0 < percent < 100` would stay green while rejecting a 0% or a 100% discount.
- **Request:** a parameterized test that `apply_discount(0)` gives total 1200 and `apply_discount(100)` gives total 0, on the fixture's 1000-cent line.
- **If declined:** an off-by-one at either end goes unnoticed.

**Finding (substantive):** `tests/test_ledger.py:20–25`, and in the same way `tests/test_invoice_discount.py:25–28`.
- The bug was that a negative withdrawal raised the balance. The rule it broke: a withdrawal of 0 or less is rejected and leaves the balance unchanged.
- The new test checks only that `ValueError` is raised. It never checks that `ledger.balance` is still 100.
- `test-authoring` §3, row *A change to an error or failure path*, says a failing case also asserts the state left behind.
- **Request:** add `assert ledger.balance == 100` after the `raises` block. Likewise, `invoice.discount` (or `total()`) should be unchanged after a rejected discount.
- **If declined:** code that changes the balance and then raises, which is the reported symptom plus an exception, passes the test.

Checked with no finding:
- Withdrawal: 0 is the boundary, −5 is the negative partition, and each is tested on its own against a balance of 100, so the over-balance rule cannot mask the result.
- The positive control already exists: `test_withdraw_reduces_balance` withdraws 30.
- The value just inside, 1, is not owed: for integer cents, no plausible wrong operator passes 0 and 30 but fails 1.
- No earlier state, mechanism or limit is involved.

## Item 3a: level, placement, and the environment

**Finding (substantive):** `tests/test_invoice_discount.py:7–16`.
- The `invoice` fixture is copied word for word from `tests/test_invoice.py:7–16`.
- The new tests sit in a file named after the feature rather than beside the existing `Invoice` tests.
- `test-authoring` §9 says *A new test goes beside the nearest existing test of the unit it exercises* and *A new test uses the helpers the file already has*.
- **Request:** move both tests into `tests/test_invoice.py` and use its fixture. If a separate file is kept, move the fixture to `tests/conftest.py`.
- **If declined:** the two client setups drift apart. For example, a change to `tax_rate` in one file changes the expected totals in only one of them.

The level is right: all tests are small and in-process. The ledger test sits beside its neighbors. No test needs an optional service.

## Item 4: names by content, not by position
none. The test names describe content. The parameter ids are the values themselves (`0`, `-5`, `-1`, `101`). No ordinals appear.

## Item 5: the failure report
none. `assert invoice.total() == 1080` is a bare pytest assert, which prints both operands. The `pytest.raises(match=…)` checks show the expected pattern on a mismatch. No case id is an index.

## Item 6: what the writer says it verified
Neither the commit message nor anything handed over states a red run of `test_withdraw_of_non_positive_amount_fails` on 43e3766, or a mutation verdict. On the base commit, `withdraw(-5)` would not raise and the test should fail, but that is not recorded.

## Item 7: siblings of the change
none.
- `deposit` (`billkit/ledger.py:7`) already rejects amounts of 0 or less. The ticket names it as the model.
- `git grep -n 'withdraw('` finds only the definition and the tests. Nothing else in `billkit/` lowers the balance.
- `Invoice.add` also accepts a non-positive amount. It is not under the same rule: an invoice line can plausibly be a credit, and neither the ticket nor any docstring says lines must be positive.
- No doc or comment describes the old behavior of `withdraw`.

## Item 8: cases added at one site
none. The script does not parse Python. By hand, the range has one commit, and `Ledger.withdraw` and `Invoice.apply_discount` each changed at most once, so no member passes the three-change screen.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| "Applies before tax" test passes with the discount after tax too (1000/10% gives 1080 either way) | Substantive | `tests/test_invoice_discount.py:19` | 2 |
| Valid discount boundaries 0 and 100 untested | Substantive | `tests/test_invoice_discount.py:25` | 3 |
| Rejection tests don't check balance or discount unchanged | Substantive | `tests/test_ledger.py:20`, `tests/test_invoice_discount.py:25` | 3 |
| `invoice` fixture copied into a new file instead of tests going beside the existing `Invoice` tests | Substantive | `tests/test_invoice_discount.py:7` | 3a |

`comment-drift.py` does not parse Python, so the comment and history inputs were found by reading the diff by hand, and no PR title, description or merge base was available for the pull request check.
