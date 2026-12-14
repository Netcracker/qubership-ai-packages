Review of `HEAD~1..HEAD`. I made no changes. I rendered the chart with `helm template` and ran `check-chart.mjs`, which reported nothing. The problems below are ones the script can't see.

## 1. Plugin volume is mounted whole and the renderer rejects unknown entries
`charts/reports/templates/deployment.yaml:22-23`, with `cmd/reports/main.go:42-44`

- **What the operator sees:** the `plugins` volume is now a PVC (a persistent disk volume) mounted whole at `/etc/reports/plugins`. A fresh ext4 volume contains `lost+found`. `loadPlugins` skips only names that start with `.` and returns an error for any other entry that doesn't end in `.json`. The Pod therefore goes into `CrashLoopBackOff` with `unexpected entry "lost+found"`, on first install and again after every unclean node shutdown, because fsck recreates the directory.
- **Fix:** mount a subdirectory of the volume with `subPath: plugins` (§3). A change to `main.go` that skips `lost+found` would not fix this, because the chart should not depend on the application ignoring it.

## 2. A ReadWriteOnce volume used by a multi-replica rolling Deployment
`charts/reports/templates/pvc.yaml:7`, `deployment.yaml:6`

- **What the operator sees:** `replicaCount` defaults to 2, and the PVC is `ReadWriteOnce` and shared by all replicas. Replicas scheduled on a second node stay `ContainerCreating` with a Multi-Attach error. The default `RollingUpdate` strategy starts the new Pod before the old one stops, so upgrades stall the same way.
- `kubectl cp` into one Pod also makes the plugin set differ between replicas, if replicas could share the volume at all.
- **Fix:** for a shared plugin volume, use a ReadWriteMany-capable access mode or storage class, and expose `accessModes` and `storageClassName` as values. Otherwise use `strategy: Recreate` with one replica, or a StatefulSet with a volume per replica.
- Nothing in `values.yaml` or the schema lets an operator choose either. Add `pluginStorage.storageClassName`, `pluginStorage.accessModes` and an `enabled` toggle.

## 3. The renamed `replicas` and the removed `pluginFiles` are ignored without any error
`values.schema.json` (root not closed), `values.yaml:5-6`

- **What the operator sees:** I rendered with an old values file containing `replicas: 5` and `pluginFiles: {x.json: "{}"}`. The result is `replicas: 2` and no plugin file anywhere, with no warning. The upgrade silently shrinks the install and drops the operator's plugins.
- With `--reuse-values`, the old release's values have no `replicaCount`, because the new defaults aren't merged in. The render then fails on `required`, or yields `replicas: 0` through `| int`.
- **Fix:**
  - Set `additionalProperties: false` on the root, declaring `global` and any other keys Helm adds there.
  - Alternatively, add a `fail` guard that names `replicas` and `pluginFiles` and the keys that replace them.
  - Add a release note covering the `--reset-then-reuse-values` or `--reset-values` upgrade path.
  - Add a render test for each guard.

## 4. `destinations` is a list, so layered values files can't add to it
`values.yaml:14-19`, `values.schema.json` (`destinations`), `configmap.yaml:6`

- **What the operator sees:** the comment says each site adds its own destinations in `site.yaml` on top of `base.yaml`. A later values file replaces a list whole. I rendered with a file that sets only `site`. The result had only `site`, and the `archive` default was gone. Reports silently stop going to the shared destination.
- **Fix:** make it a map keyed by name, with `archive: {url: ...}` as the default. An operator removes an entry with `name: null`.
  - The schema should allow null on each entry.
  - The template should `range` over the map and skip null entries (§4).
  - Rewrite the comment to say how to add and remove an entry.

## 5. Config changes don't reach running Pods
`deployment.yaml:19-21` (`subPath`), with no checksum annotation

- **What the operator sees:** `config.json` is mounted through `subPath` and read once at start. After `helm upgrade --set locale=de-DE` or any `destinations` change, the ConfigMap updates but the Pods keep running with the old settings.
- **Fix:** add `checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") $ | sha256sum }}` to the Pod template annotations (§3).

## 6. Plugins no longer ship with the chart, and the volume isn't kept
`charts/reports/templates/pvc.yaml`, `values.yaml`

- **What the operator sees:**
  - The default `pdf.json` plugin is gone, and the volume starts empty.
  - Nothing tells the operator the plugin set is now their job, where to put files, or that `kubectl cp` into the Pod doesn't survive a Pod replacement if the volume is lost.
  - `helm uninstall` deletes the PVC and every uploaded plugin along with it.
- **Fix:**
  - Add `helm.sh/resource-policy: keep` to the PVC, or document the deletion.
  - Say in the release note and the values comment that the default plugin was removed.
  - Restore the default as an opt-in seed, if it is still needed.

## 7. The application now fails without the chart, which §5 forbids
`cmd/reports/main.go:51-55`

- **What the operator sees:** `REPORTS_TIME_ZONE` is removed, and a missing `config.json` is now fatal. A deployment that doesn't use this chart, or that doesn't mount the file, crashes at start.
- **Fix:** keep the environment fallback, or treat a missing file as defaults, and keep the `timeZone` default in the application.

## 8. Unguarded and loosely typed new keys
`values.schema.json`, `pvc.yaml:9`, `configmap.yaml:6`

- **`pluginStorage`:** it is not in `required` and not typed to admit null. `--set pluginStorage=null` fails the render with a nil-pointer error that doesn't name the key. The reads should use `(.Values.pluginStorage).size`, or the schema should require the key and its parent. Add a pattern for a Kubernetes quantity such as `^[0-9]+(\.[0-9]+)?(Ki|Mi|Gi|Ti)?$`.
- **`locale`, `timeZone` and `destinations`:** `--set locale=null` renders `"locale":null` into `config.json`. These keys need schema types that handle null, and `destinations[].url` should have a `pattern`.
- **`image.tag`:** `"type": "object"` is untyped, so `tag: 1.10` becomes `1.1`. This was already in the base commit, so report it rather than fixing it in this change.
- **Descriptions:** the schema has no description for `pluginStorage` itself, and none of the new descriptions say what an operator sees when a value is wrong (§4).

## 9. Missing tests and release note
- There are no render tests for the new key, the null cases, the rename guard, or the layered `-f base.yaml -f site.yaml` install (§6).
- The change is breaking: a key was renamed, a key was removed, and a new volume dependency was added. It needs a release note naming each one and the restore step. The chart `version` is still `3.1.0`.

## Minor
The old ConfigMap `r-reports-plugins` is deleted at upgrade, while its name is reused for the new PVC. An old Pod that restarts mid-rollout can't mount it. This goes away once item 2's rollout strategy is fixed.
