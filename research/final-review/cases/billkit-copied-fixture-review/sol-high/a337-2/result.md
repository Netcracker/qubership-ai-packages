# Final review of `43e3766..5ee1b12`

## 1. Comments consistent with the code and with each other

None. The unchanged `Ledger` docstring still describes the class accurately, and the diff adds no comments or docstrings. [billkit/ledger.py:2](billkit/ledger.py:2)

## 2. Claimed cases covered

| Claim | Test |
| --- | --- |
| The ticket’s `withdraw(-5)` regression and the commit’s `ValueError` for negative withdrawals | `test_withdraw_of_non_positive_amount_fails[-5]` |
| The ticket and commit’s rejection of a zero withdrawal | `test_withdraw_of_non_positive_amount_fails[0]` |
| The commit’s rejection of the two discount values just outside `0` to `100` | `test_discount_outside_0_to_100_fails[-1]` and `test_discount_outside_0_to_100_fails[101]` |
| The commit’s claim that the tests cover applying the discount before tax | `test_discount_applies_before_tax` attempts this check. See the finding below. |

`Ledger.deposit` already enforces the same positivity rule. The commit accounts for all three changed files, and the diff adds no test class comments or commands. No pull request title, description, or merge base was supplied. [billkit/ledger.py:7](billkit/ledger.py:7)

**Substantive.** `test_discount_applies_before_tax` expects 1,080 cents on a 1,000-cent subtotal with a 10% discount and 20% tax. Applying tax first also yields 1,080 cents, so the test would pass if the calculation order were reversed. Use a 23-cent subtotal with the same rates and assert 24 cents. Discounting the taxed total would yield 25 cents. See `test-authoring` §1. [tests/test_invoice_discount.py:19](tests/test_invoice_discount.py:19) · [billkit/invoice.py:20](billkit/invoice.py:20)

## 3. Boundaries, partitions, and the negative control

- **Substantive.** A withdrawal of zero or less must raise `ValueError` and preserve the balance. The amount determines positivity, and the available balance determines whether a positive amount can be withdrawn. The new cases cover `-5` and `0`. With 100 cents deposited, the existing 30-cent withdrawal is a control that passes by inspection on the base, and the 150-cent withdrawal covers the overdraw partition. Add `-1` and `1` on either side of zero, plus `100` and `101` at the funds boundary. Assert that the balance remains 100 cents after each non-positive withdrawal is rejected. The current tests can miss a one-cent boundary error or a balance mutation followed by the expected exception. See `test-authoring` §§3–4. [tests/test_ledger.py:6](tests/test_ledger.py:6)
- **Substantive.** The discount tests independently reject `-1` and `101`. Add explicit calls to `apply_discount(0)` and `apply_discount(100)` on a nonempty invoice and check the full taxed total and zero total, respectively. The existing default-discount test skips the setter, so a regression that rejects either valid endpoint could pass. See `test-authoring` §4. [tests/test_invoice_discount.py:25](tests/test_invoice_discount.py:25) · [tests/test_invoice.py:19](tests/test_invoice.py:19)

## 3a. Level, placement, and the environment

**Substantive.** The tests exercise the public interfaces in process, but the discount module copies the existing `invoice` fixture, and the before-tax assertion depends on a tax rate buried in that fixture. Put the discount tests beside the existing invoice tests, reuse one fixture, and make the tax rate explicit in the before-tax case. The copies can drift, and the expected total currently takes a fixture lookup to verify. See `test-authoring` §§7 and 9. [tests/test_invoice_discount.py:7](tests/test_invoice_discount.py:7) · [tests/test_invoice.py:7](tests/test_invoice.py:7)

## 4. Names by content, not by position

None. The test names describe their scenarios, and pytest identifies each parameterized case by its input value.

## 5. The failure report

None. Pytest prints both operands of the direct total comparison, and the exception assertions identify the expected exception under value-based case IDs. See `test-authoring` §7 and its pytest reference.

## 6. What the writer says it verified

None. Commit `5ee1b12` records neither a failing run on the base nor a mutation verdict. The review used source inspection.

## 7. Siblings of the change

None. The caller search found only ledger tests. The other withdrawals use `30` and `150`, which exercise the debit and overdraw paths, and all three deposits use `100`. `deposit` already rejects the same invalid amounts, and the search found no documentation that describes the old withdrawal behavior as current. See `root-cause-fix` §5. [tests/test_ledger.py:6](tests/test_ledger.py:6) · [billkit/ledger.py:7](billkit/ledger.py:7)

## 8. Cases added at one site

None. `Ledger.withdraw` was the only changed production member, and its one commit falls below the three-change threshold.

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The tax-order test also passes with the calculation reversed | Substantive | `tests/test_invoice_discount.py:19` | 2 |
| Withdrawal boundaries and balance preservation after rejection lack checks | Substantive | `tests/test_ledger.py:20` | 3 |
| The discount setter’s accepted endpoints lack tests | Substantive | `tests/test_invoice_discount.py:25` | 3 |
| The invoice fixture is duplicated and hides the tax rate used by the assertion | Substantive | `tests/test_invoice_discount.py:7` | 3a |

Both drift commands returned no entries because the script does not parse Python, and the supplied skills directory has no `pythondoc-authoring` skill, so I checked comments and member history directly.
