I've finished the review. The main problems: the change raises the default grace period for every install and upgrade from 30 seconds to 3600, and the new top-level key also silently controls the restic daemonset.

# Final review: `bd5bf86..HEAD` (velero chart, `terminationGracePeriodSeconds`)

The inputs were the diff (two commits), the PR description and both commit messages. The drift script printed nothing, because the change is YAML and Helm templates. I took the comments from the `values.yaml` lines by hand. There was no previous report. I loaded no doc-comment skill, since none applies to Helm values. I checked with `helm lint` (passes) and with `helm template` using `ci/test-values.yaml` and `deployRestic=true`.

### Item 1: comments consistent with the code and with each other

**Finding: the new comment does not say the value also applies to the restic daemonset.** `charts/velero/values.yaml:89` says: "The number of seconds to allow for graceful termination of the pod." It sits among top-level keys that each say "for the Velero deployment" (lines 83, 86, 92). In `values.yaml`, top-level keys are for the server Deployment and `restic.*` keys are for the daemonset (`priorityClassName` / `restic.priorityClassName`, `lifecycle` / `restic.lifecycle`). But commit 98041d0 makes `templates/restic-daemonset.yaml:56` read the top-level key too. Someone who raises it to give the Velero server time also changes every restic pod without knowing it.
- **Request:** add a `restic.terminationGracePeriodSeconds` key and have `restic-daemonset.yaml` read it. If one shared key is intended, say "for the Velero deployment and the Restic daemonset". (Substantive.)

**Finding: "Optional." is misleading.** The template writes the line every time, the default is 3600, and leaving the key unset is not the same as before. Clearing it (`null` or empty) renders `terminationGracePeriodSeconds:` with no value, which the API turns into 30 (I rendered this). So the comment should say what an empty value does.
- **Request:** give the default and what an empty value means, e.g. "Defaults to 3600; set to null to use the Kubernetes default of 30." (Substantive.)

### Item 2: claimed cases covered

Claimed cases:

| Claimed case | Covered by |
| --- | --- |
| A value can be set and reaches the Velero Deployment (PR, e5632c1) | No test in the repo. My `helm template` run renders 3600 by default and 7200 when overridden. |
| The same value reaches the restic daemonset (98041d0) | No test. My run renders it on `restic-daemonset.yaml` too. |
| "Allow Velero to finish a backup" that takes longer than 30 s (PR, the reason for the change) | **None.** CI (`ct install`, `.github/workflows/lint-test.yaml`) does not set the key and does not check it. Nothing shows a pod deleted mid-backup now finishes the backup. |

**Finding: nothing shows the stated reason works.** No test or recorded run shows Velero completing a backup after SIGTERM within the longer grace period.
- **Request:** run on kind: start a backup that takes longer than 30 s, delete the Velero pod, and record that the backup ends `Completed` rather than `Failed`/`PartiallyFailed`. Run it once with the grace at 30 and once at 3600 as the control. (Substantive.)

**Finding: the default change is not claimed.** `values.yaml:90` sets `3600`, not 30. Every existing install that upgrades goes from 30 s to 1 h on both workloads. The description claims only "the ability to specify" the value, and both commit messages claim only adding it.
- **Request:** either keep the default at Kubernetes' 30 (or leave the field out when unset), or add a sentence to the description that claims the new default and what it does on upgrade. (Substantive.)

The `Chart.yaml` version bump to 2.31.9 is the chart release that ships this change, so it is claimed with it.

### Item 3: boundaries, partitions, and the negative control

- **Boundaries:** `0` renders `0`, which Kubernetes treats as immediate kill. Null or empty renders an empty field, which the API defaults to 30. No test pins either one; this is covered by the run requested under Item 2.
- **State left by earlier versions:** the CI `ct install` (with `upgrade: true`) upgrades from 2.31.8, but it does not assert anything about this field. Upgrade behaviour is the unclaimed default change from Item 2.
- **Who reads the value:** this is a new key, but it reaches two workloads. That is the finding under Item 1.
- **Other limits on the same work:**
  - **Velero's own SIGTERM behaviour** (the `velero server` binary, not in this repo). The grace period only helps if the server waits for the backup in progress before exiting. If it exits right away, any value has no effect. *Request:* the run from Item 2.
  - **`configuration.resticTimeout`** (`values.yaml:290`, server default 1h per the comment there; the chart sets no value). It bounds the restic part of a backup, which falls inside the backup. With the grace period at 3600 = 1h, a backup waiting on restic after SIGTERM can be killed first. Raise `resticTimeout` past the grace period and the grace period always fires first.
    - *Request:* derive one from the other, or document that the grace period should be set above `resticTimeout`.
  - **Environment limits that wrap pod deletion:** `kubectl drain --timeout`, and cluster-autoscaler's `--max-graceful-termination-sec` (default 600) when it scales a node down. These cap the grace period below 3600 when they apply.
    - *Request:* name them in the values comment. (Substantive.)
  - **`helm upgrade --wait`** (default `--timeout 5m`). A DaemonSet rolling update starts the new pod on a node only after the old one has gone. If restic does not exit promptly on SIGTERM, each node can now take up to 1 h, and `--wait` fails.
    - *Request:* run an upgrade with `--wait` and `deployRestic=true`, or give restic its own smaller value (the restic key from Item 1). (Substantive.)

### Item 3a: level, placement, and the environment

The smallest level that can see this change is rendering (`helm template`). The repo has no template unit tests, and CI only runs `ct lint` / `ct install`, so there is no fixture a new test could join. Not a finding beyond what Item 2 asks for.

### Item 4: names by content, not by position

None. The key name and the comment refer to nothing by position.

### Item 5: the failure report

None. The change adds no assertions.

### Item 6: what the writer says it verified

Neither commit nor the PR description says anything was run: no render, no install, no backup surviving a pod deletion. I did not run anything to fill this in beyond the rendering checks reported above.

### Item 7: siblings of the change

- I searched for two existing members of the same set (`priorityClassName`, `lifecycle`). The restic section of `values.yaml` lists its own `priorityClassName` and `lifecycle` but no grace-period key. That is the same gap as the Item 1 finding, not a second one. `README.md` has no values table, so there is nothing there to update.
- One pre-existing sibling of the top-level vs. `restic.*` mix-up, not caused by this change: `templates/restic-daemonset.yaml:164` checks `if .Values.lifecycle` but renders `.Values.restic.lifecycle`. (Taste: worth fixing alongside, or noting as an open defect.)

### Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Comment says "the pod", but the daemonset reads the key too, against the chart's `restic.*` convention | Substantive | `charts/velero/values.yaml:89`, `templates/restic-daemonset.yaml:56` | 1 |
| "Optional." hides that the default is 3600 and that an empty value means 30 | Substantive | `charts/velero/values.yaml:89` | 1 |
| Nothing shows a backup now survives a pod deletion | Substantive | `.github/workflows/lint-test.yaml`, `ci/test-values.yaml` | 2 |
| Default raised from 30 to 3600 on every install and upgrade, not claimed | Substantive | `charts/velero/values.yaml:90` | 2 |
| Grace period not related to `resticTimeout`, drain or autoscaler limits, or Helm `--wait` on DaemonSet rollouts | Substantive | `charts/velero/values.yaml:90`, `:290` | 3 |
| Pre-existing `lifecycle` / `restic.lifecycle` mix-up in the daemonset template | Taste | `templates/restic-daemonset.yaml:164` | 7 |

The drift script does not parse YAML or Helm templates, so I found the changed comments by reading the diff. Velero's behaviour on SIGTERM could not be checked, because its source is not in this repository and there is no cluster.
