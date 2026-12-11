# Final review: `43e3766..HEAD` (5ee1b12, "Reject a non-positive withdrawal, and test invoice discounts")

The task statement came from the ticket you quoted. No pull request title, description or merge base was handed over, so the pull-request paragraph of item 2 was not applied. I loaded `test-authoring`, `change-description-authoring`, `root-cause-fix` and `english-developer-style`. A Python doc-comment skill (`pythondoc-authoring`) is not installed, but the change adds no comment, so nothing depended on it. Both runs of the drift script (`comment-drift.py 43e3766 HEAD` and `--history`) printed nothing. I checked the members by hand instead.

## Item 1: comments consistent with the code and with each other
None. The change adds and edits no docstring or comment. I re-read the unchanged comments above the changed code. `Ledger`'s "A running balance in cents." (`billkit/ledger.py:2`) is still true. The new message `withdrawal must be positive, got {amount}` follows the wording of `deposit`'s message (`ledger.py:9`). The change coins no term.

## Item 2: claimed cases covered
| Claimed case | Source | Test |
| --- | --- | --- |
| `withdraw(-5)` is rejected and leaves the balance alone | task | `test_withdraw_of_non_positive_amount_fails[-5]` (asserts the raise only, see below) |
| `withdraw(0)` is rejected | task, commit | `test_withdraw_of_non_positive_amount_fails[0]` |
| It is rejected "as `deposit` rejects one": `ValueError` with the same message shape | task, commit | same test, `match=` on the message |
| "a discount applied before tax" | commit | `test_discount_applies_before_tax`: **does not establish it** |
| "the two values just outside 0 to 100" | commit | `test_discount_outside_0_to_100_fails[-1]`, `[101]` |

**Finding (substantive): `tests/test_invoice_discount.py:19-22`.** Applying the discount before tax and applying it after tax give the same answer on this input. Discount first: 1000 × 90 // 100 = 900, plus round(900 × 0.2) = 1080. Tax first: 1200 × 90 // 100 = 1080. The test therefore stays green if `total()` applies the discount after tax, which is the alternative that the name and the commit message claim it rules out. The orders only differ where the rounding differs.
- **Request:** use an input that separates them, for example `add("widgets", 1005)` with `apply_discount(50)`. That expects 602 when the discount comes first; the tax-first order gives 1206 × 50 // 100 = 603.
- **If declined:** the claim "applied before tax" has no test, and swapping the order ships green.

Read the other way, every hunk is claimed: the guard and its test by the first two sentences of the message, and the discount tests by the last.

**Pull request:** not handed over, so I read no title or description and none of their hunks.

## Item 3: boundaries, partitions, and the negative control
**Finding (substantive): discount boundaries, `tests/test_invoice_discount.py:25-28`.** Only the values just outside the range (−1, 101) are tested. The boundaries 0 and 100 are not, so nothing shows they are accepted (`test-authoring` §4, *Each boundary and its neighbors*). A mutant `0 < percent < 100` passes the whole suite.
- **Request:** a test that `apply_discount(0)` keeps the undiscounted total (1200 on the existing fixture), and one that `apply_discount(100)` gives a total of 0.
- **If declined:** a strict-inequality regression on either end ships green. These accepted values are also the controls the two rejecting cases lack.

**Finding (substantive): withdrawal rule, `tests/test_ledger.py:20-25`.** The bug broke the rule "a withdrawal of 0 or less is refused and the balance is unchanged". Its only axis is the amount (`test-authoring` §4: the bug-fix paragraph and *Each boundary and its neighbors*). There are two gaps:
- **The balance is not checked after the refusal.** The ticket's symptom is that the balance moved, but the test asserts only the raise. A version that changes `self.balance` before raising passes.
  - **Request:** assert `ledger.balance == 100` after the `pytest.raises` block.
- **The smallest valid amount, 1, is not tested.** The only accepted withdrawal in the suite is 30 (`test_withdraw_reduces_balance`), so the mutant `amount <= 1` passes every test.
  - **Request:** a test that `withdraw(1)` succeeds from 100 and leaves a balance of 99.

The ledger's prior balance does not change this outcome: a balance can never be negative, so `amount <= 0` can never also exceed the balance. No partition of the balance is owed. No inherited state, limit or replaced mechanism is involved.

## Item 3a: level, placement, and the environment
**Finding (substantive): `tests/test_invoice_discount.py:1-16`.** The new file copies the 10-line `invoice` fixture from `tests/test_invoice.py:7-16` verbatim. The tests sit in a file named for the ticket rather than beside the existing `Invoice` tests (`test-authoring` §9: *A new test goes beside the nearest existing test of the unit it exercises* and *A new test uses the helpers the file already has*; §7 principle 2).
- **Request:** move both tests into `tests/test_invoice.py`, use its `invoice` fixture there, and delete the new file.
- **If declined:** the two fixtures drift apart, for example a tax-rate change made in only one of them, and the discount expectations quietly test a different client.

The level is right: every test is small and in-process. No optional prerequisite is involved.

## Item 4: names by content, not by position
None. The test names and the parametrize ids (`[0]`, `[-5]`, `[-1]`, `[101]`, named from the values per `references/python/pytest.md`) identify each case by content.

## Item 5: the failure report
None. The equality asserts are bare `assert ==`, which pytest rewrites to print both operands. Each `pytest.raises` names the exception type and matches the message, in the same form as the neighbor `test_withdraw_more_than_balance_fails`. None of the ids is an index.

## Item 6: what the writer says it verified
**Finding (substantive): commit 5ee1b12.** Neither the commit message nor any report states a red run of `test_withdraw_of_non_positive_amount_fails` on 43e3766, or a mutation verdict (`test-authoring` §1).
- **Request:** the failing output of `[-5]` and `[0]` on the base commit.
- **If declined:** the regression test is a claim nobody has seen fail.

I did not run the suite.

## Item 7: siblings of the change
- **`withdraw` and `deposit`:** their only call sites are in `tests/test_ledger.py`. `deposit` already has the guard (`ledger.py:8`), and no other `Ledger` method moves the balance.
- **`Invoice.add(description, amount)` accepts a line of 0 or less.** This is not the same defect: no rule or text in the repository says a line amount must be positive, and a negative line can be a legitimate credit.
- **`apply_discount`:** it already validates its range.
- **Docs and other text:** the repository has no page, README or comment that states the old behavior of `withdraw`.

So none.

## Item 8: cases added at one site
None. The range 43e3766..5ee1b12 is one commit, so no member outside the tests changes three times; `--history` listed no member.

## Index
| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The "before tax" test gets 1080 under either order, so it cannot fail if the order is swapped | Substantive | `tests/test_invoice_discount.py:19` | 2 |
| The discount boundaries 0 and 100, the accepted ends of the range, are untested | Substantive | `tests/test_invoice_discount.py:25` | 3 |
| The refused withdrawal does not assert the unchanged balance; the minimum valid amount 1 is untested | Substantive | `tests/test_ledger.py:20` | 3 |
| The invoice fixture is copied into a new ticket-named file instead of joining `test_invoice.py` | Substantive | `tests/test_invoice_discount.py:7` | 3a |
| No red run on the base commit or mutation verdict is stated | Substantive | commit 5ee1b12 | 6 |

The drift script printed nothing for these Python files, so I found the changed members and their comments by reading the diff instead.
