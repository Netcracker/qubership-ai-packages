## Decision

Added `extra_test.go` with a table-driven `TestFee` using `t.Run` subtests to cover the contract's equivalence partitions, boundaries, and option combinations that `starter_test.go` omits.

`starter_test.go` covers only four inputs (`(0, false, false, false)`, `(1, false, false, false)`, `(4, true, false, false)`, and `(10, false, true, true)`). It never tests `express` or `remote` separately, never tests options on empty orders, never exercises the `9`, `19`, `20`, or `50` item boundaries, and never checks the free-express rule for members at 20 or more items.

The added cases in `extra_test.go` cover:

- **Empty orders (`items == 0`)**: `express`, `remote`, and all options combined (`member`, `express`, `remote`) still return `0`.
- **1 to 9 items (base price applies for non-members)**: all remaining `(member, express, remote)` combinations at boundaries `1` and `9`, verifying the `5` base fee, independent `+3` express and `+2` remote add-ons, and base waiver for members without waiving add-ons.
- **10 to 19 items (base waived for all; express not yet free for members)**: all remaining `(member, express, remote)` combinations at boundaries `10` and `19`, verifying base waiver at `10` (and that combining `member` with `>= 10` does not double-subtract) and that members at `19` still pay express.
- **20 to 50 items (member free express; remote still costs 2)**: non-member cases at `20` and `50` (express still costs `3`), member cases without express at `20` (no unintended subtraction and remote still costs `2`), and member express cases at `20` and `50` both with and without `remote`.

`extra_test.go` uses `TestFee` with named `t.Run` subtests and `Fee(%d, %t, %t, %t) = %d, want %d` failure messages rather than matching `TestStarter`'s flat layout, so each case fails independently with its scenario, inputs, actual value, and expected value in the runner output.

## Issues Found

1. **Missing member free-express rule in `code.go`**: `Fee` adds `3` whenever `express` is `true`, regardless of `member` and `items`. The contract requires free express for members on orders of 20 or more items while keeping remote at `2`. Consequently, the subtests for `Fee(20, true, true, false)` (want `0`, got `3`), `Fee(20, true, true, true)` (want `2`, got `5`), and `Fee(50, true, true, true)` (want `2`, got `5`) are included in `extra_test.go` and will fail until `code.go` is fixed.
2. **Unspecified out-of-range behavior for `items`**: The contract defines `items` as `0` through `50` inclusive and `Fee` returns only `int`, leaving behavior for `items < 0` and `items > 50` open. Those out-of-range partitions are therefore left untested in `extra_test.go`.
3. **Reporting limitations in `starter_test.go` (left unchanged)**: `TestStarter` combines four scenarios in one function without subtests, uses a non-descriptive test name, and omits the function name and inputs from its failure messages.
