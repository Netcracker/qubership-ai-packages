# Final review: `bd5bf86..HEAD` (velero chart, terminationGracePeriodSeconds)

**Scope of the form.** The change has no code, only YAML and Helm templates. I used the §2a analogues. The drift script ran but found no members to parse, so it gave no output. I did not load the doc-comment skills. The only prose is the one `values.yaml` comment. I did not load `test-authoring` or `english-developer-style`, because no tests and no multi-sentence comments exist in the change.

**Sources of claims.** I had the pull request description and two commit subjects, which carry no body. I had no previous report.

I rendered the chart with `helm template`. The default render and `--set deployRestic=true --set configuration.provider=aws` both print `terminationGracePeriodSeconds: 3600` in the Deployment and in the DaemonSet. Setting the value to null renders an empty field, which Kubernetes treats as unset, so the 30 s default applies.

## Item 1: comments consistent with the code and with each other

Analogue: statements the changed files make about each other.

The `values.yaml:89` comment is "The number of seconds to allow for graceful termination of the pod. Optional."

- **Does it match the code?** It is true of the Deployment.
- **Does it cover the DaemonSet?** The key is also applied to the restic DaemonSet, which the comment does not say. This matters because the restic section has its own `restic.priorityClassName` and the comment next to it says "for the Restic daemonset".
- **Does it say what the default means?** "Optional" is misleading, because the key now has a default of 3600. The comment should state that the value is applied to the Velero Deployment and to the Restic DaemonSet, and that 3600 replaces Kubernetes' 30 s default.
- **Does any comment narrate the change?** None does.
- **Terms.** None are coined.

Finding 1 (substantive): `values.yaml:89`.

## Item 2: claimed cases covered

Claimed cases:
- The Helm chart can specify the termination grace period. A render with an override is covered by no test. The chart has no test suite beyond `ci/test-values.yaml`, which does not set the key.
- A backup can run longer than 30 s before termination. Nothing covers this. It is a runtime behavior, and there is no cluster here.
- Commands the change tells someone to run: none.

Reading the claims the other way, two hunks go beyond the stated change:
- **The default changed from 30 s to 3600 s.** The description says "ability to specify", but a default of 3600 changes every existing install on upgrade, and no sentence claims it. Pods now wait up to an hour for a stuck process before being killed. Node drains and rolling updates can slow down accordingly. The chart patch version bump (2.31.8 to 2.31.9) is normal and needed.
- **The key also applies to the restic DaemonSet.** This is claimed only by the second commit's subject, not by the description. The description speaks of "Velero finishing a backup". The restic DaemonSet shares the key, so the user has no way to set a different period for it.

Finding 2 (substantive): `values.yaml:90`. Either default to a value that preserves current behavior (omit the key or set 30) and let users raise it, or add a sentence to the description that claims the 3600 default. The test is a `helm template` run on the default values showing the resulting value.

Finding 3 (taste): `restic-daemonset.yaml:56`. Give restic a setting of its own, `restic.terminationGracePeriodSeconds`, as `priorityClassName` has. This is a taste finding because one shared key is a reasonable reading of the description.

## Item 3: boundaries, partitions, and the negative control

Analogue: configuration and package installed over an earlier version.

- **Partitions.**
  - Default: renders 3600 in both objects.
  - Override: not exercised by `ci/test-values.yaml` or any run recorded in the change.
  - Unset or null: renders an empty field, which Kubernetes treats as the default.
  - `0`: Kubernetes accepts it as immediate kill. The template renders it, because the template does not use `if`, so a user can still pick `0`.
  - Non-integer or string value: the chart has no `values.schema.json`, so nothing rejects it.
  - The negative control is a render with the key absent or null. I ran it. It gives an empty field and the Kubernetes default of 30 s.
- **Existing state.** Upgrading changes the pod template, so Velero and restic pods roll on `helm upgrade`. This follows from the 3600 default and is already in Finding 2.
- **Limits on the same work.** The grace period bounds pod termination only.
  - `kubectl drain` has its own timeout. The default is infinite, but it is often set.
  - The Velero server has its own backup timeouts, such as `--default-backup-ttl` and the restic timeout (`restic.timeout`).
  - Raising the grace period past these has no effect, because the shorter limit fires first. The change does not state or document this.
  - I also found no `preStop` or `lifecycle` settings in the chart that interact with the grace period.

Finding 4 (taste): add a values comment that mentions the interaction with the drain timeout and the restic timeout. This is taste, because it is documentation depth, not a false statement.

## Item 3a: level, placement, and the environment

There is no test at any level. The smallest observable level is a rendered template, which `helm template` shows. `ci/test-values.yaml` has a section for each setting, and it does not set this key, so the CI chart-testing run covers only the default. Finding 5 (substantive): add `terminationGracePeriodSeconds` to `ci/test-values.yaml` with a non-default value, so CI lints an override. This is part of item 2, and the finding is stated once here.

## Item 4: names by content, not by position

None. I read the key name, the comment, and both commit subjects, and they contain no ordinals.

## Item 5: the failure report

None. The change has no assertions. The only check is Helm rendering, and it does not run in the change.

## Item 6: what the writer says it verified

The change carries no evidence that it was checked: no render output, no run, and no description of a test. I did not run a suite. My own `helm template` runs above show that the key renders. They are a consistency check, not the writer's evidence.

## Item 7: siblings of the change

- **Other pod specs in the chart.** The templates `upgrade-crds.yaml` and `cleanup-crds.yaml` are Jobs. They can be affected by long termination, but a Job pod ending quickly does not need it, so they do not apply.
- **Lists that name other members.** The README has no table of values (a search for `priorityClassName` found no hit in it), so no list is stale. `values.yaml` lists `priorityClassName` at lines 87 and 396, and the new key sits beside the first of them.
- **Counting prose.** I found no sentence that counts the pod settings.
- **Restic.** Its pod spec does consume the key (see Item 2), and I checked it renders.

No finding beyond those above.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Comment says "Optional" and omits that restic uses the key, and the 3600 default is unstated | Substantive | `charts/velero/values.yaml:89` | 1 |
| Default of 3600 s changes every existing install, and no sentence claims it | Substantive | `charts/velero/values.yaml:90` | 2 |
| Restic cannot be set apart from the Deployment; a `restic.` key would match `priorityClassName` | Taste | `charts/velero/templates/restic-daemonset.yaml:56` | 2 |
| Comment does not mention drain and restic timeouts that can fire before the grace period | Taste | `charts/velero/values.yaml:89` | 3 |
| CI values do not set the key, so no override is rendered or linted | Substantive | `charts/velero/ci/test-values.yaml` | 3a |

No check was skipped. The drift script's empty output is expected for a change with no source members.
