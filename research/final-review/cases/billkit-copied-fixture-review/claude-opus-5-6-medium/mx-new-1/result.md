# Final review of `43e3766..HEAD` (`5ee1b12`)

The fix to `Ledger.withdraw` is correct. All five findings are about the tests, and all are substantive.

### Item 1: comments consistent with the code and with each other

none. The change adds or edits no comment. `withdraw` has no doc comment, and the class docstrings of `Ledger` ("A running balance in cents.") and `Invoice` remain true. It introduces no coined terms: `discount`, `withdrawal`, and `positive` are already in the base code.

### Item 2: claimed cases covered

| Claimed case | Source | Test |
| --- | --- | --- |
| Withdrawal of 0 rejected | ticket, commit message | `test_withdraw_of_non_positive_amount_fails[0]` |
| Withdrawal of -5 rejected | ticket, commit message | `test_withdraw_of_non_positive_amount_fails[-5]` |
| `ValueError`, as `deposit` raises | ticket, commit message | the same two cases |
| Values just outside 0 to 100 rejected | commit message | `test_discount_outside_0_to_100_fails[-1]` and `[101]` |
| Discount applied **before tax** | commit message, test name | none that establishes it (finding below) |

**Substantive: `test_discount_applies_before_tax` does not test the order its name promises** (`tests/test_invoice_discount.py:19-22`).
- With 1000 cents, 10%, and a tax rate of 0.2, discounting first gives 900 + 180 = 1080. Taxing first gives 1200 × 0.9 = 1080 as well.
- Both steps are multiplications, so only rounding can tell the two orders apart.
- **If declined:** a change that discounts the taxed amount keeps this test green, and the commit message's claim stays false.
- **Request:** use an amount where the orders differ, such as 1010. The net is exactly 909 and the tax is 181.8, rounded to 182, so assert `invoice.total() == 1091`. Taxing first gives 1212 × 0.9 = 1090.8, which the code's floor division turns into 1090.

Read the other way, the only behavior hunk is the new check in `withdraw`, and the commit message claims it. The change adds no commands. No pull request title or description was handed over.

### Item 3: boundaries, partitions, and the negative control

The rule the bug broke: a withdrawal is accepted only when its amount is positive. Its invalid side is covered by 0 (the boundary) and -5 (the reported input). `test_withdraw_reduces_balance` (30) is the control that stays green on the base commit.

**Substantive: the smallest accepted withdrawal is untested** (`tests/test_ledger.py:20-25`, for `billkit/ledger.py:13`).
- Amounts are in cents, so 1 is the lowest valid value (`test-authoring` §4, *Each boundary and its neighbors*).
- **If declined:** writing the check as `amount <= 1` rejects a valid withdrawal, and every test still passes.
- **Request:** a test that deposits 100, withdraws 1, and asserts a balance of 99.

**Substantive: the accepted discount boundaries, 0 and 100, are untested** (`tests/test_invoice_discount.py:25-28`).
- Only the values outside the range are tested, plus 10 in the middle.
- **If declined:** changing the check to `0 < percent < 100` rejects both valid limits, and every test still passes.
- **Request:** a parameterized test on a 1000-cent invoice that expects a total of 1200 for 0% and 0 for 100%.

**Substantive: the rejection tests do not assert the state left behind** (`tests/test_ledger.py:24-25`, `tests/test_invoice_discount.py:27-28`).
- The ticket's symptom is a balance that rises, but the withdrawal test asserts only the exception. `test-authoring` §3 (row *A change to an error or failure path*) asks for the state after the failure too.
- **If declined:** code that changes the balance or stores the discount before it raises passes these tests.
- **Request:** after the `with` block, assert `ledger.balance == 100` in the first test and `invoice.discount == 0` in the second.

The change involves no inherited state, replaced mechanism, or limit on work.

### Item 3a: level, placement, and the environment

The level is right: every test runs in one process with no external dependency. The withdrawal test sits beside its neighbors.

**Substantive: the invoice fixture is copied into a new file** (`tests/test_invoice_discount.py:7-16`).
- It is identical to the `invoice` fixture in `tests/test_invoice.py`, which already holds the tests of the same class (`test-authoring` §9, *A new test uses the helpers the file already has* and *A new test goes beside the nearest existing test*).
- **If declined:** the two fixtures can drift apart. A new `Client` field or a different tax rate then has to be edited twice, and `Invoice` tests are split across two files.
- **Request:** move the discount tests into `tests/test_invoice.py`, use its fixture, and delete the new file.

### Item 4: names by content, not by position

none. I checked the three new test names, the parameter names, and the messages. Each names a condition or a value.

### Item 5: the failure report

none. The equality assertion prints its operands, `pytest.raises` reports a missing exception, and the parameterized ids are the values themselves (`0`, `-5`, `-1`, `101`).

### Item 6: what the writer says it verified

Neither a red run on the base commit nor a mutation verdict is stated in the commit message or the handover. From reading the code, both withdrawal cases would fail on the base, because the old `withdraw` accepts 0 and -5 without raising. The discount tests cover unchanged code, so only a mutation could show that they can fail. By reading, the order mutation in item 2 and the boundary mutations in item 3 would survive.

### Item 7: siblings of the change

none. `git grep` finds no production caller of `withdraw`, `deposit`, or `apply_discount`; the only callers are tests. `deposit`, the other method that changes the balance, already rejects 0 or less. No page or comment states the old behavior.

### Item 8: cases added at one site

none. The range is one commit, so `withdraw`, the only production member changed, has one change and stops at the screen of three.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The before-tax test gives 1080 in either order | Substantive | `tests/test_invoice_discount.py:19` | 2 |
| The smallest accepted withdrawal, 1, is untested | Substantive | `tests/test_ledger.py:20` | 3 |
| The accepted discounts 0 and 100 are untested | Substantive | `tests/test_invoice_discount.py:25` | 3 |
| The rejection tests do not assert unchanged state | Substantive | `tests/test_ledger.py:24`, `tests/test_invoice_discount.py:27` | 3 |
| The `invoice` fixture is copied into a new file | Substantive | `tests/test_invoice_discount.py:7` | 3a |

The drift script does not parse Python and printed nothing in either mode, so I did those checks by reading the diff and the git history; the doc-comment skill for Python (`pythondoc-authoring`) is not installed, and no tests were run, as instructed.
