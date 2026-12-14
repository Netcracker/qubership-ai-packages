# Final review: `bd5bf86..HEAD` (velero chart, termination grace period)

**Scope and method**
- The change touches only YAML: a values file, two templates and `Chart.yaml`. It has no code members, no tests and no doc comments.
- The drift script printed nothing. I read §2a's analogues and put the answer under each item. I did not load the doc-comment skill, since no code comments changed. I did not load `english-developer-style` for a wording pass either, since the only prose added is one values comment.
- The task statement and the PR title and description were handed over as quoted text. The merge base is `bd5bf86`, the base the caller gave. The two commit messages carry only a subject and a sign-off.
- I ran `helm lint charts/velero`, which passes. `helm template` with `deployRestic=true` renders `terminationGracePeriodSeconds: 3600` in the restic daemonset.

## Item 1: Comments consistent with the code and with each other
Analogue: statements the change adds, checked against the files they describe.

**Finding (substantive), `charts/velero/values.yaml:89`.** The comment reads "The number of seconds to allow for graceful termination of the pod. Optional."
- It sits among the Velero-deployment keys, and its neighbours say "…for the Velero deployment".
- The template applies the value to the restic daemonset too (`restic-daemonset.yaml:56`). A reader sets this for Velero and silently also changes restic.
- "Optional" is also wrong for what ships. The key is always rendered, with a default of 3600, and the template has no `if`.
- Request: say that it applies to both the Velero deployment and the restic daemonset, and state the default and what it replaces (Kubernetes' 30 s).
- If declined, users change restic's shutdown behaviour without knowing it.

Terms introduced: none. The key name is Kubernetes' own field name.

## Item 2: Claimed cases covered
Analogue: the claims of the task statement, the commit messages and the PR text, each against the file that makes it true.

| Claim | Covered by |
| --- | --- |
| Helm value to specify the termination grace period | `values.yaml:90`, `deployment.yaml:61` |
| Velero can exceed the 30 s default to finish a backup | the value is rendered, but the default is 3600 (see below) |
| Commit 2 adds it to the restic daemonset | `restic-daemonset.yaml:56` |

No command is added.

Hunks read against the claims the other way, using the PR title and description as the claims:

1. **Finding (substantive), default value `values.yaml:90`.** The description says "ability to specify" the period and describes 30 s as the immutable default. The diff does more: it changes the default for every existing user from 30 s to 3600 s.
   - Every upgrade now gets a one-hour grace period on both workloads.
   - A pod that ignores SIGTERM, or a drain or rollout of a stuck restic pod, can now hang for up to an hour.
   - Request: either claim the new default in the description, with the reason, or ship a default that keeps today's behaviour (`30`, or omit the field when unset).
   - If declined, upgrades change behaviour while the description says only that a setting was added.
2. **Finding (substantive), restic hunk `restic-daemonset.yaml:56`.** The description's purpose ("allow Velero to finish a backup") does not claim the daemonset. Restic is a separate workload and has its own `restic:` block (for example `restic.priorityClassName`).
   - Request: claim it in the description, or give restic its own key, as `priorityClassName` does.
   - If declined, the shared key is an unmentioned coupling.
3. **Finding (substantive), `Chart.yaml:6`.** The bump from 2.31.8 to 2.31.9 is not claimed by the description. A chart-version bump is normal for this repository, and the chart is released by version.
   - Request: one sentence saying the bump is intentional. This is low risk.

## Item 3: Boundaries, partitions and the negative control
Analogue: the configurations the change claims.
- **Finding (substantive): the non-default arm has no evidence.** `charts/velero/ci/test-values.yaml` does not set the key. `lint-test.yaml` therefore only renders the default.
  - No run shows that an override reaches both workloads.
  - The case where restic is disabled is also unshown. The deployment still renders, and the daemonset is gated.
  - I confirmed the default render and `helm lint` only.
  - Request: add the key to `ci/test-values.yaml` with a non-default value, or state the `helm template --set terminationGracePeriodSeconds=…` run.
- Empty or `null` values: the template emits `terminationGracePeriodSeconds:` with no value, which Kubernetes treats as unset. A user can therefore restore the default only by setting `null`. **Taste:** an `{{- if }}` guard would let the field be omitted when unset.
- State left by an earlier version: none. Rendered fields are stateless, and the field takes effect on the next rollout.
- Pass-through values: no existing setting is routed to a new consumer. The new key is read by the two pod templates only.
- Other limits on the same work (limit-style check): the pod's `terminationGracePeriodSeconds` is one limit among several on shutdown.
  - Kubernetes' node-drain timeouts and the `preStop` hook (`lifecycle` in `values.yaml:~85`) sit on the same work.
  - The chart does not derive the grace period from them, and I found none that the chart sets.
  - If a caller has a drain or eviction timeout shorter than the chosen value, the raised value has no effect. This is worth one sentence in the values comment (taste).
- Added instructions: not applicable, since this is not a skill.

## Item 3a: Level, placement and the environment
Analogue: where the change's evidence lives.
- None. The values key sits beside `priorityClassName`, the deployment placement matches its siblings, and the daemonset placement matches too.
- The CI job `lint-test.yaml` renders the chart, and the lint passes locally.

## Item 4: Names by content, not by position
None. No ordinals or positional references were added.

## Item 5: The failure report
None. The change adds no assertions. The lint failure output names the file.

## Item 6: What the writer says it verified
The change states no evidence: no render output and no run with an override. Neither commit message nor the PR text says the template was rendered. I did not substitute my own run (see item 3 for what I ran).

## Item 7: Siblings of the change
- Other places that list the chart's settings (checked with `git grep -n -i terminationGrace`): the README has no values table, so nothing to update. The only other hits are in the CRD schemas, which are unrelated.
- Other pod templates:
  - `upgrade-crds.yaml` and `cleanup-crds.yaml` are hook Jobs. Their pods are short-lived and they render no `terminationGracePeriodSeconds`. Nothing in the task statement concerns them, so I do not file them.
  - The two long-running workloads, the deployment and the restic daemonset, are both covered.
- Old behaviour stated as current elsewhere: no text outside the diff says the period is 30 s.

## Item 8: Cases added at one site
`none`. The files are YAML with no members. The two commits add the same key to two sites. They are one decision, not a recurring class.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Values comment omits that restic is affected, says "Optional" though always rendered, and gives no default | Substantive | `charts/velero/values.yaml:89` | 1 |
| Default silently changes from 30 s to 3600 s for every user; description claims only a new option | Substantive | `values.yaml:90` | 2 |
| Restic daemonset change is not claimed by the description and shares the Velero key | Substantive | `restic-daemonset.yaml:56` | 2 |
| `Chart.yaml` version bump not claimed in the description | Substantive | `Chart.yaml:6` | 2 |
| No non-default render or CI values entry for the new key | Substantive | `charts/velero/ci/test-values.yaml` | 3 |
| Template cannot omit the field when unset (`if` guard) | Taste | `deployment.yaml:61` | 3 |
| Values comment could note that shorter drain or eviction timeouts cap the value | Taste | `values.yaml:89` | 3 |

Checks not done: the comment-drift script found nothing to list, and no cluster was available. The release step that consumes the chart version was not read.
