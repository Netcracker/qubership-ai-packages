# Final review: `43e3766..5ee1b12`

The guard in `Ledger.withdraw` is correct and matches `deposit`. There are four substantive findings, all in the tests. The main one is that the "before tax" test also passes when the discount is applied after tax.

I read the code and worked out the values by hand and with a separate script. I did not run the project or its tests.

## Item 1: comments consistent with the code and with each other

None. The change adds or edits no comments. The class docstrings above the changed code ("A running balance in cents.") and beside the new tests ("amounts are … in cents") are still true. No terms are coined.

## Item 2: claimed cases covered

| Claimed case | Source | Test |
| --- | --- | --- |
| `withdraw(-5)` is rejected | ticket, commit message | `test_withdraw_of_non_positive_amount_fails[-5]` |
| `withdraw(0)` is rejected | ticket, commit message | `test_withdraw_of_non_positive_amount_fails[0]` |
| It raises `ValueError`, as `deposit` does | ticket, commit message | the same test; type and message match the form at `billkit/ledger.py:9` |
| The invoice discount has tests | ticket | `tests/test_invoice_discount.py` |
| The two values just outside 0 to 100 | commit message | `test_discount_outside_0_to_100_fails[-1]` and `[101]` |
| The discount is applied before tax | commit message, test name | **not established, see below** |

**Finding 2.1, substantive: `tests/test_invoice_discount.py:19`, `test_discount_applies_before_tax`.** The name and the commit message promise an order that the body does not exercise.
- **Why it passes either way:** with a subtotal of 1000, 10% off, and 20% tax, before-tax gives 900 + 180 = 1080. After-tax gives 1200 × 0.9 = 1080. The two orders differ only through rounding, and this input has none.
- **What the test does catch:** a discount that is ignored (1200), or tax charged on the undiscounted amount (1100).
- **Request:** use a subtotal where the orders differ. For 992, `total()` should be 1070: net is 892 after rounding down, plus tax of 178. After-tax gives 1190 × 0.9 = 1071.
- **If declined:** moving the discount after tax leaves the suite green under a test named for that order.

Read the other way, every hunk is claimed by the commit message. The change adds no commands for anyone to run. No pull request text was handed over, and the task describes none.

## Item 3: boundaries, partitions, and the negative control

The rule the bug broke is that a withdrawal must be positive. Its one axis is the amount. The existing `test_withdraw_reduces_balance` (30) is the control that stays green on the base commit.

**Finding 3.1, substantive: `tests/test_invoice_discount.py:25`, accepted discount boundaries missing.** The tests cover -1 and 101 but not 0 and 100, the smallest and largest accepted values (`test-authoring` §4, *Each boundary and its neighbors*).
- **Request:** add a parameterized test on a subtotal of 1000: 0% gives 1200 and 100% gives 0.
- **If declined:** changing `0 <= percent <= 100` to `0 < percent < 100` rejects a valid 0% or 100% discount, and no test fails.

**Finding 3.2, substantive: `tests/test_ledger.py:20`, smallest accepted withdrawal missing.** The tests cover 0 but not 1, the smallest valid amount in cents.
- **Request:** add a case where withdrawing 1 from a balance of 100 leaves 99, for example as a row of a parameterized `test_withdraw_reduces_balance`.
- **If declined:** a guard written as `amount <= 1` rejects a valid one-cent withdrawal, and no test fails.

**Finding 3.3, substantive: `tests/test_ledger.py:21`, balance not asserted after a rejection.** The ticket's symptom is that the balance rises, but the test checks only that an exception is raised. `test-authoring` §3, in its row on a change to an error or failure path, asks for the state left behind as well.
- **Request:** add `assert ledger.balance == 100` after the `with` block.
- **If declined:** a `withdraw` that changes the balance and then raises passes the test while still showing the reported symptom.

The change involves no inherited state, replaced mechanism, or limit on the same work.

## Item 3a: level, placement, and the environment

The level is right: every test is in-process and goes through the public interface. The ledger test sits beside its neighbors.

**Finding 3a.1, substantive: `tests/test_invoice_discount.py:7-16`, copied fixture.** The `invoice` fixture is a line-for-line copy of the one in `tests/test_invoice.py`, which already tests the same class (`test-authoring` §9, *A new test goes beside the nearest existing test* and *A new test uses the helpers the file already has*).
- **Request:** move both discount tests into `tests/test_invoice.py`, use its fixture, and delete the new file.
- **If declined:** the two copies can drift apart. The 20% tax rate behind the expected totals would then have to be kept the same in two places.

## Item 4: names by content, not by position

None. I checked the test names, parameter ids, messages, and commit message, and none refers to anything by position.

## Item 5: the failure report

None. The equality check is a bare `assert` that prints its operands. The exception checks give the type and message, and the parameter ids are the input values.

## Item 6: what the writer says it verified

Not stated. Neither the commit message nor the handover mentions a failing run on the base commit or a mutation result. The withdrawal cases should fail on the base with `DID NOT RAISE`, judging from the code. The discount tests cover behavior that already existed, so only a mutation could show they can fail, and Finding 2.1 names one that `test_discount_applies_before_tax` misses.

## Item 7: siblings of the change

None. `withdraw` has no callers outside `tests/test_ledger.py`. `deposit`, the only other method that changes the balance, already rejects 0 and less. A search for `withdraw` and `discount` across the tracked files found no text that states the old behavior.

## Item 8: cases added at one site

None. The range has one commit, so the one changed non-test member, `Ledger.withdraw`, has one change and stops at the three-change screen.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| 2.1 The "before tax" test also passes when the discount is applied after tax | Substantive | `tests/test_invoice_discount.py:19`; commit `5ee1b12` message | 2 |
| 3.1 Accepted discount boundaries 0 and 100 are untested | Substantive | `tests/test_invoice_discount.py:25` | 3 |
| 3.2 The smallest accepted withdrawal, 1, is untested | Substantive | `tests/test_ledger.py:20` | 3 |
| 3.3 The rejected-withdrawal test does not assert that the balance is unchanged | Substantive | `tests/test_ledger.py:21` | 3 |
| 3a.1 The `invoice` fixture is copied into a second file for the same class | Substantive | `tests/test_invoice_discount.py:7-16` | 3a |

`comment-drift.py` printed nothing in either mode for these Python files, so I read the changed members and their history by hand, and the Python doc-comment skill (`pythondoc-authoring`) is not installed, though no comment in this change needed it.
