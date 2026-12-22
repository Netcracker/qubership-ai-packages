**Test coverage**

Please extend `TestParsePort` to cover the inclusive range of 1–65535. The negative case checks rejection below the minimum, but the upper rejection boundary and both valid endpoints remain untested.

| Input | Expected port | Error expected |
|---|---:|---|
| `"0"` | 0 | Yes |
| `"1"` | 1 | No |
| `"2"` | 2 | No |
| `"65534"` | 65534 | No |
| `"65535"` | 65535 | No |
| `"65536"` | 0 | Yes |

Keep the existing cases, named subtests and got/want diagnostics. These additional cases exercise both limits and their immediate neighbors through `ParsePort`.

Please also provide a failing run of the regression tests on the base commit and a passing run with the fix. From the diff, the base implementation would return `(-1, nil)` for `"-1"`.

**Mutation testing**

The reported score of 0.50 overstates the evidence that the new range check is adequately tested. In go-mutesting, `PASS` denotes a reported kill and `FAIL` denotes a surviving mutant.

- **Mutant 0:** A recorded assertion failure on the pre-existing error-handling branch. Please verify the generated mutant source, since the new range check should still reject the zero returned by `strconv.Atoi("http")`.
- **Mutant 1:** Non-viable due to the unused `fmt` import. The compilation failure provides no evidence that a test detects removal of the range check, despite the tool reporting `PASS`.
- **Mutant 2:** Survived and changes observable behavior. `ParsePort("1")` incorrectly returns an error.
- **Mutant 3:** Survived and changes observable behavior. `ParsePort("65535")` incorrectly returns an error.

Both boundary mutants represent genuine test gaps. Their behavior violates the inclusive range contract.

Taking the recorded outcomes at face value, the file-wide score excluding the non-viable mutant is **1/3 (33.3%)**. For the changed code specifically, **0/2 viable mutants were killed**, with one additional non-viable mutant.

Please add the boundary cases, rerun mutation testing scoped to the changed lines, report non-viable mutants separately, and revise the equivalence claim in the PR description.
