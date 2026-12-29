# Tests for `Fee`

I added `extra_test.go` with one table of seven cases. The tests have not been run.

## Issue found

`Fee` does not implement free express for members on orders of twenty or more items: it always adds 3 for express.
Two of the new cases should therefore fail until `code.go` is fixed:

| Call | Current result | Required |
| --- | --- | --- |
| `Fee(20, true, true, false)` | 3 | 0 |
| `Fee(50, true, true, true)` | 5 | 2 |

The express surcharge should be skipped when `member && items >= 20`. I left `code.go` unchanged.

## Why these cases

The starter covers an empty order without options, the base price, the waiver at ten items, and the member waiver.
Each added case catches an error that the starter and the other cases would miss:

| Items | Member | Express | Remote | Want | Error it catches |
| --- | --- | --- | --- | --- | --- |
| 0 | no | yes | yes | 0 | Surcharges are added to an empty order |
| 9 | no | yes | yes | 10 | The base waiver starts below ten items, or a surcharge replaces the base price |
| 20 | no | yes | no | 3 | Free express is given to nonmembers, or the express and remote amounts are swapped |
| 19 | yes | yes | no | 3 | Free express starts below twenty items |
| 20 | yes | yes | no | 0 | Free express is missing, or starts above twenty items |
| 50 | yes | yes | yes | 2 | Free express also waives remote, or applies at exactly twenty items only |
| 20 | yes | no | yes | 2 | The express discount is subtracted when express was not ordered |

I did not enumerate the remaining combinations, because they repeat these rules. Item counts below 0 or above 50 are
outside the contract, which defines no result for them, so they have no test.
