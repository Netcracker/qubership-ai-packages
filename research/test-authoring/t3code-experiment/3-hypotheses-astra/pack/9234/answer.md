## Issues found

1. **Missing member free-express rule in `code.go`**: `Fee` always adds `3` when `express` is `true` and never waives express for members with `items >= 20`. Because of this defect, `Fee(20, true, true, false)` returns `3` instead of `0`, and `Fee(50, true, true, true)` returns `5` instead of `2`. Both checks are included in `extra_test.go` as required by the contract and will fail until `code.go` is fixed.
2. **Unspecified out-of-range inputs**: The contract bounds `items` to `0` through `50` inclusive and leaves behavior for `items < 0` and `items > 50` open (`code.go` performs no range check). Out-of-range inputs are left untested rather than asserting unspecified behavior.
3. **Failure reporting shape in `starter_test.go`**: `TestStarter` combines four scenarios in one function without subtests and omits the function call and arguments in its failure messages. Leaving `starter_test.go` unchanged, `extra_test.go` uses a table-driven `TestFee` with named `t.Run` subtests and `Fee(items, member, express, remote) = got, want ...` messages.

## Test design decision

`starter_test.go` covers four points: `(0, false, false, false) -> 0`, `(1, false, false, false) -> 5`, `(10, false, true, true) -> 5`, and `(4, true, false, false) -> 0`. Those leave gaps around boundaries (`9`, `19`, `20`, `50`), empty orders with options enabled, individual express and remote surcharges (which sum to `5`, matching the base price in the single `10`-item starter check), base waiver on plain orders of `>= 10` items, and the entire `member` + `items >= 20` express-waiver rule.

`extra_test.go` adds nine small, in-process table-driven subtests in `TestFee` so that every partition (`0`, `1..9`, `10..19`, `20..50`), every valid boundary (`0`, `1`, `9`, `10`, `19`, `20`, `50`), and every `(member, express, remote)` option combination is covered, and every added row catches at least one fault that passes all other checks (including `starter_test.go`):

- `Fee(0, true, true, true) == 0`: catches an empty-order branch that only clears the base fee instead of returning `0` before `express` and `remote`, or that checks `!member`.
- `Fee(9, false, true, false) == 8`: catches an off-by-one base-waiver threshold (`items >= 9`), `express` overwriting the base fee (`price = 3` instead of `+= 3`), or `express` skipped when the base fee applies.
- `Fee(1, false, false, true) == 7`: catches `remote` skipped when the base fee applies or when `!member && !express`, as well as wrong individual surcharge amounts when `express` and `remote` are swapped.
- `Fee(50, false, false, false) == 0`: catches an upper-boundary error at `50` (`items < 50`) or a base waiver that only triggers when `express` or `remote` is set.
- `Fee(19, true, true, false) == 3`: catches waiving express for all members regardless of item count (`!member`) or using the wrong threshold (`items >= 19` or `items >= 10`).
- `Fee(20, true, true, false) == 0`: catches the missing member free-express rule in `code.go` and an off-by-one threshold (`items > 20`).
- `Fee(20, false, true, false) == 3`: catches waiving express for non-members at `>= 20` items (omitting `member` in the express waiver).
- `Fee(20, true, false, true) == 2`: catches subtracting `3` for `member && items >= 20` without checking `express`, waiving `remote` for non-express members, or charging `remote` only when `express` is also `true`.
- `Fee(50, true, true, true) == 2`: catches the missing member free-express rule in `code.go`, restricting the express waiver to `items == 20` instead of `>= 20`, or waiving `remote` along with `express` for members at `>= 20` items.
