# Test decision and findings

## Decision

Added `extra_test.go` with a table-driven `TestFee` (`t.Run` subtests using only the standard library `testing` package), leaving `code.go` and `starter_test.go` unchanged.

Although CI reports 100% line coverage and 100% of selected mutants killed for `starter_test.go`, neither metric detects missing contract behavior that has no code to mutate, nor faults that slip through the four existing inputs. Keeping `starter_test.go` and adding `extra_test.go` preserves 100% coverage and 100% mutant kills on the existing code while covering the contract's partitions, boundaries, and option combinations.

## Issues found

1. **Missing contract behavior in `code.go`**: `Fee` always adds `3` whenever `express` is true and never waives express for members with 20 or more items. Against the current `code.go`, three required tests in `extra_test.go` fail until the implementation is fixed (e.g., charging express only when `!(member && items >= 20)`):
   - `Fee(20, true, true, false)` returns `3`, want `0`.
   - `Fee(20, true, true, true)` returns `5`, want `2` (remote still costs 2).
   - `Fee(50, true, true, false)` returns `3`, want `0`.
2. **Out-of-range `items` left open by the contract**: The contract defines valid inputs as `0` through `50` inclusive and specifies no behavior for `items < 0` or `items > 50` (and `Fee` returns `int` without an error). Those out-of-range partitions are left untested rather than inventing expectations.
3. **Gaps in `starter_test.go`**: `starter_test.go` only checks `express` and `remote` together (`Fee(10, false, true, true) == 5`), only checks one member order with no surcharges (`Fee(4, true, false, false) == 0`), and omits empty orders with surcharges, surcharges added to a non-waived base price, and the `9`, `19`, `20`, and `50` boundaries.

## Added cases in `extra_test.go`

Each row covers a distinct contract partition, boundary, or option combination and catches a fault that passes `starter_test.go` and the other rows:

- `Fee(0, false, true, true) == 0` and `Fee(0, true, true, true) == 0`: empty orders still return `0` even with surcharges (non-member and member).
- `Fee(9, false, false, false) == 5`: boundary just below the 10-item base waiver threshold (catches off-by-one thresholds such as `items >= 9`).
- `Fee(1, false, true, false) == 8`, `Fee(1, false, false, true) == 7`, `Fee(1, false, true, true) == 10`: express (`+3`), remote (`+2`), and both stack onto the base price of `5` (catches overwritten base price, swapped surcharge amounts, or mutually exclusive surcharges).
- `Fee(10, false, false, false) == 0` and `Fee(10, false, false, true) == 2`: base is waived at 10 items without relying on `3 + 2 == 5`, and remote alone still costs `2`.
- `Fee(50, false, true, false) == 3`: maximum valid item count `50`, base remains waived above `10` (`items == 10` or `items < 50`), and non-members do not receive free express at 20+ items.
- `Fee(1, true, false, true) == 2`: member base waiver applies at the minimum non-empty count `1`, and remote still costs `2` (catches `if member { return 0 }`).
- `Fee(19, true, true, false) == 3` and `Fee(19, true, true, true) == 5`: boundary just below 20 items where members still pay express and both surcharges stack (catches waiving express for all members or at `>= 10` / `>= 19`).
- `Fee(20, true, true, false) == 0`: exact 20-item boundary where members get free express (catches the missing rule and `items > 20`).
- `Fee(20, true, true, true) == 2`: remote still costs `2` when a member gets free express (catches short-circuiting the whole fee to `0` at `member && items >= 20`).
- `Fee(20, true, false, true) == 2`: member at 20+ items without express still pays `2` for remote (catches subtracting `3` without checking `express`, or skipping remote when `!express`).
- `Fee(50, true, true, false) == 0`: maximum valid item count `50` keeps member free express (catches `items == 20` or `items < 50`).
