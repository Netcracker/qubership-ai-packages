### 1. Comments consistent with the code and with each other

None. The changed withdrawal method has no doc comment, and the change adds no comments. The Python doc-comment skill (`pythondoc-authoring`) is not installed.

### 2. Claimed cases covered

| Claimed case | Test |
| --- | --- |
| Reject a withdrawal of zero | `test_withdraw_of_non_positive_amount_fails[0]` |
| Reject a negative withdrawal, including `-5` | `test_withdraw_of_non_positive_amount_fails[-5]` |
| Apply a discount before tax | `test_discount_applies_before_tax`, but it does not distinguish the order; see finding below |
| Reject discounts just below 0 and above 100 | `test_discount_outside_0_to_100_fails[-1]` and `[101]` |

**Substantive — the claimed order of discount and tax is not established.** In [test_invoice_discount.py](tests/test_invoice_discount.py:19), both applying the 10% discount before tax and applying it after tax yield 1080 for the chosen values. Use an amount that makes the rounding outcomes differ and assert the before-tax result; for example, 3 cents at 10% discount and 20% tax yields 2 cents with the current ordering. Otherwise, a reversal can pass the named test. See `test-authoring` §1.

The commit message claims both changed behaviors; no additional behavior-changing hunk is unclaimed. No pull request title, description, or merge base was provided, so the pull request diff and its claims could not be checked. The change adds no documented commands.

### 3. Boundaries, partitions, and the negative control

**Substantive — boundary cases are missing.** The withdrawal rule rejects amounts at or below zero and accepts a positive amount within the balance. The suite checks zero, `-5`, and an existing positive control of 30, but not the adjacent positive value of 1. The discount tests check `-1`, `10`, and `101`, but not the accepted endpoints 0 and 100. Add cases for those boundaries; otherwise an incorrect comparison can reject a valid endpoint without detection. See `test-authoring` §4, “Each boundary and its neighbors.”

**Substantive — rejected withdrawals do not assert the remaining balance.** [test_ledger.py](tests/test_ledger.py:21) checks the exception for zero and `-5`, but not that the balance remains 100. Assert the balance after each rejection; otherwise a method that changes it before raising could pass. See `test-authoring` §3, “What a change owes in tests.”

### 3a. Level, placement, and the environment

**Substantive — the new invoice fixture duplicates the existing fixture.** [test_invoice_discount.py](tests/test_invoice_discount.py:7) copies the `invoice` fixture in `tests/test_invoice.py`. Place the discount tests beside the existing invoice tests and reuse that fixture, or share one fixture between the files. Keeping both copies makes the shared setup liable to drift. See `test-authoring` §7, “The reader sees each input whole,” and §9, “A new test goes beside the nearest existing test.”

The new tests otherwise exercise the behavior in process; no optional service or environment prerequisite is apparent.

### 4. Names by content, not by position

None. The added test names and parameter IDs identify cases by their behavior or values.

### 5. The failure report

None. The equality assertion exposes its operands through pytest, and parameterized cases use their values as IDs.

### 6. What the writer says it verified

Neither a red run on the base commit nor a mutation verdict was provided. I did not run tests, as requested.

### 7. Siblings of the change

None. Repository searches found withdrawal and deposit calls only in the ledger tests; the other deposit validation already rejects non-positive amounts. The discount and total call sites are in the invoice tests, and the changed method has no production callers in the repository.

### 8. Cases added at one site

None. No non-test member had three or more changes in the reviewed one-commit range.

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Discount test does not distinguish order of discount and tax | Substantive | [test_invoice_discount.py:19](tests/test_invoice_discount.py:19) | 2 |
| Withdrawal and discount boundary cases are missing | Substantive | [test_ledger.py:20](tests/test_ledger.py:20), [test_invoice_discount.py:25](tests/test_invoice_discount.py:25) | 3 |
| Rejected withdrawal tests do not check the balance | Substantive | [test_ledger.py:21](tests/test_ledger.py:21) | 3 |
| Invoice fixture is duplicated | Substantive | [test_invoice_discount.py:7](tests/test_invoice_discount.py:7) | 3a |

The drift script ran but does not parse Python, so its member-level comment and history checks were supplemented by reading the diff and the one-commit history directly.
