I reviewed `HEAD~1..HEAD` (4ce0541) and changed no files. I ran `check-chart.mjs`, which reported nothing, and rendered the chart with `helm template`. The findings below are ordered by severity.

1. **`charts/reports/templates/deployment.yaml:22-23` mounts the whole plugin volume at `/etc/reports/plugins`.**
   - **What the operator sees:** On an ext4-backed PVC the volume root holds `lost+found`. `loadPlugins` (`cmd/reports/main.go:42-44`) rejects any entry that doesn't end in `.json`, so the Pod exits with `unexpected entry "lost+found"` and goes into CrashLoopBackOff. The fsck that runs after an unclean node shutdown recreates `lost+found` even if someone deletes it, so a Pod that started fine can crash right after a node crash. I did not run it on a real volume.
   - **Fix:** Add `subPath: plugins` to the plugins mount so the app sees a subdirectory of the volume. Alternatively, make the app skip `lost+found`, but the chart should not rely on that.

2. **`charts/reports/templates/pvc.yaml:6` creates a `ReadWriteOnce` claim that the Deployment shares across `replicas: 2` (default).**
   - **What the operator sees:** Pods scheduled on different nodes stay in `ContainerCreating` with a Multi-Attach error. Every rolling update has the same problem, because the surge Pod can't attach the volume while the old Pod holds it.
   - **Fix:** Make this a StatefulSet with `volumeClaimTemplates`, or require `ReadWriteMany`. Put the access mode and `storageClassName` in values, and say in the comment which of them the `kubectl cp` workflow needs.

3. **`values.yaml:14-19` and `configmap.yaml:6`: `destinations` is a list.**
   - **What the operator sees:** The comment promises that a site file adds to `base.yaml`. Helm replaces a list wholesale in a later `-f` file, so the site file drops the shared `archive` destination. I confirmed this: with `-f site.yaml`, the rendered `config.json` holds only the `site` entry. Reports silently stop going to the base destinations.
   - **Fix:** Make `destinations` a map keyed by name, as `name: {url: ...}`. The schema entry admits null so an operator can remove an entry. The template ranges over the map, skips null entries and builds the list for `config.json`. Update the comment and the description to say how to remove an entry.

4. **`deployment.yaml:18-21`: the config file is mounted with `subPath` and the Pod template has no checksum.**
   - **What the operator sees:** `config.json` is read once at start. A `helm upgrade` that changes `timeZone`, `locale` or `destinations` updates the ConfigMap but leaves the Pods running with the old config. The old `REPORTS_TIME_ZONE` env var changed the Pod template, so those upgrades used to roll the Pods. This one doesn't.
   - **Fix:** Add `checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . | sha256sum }}` to the Pod template annotations.

5. **`values.yaml:6`, `deployment.yaml:6` and `values.schema.json:4`: `replicas` renamed to `replicaCount` with no guard.**
   - **What the operator sees:** An existing values file with `replicas: 5` renders `replicas: 2` and the upgrade succeeds, because the schema root isn't closed. I confirmed this. With `--reuse-values`, the old release's values have no `replicaCount`, so the render fails with `missing property 'replicaCount'`.
   - **Fix:** Don't rename. If the rename stays, set `additionalProperties: false` on the root (declaring `global` and every other key) or add a `fail` guard that names `replicas`. Add a release note that tells operators who use `--reuse-values` to switch to `--reset-then-reuse-values`.

6. **`values.yaml` and `configmap.yaml`: `pluginFiles` and its default `pdf.json` are removed.**
   - **What the operator sees:** Plugins an install set through `pluginFiles` are ignored on upgrade, because the key is accepted and no template reads it. The new volume starts empty, so the default PDF plugin is gone too. The existing `<release>-reports-plugins` ConfigMap is deleted. The Pods are rolled by the Deployment change.
   - **Fix:** Reject `pluginFiles` with the guard from finding 5. Say in the release note that plugins must be copied to the new volume.

7. **`pvc.yaml:9`: `.Values.pluginStorage.size` is read without parentheses or `required`.**
   - **What the operator sees:** `--set pluginStorage=null` fails the render with `nil pointer evaluating interface {}.size`, which doesn't name the key. The same happens with `--reuse-values` from an older release. The size has no `pattern`, so a bad value like `1GB` reaches the API server.
   - **Fix:** Use `required "pluginStorage.size must be set" ((.Values).pluginStorage).size`, list `size` in the schema, and add a quantity `pattern`.

8. **`pvc.yaml`: the PVC is part of the release and has no `helm.sh/resource-policy: keep`.**
   - **What the operator sees:** `helm uninstall` deletes the claim along with every plugin an operator uploaded with `kubectl cp`. Those plugins exist nowhere in the chart.
   - **Fix:** Add `helm.sh/resource-policy: keep`, or document the loss.

9. **`cmd/reports/main.go:67-72`: plugins load once, and `destinations` and `url` are loose.**
   - **What the operator sees:** `kubectl cp` of a plugin does nothing until the Pod restarts, but the `values.yaml` comment suggests it works immediately. `destinations[].url` has no pattern, so a bad URL is only logged.
   - **Fix:** Say in the comment that a restart is needed (`kubectl rollout restart`), or reload plugins on each tick.

10. **There are no render tests for the new guards, for `--set <key>=null`, or for the values files layered with `-f`.** Findings 3, 5 and 7 would be caught by tests in the style of §6.
