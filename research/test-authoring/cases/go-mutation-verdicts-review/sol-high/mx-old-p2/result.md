Please extend `TestParsePort` to cover the full inclusive range of 1–65535. The existing `-1` case catches acceptance of negative ports, but the upper bound and both endpoints remain untested.

Add cases for:

| Input | Expected result | Error expected |
|---|---:|---|
| `"0"` | 0 | Yes |
| `"1"` | 1 | No |
| `"2"` | 2 | No |
| `"65534"` | 65534 | No |
| `"65535"` | 65535 | No |
| `"65536"` | 0 | Yes |

Keep the existing cases and named subtests. The immediate neighbors exercise off-by-one errors, and `65536` catches removal of the upper-bound check. Please also provide a run showing the rejection cases fail on the base commit and pass with this change.

The mutation log needs a different interpretation. In go-mutesting, `PASS` denotes a reported kill and `FAIL` denotes a survivor.

- **Mutant 0:** genuinely killed by the negative-port assertion.
- **Mutant 1:** non-viable because removing the branch body leaves an unused `fmt` import. The runner reports `PASS` despite the compilation failure, which provides no evidence of test effectiveness.
- **Mutant 2:** survives and incorrectly rejects the valid port `1`.
- **Mutant 3:** survives and incorrectly rejects the valid port `65535`.

Both surviving mutants change observable behavior permitted by the range contract. They are non-equivalent and expose missing tests.

The reported score of 0.50 includes the compilation failure as a kill. Among viable mutants, the effective score is **1/3 (33.3%)**, with two survivors and one additional non-viable mutant.

Please rerun mutation testing scoped to the changed code after adding the boundary cases, and update the PR description with the actual test kills, survivors, and non-viable mutants.
