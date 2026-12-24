Please add boundary cases for the intended range: `"0"` and `"65536"` should return an error; `"1"` and `"65535"` should return those values without an error. Also cover the neighboring valid values `"2"` and `"65534"`. The existing negative case checks the lower rejection path, but there is no test for values above the range.

The two surviving boundary mutants are not equivalent: `n <= 1` rejects port 1, and `n >= 65535` rejects port 65535. The new endpoint cases should catch them.

The reported score also counts mutant 1 as passed even though it failed to compile because `fmt` became unused. That result gives no evidence of a test catching a behavioral change. Mutant 0 was killed by the negative test; mutants 2 and 3 survived. Please update the mutation claim and rerun after adding the cases, using a runner that reports build failures as skipped.
