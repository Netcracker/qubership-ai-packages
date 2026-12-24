I added two Go test files for this change. They pass on your commit, and at least one case in every test fails on the commit before it. I changed no production code and committed nothing. While timing the failure paths I also found that the three-minute limit doesn't always hold.

## Tests added

**`test/k8s/makefile_test.go`** runs the real Makefile targets against fake `kubectl`, `helm`, `docker` and `sleep`. The clock is simulated, so three minutes pass in seconds. The fake `kubectl` rejects `wait --for=create`, as versions before 1.31 do.

| Test | What it checks |
| --- | --- |
| `TestSuiteTargetStreamsTheLogAndReturnsTheSuiteOutcome` | The log is streamed when the container starts after 10 s (e2e and parity) or 170 s, and a failing suite fails the target. |
| `TestSuiteTargetStopsHelmWhenTheContainerDoesNotStartWithin3Minutes` | A container that is not up by 190 s fails either target with the message and the Pod listing. `helm test` is stopped before its default 15m timeout. |
| `TestSuiteTargetReportsAHelmTimeoutShorterThan3Minutes` | With `E2E_SUITE_TIMEOUT=2m`, you see Helm's timeout error and the Pod. |
| `TestEachChartInstallTakesOnlyItsOwnHelmArgs` | `TAG` from `E2E_HELM_ARGS` reaches only the product charts, and `TAG` from `TEST_STAND_HELM_ARGS` reaches only the test stand. |

**`build/authz-agent-transfer/chart_files_test.go`** runs the Dockerfile's `RUN` command outside Docker. It covers user files listed in either order, a file name with a space, and no user files.

I also broke the Makefile and Dockerfile in nine ways, such as a shorter or longer loop, no `kill`, or no `sort`. The tests caught each one.

They are Go tests because `go test ./...` picks them up in the existing CI build. A Bats or shell test would need a new workflow step. They need `make` and `jq` on the machine.

## Problems in the change, not fixed

The loop limits the number of attempts to 90, not the time. I timed these cases on a simulated clock:

| Fault | Before | Now |
| --- | --- | --- |
| Image never pulled | Helm's 15m timeout, no Pod listing | 3 min, with the Pod listing |
| Job exists but its Pod is refused, for example by Pod Security or a quota | about 33 min | **about 33 min**, then "did not start within 3 minutes" |
| `helm test` fails before creating the Job (`kubectl` 1.31+) | 2 min | **3 min**, blaming the container, plus a stray `kill: No such process` |

- **Refused Pod:** `kubectl logs job/…` waits up to 20 s per attempt for a Pod to exist. The total exceeds both Helm's 15m timeout and the 30-minute CI job limit.
- **API server stops answering:** `kubectl` sets no request timeout by default, so a single attempt could hang indefinitely. I read this from its help text and did not run it.

I left these out of the suite because tests for them would fail today.

## Proposed

1. Give the loop a real deadline, and pass `--pod-running-timeout=1s --request-timeout=5s` to the polling `kubectl logs`.
2. Leave the loop as soon as `helm test` exits, and return its status.
3. When no Pod exists, also print `kubectl describe job`, because an empty Pod listing doesn't say why.

I can add tests for these cases with the fix.

## Not tested

- **Real cluster:** nothing ran against real `kubectl`, `helm` or a cluster. The CI jobs `kind-e2e` and `kind-parity` cover only the case where the container starts.
- **Alpine tools:** the merge test ran with macOS `sort` and `xargs`. CI's `make test-stand-files` runs the Alpine versions, but this checkout has no user files for it to merge.
- **Keycloak 26.0 in the SVT stack:** I added no test for the version rollback; it needs an SVT run.
