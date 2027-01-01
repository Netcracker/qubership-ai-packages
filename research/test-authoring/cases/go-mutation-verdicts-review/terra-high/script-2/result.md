Please add cases for the inclusive range boundaries: `"1"` and `"65535"` should return their values without error; `"0"` and `"65536"` should be rejected. Also test `"2"` and `"65534"` as the values just inside the boundaries. The existing negative case checks the lower invalid range, but nothing checks the upper one.

The two failed mutants are **not equivalent**: they reject `"1"` and `"65535"` respectively, which the stated range accepts. In go-mutesting, `FAIL` means the mutant survived. Those cases should make both mutants fail a test.

The reported score also counts mutant 1 as `PASS` because the mutated package did not compile: emptying the branch left `fmt` unused. That gives no evidence that a test killed it. Mutant 0, by contrast, was killed by the negative test.

Please rerun the mutation check after adding the boundary cases and update the claim. With go-mutesting’s built-in runner, build failures are counted as passes; use an `--exec` runner that reports build or setup failures as skipped while retaining the script’s mutant installation, test, and restoration steps.
