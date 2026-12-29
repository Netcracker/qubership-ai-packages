## Decision

Added `extra_test.go` with a table-driven `TestFee` suite covering the contract's equivalence partitions, item-count boundaries, and option combinations not established by `starter_test.go`, while leaving `code.go` and `starter_test.go` unchanged.

100% executable line coverage and 100% mutant kill rate on `starter_test.go` are not sufficient evidence that `Fee` is adequately tested: coverage only shows that lines ran, and mutation testing only mutates code that already exists—it cannot expose an unimplemented requirement or missing contract partitions and boundaries. Keeping `starter_test.go` unchanged and adding specification-derived tests in `extra_test.go` preserves 100% coverage and 100% mutant kill rate.

## Issues Found

### Defect in `code.go`

`Fee` does not implement free express shipping for members on orders of 20 or more items. It unconditionally adds `3` whenever `express` is true:

- `Fee(20, true, true, false)` and `Fee(21, true, true, false)` return `3`, want `0`.
- `Fee(20, true, true, true)` and `Fee(50, true, true, true)` return `5`, want `2` (remote still costs `2`).

These required-behavior tests are included in `extra_test.go` and will fail until `code.go` is fixed.

### Gaps in `starter_test.go`

- **Empty orders with options:** Only `Fee(0, false, false, false)` is tested; empty orders with `express`, `remote`, or `member` set are unchecked.
- **Individual surcharges and base-price interaction:** `express` and `remote` are only tested together on a base-waived order (`Fee(10, false, true, true)`). Neither surcharge is tested alone, neither is tested when the base price `5` applies (`1..9`, non-member), and neither is tested on a member order.
- **Boundaries and neighbors across `0..50`:** Missing `9` (just below the 10-item base waiver), `10` without surcharges, `11` (just inside `>= 10`), `19` (just below the 20-item member express waiver), `20` and `21` (at and just inside the 20-item member express waiver, including non-member express and member non-express cases at `20`), and `50` (maximum of the valid domain).
- **Overlapping base waivers:** No test checks `member == true` together with `items >= 10` to confirm the base price is waived once.
- **Failure reporting in `starter_test.go`:** All four checks live in one test without subtests and omit the function call and inputs from failure messages. Because `starter_test.go` stays unchanged, `extra_test.go` uses `TestFee` with named `t.Run` subtests and `Fee(items, member, express, remote) = got, want want` messages.

### Untested Out-of-Range Inputs

`items < 0` and `items > 50` are left untested because the contract limits `items` to `0` through `50` inclusive and leaves out-of-range behavior unspecified.
