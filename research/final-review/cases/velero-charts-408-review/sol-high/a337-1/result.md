Reviewed `bd5bf865cb45a74a45004f2e0bfebbd4e6bdd076..98041d0`. Helm rendered a 90-second override on both workloads and preserved an explicit zero. The change also extends the default from 30 seconds to one hour, and the supplied commits contain no test that checks whether an in-flight backup finishes after termination begins.

## 1. Comments consistent with the code and with each other

**Substantive.** “The number of seconds to allow for graceful termination of the pod. Optional.” appears in the section for the Velero Deployment, but the same key also controls every Restic DaemonSet pod when Restic is enabled. An operator tuning only the server can extend Restic shutdowns too. Name both workloads and the `deployRestic` condition in the comment. This is a scope issue under final-review Item 1 and English developer style §4. No Helm-specific doc-comment skill was installed. [values.yaml](charts/velero/values.yaml:89)

## 2. Claimed cases covered

**Substantive.** No named test covers these claims. The CI fixture enables Restic, but supplies no grace-period override or assertion. [ci/test-values.yaml](charts/velero/ci/test-values.yaml:62)

| Claim | Named test | Reviewer evidence |
| --- | --- | --- |
| The Helm value configures the Velero Deployment, as claimed in the task and `e5632c1`. | none | The Deployment rendered `90` with the override. |
| The same value configures the optional Restic DaemonSet, as claimed in `98041d0`. | none | The DaemonSet rendered `90` when enabled and was absent when disabled. |
| The longer grace period lets Velero finish a backup that needs more than 30 seconds, as stated in the task. | none | The render confirms the Kubernetes setting. Backup completion depends on how the Velero process handles termination. |

Add offline manifest assertions for the two workloads and record a shutdown run in which an in-flight backup needs more than 30 seconds after termination begins. A manifest assertion would catch a dropped override. The shutdown run would show whether Velero actually uses the additional time. See test-authoring §3. [deployment.yaml](charts/velero/templates/deployment.yaml:61) · [restic-daemonset.yaml](charts/velero/templates/restic-daemonset.yaml:56)

**Substantive.** Commit `e5632c1` claims a new Helm value and also changes the behavior of releases that omit it. With the new defaults, Kubernetes can give a slow pod up to 3,600 seconds to stop. Neither the commit message nor the supplied PR text says that the default is changing. Keep 30 seconds as the default, or explain the one-hour default for both workloads in the commit outcome and the PR’s **User-visible changes** slot, with a check for omitted values. The chart version bump is required by the repository checklist. See change-description-authoring §2, *The slots*. [values.yaml](charts/velero/values.yaml:90) · [PR template](.github/PULL_REQUEST_TEMPLATE.md:6)

The PR title matches the chart capability in the supplied range. The PR’s target merge base was not supplied separately, so the reverse check used the two commit messages over the specified range.

## 3. Boundaries, partitions, and the negative control

**Substantive.** The chart has no assertions for omitted values, immediate termination at `0`, or the `deployRestic=false` control that holds on the base. Offline rendering preserved `0` and `1`, emitted YAML null for empty and null input, and passed through `-1`, a fraction, a nonnumeric string, and an integer above the signed 64-bit maximum. Helm lint accepted both `-1` and a nonnumeric string. Add cases for omission, zero, the adjacent values, the upper field boundary and overflow, and each invalid input separately. Assert the intended empty/null behavior and where invalid input is rejected. See test-authoring §4. [values.yaml](charts/velero/values.yaml:90)

**Substantive.** The documented Helm 3 command `helm upgrade <RELEASE NAME> vmware-tanzu/velero --namespace <YOUR NAMESPACE> --reuse-values --set configuration.provider=<NEW PROVIDER>` preserves the old release’s values while applying the provider override. No CI job runs that exact form. Helm’s `--reuse-values` path carries forward the old chart’s defaults, which lack this key in 2.31.8. An offline render using the old values and modeling the absent key produced null on both workloads, which falls back to Kubernetes’ 30 seconds. An explicit `90` rendered on both. Test the documented upgrade from an installed 2.31.8 release with and without an override, then document the effective default on that path. See test-authoring §§3–4. [README.md](charts/velero/README.md:75) · [CI workflow](.github/workflows/lint-test.yaml:59)

For competing limits, `kubectl drain --grace-period=300` overrides a chart value of `301`, while the drain default uses the pod’s setting. Helm’s five-minute timeout bounds the client’s wait when `--wait` is used. For Restic-assisted backups, the server also has a separate one-hour default for `--restic-timeout`. A render at `3601` seconds with `configuration.resticTimeout=1h` kept both settings, so the longer pod grace cannot extend the server’s Restic wait. Include the effective Restic deadline in the shutdown evidence requested in Item 2. [values.yaml](charts/velero/values.yaml:289) · [deployment.yaml](charts/velero/templates/deployment.yaml:83)

## 3a. Level, placement, and the environment

none. Offline manifest rendering is the smallest level for the assertions in Item 2, and local `ct lint` passed with the existing chart CI fixture. [ci/test-values.yaml](charts/velero/ci/test-values.yaml:1)

## 4. Names by content, not by position

none. The added key names the Kubernetes field, and the changed text contains no positional references or case names.

## 5. The failure report

none. The CI fixture supplies inputs, and the diff adds no assertions or parameterized case IDs to review.

## 6. What the writer says it verified

none. Neither commit message nor the supplied PR description records a failing run on the base or a mutation verdict.

## 7. Siblings of the change

none. Searches for `priorityClassName`, `tolerations`, and the old grace-period behavior found both application workloads, no exhaustive options table or values schema, and only CRD hook Jobs as other chart-owned workloads. Those Jobs handle CRDs and do not run backups.

## 8. Cases added at one site

none. Each changed file was touched by one commit in the review range, so no site met the three-change threshold.

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The values comment omits the Restic scope | Substantive | `values.yaml:89` | 1 |
| The two workload claims and backup completion lack named tests | Substantive | Task statement, `e5632c1`, `98041d0` | 2 |
| The one-hour default is unclaimed | Substantive | `values.yaml:90`, `e5632c1` | 2 |
| Value boundaries and the Restic-disabled control lack assertions | Substantive | `values.yaml:90`, `ci/test-values.yaml:63` | 3 |
| The documented reuse-values upgrade lacks evidence from a 2.31.8 release | Substantive | `README.md:75` | 3 |

The drift script’s two modes returned no entries because it does not parse Helm YAML, so I checked the templates and comments directly. Live upgrade and shutdown checks were unavailable without a Kubernetes cluster.
