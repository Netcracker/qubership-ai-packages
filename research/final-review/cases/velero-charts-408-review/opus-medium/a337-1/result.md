# Final review: `bd5bf86..HEAD`, termination grace period value for the velero chart

I made no edits and no commits. The change is a chart configuration with no code members, so I filled every item through the §2a analogue for a configuration. The skills loaded were `final-review`, `test-authoring` (§3, §4, §10) and `english-developer-style` (§4, §4a), plus the *slots* section of `change-description-authoring`. No doc-comment skill applies.

**Drift script.** I ran `comment-drift.py bd5bf865 HEAD` and `--history bd5bf865 HEAD`. Both printed nothing, because the script does not parse Helm templates or YAML. I checked the `values.yaml` comment by hand.

**Merge base.** It was not handed over. This checkout has no `main`: `git merge-base main HEAD` fails with "Not a valid object name main". So I read the pull request text only for claims that the tree contradicts, and did not read it the other way (claims against hunks). I read the commit messages both ways.

**My runs** (Helm v4.3.0):
- `helm lint .` and `helm lint . -f ci/test-values.yaml` both pass.
- `helm template r . -f ci/test-values.yaml` renders `terminationGracePeriodSeconds: 3600` in both `deployment.yaml` and `restic-daemonset.yaml`.
- `--set terminationGracePeriodSeconds=null` or `=` renders an empty (null) field.
- `--set terminationGracePeriodSeconds=30s` renders `30s`.
- `--set restic.terminationGracePeriodSeconds=60` changes nothing.

## Item 1: comments consistent with the code and with each other

Analogue used: every statement the change adds, checked against the templates.

- **`charts/velero/values.yaml:89`**, "The number of seconds to allow for graceful termination of the pod. Optional." (substantive)
  - The key is read by two templates: `templates/deployment.yaml:61` and `templates/restic-daemonset.yaml:56`.
  - "The pod" reads as one pod. Every neighboring comment names the workload it affects: line 86 says "for the Velero deployment", and the `restic:` block says "for the Restic daemonset".
  - What goes wrong: an operator who raises the value for long backups would not know that every restic pod on every node also gets that grace period. Node drains and restic upgrades then wait up to that long per pod.
  - Request: "Grace period, in seconds, for the Velero deployment's pods and the Restic daemonset's pods." If the fix under item 3 gives restic its own key, name only the Velero deployment here.

No sentence narrates the change. No coined terms: "termination grace period" is the Kubernetes field's own name.

## Item 2: claimed cases covered

Cases claimed by the task statement and the commits:

| Claimed case | Covered by |
| --- | --- |
| The grace period can be specified through a Helm value (task statement, `e5632c1`) | `ct lint` and `ct install` in `.github/workflows/lint-test.yaml` with `ci/test-values.yaml`. These only exercise the default 3600, because `ci/test-values.yaml` does not set the key. My `--set-string terminationGracePeriodSeconds=60` render shows a custom value reaches both pod specs, but nothing in the repository runs that. |
| The value applies to the restic daemonset (`98041d0`) | Same CI run, with `deployRestic: true` in `ci/test-values.yaml`. |
| "allow Velero to finish a backup before terminating" (task statement) | No test or run. This depends on how `velero server` handles SIGTERM; see item 3. |

PR text read forward: "previously immutable, 30 seconds" holds at `bd5bf86`. The base pod specs have no `terminationGracePeriodSeconds`, so the Kubernetes default of 30 applied.

Hunks read against the commit messages:

- **Unclaimed default change, `charts/velero/values.yaml:90`** (substantive)
  - The default is `3600`, so every existing install that upgrades to 2.31.9 changes from 30 s to 3600 s, on both the Velero deployment and every restic pod.
  - Neither commit message claims a change of default. `e5632c1` says only "adding termination grace period seconds Helm value". The PR description also speaks only of "the ability to specify".
  - What goes wrong if declined: users who change nothing get a 120× longer grace period on all node-local restic pods. That is unannounced behavior on node drain and rollout.
  - Request, either of:
    - Default the key to `null` or leave it empty. That renders a null field, so Kubernetes keeps 30 and behavior is unchanged. I verified the render.
    - Keep 3600 and add a sentence to the commit message and the description that claims the new default for both workloads, with the reason for 3600.

`Chart.yaml` 2.31.8 → 2.31.9 is the version increment that `ct lint` requires for a chart change, so it is claimed with the change.

## Item 3: boundaries, partitions, and the negative control

1. **One key drives two consumers, though the chart has a per-workload convention** (`templates/restic-daemonset.yaml:56`, substantive)
   - The restic daemonset has its own block for pod-spec settings: `restic.priorityClassName` (`values.yaml:396`), `restic.tolerations`, and `restic.lifecycle`. The change has restic read the top-level `terminationGracePeriodSeconds`, which `values.yaml` documents among the Velero deployment's settings.
   - A value meant for the server, such as an hour so that a backup can finish, also lands on restic pods.
   - Following the chart's convention, a user who sets `restic.terminationGracePeriodSeconds=60` gets nothing. I rendered it, and the field stays 3600.
   - Request: a `restic.terminationGracePeriodSeconds` key read by `restic-daemonset.yaml`, with its own default. Or, if one shared value is intended, the comment from item 1 and a sentence in the description saying so.

2. **The limit set elsewhere decides whether the value has any effect** (substantive)
   - The grace period only helps if `velero server` keeps a backup running after SIGTERM and exits when the backup ends. If it cancels its context on SIGTERM and exits, the pod terminates at once whatever the value.
   - That behavior is in the Velero binary (v1.9.2 per `Chart.yaml`), which this repository does not contain. I could not confirm it either way.
   - Other limits on the same work, each with where it is set:
     - The `lifecycle` preStop hook (`values.yaml:84`) runs inside the same budget.
     - Environment limits cap the grace period below 3600: cluster-autoscaler scale-down (`--max-graceful-termination-sec`, default 600) and kubectl drain `--timeout`.
     - `resticTimeout` (default 1h, `values.yaml:290`) bounds a single pod volume backup inside the backup. It does not bound the backup as a whole, so it does not count.
   - Request: either of:
     - The line in Velero v1.9.2's server shutdown path that waits for an in-progress backup.
     - A run: start a long backup, delete the Velero pod, and show that the backup completes before the pod terminates.
   - Without one of these, the PR's stated use case is unverified.

3. **Pre-existing state on upgrade** (substantive)
   - The deployment has `replicas: 1` and no `strategy`, so the Kubernetes default RollingUpdate applies (maxSurge 1, maxUnavailable 0).
   - On `helm upgrade`, the new pod starts before the old one is told to terminate. If Velero honors the longer grace period, which is this change's aim, the old and new servers can run side by side for up to 3600 s.
   - Every test and run so far starts from a fresh install (`ct install`).
   - Request: a run of `helm upgrade` from 2.31.8 with a backup in progress, recording whether both servers act on Backup objects at the same time. Or a deployment `strategy: Recreate`, or a stated reason why the overlap is safe.

4. **Invalid partition** (taste)
   - A non-integer such as `30s` renders as-is and is rejected only by the API server at apply time.
   - A `values.schema.json` entry or a `{{ int ... }}` cast would fail at `helm template` instead. Declining leaves no claimed case untested.

The negative control (empty or null value) renders a null field, which Kubernetes defaults to 30. I verified the render. The repository has no test for it.

## Item 3a: level, placement, and the environment

Analogue used: layout against the siblings, and the repository's gate. The gate runs offline as `helm lint`, and it passes with the defaults and with `ci/test-values.yaml`.

- The chart has no template unit-test harness. The smallest level that can observe the change is a `helm template` render, which CI does not run with a non-default value.
- Placing the key beside `priorityClassName` in `values.yaml` matches its siblings for the deployment. The restic placement is filed under item 3, finding 1.

Nothing further.

## Item 4: names by content, not by position

`none`. The key name, the comment, and the commit subjects use no positions or ordinals.

## Item 5: the failure report

`none`. Analogue used: the change adds no assertions or checks. The only gate is `ct lint`/`ct install`, which the change does not modify.

## Item 6: what the writer says it verified

Neither the commits nor the description state any run: no `helm template` output, no install, and no backup that survived pod termination. The evidence that the value has its intended effect is missing; see item 3, finding 2.

## Item 7: siblings of the change

- **Set of pod-spec settings.** Every key under the `restic:` block that mirrors a top-level key has its own per-workload copy. `terminationGracePeriodSeconds` lacks one; this is filed as item 3, finding 1.
- **Other pod templates.** `upgrade-crds.yaml` and `cleanup-crds.yaml` are short-lived Jobs; long backups do not apply to them.
- **Lists of values.** The README lists none; it points to `values.yaml` (`README.md:27`). No `values.schema.json` exists.
- **Text stating the old behavior.** `git grep -i 'grace\|30 sec'` over the READMEs finds nothing.

## Item 8: cases added at one site

`none`. A configuration has no members, and `--history` lists none over `bd5bf86..HEAD`.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The comment says "the pod", but the value also sets every restic pod's grace period | Substantive | `charts/velero/values.yaml:89` | 1 |
| The default changes from 30 s to 3600 s for every existing install, and no commit message claims it | Substantive | `charts/velero/values.yaml:90`, commit `e5632c1` | 2 |
| Restic reads the top-level key instead of a `restic.*` key, so `restic.terminationGracePeriodSeconds` is silently ignored | Substantive | `charts/velero/templates/restic-daemonset.yaml:56` | 3 |
| No evidence that `velero server` keeps a backup running after SIGTERM, so the value may have no effect; environment limits cap it too | Substantive | task statement, "allow Velero to finish a backup before terminating" | 3 |
| A RollingUpdate with a long grace period can run two Velero servers at once on upgrade; no run starts from an existing install | Substantive | `charts/velero/templates/deployment.yaml:24`, `:61` | 3 |
| No validation of the value's type; `30s` fails only at apply time | Taste | `charts/velero/values.yaml:90` | 3 |

Checks I could not do:
- The drift script does not parse Helm templates or YAML, so I checked the comments by hand.
- The pull request's merge base is unknown (no `main` in this checkout), so I did not read the PR text against the hunks.
- The Velero server's SIGTERM handling is in a binary this repository does not contain, so I could not confirm it.
