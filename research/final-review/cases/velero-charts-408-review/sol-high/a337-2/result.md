# Final review

Reviewed `e5632c1` and `98041d0` in `bd5bf865cb45a74a45004f2e0bfebbd4e6bdd076..HEAD`. The patch exposes `terminationGracePeriodSeconds` on both workloads and changes the effective default from 30 to 3,600 seconds. Local Helm rendering confirmed the new default and explicit overrides. Whether an in-flight backup completes during termination remains unverified.

## 1. Comments consistent with the code and with each other

**Substantive — The values comment leaves the Restic scope unclear.** “The number of seconds to allow for graceful termination of the pod” appears among the Velero Deployment settings, while the Restic DaemonSet reads the same key. An operator tuning the server can also change how long Restic pods get to terminate. Name both workloads in the comment and say that the setting applies to Restic when `deployRestic` is enabled. See `english-developer-style` §4, “Keep a truth condition in the sentence it limits.” [values.yaml](charts/velero/values.yaml:89) · [restic-daemonset.yaml](charts/velero/templates/restic-daemonset.yaml:56)

## 2. Claimed cases covered

| Claimed case | Named test | Evidence |
| --- | --- | --- |
| The task statement and `e5632c1` expose a Helm override for Velero | none | `90` rendered in the Deployment’s PodSpec with Restic enabled and disabled. |
| `98041d0` applies the override to the Restic DaemonSet | none | `90` rendered in the DaemonSet’s PodSpec when enabled. |
| The task statement says the longer grace period lets Velero finish a backup that needs more than 30 seconds | none | The diff changes the PodSpec. The backup’s outcome after Velero receives the termination signal was unverified. |

**Substantive — The override and backup completion have no regression coverage.** Add named render assertions for both workloads and record a cluster run in which an in-flight backup needs more than 30 seconds after ordinary pod deletion and reaches `Completed` with the longer grace period. A smoke install can stay green if the templates ignore the override, and a render can pass even if Velero cancels the backup on shutdown. See `test-authoring` §3. [CI values](charts/velero/ci/test-values.yaml:62) · [CI workflow](.github/workflows/lint-test.yaml:59)

**Substantive — The commit messages omit the one-hour default change.** `e5632c1` says “adding termination grace period seconds Helm value,” but its values hunk sets `3600` even when users supply no override. `98041d0` extends that behavior to Restic. Pods that use the full grace period can take substantially longer to terminate after an upgrade. Preserve the 30-second default, or record the deliberate change and its affected workloads in the commit outcomes and the PR’s user-visible changes, with verification. See `change-description-authoring` §2, “The slots.” [values.yaml](charts/velero/values.yaml:90)

The quoted PR title and description agree with the tree’s configurability. The supplied SHA establishes the review base, and the PR target merge base was unavailable, so the review could not check the PR text for unclaimed hunks. The chart version increment satisfies the repository’s PR checklist. The diff adds no documented command. [PR checklist](.github/PULL_REQUEST_TEMPLATE.md:6)

## 3. Boundaries, partitions, and the negative control

- **Substantive — The input boundaries and controls lack assertions.** Local Helm rendering passed `0`, `1`, `30`, and `90` through, emitted a blank field for null and empty input, and emitted invalid PodSpec values for inputs such as `-1` and `1.5`. The YAML value `9223372036854775807` also lost precision in Helm 4.3.0, rendering as `9.223372036854776e+18`. Define the supported range and the behavior for omitted, null, and empty input. Cover the lower and upper boundaries and their neighboring rejected values, with each invalid input type exercised separately. Use Restic disabled and an effective 30-second grace period as controls that also hold on the base. Otherwise, an override can render successfully and still be rejected by Kubernetes or silently use its default. See `test-authoring` §4. [Deployment](charts/velero/templates/deployment.yaml:61) · [Restic DaemonSet](charts/velero/templates/restic-daemonset.yaml:56)
- **Substantive — The documented upgrade path can bypass the new default.** The Helm 3 example uses `--reuse-values`. An existing 2.31.8 release has no grace-period key in its chart defaults, so this path can leave the rendered field null and retain Kubernetes’ 30-second default. Although chart-testing enables upgrade checks, it has no assertion for this path. Test an upgrade from a real 2.31.8 release with saved values and document the explicit override if required. See `test-authoring` §§3–4. [README](charts/velero/README.md:75) · [chart-testing config](ct.yaml:6)
- **Substantive — A waited Restic rollout can time out during the new grace period.** Helm’s default `--timeout` is five minutes. On an upgrade with `--wait`, a Restic pod that needs more than five minutes to terminate can delay its DaemonSet replacement past Helm’s deadline. The chart’s `resticTimeout` is a separate Velero operation timeout. Verify a waited rollout with the pod grace just above the Helm timeout and document how to size the timeout for that rollout. See `test-authoring` §4, “A limit set elsewhere on the same work.” [Restic DaemonSet](charts/velero/templates/restic-daemonset.yaml:24) · [Velero timeout setting](charts/velero/values.yaml:289)

## 3a. Level, placement, and the environment

**Substantive — CI checks installation but skips the smallest check of the new behavior.** Add the render assertions from item 2 to the chart’s lint job, reusing its existing values fixture. The render can catch an override wired to the wrong workload without waiting for a cluster. Local Helm 4.3.0 lint passed with defaults and the CI fixture. Offline `ct lint` also passed with repository, dependency, maintainer, and version-increment checks bypassed. The chart version increment was checked against Git separately. See `test-authoring` §§3 and 9. [CI lint job](.github/workflows/lint-test.yaml:48)

## 4. Names by content, not by position

none. The new value, manifest field, and comment identify the behavior by name.

## 5. The failure report

none. The diff adds no assertions or failure messages to inspect.

## 6. What the writer says it verified

none. The two commit messages and quoted PR description contain no red run on the base commit or mutation verdict.

## 7. Siblings of the change

none. Both long-running workload templates consume the setting. The other pod templates belong to CRD maintenance Jobs, and the README delegates the list of chart defaults to `values.yaml`.

## 8. Cases added at one site

none. Each changed file was touched once in the supplied range, so no site reached the three-change screen.

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Values comment leaves Restic scope unclear | Substantive | `values.yaml:89` | 1 |
| Override and backup completion lack regression coverage | Substantive | Both workload templates and the CI fixture | 2 |
| Commit messages omit the one-hour default change | Substantive | `e5632c1`, `98041d0` | 2 |
| Boundaries and controls lack assertions | Substantive | Both workload templates | 3 |
| Documented upgrade path can bypass the new default | Substantive | `README.md:75` | 3 |
| Waited Restic rollout can exceed Helm’s timeout | Substantive | `restic-daemonset.yaml:24` | 3 |
| CI lacks an offline render assertion | Substantive | `.github/workflows/lint-test.yaml:48` | 3a |

Both drift-script modes returned no entries because the parser has no Helm or YAML support, so those files were checked manually using the configuration analogues where applicable, with no chart-specific comment authoring skill installed and no cluster available to verify upgrade, rollout, or backup completion.
