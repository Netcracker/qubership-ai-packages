# Final review: `bd5bf86..HEAD` (termination grace period Helm value)

I read both commits whole, along with the PR description and the commit messages. I loaded no other skill, because the change is Helm YAML and has no doc comments to check against a doc-comment skill. The drift script printed nothing. It parses code members, and this change has none, so I treated the YAML comment and template lines as the analogue. I ran `helm template` on the chart with `configuration.provider=aws`. The default render gives `terminationGracePeriodSeconds: 3600` on the Deployment. Setting the value to `null` renders an empty `terminationGracePeriodSeconds:`, which Kubernetes treats as unset. I did not render the restic DaemonSet. `deployRestic` is false by default, so the DaemonSet is not in that output.

## Item 1: comments consistent with the code and with each other

**Finding (substantive), `values.yaml:89`.** The comment is "The number of seconds to allow for graceful termination of the pod. Optional."
- The value is applied to two workloads, the Velero Deployment (`templates/deployment.yaml:61`) and the restic DaemonSet (`templates/restic-daemonset.yaml:56`). "The pod" names neither.
- The neighbouring comments are scoped by workload ("for the Velero deployment", "for the Restic daemonset"). A reader would take this key to be Velero-only.
- "Optional" is misleading. The template always renders the key, and the chart default is 3600, not the Kubernetes default of 30.
- Request: say that it applies to both the Velero deployment and the restic daemonset, and that the default is 3600 s (the Kubernetes default is 30 s).

Other questions in this item:
- No comment narrates the change.
- Added terms: none coined.
- Inline comments: none added.
- Unexplained expressions: the `3600` constant has no stated reason (see item 3).

## Item 2: claimed cases covered

Claims from the PR description and the two commit messages:
1. A Helm value sets the termination grace period. Evidence: the rendered Deployment, which I checked by hand. There is no test.
2. Velero can finish a backup that takes longer than 30 s. This is the stated purpose. The only evidence is the 3600 default, and nothing exercises it.
3. The restic DaemonSet carries the value (commit `98041d0`). I did not render the DaemonSet. There is no test.

**Finding (substantive).** No test or CI value covers any of these cases.
- `ci/test-values.yaml` exists and is the chart's only CI input. Check whether it sets `deployRestic: true`, since the DaemonSet branch renders only then.
- Request: add a CI values case that sets a non-default `terminationGracePeriodSeconds` and `deployRestic: true`, and assert both rendered manifests carry it.

Claims read the other way:
- **Finding (substantive), `values.yaml:90`.** The PR says it adds "the ability to specify" the period. It does not claim to change the default for every existing install, from 30 s to 3600 s. Users who upgrade now get a one-hour grace period on the Velero pod and on every restic node pod, without opting in. In practice that makes node drains and rolling updates of the DaemonSet wait up to an hour on a stuck pod. Request: either default to unset, which leaves 30 s and preserves current behaviour, or put the new default in the PR description with the reason for 3600.
- The `Chart.yaml` bump from 2.31.8 to 2.31.9 is the chart's release convention for a values change. It is claimed with the change, so it is not a finding.

## Item 3: boundaries, partitions, and the negative control

- **Missing control and boundaries (substantive).** No test varies the value. The cases the suite owes are:
  - the default (3600);
  - an explicit override, such as 30;
  - `0`, which Kubernetes treats as immediate kill, as the boundary;
  - null or empty. Rendering `terminationGracePeriodSeconds:` with no value is accepted, but only by accident, not by design.
- **Pre-existing state.** The change adds a field to the pod templates of existing releases. On `helm upgrade`, both workloads roll with the new period, and nothing in the change addresses that. This is the same finding as the default change in item 2.
- **Shared value.** Restic has its own `restic.*` settings block, for example `restic.priorityClassName`. The new key is top-level only, so restic cannot get a different grace period from Velero. This is a finding of taste: a `restic.terminationGracePeriodSeconds` override would match the existing pattern.
- **Other limits on the same work.** There are two:
  - The chart sets no Velero-side backup timeout, so a backup running past 3600 s is still killed.
  - Helm `--timeout` and a drain or rollout deadline wrap the pod, and a larger grace period can hit them first.
  - Request: state in the values comment that the value must stay above the longest backup. Verify the second point by running `helm upgrade --wait` against a cluster, which I could not do here.

## Item 3a: level, placement, and the environment

None beyond item 2. The behaviour is observable offline through `helm template`, so the owed test is a render assertion. No cluster is needed.

## Item 4: names by content, not by position

None. I checked the added key name and comment for ordinals and positional references.

## Item 5: the failure report

None. The change adds no assertions.

## Item 6: what the writer says it verified

Neither commit message nor the PR description states a red run, a render check, or a mutation verdict. Both commit messages are one line plus a sign-off. I did not run anything to supply this evidence.

## Item 7: siblings of the change

- **Other pod specs.** The templates that carry a pod spec are `deployment.yaml` and `restic-daemonset.yaml`, and both are covered. `upgrade-crds.yaml` and `cleanup-crds.yaml` are Jobs. They are short-lived and not the target of the purpose, so there is no finding.
- **Sets that list their members.**
  - `git grep` for `priorityClassName` and `terminationGracePeriod` finds no README or schema entry for the sibling `priorityClassName` key, so the README has no table of values to update.
  - Nothing counts the keys in prose.
  - The only other `terminationGracePeriodSeconds` hits are in the generated CRDs, unrelated to this key.
- **Symptom paths.** The symptom is Velero being killed at 30 s. The restic DaemonSet is the only other path the same rule reaches, and `98041d0` covers it.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The `values.yaml` comment says "the pod" and "Optional", and omits restic and the 3600 default | Substantive | `values.yaml:89` | 1 |
| No test or CI values case covers the Velero or restic rendering of the new key | Substantive | `charts/velero/ci/test-values.yaml` | 2 |
| The default changes from 30 s to 3600 s for every install, and the PR claims only the ability to specify | Substantive | `values.yaml:90` | 2 |
| No default, override, `0`, or null cases; a backup past 3600 s is still killed | Substantive | `values.yaml:90` | 3 |
| Restic cannot take its own value, unlike `restic.priorityClassName` | Taste | `templates/restic-daemonset.yaml:56` | 3 |

I could not run a cluster, so the rollout and drain behaviour, and the `helm upgrade --wait` check in item 3, are reasoned from the templates and unverified.
