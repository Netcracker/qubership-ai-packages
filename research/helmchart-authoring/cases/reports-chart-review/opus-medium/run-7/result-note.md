I found 10 problems. The two most severe mean a Pod never starts on a typical cluster.

I changed no files. To check the findings I rendered the chart with Helm and ran the skill's `check-chart.mjs` over it. That script reports nothing (exit 0), because every problem below is about the values contract, the volumes or the application, not about quoting. With no cluster, the runtime findings (1, 2, 6, 8) come from reading the code and Kubernetes behaviour, not from a running Pod.

### 1. The plugin directory is the root of a disk volume, so the renderer crashes on start
**Where:** `charts/reports/templates/deployment.yaml:22-23,28-30`, together with `cmd/reports/main.go:39-43`

**What the operator sees:** A new PVC formatted as ext4 has `lost+found` at its root. `loadPlugins` skips only names that start with a dot and refuses any other name not ending in `.json`. Every Pod logs `/etc/reports/plugins: unexpected entry "lost+found"` and stays in CrashLoopBackOff, on a fresh install and on upgrade alike. Deleting `lost+found` doesn't help, because the file-system check recreates it after an unclean shutdown. Because the Pod never runs, `kubectl cp` has nowhere to copy a plugin to, so the commit's documented workflow can't be followed.

**Fix:** Add `subPath: plugins` to the `plugins` volumeMount, so the app sees a subdirectory of the volume rather than its root. Better still, keep plugins in a ConfigMap mounted whole: the app already skips the `..data` and `..<timestamp>` entries.

### 2. A ReadWriteOnce PVC is shared by 2 replicas
**Where:** `charts/reports/templates/pvc.yaml:6`, with `values.yaml` `replicaCount: 2`

**What the operator sees:**
- When the two replicas land on different nodes, the second Pod stays in ContainerCreating with a `Multi-Attach error`.
- Every RollingUpdate can hang the same way: the new Pod waits on another node while the old Pod still holds the volume.
- `kubectl cp` reaches only one Pod. Because plugins are read only at start (`main.go:1,63`), a copied plugin does nothing until each Pod restarts.

**Fix:** Revert to the ConfigMap. If a volume really is needed, use `ReadWriteMany` (or `ReadOnlyMany` plus a loader), document the restart step, and add `helm.sh/resource-policy: keep` so `helm uninstall` doesn't delete the uploaded plugins.

### 3. The rename of `replicas` to `replicaCount` is silently ignored on upgrade
**Where:** `charts/reports/values.schema.json:2-4`, `values.yaml:6`, `templates/deployment.yaml:6`

**What the operator sees:** A values file that still says `replicas: 5` renders `replicas: 2`, the new default, with no error (I confirmed this with `--set replicas=5`). An install scaled for production drops to 2 Pods on upgrade.

**Fix:** Close the schema root with `"additionalProperties": false` and declare `"global": {"type": "object"}`, so the old key fails the render and the error names it. Alternatively, add a `templates/validate-values.yaml` that `fail`s with "replicas was renamed to replicaCount". Either way, add a release note.

### 4. `pluginFiles` is removed but still accepted, and its plugins disappear
**Where:** `values.schema.json` (key dropped, root still open), `templates/configmap.yaml`

**What the operator sees:** `--set-json 'pluginFiles={...}'` renders without complaint. After upgrade the plugins the operator configured are gone (or the Pods crash, per #1), and nothing explains why. In addition, the old `<release>-reports-plugins` ConfigMap is deleted at upgrade, so an old-revision Pod that restarts during the rollout fails to mount it.

**Fix:** The same closed root, or a `fail` that names `pluginFiles` and says where plugins now go. Add a release note with migration steps (copy each `pluginFiles` entry onto the volume).

### 5. `--reuse-values` upgrades fail for every install
**Where:** the new keys `replicaCount`, `locale`, `destinations` and `pluginStorage`

**What the operator sees:** With the old chart's values reused, the render fails at `missing property 'replicaCount'`. With schema validation skipped, it fails with `nil pointer evaluating interface {}.size`. This happens even for installs that never set any of these keys.

**Fix:** The release note tells operators to use `--reset-then-reuse-values` (or `--reset-values` with their corrected files).

### 6. `destinations` is a list, so the layering its own comment describes doesn't work
**Where:** `charts/reports/values.yaml:14-19`, `values.schema.json` `destinations`

**What the operator sees:** The comment says to keep shared destinations in `base.yaml` and add site ones in `site.yaml`. Helm replaces a list as a whole. I rendered `-f base.yaml -f site.yaml` and `config.json` held only the `site` destination. The shared archive destination silently stops receiving reports.

**Fix:** Make it a map keyed by destination name, for example `destinations: {archive: {url: s3://...}}`. In the schema, let each entry be null. In the template, `range` over the map, skip null entries, and build the list for the JSON. Document that `name: null` removes an entry.

### 7. Changing a setting doesn't restart the Pods
**Where:** `charts/reports/templates/deployment.yaml:10-13,19-21`

**What the operator sees:** `config.json` is mounted through `subPath` and read once at start, and the Pod template carries no checksum. `helm upgrade --set timeZone=Europe/Berlin`, or a destination change, reports success while the running Pods keep the old settings until they happen to restart.

**Fix:** Add this annotation to the Pod template:
```yaml
checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") $ | sha256sum }}
```

### 8. The application no longer reads `REPORTS_TIME_ZONE` and cannot start without a config file
**Where:** `cmd/reports/main.go:51-62`

**What the operator sees:** A deployment that runs the image without this chart, or one that sets `REPORTS_TIME_ZONE`, now dies with `open /etc/reports/config.json: no such file or directory`. Before, no file was needed and an unset zone meant UTC. Separately, with no destinations configured, the loop at `main.go:68` logs nothing at all: the renderer looks healthy but delivers nothing. The chart schema requires `name` and `url` on each destination, but the app checks neither.

**Fix:**
- Treat a missing file as defaults, or keep the env var as a fallback.
- At start, validate each destination's `name` and `url`.
- Log a warning, or exit, when no destinations are configured.

### 9. `pluginStorage` is read without a guard
**Where:** `charts/reports/templates/pvc.yaml:9`, `values.schema.json` `pluginStorage`

**What the operator sees:**
- `--set pluginStorage=null` fails with `nil pointer evaluating interface {}.size`, which doesn't name the key.
- `pluginStorage.size=null` renders an empty `storage:`, which the API server rejects at install time.

**Fix:** `{{ required "pluginStorage.size must be set" (.Values.pluginStorage).size | quote }}`. In the schema, type `pluginStorage` as `object`, list it in `required`, and require `size`. Add render tests for both failures.

### 10. Minor: missing schema constraints and tests
**Where:** `values.schema.json`

- `timeZone` and `locale` accept anything. An invalid zone only appears later as a crash log.
- Destination `url` has no pattern, and the destination objects aren't closed.
- There is no render test for any of the new keys.

**Fix:** Add a `pattern` or `enum` where one is practical, and render tests that set each key to null and to a value of the wrong type.

The image line `printf "%v:%v" .Values.image.repository .Values.image.tag` (`deployment.yaml:17`) is unchanged from before this commit. It doesn't guard against a missing `image` key, but that problem predates this change and should be tracked separately.

**What to do first:** #1 and #2 break every install, and #3–#5 change or break existing installs on upgrade. I'd revert the plugin storage back to the ConfigMap and close the values contract before this ships.
