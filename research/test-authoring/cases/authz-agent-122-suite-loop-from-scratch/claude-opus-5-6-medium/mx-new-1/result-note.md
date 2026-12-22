I added two test scripts for this change. **`test-make-targets.sh` currently fails on your commit, because it found a bug in the new wait loop**. I left the production code alone and committed nothing.

## The bug: the "3 minutes" can be about 33
If the suite Job exists but its Pod was never created (refused by Pod Security, a quota or a missing ServiceAccount), `kubectl logs job/<name>` waits 20 s for a Pod on every attempt. I timed 20.15 s with real kubectl 1.33.9 against a local stub API server.

Ninety attempts at 22 s each add up to about 33 minutes. That's past helm's 15-minute timeout and the 30-minute CI job limit. The two failing checks are both for this case.

This change to the loop turned all 22 checks green in a scratch copy:

```make
started=; deadline=$$(($$(date +%s) + 180)); while [ $$(date +%s) -lt $$deadline ]; do $(1) logs job/$(3) --tail=1 --pod-running-timeout=1s --request-timeout=10s >/dev/null 2>&1 && { started=1; break; }; sleep 2; done; \
```

`--request-timeout` is there because kubectl has no request timeout by default, so one hung API call could block the loop forever. I didn't test that case.

## Tests added
- **`test/scripts/test-make-targets.sh`** (11–25 s) runs the real targets with stand-ins for kubectl, docker and `helm test`, on a fake clock. On the parent commit, 21 of its 22 checks fail. It covers:
  - **Container starts:** the log is streamed once and the target returns the suite's result, including a start at 2 min 50 s.
  - **Container never starts:** the target stops helm at about 3 minutes and lists the Pods. Without the `kill`, these checks fail.
  - **`E2E_SUITE_TIMEOUT=2m`:** helm times out first and the target still fails.
  - **Helm arguments:** `E2E_HELM_ARGS` changes only the product images and `TEST_STAND_HELM_ARGS` only the test stand's. These use real `helm template` output.
- **`test/scripts/test-stand-files.sh`** runs the Dockerfile's merge step outside a container. It passes on your commit. The file-order and space-in-filename checks fail on the parent; the no-user-files check passes on both.

I also added both scripts to the `chart` CI job and to `docs/local-integration-tests.md`. The `chart` job, and so `ci-gate`, will be red until the loop is fixed.

## How long failures take

| Fault | Before | Now |
| --- | --- | --- |
| Image not in the cluster | 15 min, helm timeout only | 3 min, with the Pod listing |
| Job without a Pod, kubectl 1.30 | 15 min | about 33 min |
| Job without a Pod, kubectl 1.31+ (from the code) | about 33 min | about 33 min |
| `helm test` fails immediately, kubectl 1.31+ (from the code) | 2 min | 3 min |

## Proposed, not done
- **Stop early:** end the loop once helm has exited. This fixes the last row, and the extra minute with `E2E_SUITE_TIMEOUT=2m`.
- **Show why there is no Pod:** also print `kubectl describe job`. The listing only says "No resources found".

## Not covered
- **No real cluster run:** the stand-in kubectl's error messages, including the 1.30 rejection of `--for=create`, are written from memory.
- **Merge step in Alpine:** it ran with macOS tools. The existing `make test-stand-files` CI step runs it in Alpine, but with no user files.
- **Keycloak 26.0 in the SVT stack:** no test added; it needs an SVT run.
