The review is done; I'm writing up the report now.

# Final review: `bd5bf86..HEAD` ("[velero] Add Termination Grace Period Helm Value")

There is no earlier report of this form for this change, so there is no table of earlier findings.

The diff adds a top-level values key `terminationGracePeriodSeconds: 3600` with a one-line comment (`charts/velero/values.yaml:89-90`), renders it into the Velero Deployment (`templates/deployment.yaml:61`) and the restic DaemonSet (`templates/restic-daemonset.yaml:56`), and bumps the chart from 2.31.8 to 2.31.9. The change has no code, so I filled the form with the §2a analogues for a configuration. I loaded `english-developer-style` and `test-authoring`; no doc-comment skill applies to YAML. The drift script ran (`comment-drift.py bd5bf86 HEAD`) and printed nothing because it does not parse Helm templates or YAML, so I read the only comment by hand.

## Item 1: comments consistent with the code and with each other
I used the analogue that treats every statement a changed file makes as a comment. There is one added comment, at `values.yaml:89`: "The number of seconds to allow for graceful termination of the pod. Optional."

- **Finding 1a (substantive).** "the pod" sits between "for the Velero deployment" lines (`:86`, `:92`), so a reader takes the key to cover the Velero server pod only. Since 98041d0, the same key also sets the restic DaemonSet (`restic-daemonset.yaml:56`). Every other restic pod setting lives under `restic:` (`:394-411`) and says "for the Restic daemonset". A user who raises the value for backups also changes how long every restic pod takes to stop, without knowing it.
  - **Request:** say "for the Velero deployment and the Restic daemonset". Better still, add `restic.terminationGracePeriodSeconds` (see Item 7).
- **Finding 1b (substantive).** "Optional." means "leave it empty and nothing is set" on the siblings (`priorityClassName: ""`, `tolerations: []`). Here the default is 3600, which replaces the Kubernetes default of 30.
  - **Request:** state the default and how to get back the Kubernetes behavior. For example: "Defaults to 3600; set to null to use the Kubernetes default of 30 seconds."

No coined terms: "graceful termination" is the Kubernetes field's own term.

## Item 2: claimed cases covered
Claims from the PR description and the two commit messages:

| Claimed case | Evidence |
| --- | --- |
| The grace period can be set from a Helm value | `helm template` with a non-default value renders it in both templates (I ran 0, empty and null). No CI values file sets it: `ci/test-values.yaml` does not mention it, so `ct install` only exercises the default. |
| Velero can "finish a backup before terminating" when a backup takes more than 30 s | none (see Item 3, limits) |
| The setting applies to the restic DaemonSet (commit 98041d0) | `ct install` with `deployRestic: true` in `ci/test-values.yaml` renders it at the default only |

Reading the claims the other way:

- **Finding 2a (substantive).** The default moves from 30 s to 3600 s for every install and every upgrade that does not use `--reuse-values`. The description says this PR "allow[s]" a longer period; no sentence says the period becomes an hour by default.
  - **Request:** default to `30`, or leave it empty and render the field under `{{- if }}` like `priorityClassName`. Otherwise, add a sentence to the description, the chart README and the release note that claims the new default.
- The Chart.yaml version bump is required by `ct lint`'s version-increment check, so it is claimed with the change. Not a finding.
- No commands were added.

## Item 3: boundaries, partitions, and the negative control
I used the configuration analogue.

**Values.** Rendered with `ci/test-values.yaml`:
- `0` renders `0`.
- `""` or null renders `terminationGracePeriodSeconds:` (YAML null), so the API server applies 30.
- `abc` renders `abc` and is only rejected at apply time. There is no `values.schema.json`. This is taste, not a request.

**Earlier state.** A user upgrading with the documented `helm upgrade … --reuse-values` (`README.md:75`, `:87`) gets a null value and keeps 30 s. A user upgrading without it silently gets 3600 s. That split is Finding 2a; the null render is valid.

**Finding 3a (substantive): limits on the same work.** The change exposes a limit, and these other limits bound the same work:
- **Velero's own SIGTERM handling** (velero repository, `pkg/cmd/server`; not in this repository). Raising the grace period only helps if the server keeps an in-progress backup running after SIGTERM, rather than cancelling its context and exiting. Nothing in the change shows that it does. If it exits promptly, the value has no effect.
- **`lifecycle.preStop`** (`values.yaml:84`, unset by default). It runs inside the grace period.
- **Deployment rollout** (`deployment.yaml:24`, `replicas: 1`, default RollingUpdate with maxSurge 1). If the old pod really keeps working for up to an hour, the new Velero server starts alongside it during every `helm upgrade`. That is two servers on the same Backup objects.
- **Environment limits:**
  - cluster-autoscaler `--max-graceful-termination-sec` (default 600) caps scale-down at 600 s, so the raised value has no effect there.
  - `kubectl drain --timeout`, and drain skips DaemonSet pods.
  - kubelet `shutdownGracePeriod` on node shutdown.

**Request:** for Velero, the line in Velero 1.9's server that keeps a backup running after SIGTERM, or a run that sends SIGTERM during a backup longer than 30 s and shows it completing. For the 600 s cap, a sentence in the values comment. For the rollout, a run of `helm upgrade` during a backup, or `strategy: Recreate`.

This is not a bug fix, so the `test-authoring` §4 rule-based cases do not apply.

## Item 3a: level, placement, and the environment
I used the analogue of the repository's own gate, `ct lint` plus `ct install` with `ci/test-values.yaml`. Offline, I ran `helm lint charts/velero -f charts/velero/ci/test-values.yaml`: 1 chart linted, 0 failed. `helm template` renders the field in both workloads. The layout matches its siblings (the key sits beside `priorityClassName`, and the field is placed in the pod spec in both templates). The missing non-default case in CI is filed under Item 2. Nothing new to report here.

## Item 4: names by content, not by position
None. The key name and the comment refer to the field by its content, and there are no ordinals or "above/below" references.

## Item 5: the failure report
None. The change adds no assertions or CI checks. The only failure report is what the API server says when it rejects a bad value at apply time.

## Item 6: what the writer says it verified
Neither the commits nor the description give any evidence: no rendered output, no install run, and no run showing a backup surviving SIGTERM. I am reporting this as missing and did not supply that evidence myself.

## Item 7: siblings of the change
This change adds a member to the set of pod-spec values. That set has two halves: top-level keys for the Velero deployment, and `restic.*` keys for the DaemonSet (`priorityClassName`/`restic.priorityClassName`, `tolerations`/`restic.tolerations`, `resources`/`restic.resources`, `annotations`/`restic.annotations`).

- **Finding 7a (substantive).** The new key is added only at the top level but is read by the restic template, which goes against the split every other restic setting follows. A user cannot give the server a long grace period and leave restic at 30 s.
  - **Request:** add `restic.terminationGracePeriodSeconds` and use it in `restic-daemonset.yaml:56`.
- I searched the chart README for `priorityClassName` and `tolerations`. It has no values table, so there is no list to update.
- `ci/test-values.yaml` lists other values but this is not a list of every key; the missing case is filed under Item 2.
- No sentence counts the members of the set.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The comment says "the pod" next to Velero-deployment settings, but the key also sets the restic DaemonSet | Substantive | `charts/velero/values.yaml:89` | 1 |
| "Optional." hides that the default of 3600 replaces Kubernetes' 30 | Substantive | `charts/velero/values.yaml:89-90` | 1 |
| The default rises from 30 s to 3600 s and no claim covers it | Substantive | `charts/velero/values.yaml:90` | 2 |
| Nothing shows Velero keeps a backup running after SIGTERM; the preStop, rollout surge and autoscaler cap are not considered | Substantive | `charts/velero/templates/deployment.yaml:61` | 3 |
| The restic DaemonSet reads the top-level key instead of a `restic.*` key | Substantive | `charts/velero/templates/restic-daemonset.yaml:56` | 7 |

The drift script does not parse YAML or Helm templates, so I checked the one changed comment by hand. I could not read Velero's server source because it is not in this repository, so Finding 3a asks for that evidence rather than settling it.
