Final review of `5dcb6be..HEAD` (commit `f3b64e0`): two substantive findings and one taste finding. I changed no files and committed nothing.

I did not read `test-authoring` or `english-developer-style` in full. The wording checks are my own reading of the added sentences. I also ran no kind cluster, so nothing below was run end to end.

**What the form could and could not do**
- This is a change with no code, since it touches only a Makefile, a Dockerfile and docs, so I used the analogues in §2a.
- `comment-drift.py 5dcb6be HEAD` printed nothing, and `--history` found no member with three or more changes.
- The task statement came as the three inline comments and the general comment. There was no previous report and no pull request title or description.

**Review comments: do the fixes hold?**

| Comment | Result |
| --- | --- |
| Helm 4.3.0 boundary | Holds. `helm-templates/authz-test-stand/README.md:62` now says "Helm 4.3 and later print nothing". CI pins Helm v4.3.1. |
| `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` undocumented | Holds. `test/k8s/README.md:67-70` and a new troubleshooting row in `docs/local-integration-tests.md` name them. |
| `make e2e` vs `make parity` after `make e2e-down` | Holds. The `exists and cannot be imported` row now says to rerun `make e2e` or `make parity`. |
| kubectl 1.31 and `--for=create` | Holds. The wait is gone and the polling loop always runs. |
| 15 minutes on a Pod that never starts | Holds for `ErrImageNeverPull`. My stub run of `run-suite` with `kubectl logs` always failing printed the Pod listing and exited 1 after the loop. It killed helm instead of waiting out its timeout. |
| Dockerfile file order and names with spaces | Holds. I ran the new `find -print0 \| sort -z \| xargs -0 -r cat \| jq --slurpfile` pipeline with jq 1.8.2. Two files in different directories merged in sorted order, and an empty file set gave `{"users":[]}`. |
| `E2E_HELM_ARGS` reaching the test stand | Holds. Both harness targets now use `TEST_STAND_HELM_ARGS`. The Makefile comment and `test/k8s/README.md` name both variables. |
| SVT Keycloak 26.3.5 | Holds. `docker-compose.yml` is back to `keycloak:26.0`, which is its state at `4050c9b`, before the branch. The commit message says so. Nothing else in `test/svt` names 26.3.5. |
| `README.md` "CI builds both" and "two-entry array" | Holds. Both are reworded, and `.qubership/docker.cfg` and `.github/docker-dev-config.json` both list five components. |

### Item 1: Comments consistent with the code and with each other
**Analogue used:** every statement a changed file makes about another file or about the repository.

Finding 3 (taste). `Makefile:105-107`: "A container that has not started by then, for example on ErrImageNeverPull, will not" is a prediction. A slow image pull that finishes after 3 minutes would also be killed. I would say "is not waited for". Two readings are both right.

Otherwise none. I checked these statements against their files:
- The Makefile comments against the recipe.
- The `docs/local-integration-tests.md` rows against the Makefile variables.
- The README counts against `docker-dev-config.json`.
- The README text against `helm test --logs` and CI's Helm v4.3.1.

No added sentence narrates the change, and none needs unpacking. The change coins no terms.

### Item 2: Claimed cases covered
**Command lines the change documents or edits, and what runs them:**

| Command and promised outcome | What runs it |
| --- | --- |
| `make e2e-suite`, streams the log and fails after about 3 minutes with the message when the container never starts | CI runs `make e2e-suite` and `make parity-suite`, but the happy path only. The failure path is not run anywhere. |
| `make parity-suite PARITY_SUITE_TIMEOUT=5h30m` raises the wait | none |
| Helm 3.14 or later works | none. CI runs only Helm v4.3.1. |
| Docker 23.0 or later works, with BuildKit as the default builder | none. CI uses the runner's Docker. |
| "No tool feature newer than these versions" | none. The only local kubectl is 1.33.9. |
| `make e2e-down`, then `make parity`, clears the import error | none |

Finding 2 (substantive). `docs/local-integration-tests.md:35,38` and the commit title ("run on year-old tools") claim Helm 3.14 and Docker 23.0 as floors. Nothing runs them, and the docs and commit name no feature that sets Helm 3.14 as the floor. The request is one `make e2e` run on Helm 3.14 and Docker 23.0, or wording that says the floors are untested. If they stay documented, the doc should also name the feature that sets each floor.

Claims read the other way: every hunk is claimed by the commit message. None found.

### Item 3: Boundaries, partitions, and the negative control
**Pre-existing state:** a harness left by an older `make e2e` is handled by the `e2e-down` row.

**Pass-through values:** `E2E_HELM_ARGS` now reaches only the agent and policy-admin charts, and `TEST_STAND_HELM_ARGS` reaches the stand. A `--set TAG=x` can no longer reach the stand. Anyone who passed stand values through `E2E_HELM_ARGS` now loses them silently. The commit message states this, and CI passes neither variable.

**Limits:**
- `suite.activeDeadlineSeconds` is 900 (`values.yaml:99`), and the `helm test` timeout is 15m. These match.
- The 3-minute start loop bounds only startup.
- The loop makes up to 90 attempts of `kubectl logs` plus a 2-second sleep. A hung `kubectl` has no timeout, so the bound is approximate.
- Fixing the timeout variables was the previous commit's work, so nothing is owed here.

**Replaced mechanism:** the old `kubectl wait --for=create` plus loop is now a loop alone.
- On `ErrImageNeverPull` the old target took 3 minutes in the loop. After that `kubectl logs -f` failed and `wait` waited out the 15m `helm test` timeout (the general comment's scenario). The new target takes 3 minutes and exits 1 with the Pod listing. Fixed.
- When `helm test` exits at once, for example when the release is not installed after a skipped `make e2e-harness`, the old path waited up to 2 minutes for the Job to exist and then returned helm's error. The new loop polls the full 3 minutes with no check on `$$helm_pid`. It then prints "The runtime-suite container did not start within 3 minutes:", though the cause is helm's own error. I ran this with stub `kubectl` and `helm` (helm exits 1, `logs` fails): the output was helm's error line, the false message, the Pod listing, and `kill: No such process`.

Finding 1 (substantive). `Makefile:113-118`: the loop waits the full 3 minutes when `helm test` has already exited, and then prints a message that blames the container. The request is to leave the loop as soon as `kill -0 $$helm_pid` fails and return `wait $$helm_pid`'s status. Then run that fault, with the duration and output, as well as the `ErrImageNeverPull` fault.

**Dockerfile:** the empty-set and spaced-name partitions both work (above). The pipeline has no `pipefail`, but a failure in `find`, `sort` or `cat` would leave jq with truncated input, and jq errors on that.

### Item 3a: Level, placement, and the environment
**Analogue used:** which file each rule lives in, and whether the repository's gate was run.
- Each fix is in the file that owns the behavior.
- I did not run the repository's gate, `make lint`, because it needs tools I did not install.
- CI's kind jobs run `make e2e-suite` and `make parity-suite` under `timeout-minutes: 30`. The new path caps a stuck start at about 3 minutes plus one attempt, well inside that.

### Item 4: Names by content, not by position
None. No ordinals or "see below" in the added text.

### Item 5: The failure report
**Analogue used:** what the failure tells the reader to look at.

The new message names the Job and prints the Pod listing, so a reader can see the Pod state. It would be misleading in the early-helm-exit case (finding 1). Otherwise none.

### Item 6: What the writer says it verified
None stated. The commit message names no red run of the new start-failure path, no run on Helm 3.14 or Docker 23.0, and no run of the Dockerfile merge. I did not run the suite for this review. I ran only the stub and jq checks above.

### Item 7: Siblings of the change
- **New variable `TEST_STAND_HELM_ARGS`:** I searched for `E2E_HELM_ARGS`, and only the Makefile and `test/k8s/README.md` name it. Both are updated. `docs/local-integration-tests.md` names neither variable.
- **Set sizes:** I searched for "both", "two" and "two-entry" in the files that mention `docker-dev-config.json`. The README and `.github/docs-for-publication-task.md` are fixed. `.qubership/docker.cfg` is five entries, and the README's "besides the two services" sentence is still true.
- **Old behavior stated as current:** the `ErrImageNeverPull` troubleshooting row in `docs/local-integration-tests.md:192` is still true. It does not mention that `make e2e-suite` now fails with the new message after 3 minutes. That is incomplete rather than wrong, so it is not a finding.
- **Symptom twins:** the `exists and cannot be imported` row now names both `make e2e` and `make parity`, so both paths are covered.
- **Helm versions:** `test/scripts/test-chart-render.sh:208` already treats Helm 3 and 4 as different. No other text states `helm test --logs` behavior.

### Item 8: Cases added at one site
None. `run-suite` was changed by three commits (`8b85515`, `5dcb6be`, `f3b64e0`). They changed different decisions: the start detection, the timeout parameter, and the failure path. They did not add cases to one decision.

### Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| A `helm test` that exits at once still costs 3 minutes and prints "container did not start" | Substantive | `Makefile:113-118` | 3 |
| Helm 3.14 and Docker 23.0 floors, and "year-old tools", are claimed with no run | Substantive | `docs/local-integration-tests.md:35,38` | 2 |
| "will not" overstates what happens on a slow image pull | Taste | `Makefile:105-107` | 1 |
