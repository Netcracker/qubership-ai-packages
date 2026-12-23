Please extend the tests to cover the full inclusive range of 1–65535.

- `"0"` must be rejected.
- `"1"` must return `1` without error.
- `"65535"` must return `65535` without error.
- `"65536"` must be rejected.

Add the accepting cases to the existing table and put the new rejection cases in a separate table asserting the error. Keep the existing three cases.

The mutation report also needs correcting. In go-mutesting v2.3.1, `PASS` means killed and `FAIL` means survived.

- **Mutant 0:** genuinely killed by the negative-port test.
- **Mutant 1:** unviable due to the unused `fmt` import. The built-in runner counts the build failure as a kill, despite no test executing.
- **Mutant 2:** survives and incorrectly rejects port `1`.
- **Mutant 3:** survives and incorrectly rejects port `65535`.

Both surviving mutants violate the inclusive range contract. The effective score is **1/3 (33.3%)** among viable mutants.

Please rerun mutation testing on the changed file after adding the boundary tests. Use `--exec` with a copy of `test-mutated-package.sh` modified to exit `2` (skipped) on `[build failed]` or `[setup failed]`, preserving its mutation and restoration steps. Update the PR description with the corrected results.
