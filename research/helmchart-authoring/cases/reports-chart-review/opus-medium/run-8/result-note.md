I reviewed `HEAD~1..HEAD` (commit 4ce0541) and changed no files. I ran `helm template` against the chart, ran the skill's `check-chart.mjs` (no findings) and ran `go vet` (clean). Without a cluster, findings 2, 3 and 5 come from reading the code, not from a live install.

## Problems, most severe first

**1. Renaming `replicas` and removing `pluginFiles` is silent for anyone with an existing values file**
`charts/reports/values.schema.json:2-5`, `charts/reports/values.yaml:6`, `charts/reports/templates/configmap.yaml:6`
- **What the operator sees:** the root of the schema isn't closed, so old keys are still accepted. I rendered a values file with `replicas: 5` and `pluginFiles: {csv.json: …}`. It succeeded with `replicas: 2`, and the plugins were dropped. An upgrade quietly cuts the Pod count and removes every plugin the operator had set, including the default `pdf.json`.
- **With `--reuse-values`:** the upgrade fails for every install, including ones that never set the key, with `at '': missing property 'replicaCount'`. I confirmed this by rendering the new templates with the old chart's defaults.
- **Fix:** add `"additionalProperties": false` to the root of the schema. Declare `global` there, and leave out `replicas` and `pluginFiles` so they fail the render by name. The alternative is a `templates/validate-values.yaml` that `fail`s when either key is set and names its replacement. Add a release note that:
  - says how to move from `pluginFiles` to the new plugin storage;
  - tells `--reuse-values` users to switch to `--reset-then-reuse-values`.

**2. The new plugin volume will make the renderer crash on start**
`charts/reports/templates/deployment.yaml:22-23,28-30`, with `cmd/reports/main.go:37-44`
- **What the operator sees:** the PVC's root is mounted directly at `/etc/reports/plugins`. A freshly formatted ext4 volume contains `lost+found`, and the file-system check after an unclean shutdown creates it again. `loadPlugins` rejects any entry that doesn't end in `.json`, so it stops with `/etc/reports/plugins: unexpected entry "lost+found"` and the Pod goes into CrashLoopBackOff.
- **Knock-on effect:** `kubectl cp` needs a running container, so the workflow the commit message describes (adding a plugin with `kubectl cp`) can't even start.
- **Fix:** mount a subdirectory of the volume with `subPath: plugins`. Don't make `loadPlugins` tolerate `lost+found` as a workaround.

**3. A `ReadWriteOnce` volume shared by two replicas**
`charts/reports/templates/pvc.yaml:6`, against `values.yaml:6` (`replicaCount: 2`)
- **What the operator sees:** with the default two replicas, a Pod scheduled on a different node stays in `ContainerCreating` with a `Multi-Attach error`. A RollingUpdate across nodes hits the same problem. A `kubectl cp` into one Pod also doesn't reach the others unless they share the volume.
- **Fix:** do one of these:
  - use `ReadWriteMany` and let the operator set the storage class;
  - limit the chart to one replica with the `Recreate` strategy;
  - keep plugins in a ConfigMap keyed by file name, which avoids findings 2 and 3 entirely.

**4. The documented base-plus-site layout for `destinations` drops the base destinations**
`charts/reports/values.yaml:14-19`, `values.schema.json:10-18`
- **What the operator sees:** the comment tells operators to install with `-f base.yaml -f site.yaml`, but Helm replaces a list as a whole. My render with that pair gave `"destinations":[{"name":"site1",…}]`. The shared `archive` destination is gone, and reports silently stop going there.
- **Fix:** make `destinations` a map keyed by name, such as `destinations: {archive: {url: s3://reports-archive/}}`.
  - Build the JSON with a `range` that skips entries set to null (`kindIs "invalid"`), so `archive: null` removes a default.
  - Allow null for an entry in the schema.
  - Document in the comment and the schema description how to remove an entry.

**5. Changing the config doesn't restart the Pods anymore**
`charts/reports/templates/deployment.yaml:10-13,19-21`
- **What the operator sees:** before this change, `timeZone` was an `env` value on the Pod template, so changing it rolled the Pods. Now the config is a ConfigMap mounted through `subPath`, which is never refreshed, and the program reads it only at start. On upgrade, a change to `timeZone`, `locale` or `destinations` updates the ConfigMap and nothing else. The Pods keep the old settings until someone restarts them by hand.
- **Fix:** add this annotation to the Pod template:
  `checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") $ | sha256sum }}`

**6. `pluginStorage` set to null, or missing, fails or renders an invalid claim**
`charts/reports/templates/pvc.yaml:9`
- **What the operator sees:**
  - `--set pluginStorage=null` stops the render with `nil pointer evaluating interface {}.size`, which doesn't say which key to fix.
  - `--set pluginStorage.size=null` renders an empty `storage:`, which the API server rejects at install.
- **Fix:** use `{{ required "pluginStorage.size must be set" (.Values.pluginStorage).size | quote }}`. In the schema, list `pluginStorage` and `size` in `required` and give the object `additionalProperties: false`. Add render tests that set each one to null.

**7. The program now needs `config.json` and lost its built-in defaults**
`cmd/reports/main.go:51-58`
- **What the operator sees:** before, a missing `REPORTS_TIME_ZONE` fell back to UTC. Now, running the program without the chart's ConfigMap exits immediately with `open /etc/reports/config.json: no such file or directory`.
- **Empty `destinations`:** with the list empty or null, the loop at line 68 does nothing at all. The program logs nothing and gives no sign that it is idle.
- **Fix:** treat a missing file as an empty config, with UTC as the default time zone. Log a warning, or refuse to start, when no destinations are configured.

**8. The values comments and schema descriptions describe behaviour the chart doesn't have**
`charts/reports/values.yaml:21-22`, `values.schema.json:19-22`
- **The plugin comment:** it says an operator adds a plugin "with `kubectl cp` instead of a chart release". But `loadPlugins` runs only at start (`main.go:63`), so a copied plugin does nothing until the Pod restarts.
- **The uninstall gap:** nothing tells the operator that `helm uninstall` deletes the PVC, and with it every uploaded plugin. A `helm.sh/resource-policy: keep` annotation would prevent that.
- **Missing schema text:** `pluginStorage` has no description, and the schema says nothing about what happens when `size` is reduced (the API server rejects shrinking a PVC, so the upgrade fails).
- **Fix:** document all of these. For the plugin comment, say that the operator should then run `kubectl rollout restart`.

**9. Not introduced by this commit**
`charts/reports/templates/deployment.yaml:17` reads `.Values.image.repository` and `.Values.image.tag` without parentheses. If they're unset it renders `<nil>`, and it doesn't fall back to `.Chart.AppVersion` for the tag. It should go in a separate issue rather than be fixed in this change.

## Missing tests
None of these changes has a render test. Worth adding:
- the old keys `replicas` and `pluginFiles` failing the render;
- two values files merged, checking that both sets of destinations survive;
- `pluginStorage.size` set to null;
- the checksum annotation changing when `timeZone` changes.
