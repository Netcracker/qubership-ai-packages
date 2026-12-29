# Decision

I added `extra_test.go` with one table-driven test of 18 cases. `starter_test.go` is unchanged. The tests have not been
run; the results below come from reading the code.

**The change is not ready to merge: `Fee` does not implement free express for members with twenty or more items.** The
function always adds 3 for express. Three of the new cases should fail until this is fixed:

| Case | Current result | Required |
| --- | --- | --- |
| Member, 20 items, express | 3 | 0 |
| Member, 20 items, express and remote | 5 | 2 |
| Member, 50 items, express and remote | 5 | 2 |

I left `code.go` alone. This condition would fix it:

```go
if express && !(member && items >= 20) {
    price += 3
}
```

## Why 100% coverage and 100% killed mutants were not enough

Both figures measure only code that exists. The missing rule has no line to cover and no condition to mutate, so the
starter tests can meet both thresholds while the contract is broken. The added cases come from the contract instead.

## What the added cases cover

- **Options:** together with the starter tests, every express and remote combination for non-members below and from ten
  items, and for members below and from twenty items.
- **Base waiver:** nine items against ten.
- **Free express:** nineteen items against twenty for members, and twenty items without membership, which still pay for
  express. Members with twenty items who did not choose express get no discount on anything else.
- **Range limits:** an empty order with express and remote, one item, and fifty items.

The new tests add to the starter tests, so they cannot lower coverage or the number of mutants killed in the current
code. The fix adds a condition; the cases on both sides of it are there to keep the thresholds met, but rerun both
checks after the fix. A mutation tool may also refuse to run while the three cases fail.

## Open point

The contract does not say what happens below 0 or above 50 items, so I added no tests for those inputs. The current code
charges a negative count as a small order and a count above 50 as a large one. If callers can pass such values, the
contract needs to define the result.
