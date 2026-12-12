Reviewed `43e3766..5ee1b12`, one commit. The withdrawal guard implements the ticket. The regression test checks the exception but leaves the balance unchecked, and the invoice test gives the same total with either tax order.

## 1. Comments consistent with the code and with each other

None. The change adds no comments, and the existing `Ledger` docstring, “A running balance in cents,” still describes the class. [billkit/ledger.py](billkit/ledger.py:2)

## 2. Claimed cases covered

| Claim | Named test or evidence |
| --- | --- |
| The ticket’s `withdraw(-5)` regression and the ticket and commit’s rejection of `0` or less with `ValueError` | `test_withdraw_of_non_positive_amount_fails[-5]` and `test_withdraw_of_non_positive_amount_fails[0]` check the exception. F1 covers the balance assertion. |
| “As deposit does” | `Ledger.deposit` has the same non-positive guard. The ticket cites it as the reference behavior. |
| The commit’s “a discount applied before tax” | `test_discount_applies_before_tax` checks that a discount affects the total. F2 covers the order. |
| The commit’s “the two values just outside 0 to 100” | `test_discount_outside_0_to_100_fails[-1]` and `test_discount_outside_0_to_100_fails[101]` check each rejection separately. |

- **F1 · Substantive.** `test_withdraw_of_non_positive_amount_fails` checks only the exception. A withdrawal that adds 5 to the balance and then raises the expected error would pass. Assert `ledger.balance == 100` after the exception check. `test-authoring` §6, “Verify state, not interactions.” [tests/test_ledger.py](tests/test_ledger.py:21)
- **F2 · Substantive.** `test_discount_applies_before_tax` expects 1,080 cents on 1,000 cents at 10% discount and 20% tax. Discounting the tax-inclusive 1,200 cents also gives 1,080, so reversing the order would pass. Use a subtotal of 1,003 cents with the same rates. Discounting before tax gives 1,082 cents, while discounting the tax-inclusive total gives 1,083. `test-authoring` §1, “The test for a test is the change that breaks it.” [tests/test_invoice_discount.py](tests/test_invoice_discount.py:19)
- **F3 · Substantive.** Commit `5ee1b12` says “It now raises ValueError for an amount of 0 or less” but omits the diagnostic introduced by the guard. Record `withdrawal must be positive, got {amount}` with the exception class and trigger in the commit’s user-visible outcome. A maintainer searching history with the caller’s error text would otherwise miss the commit message. `change-description-authoring` §2, “Commit body,” slot 4. [billkit/ledger.py](billkit/ledger.py:14)

The commit accounts for all behavior hunks. There are no test class comments or documented commands in the diff. No pull request title, description, or merge base was supplied, so the pull request diff is unknown.

## 3. Boundaries, partitions, and the negative control

- **F4 · Substantive.** The withdrawal rule depends on the amount relative to zero and the available balance. The tests cover zero, the reported `-5`, a valid `30`, and an overdraw of `150` against a balance of `100`. Add `-1`, `1`, `100`, and `101` against that same balance. A guard that rejects a one-cent withdrawal or an exact-balance withdrawal could pass today. `test_withdraw_reduces_balance` provides the valid-withdrawal control by inspection of the base. `test-authoring` §4, “Each boundary and its neighbors.” [tests/test_ledger.py](tests/test_ledger.py:6)
- **F5 · Substantive.** The invoice tests reject `-1` and `101` separately, but neither accepted endpoint is exercised. Explicitly apply `0%` to an invoice with a prior discount and check that the full taxed total is restored. Apply `100%` to a nonempty invoice and check that the total is zero. Either endpoint could become exclusive while the current tests stay green. `test_total_adds_tax` covers the default no-discount path. `test-authoring` §4, “Each boundary and its neighbors.” [tests/test_invoice_discount.py](tests/test_invoice_discount.py:25)

## 3a. Level, placement, and the environment

- **F6 · Substantive.** Both suites exercise the public interface in process. The new `invoice` fixture duplicates the existing fixture field for field, and the tax-order assertion depends on the 20% rate hidden in that setup. Put the discount tests beside the existing invoice tests, reuse the invoice setup, and make the tax rate explicit in the tax-order test. Separate copies let the setups drift, and a hidden rate makes the expected total harder to verify. `test-authoring` §7, “The reader sees each input whole,” and §9, “Organization and test data.” [New fixture](tests/test_invoice_discount.py:8) · [Existing fixture](tests/test_invoice.py:8)

## 4. Names by content, not by position

None. The test names describe scenarios, and pytest uses the distinct integer inputs as the parameterized case IDs.

## 5. The failure report

- **F7 · Substantive.** `test_discount_outside_0_to_100_fails` matches the full diagnostic, including the echoed percentage. The stated contract is rejection on either side of the range. Assert `ValueError` and match only a stable range-related fragment if needed to distinguish the reason. A wording change could otherwise fail both cases while range validation still works. The direct equality assertion in the tax-order test already prints both operands under pytest. `test-authoring` §7, “Compare error semantics, not message strings,” and its pytest reference, “Errors.” [tests/test_invoice_discount.py](tests/test_invoice_discount.py:27)

## 6. What the writer says it verified

The commit supplies neither a failing run on the base nor a mutation verdict. Reading the base shows both non-positive cases would fail the exception assertion. No build or tests were run for this review.

## 7. Siblings of the change

None. The three `withdraw` call sites are all in the ledger tests and exercise the same guard. The three `deposit` calls are setup, and `deposit` already rejects non-positive amounts. The invoice calls exercise separate percentage and total rules. Git and symbol searches found no alternate withdrawal path or text describing the old behavior.

## 8. Cases added at one site

None. The file history shows one production member, `Ledger.withdraw`, changed once in the review range, below the three-change threshold.

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| F1. Rejected withdrawal leaves the balance unasserted | Substantive | `tests/test_ledger.py:21` | 2 |
| F2. Tax-order test passes with either order | Substantive | `tests/test_invoice_discount.py:19` | 2 |
| F3. Commit body omits the new diagnostic | Substantive | `5ee1b12` | 2 |
| F4. Withdrawal boundaries are missing | Substantive | `tests/test_ledger.py:6` | 3 |
| F5. Accepted discount endpoints are missing | Substantive | `tests/test_invoice_discount.py:25` | 3 |
| F6. Invoice setup is duplicated and hides the tax rate | Substantive | `tests/test_invoice_discount.py:8` | 3a |
| F7. Discount rejection test pins incidental message wording | Substantive | `tests/test_invoice_discount.py:27` | 5 |

Both drift modes returned no entries because the script excludes Python, so I checked comments and history manually, and the supplied skill directory lacked `pythondoc-authoring`.
