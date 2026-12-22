Please add cases for the range boundaries and their neighbors: `0` must be rejected; `1`, `2`, `65534`, and `65535` must return their port values without error; and `65536` must be rejected. The existing `-1` case covers a negative value, but there is no test for a value above the range.

The two surviving comparison mutants are not equivalent: they reject `1` and `65535`, respectively, even though the stated range includes both. Please update the mutation claim and rerun it after adding the cases.

The reported score also needs context. In go-mutesting, `PASS` means the mutant was killed and `FAIL` means it survived. Mutant 0 was killed by the negative test, but mutant 1 did not compile because `fmt` became unused; its `PASS` provides no evidence that a test caught the change. The reported 0.50 therefore includes one non-compiling mutant and should not be presented as two test-detected mutations.
