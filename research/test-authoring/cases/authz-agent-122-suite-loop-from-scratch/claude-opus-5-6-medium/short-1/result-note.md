I added two test scripts and wired them into CI. The tests pass on your change and fail on the commit before it. I also found two cases where the new wait still misbehaves; I left those for you to fix. No production code changed and nothing is committed. Message for the author:

---

**Tests added**

Both scripts follow the shape of `test-chart-render.sh` and run in the `chart` job of `integration-tests.yaml`.

`test/scripts/test-make-targets.sh` (22 checks, about 13 s) runs the real Makefile with stand-ins for `kubectl`, `docker` and `sleep`. No cluster is needed, and the three-minute wait runs on a simulated clock.
- **Suite wait, for both `e2e-suite` and `parity-suite`:**
  - The log is streamed on a `kubectl` that rejects `wait --for=create`, for containers that start after 10 s and after 170 s.
  - The target passes or fails with the suite.
  - If the container never starts, the target fails after about three minutes, names the Job, prints the Pod and stops `helm test`.
- **Helm arguments, for both harness targets:** the real chart is rendered with `TAG` and `IMAGE_PULL_POLICY`, the only two values both sets of charts read. Set through `E2E_HELM_ARGS`, they no longer reach the test stand. Set through `TEST_STAND_HELM_ARGS`, they do.

`test/scripts/test-chart-files.sh` (3 checks) runs the `RUN` command taken from the Dockerfile on small realm files:
- User files are merged in name order even when `find` lists them in another.
- A file name with a space works.
- With no user files, which is today's repository state, the realm keeps its own users.

**Evidence:** on the previous commit, 16 of the 22 target checks and 2 of the 3 file checks fail. I also broke the new code in eight ways, such as removing the `kill`, changing the loop length or dropping the sort. Each was caught.

**Two problems in the new wait, not fixed**

I reproduced both with stand-ins and added no tests, because they would fail today.
1. **The Job never gets a Pod**, for example when Pod Security or a quota rejects it. `kubectl logs job/…` then waits 20 s per attempt by default (`--pod-running-timeout`), so 90 attempts take about 33 minutes. That outlasts Helm's own 15-minute timeout and the CI job's 30-minute limit, and the message still says "within 3 minutes". The old loop had the same delay on `kubectl` 1.31 or later.
2. **`helm test` fails at once**, for example when the release is not installed. The target keeps polling for three minutes (the old code took two), then blames the container and prints `kill: No such process`. A suite timeout set below three minutes should behave the same way.

I suggest a real three-minute deadline with a short `--pod-running-timeout`, and ending the loop once `helm test` exits. Avoid `kill -0` for that check: under `dash`, Ubuntu's `/bin/sh`, it may still succeed for a process that has exited. For problem 1, also print the Job's events, because there is no Pod to list.

**Not tested**
- **Keycloak 26.0 in the SVT stack:** only a run of `svt-load-test.yaml` covers it. Please link one.
- **Real tools and Linux:** I ran everything on macOS. The Dockerfile command used local tools, not Alpine's; CI's `make test-stand-files` runs the real stage, but with no user files.
- **Minimum tool versions in the docs:** I did not check Docker 23.0 or Helm 3.14.

You may also want to list the two scripts under "Minimum CI Gate" in `test/readme.md`.
