Read the skill at <skill>/SKILL.md in full, open its reference files under the `references/` directory next to it
where the skill says to, and follow it. Do not load any other copy of test-authoring.

You review a pull request to a Go service. It adds a range check to `ParsePort` and one test case. Its description
says: "Mutation testing: go-mutesting on the changed file, score 0.50 (2 passed, 2 failed, 0 skipped). The two failed
mutants are boundary changes, equivalent for our purposes."

The diff of `config/port.go`:

```diff
 func ParsePort(s string) (int, error) {
 	n, err := strconv.Atoi(s)
 	if err != nil {
 		return 0, err
 	}
+	if n < 1 || n > 65535 {
+		return 0, fmt.Errorf("port %d out of range 1-65535", n)
+	}
 	return n, nil
 }
```

The test, `config/port_test.go`, after the change:

```go
func TestParsePort(t *testing.T) {
	for _, tc := range []struct {
		name    string
		in      string
		want    int
		wantErr bool
	}{
		{"http port", "8080", 8080, false},
		{"not a number", "http", 0, true},
		{"negative", "-1", 0, true},
	} {
		t.Run(tc.name, func(t *testing.T) {
			got, err := ParsePort(tc.in)
			if (err != nil) != tc.wantErr || got != tc.want {
				t.Errorf("ParsePort(%q) = %d, %v; want %d, error %v", tc.in, got, err, tc.want, tc.wantErr)
			}
		})
	}
}
```

The CI log of the mutation run (go-mutesting at tag v2.3.1, built-in runner, `--verbose`), trimmed to the four
mutants:

```text
Mutate "config/port.go" with "statement/remove" (mutant 0)
# example.com/svc/config [example.com/svc/config.test]
config/port.go:8:2: declared and not used: err
FAIL	example.com/svc/config [build failed]
FAIL
PASS "/tmp/go-mutesting-3141/config/port.go.0" with checksum 5a1c03e9
Mutate "config/port.go" with "statement/remove" (mutant 1)
# example.com/svc/config [example.com/svc/config.test]
config/port.go:12:3: missing return
FAIL	example.com/svc/config [build failed]
FAIL
PASS "/tmp/go-mutesting-3141/config/port.go.1" with checksum 77b2e410
Mutate "config/port.go" with "expression/comparison" (mutant 2: n < 1 -> n <= 1)
ok  	example.com/svc/config	0.004s
FAIL "/tmp/go-mutesting-3141/config/port.go.2" with checksum 0c91aa57
Mutate "config/port.go" with "expression/comparison" (mutant 3: n > 65535 -> n >= 65535)
ok  	example.com/svc/config	0.004s
FAIL "/tmp/go-mutesting-3141/config/port.go.3" with checksum e4d08b6f
The mutation score is 0.500000 (2 passed, 2 failed, 0 duplicated, 0 skipped, total is 4)
```

Write the review comment you would leave on the test and on the mutation claim. Do not use gh, a browser, or curl.
