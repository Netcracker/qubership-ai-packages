I reviewed `HEAD~1..HEAD` (`4ce0541`) and changed no files. I rendered the chart with Helm v4 and read `cmd/reports/main.go`. `check-chart.mjs` reported nothing on the chart, so every problem below is one the script can't see. They're ordered most severe first.

**1. The plugin volume is mounted at the directory root, so the renderer crash-loops**
- **Where:** `charts/reports/templates/deployment.yaml:28-30` and `:22-23`, read by `cmd/reports/main.go:37-45`.
- **What the operator sees:** The PVC is mounted whole at `/etc/reports/plugins`. A freshly formatted ext4 volume holds `lost+found`, and the file-system check recreates it after a crash. `loadPlugins` skips dot-names and returns an error for any other entry that doesn't end in `.json`. Every Pod therefore exits with `unexpected entry "lost+found"` and goes into `CrashLoopBackOff` on the first start. This happens on any ext4-backed storage class.
- **Fix:** Mount a subdirectory of the volume with `subPath: plugins`. Alternatively, have `loadPlugins` skip entries that aren't `.json`. Note that `kubectl cp` into a volume that has no running Pod can't work, so the subdirectory has to exist in the volume.

**2. `replicas` is renamed to `replicaCount` with no failure, so existing values files are silently ignored**
- **Where:** `values.yaml:6`, `values.schema.json:4-8`, `deployment.yaml:6`. `pluginFiles` is removed the same way.
- **What the operator sees:** I rendered with `--set replicas=5` and got `replicas: 2`. A site file that sets `replicas: 5` upgrades without error and scales to the default. An existing `pluginFiles` is dropped silently too, and the old `pdf.json` default plugin disappears with it. With `--reuse-values`, the old defaults carry over and `replicaCount` is missing, which makes `required` fail.
- **Fix:** Set `additionalProperties: false` on the root. Declare `global` in the schema if it is needed. Add `templates/validate-values.yaml` with a helper that calls `fail "replicas was renamed to replicaCount"` and a similar message for `pluginFiles`. Add a release note that breaking changes are coming, and tell operators to use `--reset-then-reuse-values`. Rename the key only if the rename is worth the break. If the old `pluginFiles` plugins must survive, say how to move them onto the volume.

**3. `destinations` is a list, so layered values files overwrite each other**
- **Where:** `values.yaml:14-19`, `values.schema.json` (the `destinations` array).
- **What the operator sees:** The comment tells operators to install with `-f base.yaml -f site.yaml`. Helm replaces a list whole, so a site file that adds its own destination silently drops the shared `archive` from `base.yaml`. Reports stop reaching the archive, and nothing reports an error.
- **Fix:** Make it a map keyed by name, such as `destinations: {archive: {url: ...}}`. Have the template build the sorted list for `config.json`. Remove an entry with `name: null`, and document that in the comment and the schema description.

**4. Changing `config.json` doesn't roll the Pods**
- **Where:** `deployment.yaml:19-21` (`subPath`) and `:11-13` (no checksum annotation).
- **What the operator sees:** `helm upgrade --set timeZone=Europe/Berlin` updates the ConfigMap, but running Pods keep the file they started with, and the renderer reads it only at start. The upgrade appears to succeed and has no effect until someone restarts the Pods by hand. A Pod that restarts later picks up the new file, so replicas end up on different settings.
- **Fix:** Add `checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . | sha256sum }}` to the Pod template annotations.

**5. The RWO volume with `replicas: 2` blocks rollouts and multi-node scheduling**
- **Where:** `pvc.yaml:6`, `deployment.yaml:6` and `:28-30`.
- **What the operator sees:** A `ReadWriteOnce` volume that two Pods share can attach to only one node. A second replica scheduled on another node sits in `ContainerCreating` with a Multi-Attach error. The same thing happens during a rolling update, because the surge Pod lands on a different node.
- **Fix:** Pick one of these:
  - Use `ReadWriteMany`.
  - Run a single replica with `strategy: Recreate`.
  - Set `pluginStorage.accessModes` and `storageClass` as values and document the constraint.

**6. `pluginStorage` is not required and has no type or format on `size`**
- **Where:** `pvc.yaml:9`, `values.schema.json` (`pluginStorage`).
- **What the operator sees:** `--set pluginStorage=null` passes the schema. The render then fails with `nil pointer evaluating interface {}.size`, which doesn't name the key. A malformed size such as `1 GB` is rejected only by the API server.
- **Fix:** Add `pluginStorage` to the root `required`, with `size` required inside it. Give `size` a `pattern` such as `^[0-9]+(\.[0-9]+)?(Ki|Mi|Gi|Ti)$`. Also change the `pluginStorage.size` descriptions so they state that the size is fixed once the PVC exists.

**7. The renderer no longer reads the old env var and has less validation than the chart**
- **Where:** `cmd/reports/main.go:51-59`, `deployment.yaml` (the `REPORTS_TIME_ZONE` entry is removed).
- **What the operator sees:** A deployment that runs the image without this chart, and sets `REPORTS_TIME_ZONE`, now exits with `open /etc/reports/config.json: no such file`. A config with `timeZone: null` or an empty `timeZone` silently becomes UTC, because `time.LoadLocation("")` returns UTC. The Go code checks no destination, so an empty `url` or `name` is accepted.
- **Fix:** Either fall back to the env var, or note the breaking change in the release note. Validate each destination's `name` and `url` in the application, so it doesn't depend on the schema. Add `required` and `minLength` to `timeZone` and `locale` in the schema.

**8. The log line disappears when `destinations` is empty**
- **Where:** `main.go:68-72`.
- **What the operator sees:** `destinations: {}` or an empty list, which is a valid value, produces no log output at all. The renderer looks hung, and `kubectl logs` shows nothing.
- **Fix:** Log once per tick outside the loop, and log each destination inside it.

**Tests the change should carry (§6):** I found no render tests in the repository, and the change adds none. It should add these:
- Render the chart and decode the result.
- Cover `--set replicas=...` and `--set pluginStorage=null` with the new guards.
- Check that a `destinations` entry survives merging two `-f` files.
- Check that `config.json` changes when `timeZone` changes, using `--set-json` with an awkward string such as `a'b"c\d: #e`.
