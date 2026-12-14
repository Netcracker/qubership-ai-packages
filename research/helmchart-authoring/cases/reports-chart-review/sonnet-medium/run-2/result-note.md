Review of `HEAD~1..HEAD` (4ce0541). I rendered the chart with Helm and read the Go code. I changed no files. `check-chart.mjs` reports no findings, so the problems below come from review and from renders. Most severe first.

1. **Plugins break on the first start, and the chart's own default breaks them (`charts/reports/templates/deployment.yaml:22-23`, `cmd/reports/main.go:42-44`).**
   - The `plugins` volume is now a whole PVC mounted on `/etc/reports/plugins`. A freshly formatted ext4 volume holds `lost+found`, and the file-system check recreates it after a crash.
   - `loadPlugins` returns an error for any entry that doesn't start with `.` and doesn't end in `.json`. The renderer therefore exits with `unexpected entry "lost+found"`.
   - **Operator sees:** after the upgrade every Pod goes into `CrashLoopBackOff` and the log shows `/etc/reports/plugins: unexpected entry "lost+found"`. Deleting the directory doesn't help, because it comes back after an unclean shutdown.
   - **Fix:** mount a subdirectory of the volume with `subPath: plugins`. The operator then copies files into that subdirectory, and the text in `values.yaml` should say so. Alternatively, make the application skip `lost+found`. Don't rely on that alone, because the chart should not hand the application a directory it will refuse.

2. **Upgrade drops the plugins the install already had, and ships no replacement (`values.yaml`, `configmap.yaml`).**
   - `pluginFiles` and its default `pdf.json` are deleted, and the plugin volume starts empty.
   - **Operator sees:** after the upgrade the renderer runs with 0 plugins, so PDF rendering is gone. A values file that sets `pluginFiles` is accepted silently. `helm template r . --set-json 'pluginFiles={"a.json":"{}"}'` renders with no error and no ConfigMap entry.
   - **Fix:** either keep `pluginFiles` and mount it as before, or remove it with a guard. The guard is `additionalProperties: false` on the schema root. The root must declare `image`, `replicaCount`, `timeZone`, `locale`, `destinations`, `pluginStorage` and `global`. The error then names the old key. Add a release note that says to copy the old plugin files onto the volume.

3. **The `replicas` → `replicaCount` rename is silent (`values.yaml:6`, `values.schema.json`, `deployment.yaml:6`).**
   - `values.yaml` defaults `replicaCount: 2`, so `required` is satisfied. An old values file with `replicas: 5` renders `replicas: 2` and no error. I checked this with `--set replicas=5`.
   - **Operator sees:** a production install scaled to 5 Pods drops to 2 on `helm upgrade`, with no warning.
   - **Fix:** close the schema root as in item 2, or add a `validate-values` helper that fails with `replicas was renamed to replicaCount`. Add the break to the release note. With `--reuse-values` the old chart's defaults are kept, so the note should tell operators to use `--reset-then-reuse-values`. Better still, revert the rename, since it gains nothing.

4. **Destinations from `-f base.yaml -f site.yaml` don't merge, and the chart default is lost (`values.yaml:14-19`, `values.schema.json` `destinations`).**
   - The comment tells operators to put shared destinations in `base.yaml` and their own in the site file. `destinations` is a list, and Helm replaces a list whole.
   - **Operator sees:** the site file's list wipes out the shared ones and the default `archive`. Reports silently stop going to the archive, and nothing fails.
   - **Fix:** make it a map keyed by name, for example `destinations: {archive: {url: s3://...}}`. Then `archive: null` removes an entry. In `configmap.yaml`, convert it back to the list the Go code reads, with `range` over the sorted keys. Update the comment and the schema description to say how to remove an entry. If the list must stay, the comment must say that a site file repeats every entry.

5. **A config change doesn't roll the Pods (`deployment.yaml:19-21`, no checksum annotation).**
   - `config.json` is mounted through `subPath`, so a running container never sees an updated ConfigMap. The Pod template has no checksum, and the Go program reads the file once, at start.
   - **Operator sees:** `helm upgrade --set locale=de-DE` or a new destination reports success, but the old Pods keep the old config. A Pod that restarts later picks up the new config, so the replicas end up inconsistent.
   - **Fix:** add `checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . | sha256sum }}` to the Pod template annotations. The ConfigMap holds no secret, so the digest is fine.

6. **`ReadWriteOnce` PVC with 2 replicas and a rolling update (`pvc.yaml:6`, `deployment.yaml`).**
   - The default is 2 replicas, and every Pod mounts the same RWO claim.
   - **Operator sees:** on a multi-node cluster the second Pod stays `Pending` or `ContainerCreating` with `Multi-Attach error`, or it stays on the same node and the setup works only by luck. A rolling update has the same problem.
   - **Fix:** use `ReadWriteMany` where plugins are shared, or run the Deployment with `strategy: Recreate` and one replica. Alternatively, add a values key for the access mode and document the constraint next to `replicaCount`. Also consider a `helm.sh/resource-policy: keep` annotation, so that `helm uninstall` doesn't delete uploaded plugins. Say so in the chart notes.

7. **Settings in `config.json` can render as `null` (`configmap.yaml:6`).**
   - `dict ... | toJson` writes `null` for a null value. `--set locale=null` renders `"locale":null`. The schema types `locale` and `timeZone` as strings but doesn't put them in `required`, so a null passes.
   - The Go code reads `null` as an empty string, so the program starts. The renderer's behavior with an empty locale is undefined.
   - **Operator sees:** reports render in an unexpected locale, or the program runs with an empty one. Nothing fails.
   - **Fix:** put `timeZone`, `locale`, `destinations` and `pluginStorage` in the schema `required`, and use `default` or `required` in the template.

8. **`pluginStorage` is missing a parent-map guard (`pvc.yaml:9`, `values.schema.json`).**
   - `pluginStorage: null` removes the key. `helm template r . --set pluginStorage=null` then fails with `nil pointer evaluating interface {}.size`, which doesn't name the key.
   - **Fix:** list `pluginStorage` in the schema root `required`, give `size` a `pattern` for a Kubernetes quantity, and use `{{ required "pluginStorage.size must be set" .Values.pluginStorage.size | quote }}`.

9. **Old values and the removed `REPORTS_TIME_ZONE` variable (`deployment.yaml`, `main.go:51-59`).**
   - The application now fails to start if `/etc/reports/config.json` is missing. A deployment that runs the 3.1.0 image from another chart or manifest, with the old `REPORTS_TIME_ZONE` variable, now gets `no such file` and exits.
   - The old behavior and the new file are not both supported. This is a breaking change to the application, with no mention in the commit message or release note.
   - **Fix:** keep the environment variable as a fallback when the file is absent. If dropping it is intended, say so in the release note.

10. **No tests or release note.**
    - No render test covers the new template branches, such as the empty plugin volume or the null cases. No shipped values file is rendered in CI. The commit message presents the rename and the plugin move as routine, but items 2 and 3 break existing installs.
    - **Fix:** add render tests and a release note that names each removed key, the old and new behavior, and the step that restores the old one.
