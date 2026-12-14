Review of `HEAD~1..HEAD` (4ce0541). I changed no files. I confirmed the Helm behaviour below with `helm template` and `helm lint`. I didn't run the Go binary or a cluster, so the runtime claims come from reading the code.

## Problems, most severe first

### 1. Plugins now live on an ReadWriteOnce volume shared by every replica
- **Where:** `charts/reports/templates/pvc.yaml:7`, `charts/reports/templates/deployment.yaml:27-29`, with `replicas: 2` as the default in `values.yaml`.
- **What the operator sees:**
  - The PVC is `ReadWriteOnce` and the Deployment mounts it in all replicas.
  - On a cluster with several nodes, the second Pod usually lands on a different node. It then sits in `ContainerCreating` with a Multi-Attach or volume-attach error.
  - A rolling update has the same problem, because the new Pod overlaps the old one.
  - If both Pods do start, `kubectl cp` puts a plugin in only the one Pod you target.
  - Pods that can't start also fail the "no more chart releases for plugins" goal.
- **Fix:**
  - Use `ReadWriteMany` with a `storageClassName` value.
  - Or run a single replica with the `Recreate` strategy.
  - Or make the plugin store a StatefulSet with per-Pod volumes, and say that plugins must be copied to each Pod.
  - Make `accessModes` and `storageClass` configurable.

### 2. The shipped plugin disappears and operators' plugins are no longer managed by the chart
- **Where:** `values.yaml` (the `pluginFiles` default `pdf.json` is removed), `configmap.yaml`, `deployment.yaml:28`.
- **What the operator sees:**
  - The new PVC starts empty. The default `pdf.json` is no longer deployed, so the Pod starts with 0 plugins and `pdf` reports silently stop being produced.
  - On upgrade, anything the operator set under `pluginFiles` is silently dropped, because the schema has no `additionalProperties:false`. The old `…-reports-plugins` ConfigMap is deleted and a PVC of the same name replaces it.
  - The Pod doesn't fail on the empty directory, so nothing in the logs says why.
  - `loadPlugins` also returns an error on any non-`.json` entry other than a dotfile. A freshly formatted volume gets a `lost+found` directory, which crashes the Pod with `unexpected entry "lost+found"`. This depends on the storage class and filesystem.
  - `pluginDir` is only read once at startup. A plugin copied in with `kubectl cp` is not picked up until the Pod restarts.
- **Fix:**
  - Seed the volume with an init container or Helm hook from `pluginFiles`, and keep `pluginFiles` supported.
  - Set `fsGroup`, or mount the volume with a `subPath`, so `lost+found` isn't visible.
  - Have `loadPlugins` skip directories or ignore unknown entries instead of failing.
  - Re-scan the directory periodically, or document that a restart is needed.
  - Add a migration note to the chart.

### 3. `replicas` is renamed to `replicaCount` with no compatibility, so overrides are silently ignored
- **Where:** `values.yaml`, `values.schema.json:4-8`, `deployment.yaml:6`.
- **What the operator sees:**
  - Anyone upgrading with `-f values.yaml` that sets `replicas: 5` gets no error. The unknown key is accepted and the Deployment renders with `replicas: 2`. This is a silent scale-down. I reproduced it: `-f` with `replicas: 5` renders `replicas: 2`.
  - `helm upgrade --reuse-values` behaves the same way.
  - Only the `required` entry for `replicaCount` is added, and the chart default satisfies it, so the schema never fails.
- **Fix:**
  - Revert the rename, since it has no functional benefit.
  - Or fall back to the old key with `{{ default .Values.replicaCount .Values.replicas }}`.
  - Or fail with a clear message when the old key is set.
  - Set `additionalProperties: false` in the schema so typos and old keys are caught.

### 4. `destinations` can't be layered across `base.yaml` and `site.yaml` as the `values.yaml` comment says
- **Where:** `values.yaml`, the comment above `destinations`.
- **What the operator sees:**
  - Helm replaces lists instead of merging them. I confirmed this: with `-f base.yaml -f site.yaml`, only the site file's destination appears in `config.json`.
  - The chart default `archive` destination is also dropped as soon as any file sets the key.
  - The shared destinations are silently not delivered to.
- **Fix:**
  - Make `destinations` a map keyed by name, since maps merge across `-f` files, and render it as a list in the template.
  - Or give `base.yaml` and `site.yaml` separate keys (for example `destinations` and `extraDestinations`) and concatenate them with `concat`.
  - Or correct the comment and tell operators to repeat the full list.

### 5. A config change doesn't restart the Pods
- **Where:** `deployment.yaml:18-21`, `deployment.yaml:24-26`, `cmd/reports/main.go:51-58`.
- **What the operator sees:**
  - The config is mounted with `subPath`, so Kubernetes never refreshes it in a running Pod.
  - The binary reads `config.json` only once at startup.
  - There is no `checksum/config` annotation on the Pod template.
  - After `helm upgrade --set timeZone=…`, `locale=…` or a new destination, the ConfigMap changes but the Pods keep running with the old values. That is a silent no-op until someone restarts them.
  - The old `env` setting did roll the Pods, so this is a regression.
- **Fix:** add a `checksum/config` Pod annotation computed from the ConfigMap template. Alternatively, mount the whole ConfigMap directory without `subPath` and re-read the file in the binary.

### 6. Missing values render as JSON `null`, and the schema doesn't catch it
- **Where:** `configmap.yaml:6`, `values.schema.json`, `pvc.yaml:9`.
- **What the operator sees:**
  - `--set timeZone=null` or `--set locale=null` renders `"timeZone":null` and passes schema validation, because only `replicaCount` is required.
  - Go decodes the null as an empty string. `time.LoadLocation("")` returns UTC, so a bad time zone is silently replaced by UTC. Real misspellings crash the Pod at start.
  - `--set pluginStorage=null`, or removing it in an override file, fails `helm template` with `nil pointer evaluating interface {}.size`.
  - The `destinations` URLs are never checked as URLs.
- **Fix:**
  - Mark `timeZone`, `locale`, `destinations` and `pluginStorage` as required in the schema.
  - Give `pluginStorage.size` a pattern.
  - Use `default` or `required` in the templates.

### 7. Rolling the chart out without a version bump or a matching image
- **Where:** `Chart.yaml:5-6`, `values.yaml` (`image.tag: "3.1.0"`).
- **What the operator sees:**
  - The chart still says `version: 3.1.0`, and `image.tag` stays `3.1.0`, which is the tag of the previous release.
  - The old 3.1.0 image doesn't read `config.json`. It still reads `REPORTS_TIME_ZONE`, which the chart no longer sets, so it falls back to UTC. Locale and destinations are ignored.
  - If the tag is retagged to the new binary instead, installs of the old chart break.
  - The chart's behaviour and binary contract changed in an incompatible way (the config source and the removed env var), but the release is not marked.
- **Fix:**
  - Bump both versions (a minor or major bump) and publish a new image tag.
  - Document the upgrade steps in release notes.

### 8. Smaller issues
- **PVC deleted on uninstall:**
  - `pvc.yaml` has no `helm.sh/resource-policy: keep` annotation, so `helm uninstall` deletes every plugin that was uploaded with `kubectl cp`.
  - A Helm-managed PVC also has no lifecycle outside the release, and `kubectl cp` data is not part of the chart.
  - Fix: add the keep annotation, or let operators pass an `existingClaim`.
- **Log lines multiply:**
  - `main.go:68-72` now logs the "rendering due reports" line once per destination each minute. With no destinations it logs nothing.
  - The log no longer shows that rendering is happening when `destinations` is empty.
  - Fix: log one line per tick, then one line per delivery.
- **Destination URL printed in logs:**
  - `main.go:70-71` logs `d.URL` in full, and a URL can carry credentials (for example `https://user:token@host/…`).
  - Fix: log only the name, or redact the user info.
- **Missing validation:**
  - `destinations` and `url` entries aren't validated in `main.go` (empty `url`, duplicate `name`).
  - Even an unknown JSON key is accepted (no `DisallowUnknownFields`).
  - Nothing in this commit actually delivers a report. It only logs.
