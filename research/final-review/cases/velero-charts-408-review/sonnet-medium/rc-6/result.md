# Final review: `bd5bf86..HEAD` (velero chart, termination grace period value)

**Inputs.** The change has two commits and 6 added lines. The commit messages are "adding termination grace period seconds Helm value" and "adding specification of termination grace period to restic daemonset". I used the task statement from the PR description. The change is configuration only: Helm templates, `values.yaml` and `Chart.yaml`. The drift script printed nothing. I used the §2a analogues and loaded no skills, because the change has no doc comments and its only prose is one YAML comment line.

I ran `helm lint` (clean) and `helm template` (details under Items 2 and 3).

## Item 1: Comments consistent with the code and with each other (analogue: statements one file makes about another)

**Finding (substantive), `values.yaml:89`.** The comment reads "The number of seconds to allow for graceful termination of the pod. Optional." Two things in it are wrong or misleading:
- The key now applies to two pods: the Velero deployment and, when `deployRestic` is true, the restic daemonset (`restic-daemonset.yaml:56`). "The pod" names neither.
- Every neighbouring pod setting is scoped, for example "for the Velero deployment" at line 86 and "for the Restic daemonset" at line 395. Line 89 is the exception.
- "Optional" is also not true as written. The template renders `{{ .Values.terminationGracePeriodSeconds }}` with no `default` or `if`. A user who sets `terminationGracePeriodSeconds: null` gets `terminationGracePeriodSeconds: ` with an empty value (checked with `helm template --set terminationGracePeriodSeconds=null --set deployRestic=true`). Kubernetes reads that as unset and applies its 30 s default. So the comment's "Optional" describes the behaviour, but it hides that the chart's 3600 default is the one that has changed.

Request: say "Velero deployment and Restic daemonset", and state the default and its unit. The comment can also tell a reader to set `null` to get the Kubernetes default.

**Finding (substantive), `values.yaml:89-90`.** The comment says nothing about the default of 3600. The PR describes the previous behaviour as "default, previously immutable, 30 seconds". The chart's default is therefore a 120× behaviour change for every existing user, and no comment or sentence in the change says so (see Item 2).

Terms the change introduces: none. "Graceful termination" is the Kubernetes field's own term.

Added instructions: not applicable (no skill or instruction file).

## Item 2: Claimed cases covered (analogue: sections or files that make each claim true)

Claims, from the PR description and commit messages:

| Claim | Covered by | Evidence |
|---|---|---|
| The Helm chart can set the termination grace period | `values.yaml:90`, `deployment.yaml:61` | `helm template` with `configuration.provider=aws` renders `terminationGracePeriodSeconds: 3600` at line 228 |
| It applies to the restic daemonset (second commit) | `restic-daemonset.yaml:56` | Renders at line 143 with `deployRestic=true`. `--set terminationGracePeriodSeconds=0` renders 0 |
| Velero can finish a backup before terminating | Nothing | No test or run. No cluster is available, and the chart has no test directory |

Commands the change tells anyone to run: none.

**Finding (substantive), whole change.** The default moves from the implicit 30 s to 3600 s. The PR describes the feature as "ability to specify", which an opt-in default of 30 would match. Nothing in the commit messages or PR claims the default change, and a changed default is a behaviour change beyond what the claimed feature needs. Effects: every pod now takes up to an hour to terminate when it won't exit on SIGTERM, so rollouts, node drains and `helm upgrade` can stall. The daemonset is hit too, so each node drain waits on restic. Request: either keep the default at 30 (or leave it unset) so the setting is opt-in, or add a sentence that claims the 3600 default and its rollout and drain cost.

**Finding (taste), `Chart.yaml:6`.** The chart version goes from 2.31.8 to 2.31.9. This matches the repository convention (the earlier commits bump the same way), so it is claimed implicitly and needs no action.

Nothing else beyond the claimed scope: there are no other hunks.

## Item 3: Boundaries, partitions, and the negative control (analogue: configuration questions as written)

- **Boundary values.** I rendered 3600, 0 and null. I did not test 0 as a case that matters: 0 means immediate kill, and it renders. A negative value is rejected by Kubernetes at apply time, and I could not check that without a cluster.
- **Partitions.** The restic daemonset renders only when `deployRestic=true`, and the deployment only when `configuration.provider` is set. Both arms render (above). I found no rendering test in the repository.
- **Pre-existing state.** On `helm upgrade` from 2.31.8, the value changes the pod template of both workloads, so they roll. A rollout of the daemonset on every node is a consequence of the upgrade. The chart has no note about it in `NOTES.txt` or the README.
- **Shared values key.** A single top-level key, `terminationGracePeriodSeconds`, feeds both workloads. Restic has its own block (`restic:` at `values.yaml:392`, with its own `priorityClassName` at 396), and the chart's pattern is a separate key per workload. Restic and Velero do not need the same value: restic mostly reads files and is short-lived on shutdown, and only the server finishes backups. Because the key is shared, a user who raises the value to protect backups also raises the restic daemonset's. The user has no way to set the two separately. This is a finding.
  **Finding (substantive), `restic-daemonset.yaml:56`.** Request: add `restic.terminationGracePeriodSeconds`, falling back to the top-level key if unset, or document that the one value covers both.
- **Other limits on the same work.** The setting bounds the time between SIGTERM and SIGKILL. Other limits that can fire first or hold it back:
  - The Velero server's own shutdown handling and backup timeouts live in the Velero binary, outside this repository. I could not check what Velero does on SIGTERM, for example whether it finishes the current backup or aborts it. This is the PR's stated reason for the design, so it is unchecked.
  - The `cleanup-crds.yaml` and `upgrade-crds.yaml` hooks are Jobs and are unaffected.
  Request: a run, or a pointer to Velero's shutdown behaviour, showing that a backup longer than 30 s completes under the new setting.

## Item 3a: Level, placement, and the environment

No tests exist for this chart in the repository (`ct.yaml` is the only gate, and it is `ct lint`). The smallest level that observes the change is rendering, which is in-process. No rendering assertion was added. The analogue gate, `helm lint`, passes. I did not run `ct lint`. Finding: none beyond the missing run noted in Item 2.

## Item 4: Names by content, not by position

None. The two commit subjects and the key name refer to the content. The second commit is called "adding specification… to restic daemonset", which names its content.

## Item 5: The failure report

None. There are no assertions, and no parameterized cases.

## Item 6: What the writer says it verified

Neither the commit messages nor the PR description carry any evidence: no render output, no mutation, no red run. The change says nothing on whether the setting took effect. I did not supply it from the suite. My `helm template` checks above show that the value renders, and they are not the writer's evidence.

## Item 7: Siblings of the change

- **Other pod specs.** `deployment.yaml` and `restic-daemonset.yaml` are the two long-running workloads. `cleanup-crds.yaml` and `upgrade-crds.yaml` are Jobs. They have their own pod specs, and the setting does not reach them. I did not read them further. `schedule.yaml` and the other templates create no pods.
- **List of overrides.** I searched for `priorityClassName`, an existing member of the same set. Only `values.yaml` and the templates name it. `README.md` has no table of values, so there is no list to update.
- **Count.** No sentence counts the set.
- **Restic.** The second commit fixed this sibling after the first. The shared key is the consequence (Item 3).
- **Order of the key in `deployment.yaml`.** It sits after `priorityClassName` and before `containers`. This is fine.

## Index of findings

| Finding | Label | File and line | Item |
|---|---|---|---|
| Comment says "the pod" for two workloads and does not state the default or the `null` behaviour | Substantive | `values.yaml:89` | 1 |
| Default silently changes from 30 s to 3600 s, which is not claimed by any sentence, and slows rollouts and drains | Substantive | `values.yaml:90` | 2 |
| One shared key sets both Velero and restic, unlike the per-workload pattern (`restic.priorityClassName`) | Substantive | `restic-daemonset.yaml:56` | 3 |
| Nothing shows that Velero finishes a backup on SIGTERM within the new period (the stated reason) | Substantive | `deployment.yaml:61` | 3 |
| Neither commit nor PR states the verification evidence | Substantive | whole change | 6 |

Not done: no cluster, so I could not run `ct lint`, apply the manifests, or observe Velero's shutdown behaviour. Velero's SIGTERM handling is in a program the repository does not contain.
