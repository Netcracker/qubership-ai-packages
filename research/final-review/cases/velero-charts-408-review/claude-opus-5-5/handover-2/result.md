# Final review: `bd5bf86..HEAD` ([velero] Add Termination Grace Period Helm Value)

I found five substantive problems and one taste point. The biggest one: the change raises everyone's grace period from 30 to 3600 seconds, which the description never says. It also never shows that `velero server` actually waits for a running backup when it receives SIGTERM, and that is the whole use case.

The change is a Helm chart configuration with no code members, so I filled the form through the §2a analogues. I loaded `english-developer-style`; `test-authoring` applies only through its analogue here, because the chart has no unit tests.

**What was checked:**
- **Inputs:** the diff, both commit messages, and the PR title and description, which also serve as the task statement. No merge base was handed over, so I took the change's base `bd5bf86` as the PR diff's start.
- **Drift script:** it ran but printed nothing, because it does not parse YAML or Go templates. I read the comments by hand instead.
- **Runs:**
  - `helm lint charts/velero -f ci/test-values.yaml`: passed.
  - `helm template` with the default and with `terminationGracePeriodSeconds` set to `0`, `7200`, `null` and `""`. The default renders `3600` in both the Deployment and the restic DaemonSet. `null` and `""` both render `terminationGracePeriodSeconds: ` (YAML null), so Kubernetes falls back to its default of 30.

## Item 1: comments consistent with the code and with each other (analogue: statements in `values.yaml`)

**Finding 1 (substantive): the comment doesn't say which pod.**
- **Where:** `charts/velero/values.yaml:89`, "The number of seconds to allow for graceful termination of the pod. Optional."
- **What a reader gets wrong:** every neighbouring top-level comment says "for the Velero deployment" (`:83`, `:86`, `:92`, …). Restic settings live under the `restic:` key with their own comments ("for the Restic daemonset", `:395`, `:445`). So a reader takes "the pod" to mean the Velero server pod. But commit `98041d0` makes the same key set `restic-daemonset.yaml:56` too, so one value also changes every restic pod.
- **Request:** either add `restic.terminationGracePeriodSeconds` next to `restic.priorityClassName` and leave this key on the Deployment only, or reword this comment to name both workloads.

**Finding 2 (substantive): "Optional." doesn't match what renders.**
- **Where:** `values.yaml:89–90` with `deployment.yaml:61` and `restic-daemonset.yaml:56`.
- **What a reader gets wrong:** elsewhere in this file, "Optional." means the default is empty and the template leaves the field out (`priorityClassName: ""` behind `{{- if }}`). Here the default is `3600` and the field is always rendered. A reader expects the Kubernetes default (30) unless they set something, and that is not what happens.
- **Request:** either default to empty and wrap the field in `{{- with .Values.terminationGracePeriodSeconds }}`, or drop "Optional." and state the default and why it was chosen.

No coined terms: "graceful termination" is the Kubernetes field's own wording.

## Item 2: claimed cases covered (analogue: sections and CI that cover each claim)

| Claimed case | Covered by |
| --- | --- |
| A user can set the grace period through a Helm value | No CI case. `ci/test-values.yaml` never sets the key, so `ct install` only runs the default. My `helm template` runs with `0` and `7200` render correctly. |
| The Velero server gets time to finish a backup | Nothing in the repository; see finding 5 under item 3. |

**Finding 3 (substantive): no CI case sets the value.**
- **Where:** `charts/velero/ci/test-values.yaml`.
- **Request:** set `terminationGracePeriodSeconds` to a non-default value there, so the `lint-test.yaml` matrix installs a release that uses it.

**Claims read the other way.** Two hunks change behaviour beyond "adds the ability to specify":

**Finding 4 (substantive): the default changes from 30 to 3600 seconds, and nothing claims it.**
- **Where:** `values.yaml:90`.
- **Effect:** every install and upgrade that doesn't set the key now gets 3600 seconds instead of Kubernetes' 30. That covers both the Velero pod and every restic pod.
- **Request:** either keep the old behaviour by default (see finding 2), or add a sentence to the description and the commit message that claims the new default for both workloads.

**The restic DaemonSet hunk (`98041d0`).** The description says "allow Velero to finish a backup" and never mentions restic. This hunk is filed under finding 1, and that finding's request covers it.

The `Chart.yaml` version bump to `2.31.9` is the chart-testing version-increment step that goes with the claimed change, so it is not a finding.

## Item 3: boundaries, partitions, and the negative control

**Values tested by hand:**

| Value | Renders | Result |
| --- | --- | --- |
| `0` | `0` | Valid; Kubernetes kills the pod immediately |
| `null` or `""` | YAML null | Kubernetes default, 30 |
| `7200` | `7200` | As set |

Negative values are not rejected because the chart has no `values.schema.json`, but the API server refuses them, so that is not a finding.

**Existing state.** The README documents `helm upgrade … --reuse-values` (`README.md:75`, `:87`). As I understand Helm 3, `--reuse-values` keeps the previous chart's values, so the new key would be missing and render as null, which means 30. I couldn't run that without a cluster. It is harmless, since 30 is the old behaviour, but it means the new default does not reach users who follow the README's upgrade path. Not a finding by itself; it adds weight to finding 4's request to state the default explicitly.

**Other limits on the same work:**
- **Kubernetes pod termination:** the `lifecycle.preStop` hook that `values.yaml:84` exposes counts against this budget. That is consistent, so not a finding.
- **Cluster Autoscaler scale-down:** its `--max-graceful-termination-sec` defaults to 600 seconds. On scale-down it caps the grace period, so a 3600 setting has no effect past 600 there.
- **Draining a node:** `kubectl drain --grace-period` / `--timeout` and the kubelet's `shutdownGracePeriod` for graceful node shutdown can also cut the wait short.
- **`--restic-timeout`** (`values.yaml:290`) bounds one pod-volume backup inside the backup, and the backup goes on after it fires. It doesn't enclose the backup, so it doesn't count.

None of these limits are set in this repository, so I'm not filing them separately. They belong in the values comment that finding 2 asks for.

**Finding 5 (substantive): no evidence that Velero waits on SIGTERM.**
- **The limit in question:** the one that decides everything else is in the program the pod runs. A longer grace period only helps if `velero server` (v1.9.2) holds off exiting after SIGTERM until a running backup finishes. If it cancels its context and exits, the backup is cut off at once, whatever the grace period.
- **What I checked:** the repository doesn't contain the Velero source and gives no evidence either way. I could not check this offline.
- **Request:** run the scenario: start a backup that takes longer than 30 seconds, delete the pod, and report when the process exits and the final phase of the backup. Alternatively, cite the shutdown code in Velero v1.9.2 that waits for in-flight backups. The same question applies to the restic node agent, if it stays in scope.

## Item 3a: level, placement, and the environment

none. The repository's gate is chart-testing lint and install (`.github/workflows/lint-test.yaml`), and `helm lint` passes locally. The field sits next to `priorityClassName` in both templates, following the same layout. There is no in-process test level for a Helm chart. The missing CI case is finding 3.

## Item 4: names by content, not by position

none. The key name follows the Kubernetes field name, and nothing in the change refers to anything by position or ordinal.

## Item 5: the failure report

none. The change adds no assertions or detections. Its only check is chart-testing's lint and install, which reports a rendering or schema failure directly.

## Item 6: what the writer says it verified

Neither the commits nor the description give any evidence. There is no rendered output with a non-default value, and no run showing a backup surviving a pod deletion. That second run is the one finding 5 asks for.

## Item 7: siblings of the change

- **Pod templates:** `deployment.yaml` and `restic-daemonset.yaml` both get the field. The other two, `upgrade-crds.yaml` and `cleanup-crds.yaml`, are short-lived Helm hook Jobs with nothing to finish, so they don't need it.
- **Per-workload settings:** the chart sets each workload's pod settings separately (`priorityClassName` / `restic.priorityClassName`, `lifecycle` / `restic.lifecycle`, `tolerations` / `restic.tolerations`). The new key has no `restic.` sibling, but drives the DaemonSet anyway; this is covered by finding 1.
- **Places that list values:** the README has no values table and there is no `values.schema.json`, so nothing else needs updating.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| 1. "the pod" reads as the Velero pod, but the key also sets the restic DaemonSet, against the chart's `restic.*` convention | Substantive | `charts/velero/values.yaml:89`, `templates/restic-daemonset.yaml:56` | 1 |
| 2. "Optional." but `3600` is the default and is always rendered | Substantive | `charts/velero/values.yaml:89–90` | 1 |
| 3. No CI values file sets the new key | Substantive | `charts/velero/ci/test-values.yaml` | 2 |
| 4. Default changes from 30 to 3600 seconds for both workloads, not claimed | Substantive | `charts/velero/values.yaml:90` | 2 |
| 5. No evidence that `velero server` waits for an in-flight backup on SIGTERM | Substantive | `charts/velero/templates/deployment.yaml:61` | 3 |
| 6. Mention the Cluster Autoscaler and drain limits in the values comment | Taste | `charts/velero/values.yaml:89` | 3 |

Two checks could not be done: the drift script does not parse YAML or Helm templates, and without a cluster or the Velero source I couldn't confirm the `--reuse-values` behaviour or Velero's SIGTERM handling.
