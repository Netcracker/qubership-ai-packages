I found 10 problems in `HEAD~1..HEAD`. Problems 1–3 break installs outright, 4–6 silently change what operators get, and 7–10 are gaps in the values and their documentation.

**How I checked:** I rendered both commits with `helm template` and ran the skill's `check-chart.mjs`, which found nothing on either commit (exit 0). `go build ./...` passes. I changed no files. There's no cluster, so the runtime effects below (attach, mount and crash behaviour) are worked out from the manifests and from `main.go`, not observed.

### 1. The plugin volume is mounted at the root of a disk, so the Pod fails on every start
- **Where:** `charts/reports/templates/deployment.yaml:22-23` with `cmd/reports/main.go:31-45`
- **What the operator sees:** A new ext4 volume always has a `lost+found` directory at its root. `loadPlugins` skips only names starting with a dot and rejects anything that doesn't end in `.json`. So the renderer exits with `/etc/reports/plugins: unexpected entry "lost+found"` and goes into CrashLoopBackOff, on a fresh install and on every upgrade. Deleting the directory doesn't help: the file-system check after an unclean shutdown creates it again.
- **Fix:** mount a subdirectory of the volume: `subPath: plugins` on the `plugins` mount.

### 2. A ReadWriteOnce volume is shared by 2 replicas and a rolling update
- **Where:** `charts/reports/templates/pvc.yaml:6`, `values.yaml:6` (`replicaCount: 2`)
- **What the operator sees:** Only Pods on the node that holds the volume can start. A replica scheduled on another node, or the new Pod of a rolling update, waits in `ContainerCreating` with a `Multi-Attach error`. Also, `kubectl cp` reaches only the Pod it targets, and plugins are read only once at start. So "add a plugin with `kubectl cp` instead of a release" also needs a Pod restart, and the commit message doesn't say so.
- **Fix:** do one of these:
  - Use `ReadWriteMany` and a configurable `storageClassName`.
  - Keep plugins in the chart and roll the Pods on change.
  - Limit the chart to 1 replica with `strategy: Recreate`, and document that.

  In every case, document that the Pods need a restart after a plugin is added.

### 3. Upgrading with `--reuse-values` fails for every install
- **Where:** `values.schema.json:4`
- **What the operator sees:** `--reuse-values` renders the new templates with the old chart's defaults, which have `replicas` and no `replicaCount`. The upgrade then fails with `at '': missing property 'replicaCount'`. I reproduced this by rendering the new chart with the old `values.yaml`.
- **Fix:** add a release note telling operators to upgrade with `--reset-then-reuse-values`, or with `--reset-values` plus their corrected values files.

### 4. Removed keys `replicas` and `pluginFiles` are silently ignored
- **Where:** `values.schema.json:2-4` (the root object has no `additionalProperties: false`)
- **What the operator sees:** A values file with `replicas: 5` renders `replicas: 2` with no error (reproduced). An install scaled to 5 drops to 2 on upgrade. A `pluginFiles` entry is accepted and does nothing.
- **Fix:** close the root with `"additionalProperties": false` (and declare `global`). Or add a `templates/validate-values.yaml` guard that `fail`s naming `replicas` and its replacement `replicaCount`, and naming `pluginFiles` with the new way to add plugins. Add a render test that expects the failure. Mention both keys in the release note.

### 5. Upgrading removes the bundled `pdf.json` plugin
- **Where:** `values.yaml` (`pluginFiles` deleted), `templates/configmap.yaml`
- **What the operator sees:** Every install that relied on the default gets an empty plugin volume. The renderer logs `0 plugins`, and PDF output stops without any error.
- **Fix:** seed the volume with the default plugins, for example with an init container that copies shipped descriptors when they're missing. Otherwise, call it a breaking change in the release note with the manual step to restore `pdf.json`.

### 6. Config changes no longer restart the Pods
- **Where:** `templates/deployment.yaml:18-21` (no `checksum/config` annotation)
- **What the operator sees:** Before, `timeZone` was an `env` value in the Pod template, so changing it rolled the Pods. Now `config.json` is mounted through `subPath` and read only at start. After `helm upgrade` with a new `timeZone`, `locale` or `destinations`, the running Pods keep the old settings. A Pod that restarts later picks up the new ones, so replicas run with different settings.
- **Fix:** add `checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") $ | sha256sum }}` under `spec.template.metadata.annotations`.

### 7. `destinations` is a list, so the documented `-f base.yaml -f site.yaml` setup loses the shared entries
- **Where:** `values.yaml:14-19`, `values.schema.json:9-17`
- **What the operator sees:** Helm replaces a list whole when a later file sets it. Rendering with `-f base.yaml -f site.yaml` produced only the site's destination (reproduced). The archive destination is gone, and nothing reports it. The comment tells operators to use exactly this layering.
- **Fix:** make `destinations` a map keyed by name (`archive: {url: ...}`). Admit `null` per entry so an operator can remove one. Render it with a `range` that skips null entries into the JSON list. Update the comment and description to explain how to remove an entry. Order doesn't matter here, so a map fits.

### 8. `pluginStorage: null` crashes the render with a nil-pointer error that doesn't name the key
- **Where:** `templates/pvc.yaml:9`
- **What the operator sees:** `--set pluginStorage=null` fails with `nil pointer evaluating interface {}.size` (reproduced).
- **Fix:** `{{ required "pluginStorage.size must be set" (.Values.pluginStorage).size | quote }}`. In the schema, list `pluginStorage` and `size` in `required` and give `size` a quantity `pattern`.

### 9. Uninstalling deletes the plugins operators uploaded
- **Where:** `templates/pvc.yaml:3-4`
- **What the operator sees:** The PVC belongs to the release. `helm uninstall`, or a reinstall, deletes it along with every plugin added by `kubectl cp`, which no values file can restore.
- **Fix:** add `helm.sh/resource-policy: keep`, or allow an existing claim (`pluginStorage.existingClaim`). Document whichever you choose.

### 10. Descriptions don't say when to change a value or what a wrong one causes, and the app now needs the chart's file
- **Where:** `values.yaml` / `values.schema.json` for `timeZone`, `locale`, `destinations[].url`, `pluginStorage.size`; and `cmd/reports/main.go:51-54`
- **What the operator sees:**
  - An invalid `timeZone` passes the schema and crash-loops the Pod with `unknown time zone`. Nothing documents that.
  - Nothing checks `url`: a missing `?`/`#` restriction or a bad scheme is only found when a report is delivered.
  - With no destinations, the loop logs nothing and renders nothing, and that isn't explained either.
  - The binary used to run with no setup, falling back to UTC when `REPORTS_TIME_ZONE` was unset. Now it exits if `/etc/reports/config.json` is missing, which breaks anyone running it without the chart.
- **Fix:**
  - Each description should name when to change the value and the symptom of a wrong one.
  - Add a schema `pattern`/`format` for `url` and `"additionalProperties": false` on destination items.
  - In the app, treat a missing config file as defaults, or keep reading `REPORTS_TIME_ZONE` as a fallback.

**Pre-existing, not introduced by this commit:** `image.tag` isn't typed `string` in the schema, so `tag: 3.10` would render as `3.1`. That's worth an issue, not a fix in this change.
