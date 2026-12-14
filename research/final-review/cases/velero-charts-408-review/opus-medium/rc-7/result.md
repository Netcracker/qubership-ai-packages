# Final review: `bd5bf86..HEAD`, termination grace period Helm value

The change has no tests, and the PR description does not state any render or run. It has six substantive findings. The largest: a new default of 3600 seconds that the PR doesn't claim, the same top-level key reused for the restic DaemonSet, and the main claim ("allow Velero to finish a backup") depending on a Velero server program this repository does not contain.

**Inputs used:**
- **Diff:** `Chart.yaml`, `templates/deployment.yaml`, `templates/restic-daemonset.yaml` and `values.yaml`.
- **Commit messages:** "adding termination grace period seconds Helm value" and "adding specification of termination grace period to restic daemonset".
- **PR description:** as quoted in the task.
- **Drift script:** printed nothing and exited 0. It does not parse YAML or Helm templates, so I did item 1 by hand.
- **Skills loaded:** `test-authoring` and `english-developer-style`. No doc-comment skill applies to Helm YAML.
- **Analogue:** this is a configuration change with no code, so each item uses its §2a configuration analogue. Item 3 applies as written.

**Runs I made:**
- `helm template` with `ci/test-values.yaml`:
  - default: both pod specs render `terminationGracePeriodSeconds: 3600`
  - `null`: renders an empty value
  - `0`: renders `0`
  - `-1`: renders `-1`
  - `""`: renders `""`
  - `--set-string ...=abc`: renders `abc`
- `helm lint`: passed.

## Item 1: comments consistent with the code and with each other

**Analogue used:** the statements that `values.yaml` makes about the templates.

`charts/velero/values.yaml:89` says: "The number of seconds to allow for graceful termination of the pod. Optional."
- **"the pod" names no pod.** The nearby comments name their target ("for the Velero deployment", line 86). This key is read by both `deployment.yaml:61` and `restic-daemonset.yaml:56`. A reader setting it for the Velero server won't know it also changes every restic pod.
- **"Optional" is wrong as written.** Both templates always render the field, with no `{{- if }}` guard (unlike `priorityClassName` right above it). The shipped default is 3600, not Kubernetes' 30. A reader who leaves it alone expects the Kubernetes default and gets one hour.
- **Request:** "Termination grace period, in seconds, for the Velero deployment and the restic DaemonSet pods. Kubernetes uses 30 when this is unset." Change the wording to match whatever is decided under items 2 and 7.

**Terms:** "graceful termination" is the Kubernetes word, so the change coins no term. **Substantive.**

## Item 2: claimed cases covered

| Claimed case | Source | Test or run |
| --- | --- | --- |
| A user can set the grace period | PR description, commit 1 | none. `ci/test-values.yaml` doesn't set the key, so `ct install` only runs the default. |
| The setting applies to the restic DaemonSet | commit 2 | none beyond the default render |
| Velero can "finish a backup before terminating" when it needs more than 30 s | PR description | none. See item 3. |

**Request:** set a non-default value (for example `120`) in a `ci/*-values.yaml` file so `ct lint` and `ct install` render and deploy it. Also add a sentence or a run that backs the backup claim. **Substantive.**

**Hunk the PR doesn't claim:** `values.yaml:90` makes the default `3600`. Every existing install that upgrades goes from 30 s to one hour on both the Deployment and the DaemonSet. The description says the period was "previously immutable, 30 seconds", and nothing in it says the default changes.

**Request:** either keep the Kubernetes default (leave the key empty, add an `{{- with }}` guard so nothing renders) or add a sentence that claims and justifies the new default. **Substantive.**

The `Chart.yaml` version bump is the chart's usual release step and comes with the change. The change adds no commands for users to run.

## Item 3: boundaries, partitions, and the negative control

**Inputs.** The chart passes every value through without checking it, and there is no `values.schema.json`:
- `null` renders empty, which is fine because Kubernetes then defaults to 30.
- `""` and `abc` render as strings, which the API server rejects on install.
- `-1` renders unchanged.
- `0` means SIGKILL right away, the opposite of what the setting is for, and the comment doesn't warn about it.

None of these is tested. **Request:** a schema entry or a template guard (`int`, at least 1), or at least a comment saying the value must be a non-negative integer. **Substantive (missing invalid partitions).**

**State left by an earlier version.** Upgrades from 2.31.8 silently get the 3600 default, as covered under item 2. No run starts from an existing install. With the restic DaemonSet's default `RollingUpdate`, only one pod is replaced at a time. If a restic pod doesn't exit on SIGTERM, each node can wait up to an hour, one after another. **Request:** a `helm upgrade` from 2.31.8 with the default value, reporting how long the rollout of each workload takes. **Substantive.**

**Existing setting reaching a new consumer.** The second commit points the top-level key, which sits among the Velero-deployment settings, at the restic DaemonSet. The chart's pattern elsewhere is a separate `restic.*` key, as with `priorityClassName` and `restic.priorityClassName`. A value someone picks so a server backup can finish, such as `7200`, also applies to every restic pod. **Request:** a `restic.terminationGracePeriodSeconds` key of its own. **Substantive.**

**Other limits on the same work:**
- **The Velero server's SIGTERM handling** (inside the work; not in this repository). The claim only holds if the server keeps a backup running after SIGTERM. My understanding is that Velero 1.9 cancels its context on SIGTERM and marks backups still `InProgress` as failed on the next start. I did not check this here. If that's right, raising the value has no effect on the claimed use case. **Request:** the line in Velero's server shutdown code that waits for an in-progress backup, or a run that sends SIGTERM during a backup with the value raised. **Substantive.**
- **`configuration.resticTimeout`** (`deployment.yaml:83`; Velero's own default, 240 min, from memory). At the defaults, a pod volume backup may legally run for 4 hours, but the 1-hour grace period cuts it off first. **Request:** derive one value from the other, or document how they relate. **Substantive.**
- **Environment limits.** Cluster-autoscaler's `--max-graceful-termination-sec` (default 600) and kubelet's `shutdownGracePeriod` both cap pod termination when a node is removed or shut down. Any value above them has no effect there. **Request:** mention these in the values comment. **Taste**, since they're outside the chart.

## Item 3a: level, placement, and the environment

The rendered field can be checked in one process with `helm template`, and the `ct lint` and `ct install` jobs in `lint-test.yaml` already run the `ci/` values files. The request is the CI values entry from item 2, either in `ci/test-values.yaml` or in a new `ci/*-values.yaml` file. Whether Velero actually waits only shows up in a cluster, and CI doesn't run that check (see item 3). No finding beyond item 2.

## Item 4: names by content, not by position

None. I checked the added key name and comment, and neither refers to anything by position.

## Item 5: the failure report

None. The change adds no test assertions. The only check is CI's install, which reports through `ct`.

## Item 6: what the writer says it verified

The PR description and commit messages state no evidence: no `helm template` output, no install run, and no run showing a backup surviving SIGTERM.

## Item 7: siblings of the change

**Values key added to the set.** `README.md:27` only points to `values.yaml` and has no table of values, so it doesn't need an entry. The chart's other pod templates are the CRD upgrade and cleanup Jobs, which don't need the key.

**Sibling defect in the restic template.** `restic-daemonset.yaml:165` already gates `.Values.restic.lifecycle` behind the top-level `.Values.lifecycle`. That's the same mix-up of top-level and `restic.*` keys that the new line 56 repeats. Setting `restic.lifecycle` alone renders nothing. **Request:** fix it in this change, or name it as an open defect in the PR. **Substantive.**

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The comment says "the pod" and "Optional", but the key is always rendered, defaults to 3600, and applies to the restic pods too | Substantive | `values.yaml:89` | 1 |
| No CI values file sets a non-default value, and nothing backs the backup claim | Substantive | `ci/test-values.yaml` | 2 |
| Default 3600 changes every install from 30 s without being claimed | Substantive | `values.yaml:90` | 2 |
| Invalid values (`""`, strings, negatives, `0`) pass through unchecked and untested | Substantive | `deployment.yaml:61`, `restic-daemonset.yaml:56` | 3 |
| No upgrade run from 2.31.8 with the new default (rollout time) | Substantive | `values.yaml:90` | 3 |
| The restic DaemonSet reads the Velero deployment's top-level key instead of a `restic.*` key | Substantive | `restic-daemonset.yaml:56` | 3 |
| Whether Velero waits for a backup on SIGTERM is unverified, so the setting may have no effect | Substantive | `deployment.yaml:61` | 3 |
| The default grace period (1 h) is shorter than the default restic timeout (4 h) | Substantive | `values.yaml:90`, `deployment.yaml:83` | 3 |
| Cluster-autoscaler and kubelet shutdown limits cap the value; the comment doesn't mention them | Taste | `values.yaml:89` | 3 |
| Existing `restic.lifecycle` is gated behind the top-level `lifecycle` | Substantive | `restic-daemonset.yaml:165` | 7 |

The drift script doesn't parse YAML or Helm templates, so I did item 1 by reading the diff. I couldn't check the Velero server's SIGTERM behavior or its default restic timeout here, because that source isn't in this repository; both come from memory and are labeled as such.
