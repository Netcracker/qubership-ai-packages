I reviewed `HEAD~1..HEAD` by reading the diff and the full Go source, and by rendering the chart with `helm template`. I changed no files. `check-chart.mjs` printed nothing on `charts/reports`, so its template rules found nothing. The problems below are the ones it can't catch.

## Problems, most severe first

### 1. The plugin volume is the root of a disk volume, and the app rejects any entry that isn't `.json`
**Where:** `charts/reports/templates/deployment.yaml:22-23, 28-30` and `cmd/reports/main.go:42-44`.

**What the operator sees:** The chart mounts a new PVC at `/etc/reports/plugins`. On an ext4-backed volume its root holds `lost+found`. `loadPlugins` returns an error for any entry that isn't dot-prefixed or `.json`, so `main` calls `log.Fatal` with `/etc/reports/plugins: unexpected entry "lost+found"`. The Pod goes into CrashLoopBackOff on first install, and again after any unclean node shutdown, because fsck recreates the directory. I traced this from the code and the mount. I couldn't confirm it here because there is no cluster.

**Fix:** Mount a subdirectory with `subPath: plugins`, so the root of the volume never reaches the app. Alternatively, have the app skip directories. Don't change the app's check on the strength of the chart, because the chart's checks don't replace the application's own (skill §5).

### 2. Upgrading deletes the bundled `pdf.json` plugin and leaves the plugin directory empty
**Where:** `charts/reports/templates/configmap.yaml`, `values.yaml` (the removed `pluginFiles`), and `deployment.yaml:28-30`.

**What the operator sees:** `pluginFiles` and its default `pdf.json` are removed. The ConfigMap `<rel>-reports-plugins` is deleted, and a new empty PVC with the same name is mounted. After the upgrade the app runs with 0 plugins and logs "with 0 plugins". An operator whose values file sets `pluginFiles` gets no error. The key is no longer in the schema, which never had `additionalProperties: false`, so Helm accepts it and nothing renders it.

**Fix:**
- Keep the plugin files rendered, for example as a ConfigMap mounted through `subPath` into the plugin directory, or an init container that seeds the PVC.
- Otherwise state the breaking change in the release note, with the `kubectl cp` step that restores the plugins.
- Add a `pluginFiles` entry to the removed-key guard from #3.

### 3. The `replicas` to `replicaCount` rename is silent, and `--reuse-values` upgrades fail
**Where:** `values.schema.json:4,7`, `values.yaml:6`, `deployment.yaml:6`.

**What the operator sees:** A values file that still sets `replicas: 5` renders `replicas: 2`, and the setting is ignored. I confirmed this with `--set replicas=5`. The root object isn't closed, so nothing names the stale key. With `helm upgrade --reuse-values`, the old chart's values (`replicas` only) are used, `replicaCount` has no default, and the schema's `required: ["replicaCount"]` fails the render for every install, including ones that never set the key.

**Fix:**
- Set `additionalProperties: false` at the root, declaring `image`, `replicaCount`, `timeZone`, `locale`, `destinations`, `pluginStorage` and `global`. Or add a `validate-values.yaml` helper that fails on `replicas` and `pluginFiles`, naming the new key.
- Or revert the cosmetic rename.
- If the rename stays, the release note should tell operators to use `--reset-then-reuse-values`, or `--reset-values` with their corrected values files.

### 4. Two replicas share a ReadWriteOnce PVC, and the PVC is deleted on uninstall
**Where:** `templates/pvc.yaml:6` and `values.yaml:2`.

**What the operator sees:** The chart still defaults to 2 replicas, but the claim is `ReadWriteOnce`. Pods scheduled on different nodes stay in `ContainerCreating` with a Multi-Attach error. `kubectl cp` also reaches only one Pod's view of the volume. `helm uninstall` removes the PVC and every plugin the operator uploaded.

**Fix:**
- Make the access mode a value, such as `pluginStorage.accessMode`, and add `pluginStorage.storageClass` and `existingClaim` options.
- Use `ReadWriteMany`, or restrict replicas to 1 for RWO.
- Add `helm.sh/resource-policy: keep` to the PVC.

### 5. The new `config.json` mount never rolls the Pods
**Where:** `deployment.yaml:19-21`, and `configmap.yaml` for the content.

**What the operator sees:** The settings moved from `env` to a `subPath` mount, and the Pod template has no checksum annotation. After `helm upgrade --set locale=de-DE` the ConfigMap changes, but running Pods keep the old file (a `subPath` mount never updates). The app reads the file once at start, so the old settings stay in effect until someone runs `kubectl rollout restart`. Before this change, a `timeZone` change altered the env and rolled the Pods.

**Fix:** Add `checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") $ | sha256sum }}` to the Pod template annotations. The ConfigMap holds no secrets, and destination URLs may carry credentials, which would then need a Secret instead.

### 6. `destinations` is a list, so layered values files replace it
**Where:** `values.yaml:14-19` and `values.schema.json:10-18`.

**What the operator sees:** The comment tells operators to install with `-f base.yaml -f site.yaml`, with shared destinations in the base file. Helm replaces a list wholesale. I rendered with `destinations=[x]` and the default `archive` entry was gone. The site file therefore silently drops the shared destinations, unless it repeats every one.

**Fix:** Make it a map keyed by name (`destinations: {archive: {url: ...}}`), where `name: null` removes an entry. Render it as a list in the ConfigMap, for example `range` into a list sorted by key. Update the comment and the schema description. This is also a shape change for the key, so it belongs in the release note.

### 7. `pluginStorage` is not required, and the PVC's size is not type-safe
**Where:** `pvc.yaml:9`, `values.schema.json:19-22`.

**What the operator sees:** The schema doesn't require `pluginStorage` or `size`. Setting `pluginStorage=null` fails the render with `nil pointer evaluating interface {}.size`, which doesn't name the key. A size of `10 Gi` or `1e3` passes the schema and fails at the API server.

**Fix:** Require `pluginStorage` and `size` in the schema, or read it as `(.Values.pluginStorage).size` with a `required` message. Add a `pattern` such as `^[0-9]+(Ei|Pi|Ti|Gi|Mi|Ki)$`.

### 8. Smaller schema and doc gaps
- `timeZone` and `locale` aren't in `required` (`values.schema.json:8-9`). `locale: null` renders `null`, and the app logs an empty locale. The Go app has no fallback for a missing or empty config, so it `log.Fatal`s at `main.go:51-54`.
- `destinations[].url` has no `pattern` or `format`. A URL like `s3://x?y#z`, or one with spaces, passes the schema (`values.schema.json:16`).
- Descriptions are thin for the new keys. `locale`, `destinations` and `pluginStorage.size` don't say what happens when the value is wrong, and nothing in the schema says how to add a plugin.
- The commit ships no render tests, such as a null-key test or a decoded-render test with quoting-sensitive input. `config.json` correctly goes through `toJson | quote`. I checked a value with `'`, `"`, `\` and `: #`, and it round-trips.

## What I checked and found fine
- `configmap.yaml:6` renders `config.json` correctly through `toJson | quote`, and `helm template` succeeds with defaults.
- The ConfigMap is mounted through `subPath`, so the `lost+found` problem applies only to the plugin volume.

I didn't compare against the previous release's default render, because the 3.1.0 tag was already published.
