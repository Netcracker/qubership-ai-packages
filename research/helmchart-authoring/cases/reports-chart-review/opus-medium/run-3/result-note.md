I found nine problems in `HEAD~1..HEAD`, most severe first. I changed no files. To check them I rendered the chart with `helm template` and ran the skill's `check-chart.mjs`, which reports nothing for either commit, so every problem below came from reading the change and rendering it.

### 1. The plugin volume's own `lost+found` entry stops the renderer from starting
**Where:** `charts/reports/templates/deployment.yaml:22-23` and `cmd/reports/main.go:42-43`

**What the operator sees:** The PVC is mounted at the root of the volume, `/etc/reports/plugins`. A freshly formatted ext4 volume holds `lost+found` at its root. `loadPlugins` skips only names that start with a dot and rejects anything that isn't `*.json`, so on the first install every Pod exits with `/etc/reports/plugins: unexpected entry "lost+found"` and goes into `CrashLoopBackOff`. Deleting `lost+found` doesn't fix it for good, because the file-system check after an unclean shutdown recreates it.

**Fix:** Mount a subdirectory of the claim with `subPath: plugins` on the `plugins` mount. Also make `loadPlugins` skip directories, so the app tolerates this even outside the chart.

### 2. A `ReadWriteOnce` claim is shared by the default 2 replicas
**Where:** `charts/reports/templates/pvc.yaml:6` with `values.yaml` `replicaCount: 2`

**What the operator sees:** Kubernetes attaches a `ReadWriteOnce` volume to one node only. When the scheduler puts the second Pod on another node, that Pod stays in `ContainerCreating` with a `Multi-Attach error for volume …` event. A rollout with the default strategy can then stall, because the new Pod waits for a volume the old Pods still hold. It's also unclear which Pod `kubectl cp` should copy into.

**Fix:** Use `ReadWriteMany` (made configurable, with a storage class that supports it), or deliver plugins some other way. One option is a ConfigMap keyed by file name, mounted whole: the app already skips dot-names, so `..data` is harmless, but it must also accept the per-key symlinks.

### 3. Changing the config through the chart no longer restarts the Pods
**Where:** `charts/reports/templates/deployment.yaml:10-21`

**What the operator sees:** `config.json` is mounted through `subPath` and the renderer reads it only at start. A `helm upgrade` that changes `timeZone`, `locale` or `destinations` updates the ConfigMap but leaves the Pod template unchanged. I confirmed the Deployment renders byte-for-byte the same with `--set timeZone=Europe/Berlin`. So the Pods keep running the old settings, with nothing to say so. Before this commit the value was in `env`, which changed the Pod template, so this is a regression.

**Fix:** Add a checksum of the ConfigMap to the Pod template's annotations:
```yaml
annotations:
  checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") $ | sha256sum }}
```

### 4. Old values files with `replicas` or `pluginFiles` are silently ignored after upgrade
**Where:** `charts/reports/values.schema.json:2-5` (the root object isn't closed); the renamed key is used at `charts/reports/templates/deployment.yaml:6`

**What the operator sees:**
- **`replicas`:** An install whose values file sets `replicas: 5` upgrades to 2 Pods without any error. I confirmed that `--set replicas=5` renders `replicas: 2`.
- **`pluginFiles`:** A file that sets `pluginFiles` renders without error, and those plugins disappear.
- **`--reuse-values`:** Every install that upgrades this way, even one that never set `replicas`, fails with a schema error saying `replicaCount` is required. The old chart's defaults carry `replicas` but not `replicaCount`.

**Fix:**
- Add `"additionalProperties": false` to the root of the schema, together with a `"global": {"type": "object"}` property, so the old keys fail the render and the error names them.
- Alternatively, add a `validate-values.yaml` guard that `fail`s with `replicas was renamed to replicaCount` or `pluginFiles was removed; plugins now live on the <release>-reports-plugins PVC`.
- Add a release note saying to upgrade with `--reset-then-reuse-values`, or `--reset-values` with corrected values files.
- Bump the chart's major version: `Chart.yaml` is still at 3.1.0.

### 5. Existing plugins are lost on upgrade, and plugins added with `kubectl cp` aren't loaded
**Where:** `charts/reports/templates/configmap.yaml` (the `pluginFiles` range is removed) and `values.yaml:21-24`; `cmd/reports/main.go:63`

**What the operator sees:**
- **On upgrade:** The new PVC starts empty, so even the default `pdf.json` is gone. Once problem 1 is fixed, the renderer logs `with 0 plugins`, and nothing explains what happened.
- **After `kubectl cp`:** The app reads the plugin directory only at start, so a newly copied plugin does nothing until the Pod restarts. That contradicts the comment in `values.yaml`.
- **On uninstall:** `helm uninstall` deletes the PVC and every plugin uploaded to it.

**Fix:**
- Document a migration step in the release note.
- Change the comment to say a Pod restart (`kubectl rollout restart`) is needed after copying a plugin.
- Add `helm.sh/resource-policy: keep` to the PVC, or document that uninstalling deletes the plugins.

### 6. `destinations` is a list, so the documented base + site layering drops the shared destinations
**Where:** `charts/reports/values.yaml:13-18` and `values.schema.json:10-18`

**What the operator sees:** The comment tells operators to install with `-f base.yaml -f site.yaml`. Helm replaces a list as a whole, though: a site file that adds one destination drops every destination from `base.yaml`. I confirmed that the rendered `config.json` held only the site entry. Reports stop reaching the shared archive, and nothing reports an error.

**Fix:** Make it a map keyed by name, `destinations: {archive: {url: s3://reports-archive/}}`. Build the JSON list in the template by ranging over the map. In the comment and the schema description, say that `archive: null` removes an entry. Because the key changes shape, an old list-shaped file must fail the render (`"type": "object"`), and the release note must cover it.

### 7. `pluginStorage: null` or `pluginStorage.size: null` breaks the render or the install
**Where:** `charts/reports/templates/pvc.yaml:9` and `values.schema.json:19-22`

**What the operator sees:**
- `--set pluginStorage=null` fails with `nil pointer evaluating interface {}.size`, and the error doesn't name the values key.
- `--set pluginStorage.size=null` renders `storage:` with an empty value, and the API server rejects the PVC.

**Fix:**
- In the schema, list `pluginStorage` in the root `required`, type it as `object` only, and give it `"required": ["size"]` and `"additionalProperties": false`.
- In the template, write `{{ required "pluginStorage.size must be set" (.Values.pluginStorage).size | quote }}`.
- Add render tests that expect both failures.

### 8. The app now runs only from the chart, and some config errors are silent
**Where:** `cmd/reports/main.go:51-53` and `67-71`

**What the operator sees:**
- A deployment outside the chart that sets `REPORTS_TIME_ZONE` now dies at start because `/etc/reports/config.json` is missing, and the variable is no longer read.
- An empty `locale` is logged as `in ` with nothing after it.
- `destinations: []` produces no log line at all, so no reports are delivered and nothing says why.

**Fix:**
- Fall back to `REPORTS_TIME_ZONE`, or document the breaking change.
- Give `Locale` a default in the app, not only in `values.yaml`.
- Log a warning, or refuse to start, when there are no destinations.

### 9. The schema doesn't catch mistakes in a destination entry
**Where:** `charts/reports/values.schema.json:13-17`

**What the operator sees:** Items aren't closed, so a mistyped key such as `{name, url, URl}` is accepted and silently ignored (confirmed). `url` has no format check, so a bad URL fails only at runtime.

**Fix:** Add `"additionalProperties": false` to the item schema and a `pattern` for `url`.

### Tests the change should add
- Render tests for the new failures: problems 4 and 7.
- A decoded-render test that `config.json` passes a value containing `'`, `"`, `\`, `: ` and ` #` through unchanged.
- A render test that changing `timeZone` changes the Deployment, which covers problem 3.
