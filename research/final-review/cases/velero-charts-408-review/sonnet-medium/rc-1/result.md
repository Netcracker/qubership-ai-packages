# Final review: `bd5bf86..HEAD` (velero chart, termination grace period)

This change is a Helm chart only, so I used the §2a analogues. The drift script was not run: it printed nothing, because the change touches only YAML templates and values. I loaded `english-developer-style`. I did not load `docs-page-authoring` or `apm-authoring`, because no docs page, skill or instruction file changed. No previous report exists. I checked the change with `helm lint` (passes) and `helm template -f charts/velero/ci/test-values.yaml --set deployRestic=true` (renders the line in both workloads).

## Item 1: comments consistent with the code and with each other
**Finding 1 (substantive), `values.yaml:89`.** The comment reads "The number of seconds to allow for graceful termination of the pod. Optional."
- The key is not optional in the templates: both templates render the line unconditionally.
- With `--set terminationGracePeriodSeconds=null` the render produces `terminationGracePeriodSeconds: ` with an empty value on both workloads. Kubernetes reads that as the default of 30 seconds.
- The comment says "the pod" and names no workload, but the key sets both the Velero Deployment and the restic DaemonSet. The neighboring comments say "for the Velero deployment" or "for the Restic daemonset".
- Requested: "Termination grace period, in seconds, of the Velero deployment and, when `deployRestic` is true, of the restic daemonset. Default: 3600." Alternatively, drop "Optional", or guard the line with `{{- with }}`.

Terms the change introduces: none. "termination grace period" is the Kubernetes field's name.

## Item 2: claimed cases covered
Claims: "ability to specify the termination grace period" and "allow Velero to finish a backup before terminating".
- Specified value reaches the Deployment: no test. The repo has only `ci/test-values.yaml`, run by `ct lint`. It sets no value for the key, so that run renders only the default.
- Restic DaemonSet: commit 2 adds it. The PR description does not mention restic.
- Commands: the change adds no command line.
- Unclaimed hunks (substantive). Two hunks go beyond the statement.
  - **Default of 3600** (`values.yaml:90`). The statement says "ability to specify", and the old behavior was a fixed 30 seconds. A default of 3600 silently changes every existing install: pod deletion, node drains and rollouts can now wait up to an hour.
  - **Restic DaemonSet** (`restic-daemonset.yaml:56`). The DaemonSet gets the Velero server's value, but the statement and the motivation concern only Velero's backup.
  - Requested: say in the description that the default changes to 3600 and that restic is included, with the reason. Alternatively, default to 30, and give restic its own `restic.terminationGracePeriodSeconds` like the other `restic.*` keys.
- The chart version bump, 2.31.8 to 2.31.9, is the repo convention for a chart change, so I did not report it.

## Item 3: boundaries, partitions, and the negative control
- **Values** (substantive, repo has no value-rendering test):
  - `0` renders `0`, which means immediate kill.
  - `null` renders an empty value, so Kubernetes uses 30.
  - A negative value is rejected by the API server, not by the chart.
  - There is no `values.schema.json` and no render test. Requested: a render case for a specified value, and a render case with `deployRestic: false` as the control.
- **Existing state:** an upgrade changes the grace period on existing workloads from 30 to 3600 (see item 2). No test or run starts from an existing release.
- **Other limits on the same work** (substantive).
  - Raising the value only helps if nothing else fires first. I read only the chart, and did not find these: Velero's own shutdown handling, the `restic.*` timeouts, and a node-drain timeout set by the cluster operator. None is in this repo.
  - At the very least, the claim that Velero will "finish a backup" needs a run showing that the server keeps working during the grace period. That is outside what I could check here without a cluster.
  - Requested: document the limits that can fire first, and a run that reaches them.

## Item 3a: level, placement, and the environment
**Finding (taste):** a template-level check such as `helm template --set` plus a grep, added to `ct` or CI, is the smallest level that can observe the change. The repo has none.

## Item 4: names by content, not by position
None. The change has no ordinal names.

## Item 5: the failure report
None. The change has no assertions.

## Item 6: what the writer says it verified
Neither the commits nor the description state a run that shows the value reaching a pod, or that the change can fail. Neither commit message says what was run.

## Item 7: siblings of the change
- **Siblings.** The sibling keys are `priorityClassName` and `restic.priorityClassName`, each set separately for the Deployment and the DaemonSet. I read every file that names them. The `README.md` has no values table that lists them, and `ci/test-values.yaml` has none, so no list is missing the new key. No prose counts the keys.
- **Other workloads.** I found no other pod template in the chart: a `git grep` for `kind: Job` and `kind: CronJob` was not run, so the upgrade/cleanup hook jobs (if any) were not checked. Please confirm those are not affected.
- **Placement.** The Deployment line sits right after `priorityClassName` and follows its position in the pod spec. The restic line does the same.

## Index of findings
| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Comment says "Optional" and "the pod", but the key is always rendered and drives two workloads; `null` renders an empty value | Substantive | `charts/velero/values.yaml:89` | 1 |
| Default of 3600 (was a fixed 30) is not claimed in the description | Substantive | `charts/velero/values.yaml:90` | 2 |
| Restic DaemonSet takes the Velero server's value, unclaimed and with no `restic.` key | Substantive | `charts/velero/templates/restic-daemonset.yaml:56` | 2 |
| No render test for a specified value, `0`, `null`, or `deployRestic: false` | Substantive | `charts/velero/ci/test-values.yaml` | 3 |
| Other limits that can fire before the raised value are not documented or run | Substantive | `charts/velero/values.yaml:89` | 3 |
| No stated run shows the value reaching a pod | Substantive | commits `e5632c1`, `98041d0` | 6 |
| Template-level check in CI would observe the change cheaply | Taste | `.github/workflows/lint-test.yaml` | 3a |

Not done: no cluster, so I could not check whether Velero 1.9.2 finishes a backup after SIGTERM within the grace period. I also did not read `restic` timeouts in Velero's source, which the repo does not contain.
