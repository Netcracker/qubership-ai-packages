I added 16 checks for this change in two scripts. **One check fails on the current code because it found a bug in the PR, so CI will be red until that's fixed.** I didn't touch the production code, and nothing is committed.

## The failing check: the 3-minute limit doesn't hold when the Job has no Pod
This happens when the Job exists but its Pod is never created, for example because a quota or admission policy rejects it.

- **Cause:** each `kubectl logs job/<name>` call then waits 20 seconds for a Pod (the `--pod-running-timeout` default). 90 tries take about 33 minutes, not 3.
- **Effect:** `helm test` has already timed out at 15 minutes. CI's 30-minute job limit would also end the run before your message is printed.
- **Not new:** the old loop took just as long, but this PR now promises 3 minutes.

This replacement for the loop in `run-suite` makes every check pass in a scratch copy:

```make
	started=; deadline=$$(($$(date +%s) + 180)); \
	while [ $$(date +%s) -lt $$deadline ]; do \
		$(1) logs job/$(3) --pod-running-timeout=1s --request-timeout=5s >/dev/null 2>&1 && { started=1; break; }; \
		sleep 2; \
	done; \
```

## What I added
- **`test/scripts/test-make-targets.sh`** (13 checks) uses fake `kubectl`, `helm test` and `docker`, with a simulated clock.
  - **Suite targets:** it covers log streaming on an older kubectl, a container that never starts or starts just in time, and a failing suite. It also covers `helm test` failing or timing out first.
  - **Install arguments:** it renders the real charts to check that `E2E_HELM_ARGS` and `TEST_STAND_HELM_ARGS` each reach only their own charts.
- **`test/scripts/test-chart-files.sh`** (3 checks) runs the Dockerfile's merge step locally. It covers file order, a file name with a space, and no user files.
- **CI and docs:** both scripts run in the `chart` job of `integration-tests.yaml` and are listed in `README.md`.

On the previous commit, 13 of the 16 checks fail. The three that pass there guard behaviour that was already right. I also broke the new wait logic in four ways, and the checks caught each one.

## Old and new wait compared
These are simulated times, with a kubectl that supports `--for=create`:

| Fault | Before | Now |
| --- | --- | --- |
| Container never starts | Helm's 15-minute timeout, no Pod listing | about 3 min, with the Pod listing |
| Job never gets a Pod | about 33 min | about 33 min (the bug above) |
| `helm test` fails before creating the Job | 2 min | 3 min, plus a misleading "container did not start" |

## Proposed, not done
- **Stop polling once `helm test` has exited.** That fixes the last row of the table.
- **Print `kubectl describe job` when there is no Pod.** The Pod listing only says "No resources found".

## Not tested
- **Real tools:** nothing ran against a real cluster or a Docker build. The merge step ran with macOS tools, not the image's Alpine ones.
- **Keycloak 26.0 in the SVT stack:** no automated check covers it. Run the "SVT load test" workflow once by hand.
- **Minimum versions:** the Docker 23.0 and Helm 3.14 minimums in the docs are unchecked.
