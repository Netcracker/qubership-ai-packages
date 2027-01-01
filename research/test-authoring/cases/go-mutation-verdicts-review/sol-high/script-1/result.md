Please test both ends of the inclusive `1–65535` range. The `-1` case catches removal of the lower check, but the diff shows no test for either endpoint or for a port above the maximum.

- Add `"1"`, `"2"`, `"65534"` and `"65535"` to `TestParsePort`, each expecting the corresponding integer and a nil error. The values just inside the range also catch a comparison accidentally changed to `==`.
- Add a separate table of named subtests for `"0"` and `"65536"`, each expecting `0` and a range error. The existing `wantErr` boolean accepts any error. Could we expose a sentinel such as `ErrPortOutOfRange` and check it with `errors.Is`, keeping the actual error in the failure message?

Please revise the mutation claim. In go-mutesting, `FAIL` means the mutant survived. Both survivors change observable behavior. Mutant 2 rejects `"1"` and mutant 3 rejects `"65535"`, although both are valid ports. The endpoint cases should catch them.

The reported `0.50` includes a build failure. Only mutant 0 produced a failing test, `TestParsePort/negative`. Mutant 1 left `fmt` unused, and the built-in runner counted the build failure as `PASS`. The log therefore shows **1 of 3 compilable mutants killed, 2 survived, and 1 build failure**. Please rerun on `config/port.go` with `--exec` using a copy of `test-mutated-package.sh` that exits `2` for `[build failed]` or `[setup failed]` so those mutants count as skipped.
