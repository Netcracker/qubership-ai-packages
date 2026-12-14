I found 9 problems in `HEAD~1..HEAD`, most severe first. I didn't change any file.

How I checked:
- **Checker script:** the skill's `check-chart.mjs` reports nothing on `charts/reports` (exit 0), so every problem below is about behaviour, not how values are written into YAML.
- **Go:** `go vet` and `go build` pass.
- **Helm:** I confirmed findings 2, 4 and 7 by rendering with `helm template`. I also rendered the new templates with the old chart's `values.yaml`, which is what `--reuse-values` does.
- **Not verified:** there is no cluster, so findings 1, 3, 5, 6 and 8 come from how Kubernetes and Helm behave, not from a test run.

### 1. Every Pod can crash at start because the plugin volume is mounted at its root
- **Where:** `charts/reports/templates/deployment.yaml:22-23` and `cmd/reports/main.go:37-44`
- **What the operator sees:** `loadPlugins` refuses any entry that doesn't start with `.` and doesn't end in `.json`. The chart mounts the root of the new PVC at `/etc/reports/plugins`. On an ext4-backed volume, which is the default in most StorageClasses, that root contains `lost+found`. Every Pod then exits with `/etc/reports/plugins: unexpected entry "lost+found"` and goes into CrashLoopBackOff, on both install and upgrade. A file-system check after an unclean shutdown recreates `lost+found` even if someone deletes it.
- **Fix:** mount a subdirectory of the claim with `subPath: plugins`.

### 2. Renamed and removed keys are silently ignored on upgrade
- **Where:** `values.schema.json:2-7`, `values.yaml:6` and `charts/reports/Chart.yaml:5`
- **What the operator sees:**
  - The schema root isn't closed, so a values file that still sets the old keys renders without error. I rendered `replicas: 5` and `pluginFiles: {pdf.json…, csv.json…}`: the output has `replicas: 2` and no plugins at all. The install scales down and loses its plugins (including the shipped `pdf.json`), with no error. The new PVC starts empty.
  - With `helm upgrade --reuse-values`, every install fails, even ones that never set `replicas`, with `at '': missing property 'replicaCount'`.
  - The chart version is still 3.1.0, so this changed chart would be packaged under the same version as the existing 3.1.0 release.
- **Fix:**
  - Add `"additionalProperties": false` at the root (declaring `global`), so `replicas` and `pluginFiles` fail the render and name the key.
  - Bump the chart's major version.
  - Write a release note covering:
    - the rename `replicas` → `replicaCount`;
    - that plugins must now be copied onto the volume and the Pods restarted;
    - `--reset-then-reuse-values` in place of `--reuse-values`.

### 3. With 2 replicas, a ReadWriteOnce volume blocks Pods on other nodes
- **Where:** `pvc.yaml:6` together with `values.yaml:6`
- **What the operator sees:** the default is `replicaCount: 2` and one RWO claim. A second Pod, or a Pod created by a rolling update, that lands on a different node stays in `ContainerCreating` with a `Multi-Attach error`.
- **Fix:** use `ReadOnlyMany` or `ReadWriteMany` and add a values key for the storage class. Otherwise, pin the chart to one replica and say so in the description.
- **Related:** the comment at `values.yaml:21-22` doesn't say that `kubectl cp` reaches only one Pod, or that plugins are read only at start. It should tell the operator to run `kubectl rollout restart` after copying.

### 4. `destinations` is a list, so the documented two-file install drops the shared entries
- **Where:** `values.yaml:14-19` and `values.schema.json:10-18`
- **What the operator sees:** the comment says to keep shared destinations in `base.yaml`, add site ones in `site.yaml`, and install with `-f base.yaml -f site.yaml`. Helm replaces a list as a whole, so the later file wins. I rendered with a site file and only the site destination was left; `archive` was gone. Reports silently stop reaching the shared archive.
- **Fix:**
  - Make it a map keyed by name, e.g. `destinations: {archive: {url: …}}`, and type each entry in the schema as an object or null.
  - In `configmap.yaml`, build the list with a `range` that skips null entries.
  - Say in the comment that `archive: null` removes an entry.

### 5. Changing the config does not restart the Pods
- **Where:** `deployment.yaml:10-21`
- **What the operator sees:** `config.json` is mounted through `subPath`, so a running container never sees an update, and the Pod template has no checksum. `helm upgrade --set timeZone=Europe/Berlin` (or a changed locale or destination) updates the ConfigMap but leaves every Pod on the old config until something restarts it.
- **Fix:** add `checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") $ | sha256sum }}` to the Pod template's annotations.

### 6. Uninstall or rollback deletes the uploaded plugins
- **Where:** `pvc.yaml:1-4`
- **What the operator sees:** Helm owns the PVC. `helm uninstall` deletes it, and so does `helm rollback` to the previous revision, which has no PVC in its manifest. Plugins added with `kubectl cp` are lost.
- **Fix:** add the annotation `helm.sh/resource-policy: keep` and document it next to `pluginStorage`.

### 7. An unset `pluginStorage.size` produces a PVC the API server rejects
- **Where:** `pvc.yaml:9` and `values.schema.json:19-22`
- **What the operator sees:** with `--set pluginStorage.size=null` the render succeeds with an empty `storage:` field, and the API server then rejects the PVC.
- **Fix:** list `pluginStorage` and `size` in `required` in the schema, or wrap the value in `required "pluginStorage.size must be set"`.

### 8. The old ConfigMap disappears while old Pods may still need it
- **Where:** `configmap.yaml:4`
- **What the operator sees:** the rename deletes `<release>-reports-plugins` during the upgrade. If findings 1 or 3 stall the rollout, an old Pod that restarts or gets rescheduled can't mount its volume and stays in `ContainerCreating`.
- **Fix:** keep the old ConfigMap for one release, or mention it in the release note.

### 9. Value descriptions don't say when to change a value or what goes wrong
- **Where:** `values.yaml:8-24`, `values.schema.json:8-21` and `cmd/reports/main.go:68`
- **What the operator sees:**
  - **`timeZone`:** a wrong value gives CrashLoopBackOff with `unknown time zone`, and the description doesn't say so.
  - **`locale`:** the renderer never checks it, so a typo is accepted silently.
  - **`destinations`:**
    - **Behaviour change:** the renderer now renders and logs only once per destination, so `destinations: []` renders nothing and logs nothing. Before this change it always rendered.
    - **URLs:** they are not validated, either in the schema or in the renderer.
  - **`pluginStorage.size`:** the description doesn't say when it needs to be larger.
- **Fix:**
  - Expand the comments and schema descriptions to cover these cases.
  - Make the renderer log or fail when it has no destinations.

**Already present before this commit:** `deployment.yaml:17` reads `.Values.image.tag`, but the schema types `image` only as `object`. A value like `tag: 1.10` renders as `1.1`. Give `image.tag` the type `"string"` in a separate change.
