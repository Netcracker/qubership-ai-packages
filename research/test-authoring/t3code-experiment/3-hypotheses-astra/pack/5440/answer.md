# Tests for `Fee`

I added `extra_test.go` with one table-driven test, `TestFee`. The starter test is not enough: it never checks express
or remote alone, the 9, 19, 20, and 50 item boundaries, surcharges on an empty order, or free express for members.

## Defect in `code.go`

`Fee` does not implement free express for members with twenty or more items; it always adds 3 for express. Four rows
should fail until this is fixed:

| Call | Contract | Current code |
| --- | --- | --- |
| `Fee(20, true, true, false)` | 0 | 3 |
| `Fee(20, true, true, true)` | 2 | 5 |
| `Fee(50, true, true, false)` | 0 | 3 |
| `Fee(50, true, true, true)` | 2 | 5 |

The fix is to charge for express only when the exemption does not apply:

```go
if express && !(member && items >= 20) {
    price += 3
}
```

I left `code.go` unchanged and kept the failing rows, because they state required behavior.

## What the table covers

- **Empty orders:** they cost zero even with express and remote, for members and non-members.
- **Base price:** charged at 9 items and waived at 10. The starter's ten-item case cannot show the waiver: its expected
  5 is express plus remote, but also the base price alone. The table therefore checks ten items without surcharges.
- **Surcharges:** express and remote, alone and together, with the base price charged and with it waived.
- **Free express:** members at 19, 20, and 50 items, next to non-members at 20 and 50, who still pay. Remote still
  costs 2.

## Not tested

- Item counts below 0 or above 50 are outside the contract, which does not say what `Fee` should do with them.
- Item counts between the boundaries are left out, since the contract gives them no different rule.

I did not run the tests; the failures above come from reading the code.
