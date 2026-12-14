I reviewed `HEAD~1..HEAD` and rendered the chart with `helm template` to check the findings below. I didn't change any files. I couldn't test anything that needs a cluster, so the scheduling, volume and rollout findings come from reading the templates and Go code.

## Problems, most severe first

### 1. A new pod with the old 3.1.0 image silently falls back to UTC
- **Where:** `charts/reports/templates/deployment.yaml:17-21`, `values.yaml:3`, `Chart.yaml`.
- **Observed:** The commit removes the `REPORTS_TIME_ZONE` env var, but `image.tag` is still `3.1.0`, and `Chart.yaml` `version` and `appVersion` are unchanged. The old image doesn't read `config.json`. It reads an unset env var, and `time.LoadLocation("")` returns UTC. The upgrade succeeds and the pods run. Schedules then fire in UTC instead of the configured zone, with no error. The new image does the opposite. It calls `log.Fatal` and crash-loops if `/etc/reports/config.json` is missing.
- **Fix:** Bump the image tag, `appVersion` and chart `version` together with this change. Ideally keep `REPORTS_TIME_ZONE` as a fallback in `main.go` for one release.

### 2. The renamed `replicas` is silently ignored, so upgrades reset the replica count
- **Where:** `deployment.yaml:6`, `values.schema.json`, `values.yaml:6`.
- **Observed:** An operator whose values file or `--set` uses `replicas: 5` upgrades and gets 2 pods. I confirmed that `--set replicas=5` renders `replicas: 2`. The schema has no `additionalProperties: false`, and the new `values.yaml` default satisfies `required: ["replicaCount"]`, so nothing warns about the old key.
- **Fix:** Don't rename. If the rename stays, accept both keys with `{{ .Values.replicaCount | default .Values.replicas }}` for a release and add a deprecation note. Also set `additionalProperties: false` on the schema root so stale keys fail loudly.

### 3. Configuration changes don't restart the pods
- **Where:** `deployment.yaml:19-21` and `configmap.yaml:6`.
- **Observed:** The settings used to be an env var, so changing one rolled the Deployment. Now they live in a ConfigMap mounted with `subPath`, and kubelet never refreshes `subPath` mounts. The pod template also has no checksum annotation. `helm upgrade --set timeZone=Europe/Berlin` updates the ConfigMap and the pods keep running with the old zone, locale and destinations until someone runs a manual restart. The Go code reads the file only once, at startup.
- **Fix:** Add `checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . | sha256sum }}` to the pod template annotations. Alternatively, mount the whole ConfigMap directory without `subPath`.

### 4. Existing plugins are removed, and the plugin volume is empty on upgrade
- **Where:** `configmap.yaml` (old plugins ConfigMap removed), `values.yaml:21-24`, `deployment.yaml:28-30`.
- **Observed:** `pluginFiles` and its default `pdf.json` are gone. The `<release>-reports-plugins` name now belongs to a new, empty PVC, and the old ConfigMap is deleted. After the upgrade the renderer runs with 0 plugins until an operator runs `kubectl cp`. Any site that set `pluginFiles` has it silently ignored. This is the same failure as #2.
- **Fix:** Keep `pluginFiles` and seed the volume from it, for example with an initContainer. Or document and automate the migration.

### 5. `lost+found` on a fresh volume makes the renderer crash at startup
- **Where:** `cmd/reports/main.go:37-45`, `pvc.yaml`.
- **Observed:** `loadPlugins` returns an error for any entry that doesn't start with `.` and doesn't end in `.json`. Many provisioners format new volumes as ext4, which puts `lost+found` in the root of the mount. Startup then fails with `unexpected entry "lost+found"` and the pod goes into CrashLoopBackOff. Any stray file an operator copies in has the same effect.
- **Fix:** Skip non-`.json` entries with a warning instead of failing. At the least, ignore directories and `lost+found`. Or mount a subdirectory with `subPath: plugins`.

### 6. A ReadWriteOnce volume shared by 2 replicas
- **Where:** `pvc.yaml:7`, `values.yaml:6` (default 2 replicas), `deployment.yaml:28-30`.
- **Observed:** On a multi-node cluster the second pod is often scheduled on a different node. It then stays Pending or ContainerCreating with a `Multi-Attach error`. Even when both pods land on one node, `kubectl cp` to one pod's path changes the one shared volume, but the other pod only picks up the plugin after a restart because plugins are read once at startup. A rolling update can hit the same Multi-Attach error when the new pod is scheduled on a different node.
- **Fix:** Use a ReadWriteMany class, or a StatefulSet with `volumeClaimTemplates`. Or force one replica and `strategy: Recreate`. Make `accessModes` and `storageClassName` configurable.

### 7. The comment promises that destinations are added, but Helm replaces lists
- **Where:** `values.yaml:14-19`, `configmap.yaml:6`.
- **Observed:** I rendered `-f base.yaml -f site.yaml` and got only the site destination in `config.json`. The base destination is gone. A site that follows the comment loses the shared destination, so reports stop going to it, with no error. The chart's default `archive` destination is dropped the same way.
- **Fix:** Make `destinations` a map keyed by name, which Helm merges. Or split it into `baseDestinations` and `extraDestinations` and concatenate them in the template. Either way, correct the comment.

### 8. Smaller issues
- **PVC lifecycle:** `pvc.yaml` has no `helm.sh/resource-policy: keep` annotation. `helm uninstall` deletes the PVC and every plugin an operator uploaded. Because the plugins no longer come from values, they can't be recovered from the chart. `pluginStorage.size` also has no `required` entry in the schema and no `storageClassName` option.
- **Schema looseness:**
  - `destinations[].url` is only checked as a string, so a malformed URL passes `helm lint` and only shows up in the logs.
  - `locale` is not validated.
  - `main.go` also never checks that `locale` or the destinations are non-empty.
- **Logging:** The tick loop logs once per destination per minute. With no destinations configured it logs nothing, so "rendering due reports" disappears from the logs entirely. That looks like an outage.
