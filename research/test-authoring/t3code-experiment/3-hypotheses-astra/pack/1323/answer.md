## Decision

Added `extra_test.go` while leaving `code.go` and `starter_test.go` unchanged. Even though `starter_test.go` reaches 100% line coverage and kills 100% of CI's selected mutants on the existing code, it misses an unimplemented contract rule and leaves key boundaries, option combinations, and surcharge interactions untested.

## Issues Found

### 1. Missing requirement in `code.go`
- **Member free express on orders of 20 or more items**: `Fee` always adds `3` when `express` is `true` (`if express { price += 3 }`), regardless of `member` and `items`.
- For `items` in `20..50` with `member == true`:
  - `Fee(items, true, true, false)` currently returns `3`, but the contract requires `0`.
  - `Fee(items, true, true, true)` currently returns `5`, but the contract requires `2` (free express, remote still costs `2`).
- Line coverage and mutation testing cannot detect omitted logic because no lines exist for the missing condition. `extra_test.go` includes the required assertions (`20_to_50/member/express` and `20_to_50/member/express_remote`), which fail against the current `code.go` and will pass once the implementation is fixed.

### 2. Gaps in `starter_test.go`
- **Coupled surcharges and additive bug blind spot**: `starter_test.go` only exercises `express` and `remote` together on a single base-waived order (`Fee(10, false, true, true) == 5`). It does not distinguish express (`+3`) from remote (`+2`) individually (swapping their prices still sums to `5`), does not verify surcharges on a non-waived base order (replacing `price += 3` with `price = 3` still passes because `price` is `0` on that case), and does not test `express` or `remote` on member orders.
- **Quantity boundaries and ranges**: Non-member orders are tested only at `items` `0`, `1`, and `10`. Boundaries at `9` (last non-waived count), `11..19` (verifying `>= 10` rather than `== 10`), `19` vs `20` (member free-express threshold), and the upper bound `50` are untested.
- **Empty orders with options enabled**: `items == 0` is only tested with `(false, false, false)`, leaving empty orders with `member`, `express`, or `remote` set to `true` unchecked.

## Tests Added in `extra_test.go`

- `TestFeeEmptyOrder`: verifies `Fee(0, ...)` returns `0` for all 8 `(member, express, remote)` combinations.
- `TestFeeTiersAndOptions`: table-driven tests with explicit contract-derived expected fees for all 3 non-empty quantity tiers (`1..9`, `10..19`, `20..50`) across all 8 option combinations, covering every `(items, member, express, remote)` input in the `0..50` contract domain while preserving 100% line coverage and 100% killed selected mutants.
