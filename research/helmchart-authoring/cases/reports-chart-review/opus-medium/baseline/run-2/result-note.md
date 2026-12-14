I found 8 problems. Four of them break or silently degrade a running install.

**How I checked:** no cluster was available, so I rendered the chart with `helm template` using the defaults, a values file from the old chart, and `-f base.yaml -f site.yaml`. I also ran the new `loadPlugins` against a plugin directory that contains `lost+found`. I changed nothing in the repository. Scratch files are in `/private/tmp/claude-501/-private-var-folders-hq-dhvxggnd1gv0fpmt8lg8xzkc0000gn-T-run-skill-case-h9s568jq-session/e699a072-e8c2-4788-81bd-25a5705962b5/scratchpad`.

### 1. Pods crash when the plugin volume has a `lost+found` directory
- **Where:** `cmd/reports/main.go:42-43` together with `charts/reports/templates/pvc.yaml`.
- **What the operator sees:** most block-backed volumes are formatted ext4, which creates `lost+found` at the root of the volume. `loadPlugins` skips only names starting with a dot and rejects anything else that isn't `*.json`. It calls `log.Fatal`, so the pod logs `unexpected entry "lost+found"` and goes into CrashLoopBackOff on a fresh install. I reproduced this locally: the program exits with status 1. Because the pod never stays up, the operator also can't use the advertised `kubectl cp` to add a plugin.
- **Fix:** skip directories (`e.IsDir()`), or at least `lost+found`, instead of failing on them. Also mount the plugins at a subdirectory of the volume (`subPath: plugins`) so filesystem metadata never shows up there.

### 2. The chart still deploys the old 3.1.0 image, which ignores the new config
- **Where:** `charts/reports/values.yaml:3` (`tag: "3.1.0"`) and `charts/reports/Chart.yaml:5-6` (`version`/`appVersion` 3.1.0).
- **What the operator sees:** the `3.1.0` image was built at `cdec6f0`. That binary reads `REPORTS_TIME_ZONE`, which this commit stopped setting, and never reads `config.json`. So the configured `timeZone`, `locale` and `destinations` are silently ignored, and schedules run in UTC. On top of that, the old binary hits the same `lost+found` crash from problem 1.
  - The chart also keeps version 3.1.0 even though its content has changed and it breaks compatibility. Two different charts now share one version number.
- **Fix:** release a new image and point `image.tag` and `appVersion` at it. Bump the chart version to a new major, 4.0.0, because of problems 4 and 5.

### 3. A ReadWriteOnce volume shared by 2 replicas
- **Where:** `charts/reports/templates/pvc.yaml:6` with `deployment.yaml:6` (default `replicaCount: 2`).
- **What the operator sees:** if the second pod lands on a different node, it stays in `ContainerCreating` with a `Multi-Attach error`. Rolling updates can hang the same way.
- **Fix:** make the access mode configurable and default it to `ReadWriteMany`, or say in the docs that RWO requires 1 replica. A better option is to drop the volume: ship plugins in the image or a ConfigMap, or fetch them with an init container.

### 4. Upgrading loses the existing plugins, and uninstalling deletes uploaded ones
- **Where:** `values.yaml:21-23`, `configmap.yaml` (the `pluginFiles` handling was removed), and `pvc.yaml:1-4`.
- **What the operator sees:**
  - **Plugins disappear on upgrade.** The old `<release>-reports-plugins` ConfigMap, holding `pdf.json` and any `pluginFiles` the operator set, is deleted. A PVC with the same name is created empty, so the renderer comes up with 0 plugins.
  - **Old `pluginFiles` values do nothing.** The schema has no `additionalProperties: false`, so they are dropped with no error.
  - **Uploads need a restart.** Plugins are read only at startup, so a file added with `kubectl cp` does nothing until the pod restarts. `kubectl cp` also needs `tar` in the image.
  - **Uninstall deletes the plugins.** The PVC has no `helm.sh/resource-policy: keep` annotation, so `helm uninstall` deletes it along with every uploaded plugin.
  - **Storage can't be fully configured.** There is no `storageClassName` value.
- **Fix:**
  - Keep `pluginFiles` working, for example by seeding the volume from it with an init container, or keep the ConfigMap path alongside the volume.
  - Fail rendering when `pluginFiles` is still set.
  - Annotate the PVC with `keep` and add a `storageClassName` value.
  - Document that a restart is needed after adding a plugin.

### 5. Renaming `replicas` to `replicaCount` silently resets the replica count
- **Where:** `deployment.yaml:6`, `values.schema.json:4,7`, `values.yaml:6`.
- **What the operator sees:**
  - **Scale-down.** An operator whose values file or `--set` uses `replicas: 10` gets 2 replicas with no warning. I rendered `-f` with `replicas: 5` and got `replicas: 2`.
  - **`--reuse-values` fails.** That flag carries over the old release's values, so the upgrade fails with `missing property 'replicaCount'`. I simulated this with the old values, not against a cluster. Even if that check passed, `pluginStorage.size` would be missing.
- **Fix:** keep the `replicas` name, or accept both:
  ```
  {{ .Values.replicaCount | default .Values.replicas }}
  ```
  Add a `fail` with a migration message when `replicas` is set, add `"additionalProperties": false` to the schema, and document the change in the major-version release notes.

### 6. Config changes no longer restart the pods
- **Where:** `deployment.yaml:19-21` (ConfigMap mounted via `subPath`, no checksum annotation).
- **What the operator sees:** before this commit, changing `timeZone` changed the pod's environment, which triggered a rollout. Now `helm upgrade` with a new `timeZone`, `locale` or `destinations` updates only the ConfigMap. Pods keep running with the old settings indefinitely, because `subPath` mounts never update and the binary reads the file only once.
- **Fix:** add the following to the pod template's annotations:
  ```
  checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . | sha256sum }}
  ```

### 7. `-f base.yaml -f site.yaml` replaces the destinations instead of adding to them
- **Where:** `values.yaml:14-19`.
- **What the operator sees:** Helm replaces lists; it doesn't merge them. A site that follows the documented workflow loses every shared destination, including `archive`, and delivers only to its own. I confirmed this: the rendered `config.json` contains only the site's destination.
- **Fix:** model destinations as a map keyed by name, for example `destinations: {archive: {url: ...}}`, which Helm merges across files. Convert it to a list in the template, and update the schema and comment to match.

### 8. With no destinations, nothing renders and nothing is logged
- **Where:** `cmd/reports/main.go:67-71`.
- **What the operator sees:** with `destinations: []`, or a value file that overrides it to empty, the loop does nothing every minute and logs nothing. Before this change, the renderer always ran.
- **Fix:** at startup, fail or warn loudly when `len(c.Destinations) == 0`, and add `"minItems": 1` to the schema. Also add `required` for `timeZone`, `locale`, `destinations` and `pluginStorage` so missing values fail at install time rather than in the pod.
