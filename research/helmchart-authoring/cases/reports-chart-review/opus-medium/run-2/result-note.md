I reviewed `HEAD~1..HEAD` (4ce0541) and changed no files. I checked the findings below with `helm template` (v4). `check-chart.mjs` from the skill found nothing: the quoting and YAML typing are correct. The problems are in what the chart now means for an install or upgrade.

## Findings, most severe first

### 1. The chart deploys the old 3.1.0 image, which never reads `config.json`
**`charts/reports/values.yaml:3`, `charts/reports/Chart.yaml:5-6`**

The templates now rely on the new binary. They drop `REPORTS_TIME_ZONE` and mount `/etc/reports/config.json` instead. But `image.tag` is still `"3.1.0"`, the release before this commit, and that binary only reads `os.Getenv("REPORTS_TIME_ZONE")`.

- **What the operator sees:** after the upgrade, Pods are Running with no error, but schedules silently use UTC. `timeZone`, `locale` and `destinations` have no effect.
- **Also:** `Chart.yaml` stays at `version: 3.1.0` despite the breaking value changes. The repository could publish different content under an existing chart version.
- **Fix:** bump `appVersion` and `image.tag` to the release that contains this `main.go`. Bump the chart to a new major version (4.0.0), because of findings 2 and 3.

### 2. Renaming `replicas` and removing `pluginFiles` silently ignores existing values files
**`values.schema.json:3-5` (root not closed), `templates/deployment.yaml:6`**

I rendered a values file containing `replicas: 5` and `pluginFiles: {csv.json: ...}`. It succeeds with `replicas: 2`, and the plugin disappears without any error.

- **What the operator sees:** after `helm upgrade -f their-values.yaml`, the replica count falls to 2 and their plugin descriptors are gone.
- **With `--reuse-values`:** the stored values have `replicas` and no `replicaCount`, so the `required: ["replicaCount"]` schema check is expected to fail every reuse-values upgrade. I couldn't run an upgrade without a cluster, so this is not verified.
- **Fix:**
  - Add `"additionalProperties": false` at the root. Also declare `global` there, so `-f` and `--set global...` still work.
  - Alternatively, add a `templates/validate-values.yaml` guard that `fail`s naming `replicas` (replaced by `replicaCount`) and `pluginFiles` (replaced by the plugin volume).
  - Add a render test for each, and a release note that says to use `--reset-then-reuse-values`.

### 3. Pods crash on a fresh install because of `lost+found` on the plugin PVC
**`templates/deployment.yaml:22-23,28-30`**

The PVC is mounted at the root of `/etc/reports/plugins`. On an ext4-backed volume the root contains `lost+found`. `loadPlugins` (`main.go:42-43`) rejects any entry that isn't `*.json` and doesn't start with a dot, so it fails with `unexpected entry "lost+found"`.

- **What the operator sees:** CrashLoopBackOff. Deleting `lost+found` doesn't help for long, because fsck recreates it after an unclean shutdown.
- **Fix:** add `subPath: plugins` to the PVC mount. The `kubectl cp` instructions then target the same path inside the container.

### 4. Upgrading loses existing plugins; new plugins only load on restart
**`values.yaml:21-24`, `templates/pvc.yaml`, `main.go:63`**

- **Plugins lost:** the new PVC starts empty. The default `pdf.json` and any `pluginFiles` an operator had are not carried over, so after the upgrade the renderer runs with 0 plugins.
- **No reload:** `loadPlugins` runs once at startup, so a file added with `kubectl cp` does nothing until the Pod restarts. The values comment ("adds one with kubectl cp") doesn't mention this.
- **Fix:**
  - Seed the volume, for example with an init container that copies the bundled defaults when the volume is empty, or ship the defaults in the image.
  - Document the migration in the release note.
  - Have the comment say to run `kubectl rollout restart` after copying a plugin.

### 5. Two replicas share a `ReadWriteOnce` PVC
**`templates/pvc.yaml:6` with `replicaCount: 2`**

- **What the operator sees:** with the default values, a second Pod scheduled on another node stays in `ContainerCreating` with a `Multi-Attach error`. Rolling updates can stall the same way.
- **Which Pod gets the file:** `kubectl cp` into one Pod only works if both Pods share the node.
- **Fix:** use `ReadWriteMany` (or make the access mode configurable and document that it needs RWX storage), or default to 1 replica.
- **Also:** add `helm.sh/resource-policy: keep`. Without it, `helm uninstall` deletes the operator's uploaded plugins.

### 6. `destinations` is a list, so the documented base + site layering drops the shared destinations
**`values.yaml:14-19`, `values.schema.json:10-18`**

The comment tells operators to keep shared destinations in `base.yaml`, add their own in `site.yaml`, and install with `-f base.yaml -f site.yaml`. Helm replaces a list as a whole. I rendered that exact pair, and `config.json` contains only the site entry; `archive` is gone.

- **What the operator sees:** reports are no longer delivered to the shared archive, with no error.
- **Fix:** make `destinations` a map keyed by name, for example `destinations: {archive: {url: s3://reports-archive/}}`. Range over it in the template to build the JSON list. Have the comment and schema say that an entry is removed with `name: null`.

### 7. Changing the config no longer restarts the Pods
**`templates/deployment.yaml:10-21`**

Before this commit, `timeZone` was an env var in the Pod template, so changing it triggered a rollout. Now `config.json` is mounted through `subPath` and read only at startup. Rendering with `--set timeZone=Europe/Berlin` produces an identical Deployment.

- **What the operator sees:** `helm upgrade --set timeZone=...` (or a destination change) updates the ConfigMap, but running Pods keep the old settings. A Pod that later restarts picks up the new config, so replicas can disagree.
- **Fix:** add `checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . | sha256sum }}` under `spec.template.metadata.annotations`.

### 8. `pluginStorage` has no guard
**`templates/pvc.yaml:9`, `values.schema.json:19-22`**

- `--set pluginStorage=null` fails with `nil pointer evaluating interface {}.size`, which doesn't name the key well.
- `pluginStorage.size=null` renders `storage:` with no value, and the API server then rejects the PVC.
- **Fix:** add `"required": ["pluginStorage"]` at the root and `"required": ["size"]` inside `pluginStorage`. Alternatively, use `required "pluginStorage.size must be set"` in the template. Add a null render test for each.

### 9. Minor points
- **No destination check in the app:** `main.go:68` does nothing when `destinations` is empty, and doesn't validate `url`. An install with `destinations: []` runs and delivers nothing, with no log line. Log a warning at startup, or reject an empty list if delivery is required.
- **Path written in two places:** `/etc/reports/config.json` appears both in `main.go:15` and in `deployment.yaml:20`. Pass the path to the binary (a flag or env var rendered from the same template value) so the two can't drift.
- **No tests:** the commit adds no render tests for the new keys, the removed keys or the null cases.
