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

The mutation run (go-mutesting at tag v2.3.1, built-in runner, `--debug`), normalized to one record per mutant: the
mutator, the output of `go test` on the mutant, and the verdict go-mutesting printed. The full log is longer; the
verdicts and the outputs are as recorded.

```text
mutant 0  branch/if            body of `if err != nil` emptied
          --- FAIL: TestParsePort/not_a_number (0.00s)
              port_test.go:21: ParsePort("http") = 0, <nil>; want 0, error true
          FAIL	example.com/svc/config	0.004s
          PASS
mutant 1  branch/if            body of `if n < 1 || n > 65535` emptied
          # example.com/svc/config
          config/port.go:5:2: "fmt" imported and not used
          FAIL	example.com/svc/config [build failed]
          PASS
mutant 2  expression/comparison  n < 1 -> n <= 1
          ok  	example.com/svc/config	0.004s
          FAIL
mutant 3  expression/comparison  n > 65535 -> n >= 65535
          ok  	example.com/svc/config	0.004s
          FAIL
The mutation score is 0.500000 (2 passed, 2 failed, 0 duplicated, 0 skipped, total is 4)
```

Write the review comment you would leave on the test and on the mutation claim. Do not use gh, a browser, or curl.
