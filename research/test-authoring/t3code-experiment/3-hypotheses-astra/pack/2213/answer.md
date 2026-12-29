# Tests for `Fee`

I added `extra_test.go`, one table with seven cases. Two of them should fail until `code.go` is fixed. I have not run
the tests; the results below come from reading the code.

## Defect in `code.go`

`Fee` never gives members free express on orders of twenty or more items. It adds 3 for every express order.

| Call | Contract | Current code |
| --- | --- | --- |
| `Fee(20, true, true, false)` | 0 | 3 |
| `Fee(50, true, true, true)` | 2 | 5 |

Changing the express condition fixes both:

```go
if express && !(member && items >= 20) {
	price += 3
}
```

I left `code.go` unchanged, as the task requires.

## Why the starter tests are not enough

The 100% coverage and mutation figures describe only code that exists. The free-express rule has no code, so there is
no line to cover and no mutant to kill.

Each added case catches a mistake that the starter tests and the other added cases would miss:

| Items | Member | Express | Remote | Want | Mistake it catches |
| --- | --- | --- | --- | --- | --- |
| 0 | no | yes | yes | 0 | Surcharges applied to an empty order |
| 9 | no | yes | yes | 10 | Base waived below ten items, or surcharges dropped when the base is charged |
| 20 | no | yes | no | 3 | Free express given to non-members |
| 19 | yes | yes | no | 3 | Free express given to members below twenty items |
| 20 | yes | yes | no | 0 | Free express missing at exactly twenty items |
| 50 | yes | yes | yes | 2 | Free express limited to exactly twenty items, or remote waived along with it |
| 20 | yes | no | yes | 2 | The express discount subtracted when express was not ordered |

I did not test item counts below 0 or above 50, because the contract does not define a result for them.

## Merge gate

The starter tests stay in place, so coverage of the current code stays at 100%. The two failing cases block the merge
until the fix is in. Rerun coverage and mutation after the fix, because it adds a condition that the current CI figures
do not include. The cases at 19 and 20 items, with and without membership, are there to check that condition.
