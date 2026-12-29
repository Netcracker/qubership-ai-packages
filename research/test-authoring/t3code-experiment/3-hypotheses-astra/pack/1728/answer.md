# Additional tests for `Fee`

**`Fee` has a defect, and it should not merge until that is fixed.** Members must get free express on orders of 20 or
more items, but the code always adds 3 for express. I added `extra_test.go`, in which two cases fail on the current code:

| Call | Required | Current code |
|---|---|---|
| `Fee(20, true, true, false)` | 0 | 3 |
| `Fee(50, true, true, true)` | 2 | 5 |

A fix, not applied because only tests were to be added:

```go
if express && !(member && items >= 20) {
	price += 3
}
```

## Why the starter tests are not enough

Coverage and mutation testing only examine code that exists, so 100% on both cannot reveal a missing rule. The starter
tests also leave these required behaviors unchecked:

- **Empty order with options:** the starter tries an empty order only without surcharges.
- **Base price below ten items:** the starter tries 1 and 10 items, so a threshold anywhere from 2 to 10 would pass.
  The 9-item case fixes it at 10.
- **Each surcharge alone:** the starter only checks express and remote together, so swapped amounts (2 and 3) would pass.
- **Free express:** the cases cover members at 19 and 20 items, a non-member at 20, remote still charged at the
  50-item maximum, and no discount when express was not requested.

I did not test all option combinations, because the remaining ones repeat these rules. Counts outside 0 through 50 are
outside the contract, so they have no tests.

## Merge thresholds

The starter tests are unchanged, so the reported 100% figures for the current code still rest on them. The fix adds a new
condition, which the 19-item, 20-item and non-member cases exercise on both sides. Rerun coverage and mutation testing
after the fix.

I ran nothing: the results above come from reading the code.
