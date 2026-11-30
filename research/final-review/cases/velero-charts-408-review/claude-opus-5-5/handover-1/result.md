# Final review: `bd5bf865..HEAD` (velero chart, terminationGracePeriodSeconds)

**Inputs.** I read the whole diff, both commit messages, and the PR title and description. Neither commit adds any tests or test class comments. I was not given a merge base for the pull request, so I read the PR text only for claims the tree contradicts, and not the other way round. The drift script ran with exit code 0 and printed nothing, because it does not parse Helm templates or YAML. The comment in `values.yaml` was therefore checked by hand.

## Item 1: comments consistent with the code and with each other

- **`charts/velero/values.yaml:89`**: the comment says the value is for "the pod" and sits among keys that each say "for the Velero deployment". The key is also used in `templates/restic-daemonset.yaml:56`, and the restic pods have their own section (`restic.priorityClassName`, `restic.tolerations`, `restic.lifecycle`, values.yaml:395–446). A reader would expect it to change only the Velero server pod. In fact it sets the grace period of every restic pod as well, which affects how long node drains take.
  - **Request:** either give restic its own `restic.terminationGracePeriodSeconds` (see item 7), or reword the comment: "Number of seconds Kubernetes waits for the Velero deployment pod and the restic daemonset pods to stop gracefully before killing them. Optional."
- **Same line, "Optional."**: The key ships with the value 3600, which replaces the Kubernetes default of 30. Setting it to `null` renders `terminationGracePeriodSeconds:` with no value, so the API falls back to 30. I checked this with `helm template --set terminationGracePeriodSeconds=null`. A reader of "Optional" would think that leaving the key alone keeps the 30-second default.
  - **Request:** state the shipped default and how to get the Kubernetes one back, for example "Defaults to 3600; set to null to use the Kubernetes default of 30."

The change coins no terms.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| A user can set the grace period of the Velero pod (PR, first commit) | none. `ci/test-values.yaml` does not set the key, so CI only renders the default. I checked by hand with `helm template --set terminationGracePeriodSeconds=30`, which renders 30 in both pods. |
| The same value applies to the restic daemonset (second commit) | none. `ci/test-values.yaml` does not enable `deployRestic`. |
| "allow Velero to finish a backup before terminating" (PR) | none. See item 3: nothing shows the server keeps running after SIGTERM. |

- **Substantive: the key has no CI coverage.** The request is to set a non-default value (and `deployRestic: true`) in `ci/test-values.yaml`, so that chart-testing renders and installs both template paths.
- **Substantive: an unclaimed behavior change.** `values.yaml:90` changes the default from 30 to 3600 for every install and upgrade that does not set the key. No commit message claims this. The PR text frames the change as adding a setting ("the ability to specify"), not as changing the default.
  - **Request:** either keep the default at 30 (or `null`) so that only opting in changes behavior, or add a sentence that claims the new 3600-second default and says why it is safe for restic pods and node drains.

The `Chart.yaml` version bump is the repository's convention for a chart change, so it is claimed along with the change.

No command lines were added.

## Item 3: boundaries, partitions, and the negative control

**Boundaries.** No test varies the value. By hand:
- The default renders 3600 and `30` renders 30.
- `null` renders an empty value, which falls back to the API default.
- `--set-string terminationGracePeriodSeconds=abc` renders `abc` with no chart-side error. `helm lint` passes.

The invalid case is left to the API server, which is the usual practice for these charts. That is taste, not a request.

**Pre-existing state (substantive).** README.md:75 and :87 tell users to upgrade with `helm upgrade … --reuse-values`. With that flag, Helm reuses the previous release's values rather than the new chart's defaults. So an upgrade from 2.31.8 probably renders the key as empty, and the pod stays at 30. A fresh install gets 3600. I inferred this from how Helm treats `--reuse-values`; I did not run it, because there is no cluster.
- **Request:** a run of the documented `helm upgrade --reuse-values` from 2.31.8 to 2.31.9 (or `helm template` against the stored values), plus a README upgrade note telling users to set the key explicitly.

**Other limits on the same work (substantive).** The setting only helps if nothing else stops the pod first:
- **The Velero server's own SIGTERM handling** (in the velero/velero v1.9.2 image, not in this repository). If the server cancels its context and exits on SIGTERM, any grace period above its exit time has no effect. Kubernetes only waits for the process; it does not keep a backup running. A controller-runtime manager's graceful-shutdown timeout (30s by default) may also apply.
  - **Request:** the line in Velero v1.9.2's server shutdown path that waits for a backup in progress, or a run that sends SIGTERM during a long backup and shows it completing.
- **Environment limits that fire before 3600 when the value is raised:**
  - cluster-autoscaler's `--max-graceful-termination-sec` (600 by default) cuts the grace period during scale-down;
  - kubelet's `shutdownGracePeriod`, for node shutdown;
  - `kubectl drain --timeout`, when it is set.
  - **Request:** a values comment that names these limits, or a default derived from them.

## Item 3a: level, placement, and the environment

The smallest level that can observe this change is a chart render. The repository has no template unit tests, only `ct lint`/`ct install` over `ci/test-values.yaml`. The request is item 2's addition to that file, which is where this repository's tests live.

Nothing here needs to be skipped.

## Item 4: names by content, not by position

None. I checked the key name, the comment and both commit messages; none refers to anything by position.

## Item 5: the failure report

None. The change adds no assertions.

## Item 6: what the writer says it verified

Neither the commits nor the PR text give any evidence: no `helm template` output, no run that shows a backup surviving SIGTERM.

## Item 7: siblings of the change

**Sibling settings.** Every per-pod setting in this chart comes in pairs, one per workload: `priorityClassName`/`restic.priorityClassName`, `tolerations`/`restic.tolerations`, and `lifecycle`/`restic.lifecycle`. The new key is top-level only, yet `restic-daemonset.yaml:56` reads it.
- **Substantive.** The restic pods get the Velero server's value, so users cannot give the server a long grace period and keep restic pods quick to drain.
- **Request:** a `restic.terminationGracePeriodSeconds` key read by `restic-daemonset.yaml`.

**Other files.** README.md has no values table, and there is no `values.schema.json`, so no other file lists the keys. The other pod templates (the CRD upgrade and cleanup Jobs) are short-lived Jobs, so this change does not apply to them.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Comment says "the pod" and sits among Velero-deployment keys, but the value also sets the restic daemonset | Substantive | `charts/velero/values.yaml:89` | 1 |
| "Optional." hides that the key replaces the default of 30 with 3600 | Substantive | `charts/velero/values.yaml:89` | 1 |
| No CI values set the key or enable restic, so the claimed setting is untested | Substantive | `charts/velero/ci/test-values.yaml` | 2 |
| Default changed from 30 to 3600 for every install; no commit or PR sentence claims it | Substantive | `charts/velero/values.yaml:90` | 2 |
| The documented `--reuse-values` upgrade probably leaves the old 30s while a fresh install gets 3600; not run | Substantive | `charts/velero/README.md:75` | 3 |
| Nothing shows the Velero server waits for a backup on SIGTERM; autoscaler and kubelet limits fire before 3600 | Substantive | `charts/velero/templates/deployment.yaml:61` | 3 |
| Restic reads the top-level key instead of its own `restic.*` key, unlike every sibling setting | Substantive | `charts/velero/templates/restic-daemonset.yaml:56` | 7 |

I could not run the drift script, since it does not parse Helm templates or YAML. I could not check the server's SIGTERM behavior or the `--reuse-values` upgrade without the Velero source and a cluster.
