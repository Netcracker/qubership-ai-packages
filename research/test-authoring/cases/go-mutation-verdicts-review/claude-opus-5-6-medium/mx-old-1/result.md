**Requesting changes: the two surviving mutants are real test gaps, and the 0.50 score counts a build failure as a kill.**

**Mutation claim**

In go-mutesting, "passed" means the mutant was killed and "failed" means it survived. The log reads:

| Mutant | Printed verdict | What it shows |
| --- | --- | --- |
| 0, `err != nil` body emptied | PASS | Killed by `not a number`, but this line was there before the PR |
| 1, range check body emptied | PASS | No information: the build failed (`"fmt" imported and not used`), so no test ran |
| 2, `n < 1` → `n <= 1` | FAIL | Survived |
| 3, `n > 65535` → `n >= 65535` | FAIL | Survived |

Of the three mutants that compiled, one was killed. On the lines this PR adds, none was killed and two survived.

Mutants 2 and 3 are not equivalent. Mutant 2 rejects `"1"` and mutant 3 rejects `"65535"`, and both ports are valid by the range in your own error message, `1-65535`. No row tries either value, so the suite stays green.

Mutant 1 needs no new test. From reading the code, `negative` would catch it: without the check, `ParsePort("-1")` returns `-1, nil`. To confirm, replace the body with `_ = fmt.Errorf` so that it compiles, and run the test.

**Test**

`negative` is the only row that reaches the new check, and it isn't at a boundary. Nothing tests the upper limit: you could delete `|| n > 65535` and the test would still pass. Changing `n < 1` to `n < 0`, which accepts port 0, would also pass.

Please add the two valid boundaries to the existing table. They kill mutants 2 and 3:

```go
{"lowest port", "1", 1, false},
{"highest port", "65535", 65535, false},
```

Please put the rejected values in a test of their own, and move `negative` there:

```go
func TestParsePortRejectsOutOfRange(t *testing.T) {
	for _, tc := range []struct {
		name string
		in   string
	}{
		{"negative", "-1"},
		{"just below the range", "0"},
		{"just above the range", "65536"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			if got, err := ParsePort(tc.in); err == nil {
				t.Errorf("ParsePort(%q) = %d, nil; want an out-of-range error", tc.in, got)
			}
		})
	}
}
```

I kept these out of the table because it also requires `got == 0` on an error, which `ParsePort` doesn't document. Checking only for a non-nil error is enough for these inputs: `Atoi` parses all three, so the error can only come from the range check. If callers need to tell "out of range" from "not a number", export a sentinel error, wrap it with `%w`, and assert it here with `errors.Is`.

**Description**

Please rerun go-mutesting with these cases and replace the mutation paragraph. Drop the "equivalent for our purposes" sentence, and report mutant 1 as a build failure, not a kill. The tool will probably still print it as passed, so list the verdict for each mutant instead of quoting only the score.

I worked from the diff and the log you recorded, and haven't run the suggested tests.
