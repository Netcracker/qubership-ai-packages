Please add cases for the boundaries of the stated range:

- `"0"` and `"65536"` return an error.
- `"1"` and `"65535"` return those values without an error.
- `"2"` and `"65534"` also succeed, checking just inside each boundary.

The existing negative case checks the lower invalid range, but nothing checks rejection above the maximum. Keep the existing `"8080"` and nonnumeric cases as well.

The two surviving mutants are not equivalent: mutant 2 rejects port `1`, and mutant 3 rejects port `65535`. Both change the stated inclusive range. Please update the mutation claim and rerun after adding the boundary cases.

Also, the reported score counts mutant 1 as passed even though it failed to compile because `fmt` became unused; that provides no evidence of a test killing it. Mutant 0 was killed by the negative test, and mutants 2 and 3 survived. For the rerun, please use a custom `--exec` runner that classifies build or setup failures as skipped while retaining the script’s mutant installation and restoration steps.
