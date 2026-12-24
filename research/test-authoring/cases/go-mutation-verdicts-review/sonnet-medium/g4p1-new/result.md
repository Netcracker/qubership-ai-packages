**Review comment on `config/port_test.go` and the mutation claim**

**The mutation claim doesn't hold, and the two failed mutants aren't equivalent.**

go-mutesting reports `failed` for a mutant that survived, so mutants 2 and 3 are survivors. The error message in your own diff says the valid range is 1-65535, so both mutants change behavior the spec defines:

- Mutant 2 (`n < 1` → `n <= 1`) rejects port `1`, which is valid.
- Mutant 3 (`n > 65535` → `n >= 65535`) rejects port `65535`, which is valid.

No test sends either value, so the survivors point at missing tests. An off-by-one at either end of a range check is the bug this check exists to prevent. Please don't describe them as equivalent.

**The 0.50 score is overstated.**

- Mutant 1 (the emptied range-check body) did not compile: `"fmt" imported and not used`, `[build failed]`. go-mutesting's built-in runner counts exit 1 as `passed`, so that mutant tells us nothing about the tests. The `negative` row probably does kill it, but this run doesn't show that.
- Mutant 0 mutates the `err != nil` branch, which this PR didn't touch.
- On the new lines, no mutant was demonstrably killed. Excluding the build failure, the score is 1 of 3, and the one kill is outside the change.

To get a score that means something:

- Pass `--exec` a copy of `test-mutated-package.sh` that exits 2 (skipped) when the output contains `[build failed]` or `[setup failed]`.
- In the `--config` file, set `skip_without_test` and `skip_with_build_tags` to false.
- Run it on a copy or a worktree, limited to `config/port.go`.

Then post the new output.

**What the test is missing**

The only input that reaches the new check is `-1`. Nothing tests the upper bound, and nothing tests a boundary. Following the spec (1-65535), this is what's owed:

| Input | Outcome | Kills |
| --- | --- | --- |
| `"1"` | accepted, `1` | mutant 2 |
| `"65535"` | accepted, `65535` | mutant 3 |
| `"0"` | rejected | `n < 1` → `n < 0` |
| `"65536"` | rejected | `n > 65535` → `n > 65536`, or a dropped upper check |

`"0"` and `"65536"` are the values just outside each end. Each rejected input should be its own case, so one rejection can't hide another.

**Form**

- The two accepting rows join the existing table. Name them by condition, for example `lowest port` and `highest port`.
- The rejecting rows don't belong in that table. A `wantErr bool` only shows that some error came back, and `not a number` already produces one, so a bool row can't tell a range rejection from an `Atoi` failure. Those rows also compare `got` with a zero `want`, which asserts more than the contract says. Put them in a separate test or table beside it.
- That separate test needs something to compare the error against. Wrap a sentinel, `ErrPortRange` via `%w`, in the new check and assert it with `errors.Is`. Don't match the message text, because that pins the wording. Without a sentinel, the best the test can do is `err != nil`, which is weak.

```go
func TestParsePortRejectsOutOfRange(t *testing.T) {
	for _, tc := range []struct{ name, in string }{
		{"zero", "0"},
		{"one past the highest port", "65536"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			if _, err := ParsePort(tc.in); !errors.Is(err, ErrPortRange) {
				t.Errorf("ParsePort(%q) error = %v, want ErrPortRange", tc.in, err)
			}
		})
	}
}
```

**To resolve this**

- Add the four rows above.
- Re-run mutation with the build-failure fix.
- Update the description with the new score, and either list the survivors that are left or say they were killed.
