I'm reviewing the velero chart change against the final-review form. The two templates render correctly, and I'm about to write the report.

# Final review: `bd5bf86..HEAD`, velero chart `terminationGracePeriodSeconds`

**Inputs.**
- The task statement is the PR description you quoted.
- The commit messages carry only a subject and a sign-off.
- No pull request title or merge base was handed over, so the pull-request reading of item 2 is skipped.
- There is no previous report.
- The drift script printed nothing, because the diff changes only YAML and Helm templates, which have no members to parse. I applied the code-less analogues of §2a to the template and values changes, and I did not run the form's table of added instructions because the change has no skill or instruction file.

I rendered the chart with `helm template`:
- With `ci/test-values.yaml`, both the Deployment and the restic DaemonSet carry `terminationGracePeriodSeconds: 3600`.
- With `--set deployRestic=true --set terminationGracePeriodSeconds=null`, the DaemonSet renders an empty value (`terminationGracePeriodSeconds: `).
- With `--set deployRestic=true --set terminationGracePeriodSeconds=0`, it renders `0`.

I did not run `helm lint`.

## Item 1: Comments consistent with the code and with each other

**Finding 1 (substantive): the new values comment is wrong about the scope and the default.**
- Location: `charts/velero/values.yaml:89`.
- The sentence is "The number of seconds to allow for graceful termination of the pod. Optional."
- Every neighbouring comment names its target: "Pod priority class name to use for the Velero deployment".
- This value is also applied to the restic DaemonSet (`restic-daemonset.yaml:56`). `restic.priorityClassName` at `values.yaml:396` has its own key, but this value has none.
- "Optional" implies an unset value falls back to the Kubernetes default. That is false: the key defaults to 3600, and an empty value renders an empty field.
- Request: say that the value applies to both the Velero deployment pods and the restic daemonset pods, and give the default (3600 seconds). Drop "Optional", or say what unsetting does.

**Finding 2 (substantive): the README has no row for the new key.**
- Location: `charts/velero/README.md`.
- I searched the README for "grace" and "priorityClass" and found nothing for either.
- No README table lists values, so there is nothing to update.

The comment does not narrate the change. No terms are coined.

## Item 2: Claimed cases covered

Claimed cases:
- (a) The Helm value exists.
- (b) It reaches the Velero Deployment.
- (c) It reaches the restic DaemonSet, a claim of the second commit's subject only.
- (d) The rationale: a backup that takes longer than 30 seconds can finish before termination.
- No command is claimed.

Coverage: the repository has no chart tests. The only automated input is `charts/velero/ci/test-values.yaml`, which is a values file with no assertions. The change adds no test for (a) to (d), so each has no named test.

I checked (b) and (c) with `helm template` as above, but that run is not committed. For (d), the test that would fail if the design were replaced by the 30-second default would be a render assertion on the default value, and none exists.

**Finding 3 (substantive): the default changes behaviour that the PR does not claim.**
- Location: `charts/velero/values.yaml:90`.
- The default is 3600 rather than Kubernetes' 30. The description speaks only of "the ability to specify" the period.
- The new default changes every existing install on upgrade, with no sentence claiming it.
- With a 3600-second grace period, a pod that does not exit on SIGTERM now takes up to an hour to stop. That slows rolling updates, node drains, and DaemonSet restarts.
- Request: either claim the 3600 default in the description with the reason, or default to 30 and let users raise it.

**Finding 4 (substantive): one shared value drives two workloads.**
- Location: `charts/velero/templates/restic-daemonset.yaml:56`.
- The description's motivating case is the Velero server finishing a backup. Restic is a different pod with a different shutdown profile.
- Request: either claim the restic change in the description (the second commit's subject does) or add a `restic.terminationGracePeriodSeconds` of its own, as `restic.priorityClassName` has.

The version bump 2.31.8 to 2.31.9 in `Chart.yaml` belongs to the claimed change, since a chart change needs a new chart version.

## Item 3: Boundaries, partitions, and the negative control

**Finding 5 (substantive): the empty value renders invalid YAML for the pod spec.**
- Location: `charts/velero/templates/deployment.yaml:61` and `restic-daemonset.yaml:56`.
- Setting the key to null, which is how a user removes a default, renders `terminationGracePeriodSeconds: ` with no value. I ran this on the DaemonSet. The Deployment renders the same line from the same expression.
- Kubernetes reads that as a null, which is valid, but `0` renders `terminationGracePeriodSeconds: 0`, which means the pod is killed immediately. Neither boundary is tested.
- Request: guard the field with `{{- if kindIs "invalid" ... }}`, or `with`, so an unset value omits the field. Then test the unset, `0`, and default values.

**Pre-existing state.** Existing releases that never set this key gain `terminationGracePeriodSeconds: 3600` on upgrade, as in finding 3. Users whose values files override the chart wholesale pick up the default key from the chart, so they are not broken.

**Other limits on the same work.**
- The Velero server's own shutdown handling and the backup `--ttl` are not touched.
- The only enclosing limit I found is the kubelet grace period. The kubelet's `--pod-max-grace-period` or an eviction hard timeout can cap it, so raising the value alone may not extend the grace period on a given cluster. The change does not mention this.
- Request: add one sentence to the values comment.

## Item 3a: Level, placement, and the environment

The chart has no unit-test layer, so there is no in-process test that is owed or missing. The one chart-level check is `ci/test-values.yaml`, run by chart-testing. I did not read its configuration, and it exercises only the default render.

Finding 5 asks for the missing render cases.

## Item 4: Names by content, not by position

None. The diff adds no test names, headings, or ordinal references.

## Item 5: The failure report

None. The change adds no assertions.

## Item 6: What the writer says it verified

Neither the commits nor the description state a red run, a render, or a lint result. The commits carry only a subject and a sign-off. I did not run any suite on your behalf. My own `helm template` runs above are not the writer's evidence.

## Item 7: Siblings of the change

- **Other pods.** The upgrade-CRDs and cleanup-CRDs Jobs have their own pod templates (`upgrade-crds.yaml`, `cleanup-crds.yaml`). They do not get the value. I judge that fine, because they are short-lived Jobs and the description's use case is the server.
- **Other readers of the new key.** `git grep -i terminationGrace` finds only the two templates and the values file. The CRD YAML hits are unrelated probe fields.
- **Sibling members of the set.** `priorityClassName` is the closest set member. It appears in `values.yaml` for both workloads and in the templates, with no README or schema listing. No file names both `priorityClassName` and the new key outside those.
- **Counts.** No prose counts the pod settings, so there is nothing stale.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Values comment names neither the restic scope nor the 3600 default, and "Optional" misleads | Substantive | `charts/velero/values.yaml:89` | 1 |
| Default of 3600 changes upgrades of existing installs, and the description does not claim it | Substantive | `charts/velero/values.yaml:90` | 2 |
| One shared value also drives the restic DaemonSet; a `restic.` key may be wanted | Substantive | `charts/velero/templates/restic-daemonset.yaml:56` | 2 |
| Null renders an empty field, `0` kills instantly, and neither is guarded or tested | Substantive | `charts/velero/templates/deployment.yaml:61`, `restic-daemonset.yaml:56` | 3 |
| Comment says nothing of the kubelet cap on the grace period | Substantive | `charts/velero/values.yaml:89` | 3 |
| No test, render assertion, or stated verification of the change | Substantive | `charts/velero/ci/test-values.yaml` | 2, 6 |

Finding 2 of item 1 (the README) is not an index row, because the README has nothing to update.

Check not done: the drift script found no members, so item 1's per-member drift check did not apply. I also did not read the chart-testing configuration that runs `ci/test-values.yaml`.
