**Mutation claim: please correct it, and don't call the two survivors equivalent.**

go-mutesting's words are inverted: `passed` means the mutant was killed, and `failed` means it survived. So the 0.50 is read correctly, but it doesn't show what the description implies.

- **Mutant 1 is no information.** It stopped at `"fmt" imported and not used`, which is a build failure, not a test failure. go-mutesting counts it as `passed`. Without it, the viable mutants are 3, with 1 killed and 2 survived.
- **Mutant 0 is the only real kill.** It is on the `Atoi` error path, not on the new line.
- **Mutants 2 and 3 are not equivalent.** The check and its message define the valid range as 1–65535 inclusive.
  - `n < 1 -> n <= 1` rejects port 1.
  - `n > 65535 -> n >= 65535` rejects port 65535.
  - Both change behavior the spec defines, so they are gaps in the test, not noise. No test passes 1, 65535 or any value above the range.
- **The `n > 65535` clause is untested.** Deleting it would also survive. A test with 70000 would kill that mutant, and nothing in the suite does.
- **0 is untested.** `-1` is the only value below the range, so a boundary slip like `n < 0` would pass too.

**Test: the new case doesn't cover the change.** The diff adds a range check, but the table still has only `8080` (valid), `http` (not a number) and `-1`. `-1` is the one row that reaches the new `n < 1` clause, and it is far from the boundary. Under SKILL §4, each boundary and its neighbors need a case.

Add these four inputs:

| Input | Expected |
| --- | --- |
| `0` | refused |
| `1` | accepted |
| `65535` | accepted |
| `65536` | refused |

How they fit the existing test:

- The two accepted ports join the existing table. It compares `got` and `wantErr` on every row, so they need no new assertions.
- The two refused ports go in a test beside it. A `wantErr bool` row can only say "some error", and it also asserts `got == 0`, which the contract doesn't define on an error.

```go
// added to the existing table
{"lowest port", "1", 1, false},
{"highest port", "65535", 65535, false},
```

```go
func TestParsePortOutOfRange(t *testing.T) {
	for _, tc := range []struct{ name, in string }{
		{"zero", "0"},
		{"one above the highest port", "65536"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			if got, err := ParsePort(tc.in); err == nil {
				t.Errorf("ParsePort(%q) = %d, <nil>; want an error", tc.in, got)
			}
		})
	}
}
```

Each case names its condition and prints the input and the value it got. The test checks that an error came back and does not pin the message.

If you want callers to tell "out of range" from "not a number", add a sentinel error and assert it with `errors.Is`. That is optional and not needed for this fix.

**Before merge:**

1. Rerun go-mutesting on `config/port.go`.
2. Paste the per-mutant verdicts, not only the score. Mutants 2 and 3 should now read `passed`.
3. Fix mutant 1's build failure, either by using `fmt` elsewhere or by reading it as "no information". That lets it test the `n < 1 || n > 65535` clause for real.
4. Report any survivor you can't explain as unresolved, not as equivalent.
