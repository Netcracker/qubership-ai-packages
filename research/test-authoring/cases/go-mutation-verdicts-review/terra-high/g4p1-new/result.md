Please add boundary cases for `0`, `1`, `2`, `65534`, `65535`, and `65536`: the four values inside the range should return their port and no error; `0` and `65536` should return an error. The existing `-1` case covers a lower out-of-range value, but nothing checks the upper rejection or either endpoint.

The two failed mutants are not equivalent: `n <= 1` rejects valid port `1`, and `n >= 65535` rejects valid port `65535`. In go-mutesting, `FAIL` means the mutant survived; these are gaps in the tests.

The reported score also counts a build failure as a passed mutant. Mutant 1 leaves `fmt` unused, so it gives no evidence that a test caught removal of the range check. Mutant 0 was killed by a test failure, but it changes the existing parse-error check, not the new range check. Please update the mutation claim and rerun after adding the cases, checking the build output or using a runner that reports build failures as skipped.
