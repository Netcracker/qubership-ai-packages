Please add boundary cases for `0`, `1`, `2`, `65534`, `65535`, and `65536`. The values from `1` through `65535` should return that value without error; `0` and `65536` should return an error. The existing `-1` case does not exercise the upper rejection boundary.

The two surviving comparison mutants are not equivalent: they reject `1` and `65535`, respectively, although both are valid ports. Please update the mutation claim and rerun after adding the cases.

Also, the reported score needs qualification. go-mutesting’s `PASS` means it counted a mutant as killed, but mutant 1 failed to compile because `fmt` became unused; it provides no evidence that a test caught the missing range check. Mutant 0 was killed by the nonnumeric-input test, but it is on unchanged code. Please report the results for the changed lines separately, identifying the compile failure as uninformative.
