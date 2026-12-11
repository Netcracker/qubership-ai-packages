### Comments consistent with the code and with each other

None. The changed `withdraw` method has no docstring, and the change adds no comments. The existing class comment remains consistent with the code. The Python doc-comment skill, `pythondoc-authoring`, is not installed.

### Claimed cases covered

- Withdrawal of `-5` and `0` raising `ValueError`: `test_withdraw_of_non_positive_amount_fails`.
- A positive withdrawal reducing the balance: existing `test_withdraw_reduces_balance`.
- Discounts of `-1` and `101` raising `ValueError`: `test_discount_outside_0_to_100_fails`.
- **Substantive:** [test_discount_applies_before_tax](tests/test_invoice_discount.py:19) does not establish the commit’s claim that the discount is applied before tax. For its values, applying the discount after tax also produces `1080`. Use an input where rounding distinguishes the orders—for example, a subtotal of 3 cents, a 50% discount, and the existing 20% tax rate produce 1 cent before tax versus 2 cents after tax. Otherwise, the named behavior can regress while the test stays green. See `test-authoring` §1, *The correction that matters most*.

The commit’s other behavior hunk is claimed, and the change adds no commands. No pull request title, description, or merge base was supplied, so those claims and the pull request diff could not be reviewed.

### Boundaries, partitions, and the negative control

**Substantive:** The rule from the task is that withdrawals of 0 or less are rejected and positive withdrawals remain allowed. [test_ledger.py](tests/test_ledger.py:20) covers 0, the reported `-5`, and an existing positive control of 30, but omits the neighboring amounts `-1` and `1`. Add those cases; otherwise an incorrect boundary condition can pass. The rejection tests should also assert that the balance remains 100 after each failure, so a withdrawal that mutates the balance before raising cannot pass. See `test-authoring` §3, *A change to an error or failure path*, and §4, *Each boundary and its neighbors*.

**Substantive:** [test_invoice_discount.py](tests/test_invoice_discount.py:25) tests the values outside the discount range but not the accepted endpoints `0` and `100`. Add cases that apply each endpoint and assert the resulting total; otherwise changing an inclusive bound to an exclusive one would pass. See `test-authoring` §4, *Each boundary and its neighbors*.

### Level, placement, and the environment

**Substantive:** The new [invoice fixture](tests/test_invoice_discount.py:7) duplicates the fixture in [test_invoice.py](tests/test_invoice.py:7). Put the discount tests beside the existing invoice tests and reuse their fixture, or share the fixture between the files. Otherwise the two copies can diverge and make future invoice cases harder to place. See `test-authoring` §9, *A new test uses the helpers the file already has*.

The tests exercise the behavior in process through the public interfaces; no larger environment is needed for these cases.

### Names by content, not by position

None. The added test names and parameterized cases identify their content rather than their position.

### The failure report

None. The equality assertion exposes its operands through pytest assertion rewriting, and pytest identifies the parameterized cases by their values.

### What the writer says it verified

Neither a red run on the base commit nor a mutation verdict was supplied. The tests were not run for this review, as requested.

### Siblings of the change

None. The repository search found no production callers of `withdraw` or `deposit`; `deposit` already rejects non-positive amounts. The other calls are the ledger tests. The invoice discount calls found are in the new tests, and no text found states that non-positive withdrawals remain accepted.

### Cases added at one site

None. The reviewed range contains one commit changing `Ledger.withdraw`, so no production member reaches the three-change screen.

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The discount test cannot distinguish the claimed order | Substantive | [test_invoice_discount.py:19](tests/test_invoice_discount.py:19) | 2 |
| Withdrawal boundary neighbors and state after rejection are untested | Substantive | [test_ledger.py:20](tests/test_ledger.py:20) | 3 |
| Accepted discount endpoints are untested | Substantive | [test_invoice_discount.py:25](tests/test_invoice_discount.py:25) | 3 |
| The invoice fixture is duplicated | Substantive | [test_invoice_discount.py:7](tests/test_invoice_discount.py:7) | 3a |

The drift script was run in both modes, but it does not parse Python; the changed Python members and their comments were inspected directly.
