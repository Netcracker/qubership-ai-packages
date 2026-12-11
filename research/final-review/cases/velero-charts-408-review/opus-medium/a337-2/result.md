# Final review: `bd5bf86..HEAD` ([velero] Add Termination Grace Period Helm Value)

The change has no code: it edits a chart's configuration (`Chart.yaml`, two templates, `values.yaml`). So each item below uses the §2a analogue for a configuration. I did not run the drift script, because these files declare no members it can parse.

Skills loaded: `final-review`, `english-developer-style` (§4, §4a) and `test-authoring` (§3). `docs-page-authoring` and `apm-authoring` don't apply, since this is not a page, skill or instruction file.

Inputs: the task statement is the PR description, and I read the title and description as the PR's text. The repository has no `main` ref (`git merge-base main HEAD` fails), so I couldn't compute the PR's merge base. As §2 *The pull request* requires, I read the PR text only for claims the tree contradicts, and not the other way. There is no previous report.

## Item 1: comments consistent with the code and with each other
Analogue used: the statements the change adds.

**Finding (substantive).** `charts/velero/values.yaml:89`, "The number of seconds to allow for graceful termination of the pod. Optional."
- This top-level key is read in two places: by the Velero Deployment (`templates/deployment.yaml:61`) and by every restic DaemonSet pod (`templates/restic-daemonset.yaml:56`).
- The comment says "the pod", and it sits among keys whose comments say "for the Velero deployment", while restic settings live under `restic:`. A reader will take it to govern only the Velero pod.
- If declined, a user who raises it for long backups also gives every restic pod on every node the same grace period, without knowing it.
- Request: name both consumers in the comment, for example "…for the Velero deployment and the restic daemonset pods", or split the key (see the Item 3 taste finding).

No coined terms. "Optional." matches the file's existing convention.

## Item 2: claimed cases covered

| Claimed case | Source | Test or run |
| --- | --- | --- |
| A user can set the grace period on the Velero pod | Task statement, commit `e5632c1` | none in the repo. `ci/test-values.yaml` doesn't set the key. My run of `helm template … --set terminationGracePeriodSeconds=60` renders `60` on both workloads |
| The same value reaches the restic DaemonSet | commit `98041d0` | none, same as above |
| The reason for the change: Velero finishes a backup that takes longer than 30 s before it terminates | Task statement | none (see Item 3, limits) |

**Finding (substantive): the claimed case has no test.**
- No CI values file sets `terminationGracePeriodSeconds`, so `ct install` only ever renders the default.
- If declined, a later template edit that drops or misspells the line passes CI.
- Request: set a value that differs from the default (for example `120`) in `charts/velero/ci/test-values.yaml`. That file already enables `deployRestic: true`, so the same run covers both workloads. This follows `test-authoring` §3, row *A change that lets an existing setting reach another consumer*: medium level, the chart under `helm template`.

**Finding (substantive): an unclaimed behavior change, the default of 3600.**
- `values.yaml:90` sets `terminationGracePeriodSeconds: 3600`. Every new install now gets 3600 s on the Velero pod and on every restic pod, where the base got the Kubernetes default of 30.
- Neither commit message claims a new default. The task statement only claims the ability to specify a value.
- If declined, every user who upgrades without setting the key gets a 120× longer pod termination for Velero and on every node, without being told. That affects node drains and rollouts (Item 3).
- Request: make the default leave the field out or keep 30, for example `terminationGracePeriodSeconds: null` with `{{- with .Values.terminationGracePeriodSeconds }}` in both templates, matching the `priorityClassName` guard just above. Otherwise, add a sentence that claims the 3600 default, with a run that shows its effect.

The `Chart.yaml` version bump (2.31.8 → 2.31.9) is output that chart-testing's version-increment check requires, so it counts as claimed with the change. No commands are added or edited.

The PR text, read only against the tree: "Adds in the ability to specify the termination grace period" holds. "previously immutable, 30 seconds" holds for the base, which has no such field. Neither is contradicted.

## Item 3: boundaries, partitions, and the negative control
Analogue used: the configuration questions of item 3, as written.

Partitions I checked by running `helm template` with `-f ci/test-values.yaml`:
- default: `3600` on both workloads
- `60`: renders `60`
- string `"60"`: renders `60`
- `null` and the empty string: render an empty `terminationGracePeriodSeconds:`, which the API server treats as unset, giving 30

`helm lint` passes. There is no invalid partition to reject (for example a negative value), but the field's own API validation covers that, and I don't file it.

**Finding (substantive): no run starts from an existing release.**
- Every run starts from a fresh render. The repository README documents `helm upgrade … --reuse-values` (`charts/velero/README.md:75`).
- With `--reuse-values`, Helm coalesces against the previous chart's defaults, which lack this key. If I read Helm correctly, the field then renders empty and the grace period stays 30, while a fresh install gets 3600. This is from reading, not a run.
- If declined, the documented upgrade path and a fresh install silently disagree.
- Request: an upgrade run from 2.31.8, with and without `--reuse-values`, stating the grace period that results on each workload.

**Finding (substantive): other limits on the same work aren't accounted for.** The work is an in-progress backup that should survive pod termination.
- **The Velero server's handling of SIGTERM.** This lives in the Velero binary, not in this repository. The grace period only helps if `velero server` keeps the backup running after SIGTERM. If it cancels its context and exits, the process ends at once and 3600 has no effect. The same applies to the restic server for pod volume backups.
- **The environment.** Two examples: cluster-autoscaler caps the grace period for scale-down evictions (`--max-graceful-termination-sec`, default 600), and kubelet node shutdown is bounded by `shutdownGracePeriod`.
- **This change's own rollout.** The restic DaemonSet replaces pods node by node. Helm's `--wait` treats a DaemonSet as ready only once every node is updated. If restic pods hold on for the full grace period, an upgrade can exceed Helm's default 5 min timeout. The Deployment's default RollingUpdate would also run a second Velero server next to a terminating one for up to an hour.
- If declined, users may raise the value and still lose the backup, or have their upgrades time out.
- Request: cite the line in Velero 1.9.2 (`pkg/cmd/server`) showing that the server waits for in-flight backups on SIGTERM, or provide a run that sends SIGTERM during a backup and shows it completing. Also state the enclosing limits in the values comment.

**Finding (taste): a separate restic key.** The restic block already has per-component keys (`restic.priorityClassName`, `restic.lifecycle`, `restic.tolerations`). A `restic.terminationGracePeriodSeconds` would let users lengthen Velero's grace period without lengthening every node's restic pod. Both designs are correct.

## Item 3a: level, placement, and the environment
None. The smallest level that can observe a template change is `helm template` or chart-testing on the files in `charts/velero/ci/`, and the repository has no unit-test framework for charts. The missing CI value is filed under Item 2. `helm lint` passes.

## Item 4: names by content, not by position
None. The key name and the comments don't refer to anything by position.

## Item 5: the failure report
None. The change adds no assertions, and the only check is CI's render and install.

## Item 6: what the writer says it verified
Neither the commits nor the PR description state a run: no render, no install, and no backup that survives SIGTERM. No evidence is given that a check would fail without the change.

## Item 7: siblings of the change
Values key added to the set of chart values:
- The README defers to `values.yaml` ("listed in values.yaml") and has no table.
- There is no `values.schema.json`.
- Other pod templates: `upgrade-crds.yaml` and `cleanup-crds.yaml` are short-lived Jobs that the backup reason doesn't reach.

No sentence counts the keys. None filed.

## Item 8: cases added at one site
None. A configuration has no members (§2a).

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The comment says "the pod", but the key also governs every restic pod | Substantive | `charts/velero/values.yaml:89` | 1 |
| No CI values file sets the new key, so the claimed case is untested | Substantive | `charts/velero/ci/test-values.yaml` | 2 |
| The 3600 default changes behavior for every install and no commit claims it | Substantive | `charts/velero/values.yaml:90` | 2 |
| No run starts from an existing release, including the documented `--reuse-values` upgrade | Substantive | `charts/velero/README.md:75`, `values.yaml:90` | 3 |
| The grace period's effect depends on how Velero and restic handle SIGTERM, autoscaler and kubelet caps, and Helm's `--wait` timeout, none of which are addressed | Substantive | `templates/deployment.yaml:61`, `templates/restic-daemonset.yaml:56` | 3 |
| Give restic a key of its own (`restic.terminationGracePeriodSeconds`) | Taste | `templates/restic-daemonset.yaml:56` | 3 |

Not done: the PR's merge base couldn't be computed because the repository has no `main` ref, the drift script wasn't run because the change has no code it can parse, and the Velero server's SIGTERM handling couldn't be checked because its source isn't in this repository.
