# Final review: `bd5bf865..HEAD` ([velero] Add Termination Grace Period Helm Value)

**What was reviewed.** The change touches only Helm chart configuration, so I filled the form using the analogues for a change with no code (final-review §2a) and loaded `english-developer-style` and `test-authoring`. I ran `comment-drift.py bd5bf865 HEAD` and it printed nothing, because it does not parse YAML or templates. I read the comments in the four changed files myself. There was no earlier report to compare against.

I also ran these checks locally:
- `helm lint charts/velero -f ci/test-values.yaml` passes.
- `helm template` gives these results:

| Value set | What both pods get |
| --- | --- |
| Nothing (default) | `terminationGracePeriodSeconds: 3600` in the Deployment and the restic DaemonSet |
| `0` | `0` |
| `7200` | `7200` |
| `"60"` | `60` |
| `null` or `""` | an empty key, which Kubernetes treats as the default 30 s |
| `restic.terminationGracePeriodSeconds: 60` | ignored; restic still gets `3600` |

## Item 1: comments consistent with the code and with each other

**Finding 1a (substantive), `charts/velero/values.yaml:89`.** The new comment says "the number of seconds to allow for graceful termination of **the pod**". Every neighboring comment in that section names its target: "for the Velero deployment" (lines 83, 86, 92, …). A reader will take "the pod" to mean the Velero server pod. In fact `restic-daemonset.yaml:56` reads the same key, so the value also applies to every restic pod.

"Optional." is also incomplete. The key is always rendered, and the default is 3600, not the Kubernetes default. Only a `null` or `""` value falls back to 30 s, and the comment doesn't say so.

Requested wording: "Seconds Kubernetes waits after sending SIGTERM to the Velero server pod (and the restic pods, while they read this key) before killing it. Set to null to use the Kubernetes default of 30 seconds."

No coined terms. No comment narrates the change.

## Item 2: claimed cases covered

Claims made by the PR description and the two commit messages:

| Claimed case | What covers it |
| --- | --- |
| A user can set the grace period through a Helm value | Nothing. `ci/test-values.yaml` doesn't set the key, so `ct lint` / `ct install` only render and install the default. |
| Velero finishes a backup that runs past 30 s instead of being killed | Nothing. No run shows a velero 1.9.2 server, after SIGTERM, keeping its backup going until it completes rather than exiting. The outcome depends on the velero binary, which isn't in this repository (see item 3). |
| The restic DaemonSet gets the value (second commit) | Rendering only. No test. |

**Finding 2a (substantive), `charts/velero/ci/test-values.yaml`.** The setting the PR adds is never exercised with a non-default value. Requested: set the key in `ci/test-values.yaml`, for example `terminationGracePeriodSeconds: 120`, so that `ct install` renders it and the API server accepts it on every Kubernetes version in the CI matrix (1.16–1.25).

**Finding 2b (substantive), `charts/velero/values.yaml:90`.** The default changes from the implicit 30 s to 3600 s for every existing release on upgrade. The description only claims "the ability to specify" a value, and no sentence claims the new default. Requested: either leave the default unset (`null`) so behavior is unchanged, or add a sentence to the description that claims the 3600 default and explains why.

**Not a finding:** the `Chart.yaml` bump from 2.31.8 to 2.31.9 is the release bump `ct lint` requires for any chart change, so it comes with the change.

## Item 3: boundaries, partitions, and the negative control

**Boundaries:** see the render results at the top. `null` and `""` fall back to 30 s, which is an undocumented but working control (covered by finding 1a). `0` means an immediate SIGKILL and is passed through unchanged. Nothing in CI covers any value other than the default.

**Pre-existing state:** an upgrade rolls both workloads because the pod template changes. The old pods terminate under their own old 30 s grace period, so the first upgrade is unaffected.

The Deployment has `replicas: 1` and no `strategy` set, so it uses the RollingUpdate default: maxSurge 1, maxUnavailable 0. The new Velero pod therefore starts **before** the old one is told to stop. For the whole extended grace period, up to 3600 s on later rollouts, two Velero servers run at once. The new server may act on the backup the old one is finishing; for example, it may mark InProgress backups as Failed on startup. I couldn't confirm that from this repository.

**Finding 3a (substantive), `charts/velero/templates/deployment.yaml:61`.** No run starts from a backup that is in progress during a `helm upgrade`. Requested: a run that rolls the Deployment while a backup is in progress, showing the final phase of that backup. Alternatively, a `strategy: Recreate` option, or a sentence that accepts the overlap.

**Other limits on the same work.** Each of these can stop the raised value from taking effect:

- **The velero server's own SIGTERM handling.** This is in the velero binary, not this repository. If the server cancels its context and exits promptly, any grace value has no effect.
- **The restic pods, during a node drain.** They get SIGTERM at the same time. A backup waiting on restic PodVolumeBackups loses its restic server, whatever the Velero pod's grace is.
- **`configuration.resticTimeout`** (`values.yaml:290`, default 1h). It applies to each restic volume backup inside the backup. The 3600 s default equals that one timeout, so a backup already waiting on restic can still be killed before restic times out.
- **The environment.** Cluster-autoscaler `--max-graceful-termination-sec` (default 600) caps the grace on scale-down. `kubectl drain --grace-period` and the kubelet `shutdownGracePeriod` override or cap it too. Above about 600 s, the 3600 default does nothing during autoscaler scale-downs.

**Finding 3b (substantive), `charts/velero/values.yaml:89-90`.** Requested:
- a run (velero 1.9.2 image, a backup in progress, then `kubectl delete pod`) showing the backup completes within the grace period, with its duration;
- a line in the values comment naming the cluster-autoscaler and `kubectl drain` limits that override this value.

## Item 3a: level, placement, and the environment

The smallest level that can observe this change is `helm template` / `ct lint`, and CI runs those through `lint-test.yaml`. That covers the default only (finding 2a). The kind install in CI checks that the pod spec is accepted; it can't show the backup-completion claim. The key sits next to the other pod-level Velero keys, which is the right place. Nothing else to report.

## Item 4: names by content, not by position

None. I checked the new key name, its comment, and both commit messages for ordinals or positional references.

## Item 5: the failure report

None. The change adds no assertions or test cases. The only gate is `ct lint`, whose output names the failing template.

## Item 6: what the writer says it verified

Neither the PR description nor the commits mention any run: no render with a custom value, no install, and no check that a backup survives a pod deletion. Without that, nothing shows the change achieves its stated purpose.

## Item 7: siblings of the change

Every other setting the restic DaemonSet reads lives under `restic.*`: `restic.priorityClassName` (`values.yaml:396`), `restic.tolerations`, `restic.lifecycle`, `restic.nodeSelector`, and so on.

**Finding 7a (substantive), `charts/velero/templates/restic-daemonset.yaml:56`.** The DaemonSet reads the top-level `.Values.terminationGracePeriodSeconds`. A user can't give restic its own value: setting `restic.terminationGracePeriodSeconds: 60` is silently ignored, as the render at the top shows. Changing the Velero server's value also changes every restic pod, and a slow restic pod exit can hold up node drains and DaemonSet rollouts. Requested: a `restic.terminationGracePeriodSeconds` key, documented in the `restic:` block, read by `restic-daemonset.yaml:56`.

The chart has no README values table or `values.schema.json` that lists keys, so no list needs the new key added. A related but separate defect already exists at `restic-daemonset.yaml:165`, where the top-level `.Values.lifecycle` gates `restic.lifecycle`. This change didn't introduce it, so it isn't filed.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Comment says "the pod" but the key also sets every restic pod; "Optional." hides the 3600 default and the null fallback | Substantive | `charts/velero/values.yaml:89` | 1 |
| No CI values file sets a custom grace period | Substantive | `charts/velero/ci/test-values.yaml` | 2 |
| Default changes from 30 s to 3600 s for every release on upgrade; the description doesn't claim it | Substantive | `charts/velero/values.yaml:90` | 2 |
| RollingUpdate with surge runs two Velero servers for the whole grace period; no run covers an upgrade during a backup | Substantive | `charts/velero/templates/deployment.yaml:61` | 3 |
| No evidence the velero server finishes a backup after SIGTERM; restic exit, autoscaler, and drain limits can make the value ineffective | Substantive | `charts/velero/values.yaml:89-90` | 3 |
| Restic DaemonSet reads the top-level key instead of a `restic.*` key, so restic can't have its own value | Substantive | `charts/velero/templates/restic-daemonset.yaml:56` | 7 |

I couldn't check how velero 1.9.2 itself handles SIGTERM, because that code isn't in this repository and there was no cluster to run it on.
