I found 9 problems in `HEAD~1..HEAD`; the first two stop the renderer from starting. No files were changed.

**What I ran:** the skill's `check-chart.mjs`, `helm lint`, `go vet` and `go build` all pass. `check-chart.mjs` and `helm lint` don't check mounts, renamed keys, list merging or Pod rollout. So the problems below come from reading the change and from scenario renders with `helm template`. I couldn't run anything against a cluster, so what operators would see at runtime is reasoned from Kubernetes behaviour, not observed.

### 1. The plugin volume's root holds `lost+found`, so the renderer exits at start
**Where:** `charts/reports/templates/deployment.yaml:22-23` and `:28-30`, with `cmd/reports/main.go:42-43`.

**What operators see:** the whole PVC is mounted at `/etc/reports/plugins`. On ext4, the usual file system for a block-backed PVC, the volume's root contains `lost+found` as soon as it is formatted. `loadPlugins` rejects any entry that isn't `*.json`, so `log.Fatal` prints `/etc/reports/plugins: unexpected entry "lost+found"`. Every Pod goes into CrashLoopBackOff on a fresh install and on upgrade. Deleting the directory doesn't help for long: the file-system check after an unclean shutdown creates it again.

**Fix:** mount a subdirectory of the volume with `subPath: plugins` on the `plugins` mount. Keep the application's check for unknown entries.

### 2. The volume is `ReadWriteOnce` but the chart runs 2 replicas
**Where:** `charts/reports/templates/pvc.yaml:6`, with `values.yaml:6` (`replicaCount: 2`).

**What operators see:** a Pod scheduled on another node can't attach the volume. It stays in ContainerCreating with a `Multi-Attach error`. The same happens to new Pods during a rolling update when they land on a different node. It also conflicts with the commit's workflow: `kubectl cp` reaches one Pod's volume, not every replica.

**Fix:** take the access mode (and a `storageClassName`) from values and default to `ReadWriteMany`, documenting that a storage class supporting it is needed. Or keep the plugins in a ConfigMap that every replica mounts, as before.

### 3. `replicas` → `replicaCount` and the removed `pluginFiles` are silently ignored
**Where:** `charts/reports/values.schema.json:3-5`; the root object has no `additionalProperties: false`.

**What operators see:** a values file with `replicas: 5` still renders `replicas: 2`. I confirmed this by rendering with an old-style values file. A site that scaled up silently drops to 2 Pods on upgrade. A values file with `pluginFiles` also renders without error, but those plugins disappear (see #4).

**Fix:** set `"additionalProperties": false` on the root and declare `global` (`{"type": "object"}`) and every current key. A values file that still sets `replicas` or `pluginFiles` then fails the render and names the key. Also add a release note:
- `replicas` was renamed to `replicaCount`.
- `pluginFiles` was removed and its plugins move to the volume.
- Anyone upgrading with `--reuse-values` should use `--reset-then-reuse-values`, or pass corrected values files with `--reset-values`.

`--reuse-values` really does break. Rendering the new templates over the 3.1.0 defaults fails with `missing property 'replicaCount'`. With `--skip-schema-validation` it fails instead with `nil pointer evaluating interface {}.size`.

### 4. Upgrading loses every existing plugin
**Where:** `charts/reports/templates/configmap.yaml` (the `pluginFiles` ConfigMap is gone) and `templates/pvc.yaml` (the new PVC is empty).

**What operators see:** after upgrade the renderer starts with 0 plugins, including the default `pdf.json`, and nothing in the chart or the logs warns them. Combined with #1, it doesn't start at all.

**Fix:** either keep a ConfigMap path for plugins, or seed the volume from `pluginFiles` with an init container, or document a migration step. Also:
- Mark the PVC `helm.sh/resource-policy: keep`. Otherwise `helm uninstall` deletes the plugins operators uploaded with `kubectl cp`.
- Document that `loadPlugins` runs only at start (`main.go:63`), so a copied plugin takes effect only after the Pod restarts.

### 5. Config changes don't reach running Pods
**Where:** `charts/reports/templates/deployment.yaml:19-21`.

**What operators see:** `config.json` is mounted through `subPath`, so kubelet never updates it, and the app reads it only once at start. The Pod template doesn't change when the ConfigMap does. So `helm upgrade --set timeZone=Europe/Berlin` (or a new destination) reports success, but the Pods keep running the old config until they happen to restart.

**Fix:** add this annotation to `spec.template.metadata`:
```yaml
annotations:
  checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") $ | sha256sum }}
```

### 6. `destinations` is a list, so the documented base + site layering drops the shared entries
**Where:** `charts/reports/values.yaml:14-19` and `values.schema.json:10-18`.

**What operators see:** with `-f base.yaml -f site.yaml`, the site's list replaces the base list entirely. The rendered `config.json` contained only `{"name":"site",…}`, so the shared `archive` destination stops receiving reports. This is exactly the workflow the values comment tells operators to use.

**Fix:** make it a map keyed by destination name, e.g. `destinations: {archive: {url: s3://reports-archive/}}`. Helm merges maps key by key. In the template, convert it to a list with `range` (or change the app to accept an object). Document that `archive: null` removes a default entry. Also close the item schema with `additionalProperties: false` so a typo like `uri:` fails the render.

### 7. `pluginStorage.size` has no guard
**Where:** `charts/reports/templates/pvc.yaml:9`, with `values.schema.json:19-22`.

**What operators see:**
- `--set pluginStorage=null`, or any render without the new defaults, fails with `nil pointer evaluating interface {}.size`, which doesn't say which key to fix.
- `--set pluginStorage.size=null` renders `storage:` (null). The render passes and the API server rejects the PVC.

**Fix:** use `{{ required "pluginStorage.size must be set" (.Values.pluginStorage).size | quote }}`. In the schema, add `pluginStorage` and `size` to `required`, and add a render test that expects this failure.

### 8. A missing destination list now means the renderer silently does nothing
**Where:** `cmd/reports/main.go:67-71`.

**What operators see:** with `destinations: []` or `null` (`--set destinations=null` drops the default), the loop body never runs. The Pod looks healthy and logs nothing. Before this change, the renderer worked without any destinations.

**Fix:** have the application log once, or fail at start, when no destinations are configured. Don't rely on the chart for this check: a deployment without the chart would skip it.

### 9. The chart version wasn't bumped for a breaking change
**Where:** `charts/reports/Chart.yaml:5-6`.

**What operators see:** the chart still says `version: 3.1.0`. Its values contract has changed (renamed key, removed key, a new PVC), but it can't be told apart from the released 3.1.0.

**Fix:** bump to 4.0.0 (and `appVersion` along with the image), with the release note from #3.

### Not introduced by this commit
- **`image.tag` isn't typed as a string** (`values.schema.json:6`): `tag: 3.10` renders as `3.1`. Worth a separate issue rather than fixing it as part of this change.
- **No render tests:** there are none for the new keys or guards, so once #7's guard is added it needs a test that expects the failure.
