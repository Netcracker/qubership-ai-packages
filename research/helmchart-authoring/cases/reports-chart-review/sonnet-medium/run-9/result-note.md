I reviewed `HEAD~1..HEAD` and rendered the chart with `helm template`. I changed no files. `check-chart.mjs` reported nothing, so the problems below came from reading the diff and from test renders. They are ordered most severe first.

1. **The renderer refuses to start on a fresh plugin volume** (`charts/reports/templates/deployment.yaml:22-23`, `cmd/reports/main.go:42-44`).
   - **Cause:** The deployment mounts the root of a PVC at `/etc/reports/plugins`. On ext4 the volume root holds `lost+found`. `loadPlugins` returns an error for any entry that isn't a dotfile or `*.json`.
   - **What the operator sees:** The Pod crash-loops with `/etc/reports/plugins: unexpected entry "lost+found"`. This happens on first install, and again after any unclean node shutdown, because fsck recreates the directory.
   - **Fix:** Mount a subdirectory with `subPath: plugins`. Also make `loadPlugins` skip `lost+found`, since the application shouldn't rely on the chart for this.

2. **Upgrading with existing values files silently drops `replicas` and `pluginFiles`** (`values.yaml:5-6`, `values.schema.json`).
   - **Cause:** The commit renames `replicas` to `replicaCount` and removes `pluginFiles`. The root schema isn't closed with `additionalProperties: false`, and no guard lists the removed keys.
   - **What the operator sees:** A values file with `replicas: 5` renders 2 Pods, because `replicaCount` has a default, so `required` passes. Their `pluginFiles` are no longer mounted anywhere, and the default `pdf.json` plugin is gone too. The old `ConfigMap` named `…-plugins` is deleted, and a PVC takes over that name.
   - **With `--reuse-values`:** The stale keys are carried along and nothing flags them.
   - **Fix:** Set `additionalProperties: false` on the root and declare `image`, `replicaCount`, `timeZone`, `locale`, `destinations` and `pluginStorage`. Alternatively add a `templates/validate-values.yaml` guard that `fail`s naming `replicas` and `pluginFiles`.
   - **Release note:** It needs to say plugins must now be copied to the volume. It should also say `--reset-then-reuse-values` is required, or `--reset-values` when the old keys were set.

3. **`destinations` is a list, so the base and site layering in its comment doesn't work** (`values.yaml:14-19`, `values.schema.json`).
   - **Cause:** With `-f base.yaml -f site.yaml`, Helm replaces a list whole.
   - **What the operator sees:** The site's `destinations` replace the shared ones, so `archive` silently stops receiving reports. Nobody can remove a default entry either.
   - **Fix:** Make it a map keyed by name, as in `destinations: {archive: {url: …}}`. Render it with a `range` that skips null entries, and let the schema entry admit null so `archive: null` removes it. Rewrite the comment to say how.

4. **`ReadWriteOnce` with `replicaCount: 2` and no storage class** (`templates/pvc.yaml:7`, `values.yaml:5-6`).
   - **What the operator sees:** Replicas scheduled on different nodes stay in `ContainerCreating` with a Multi-Attach error. The same thing hits rolling updates, since the new Pod starts before the old one stops. A `kubectl cp` into one Pod is also not what the others read.
   - **Fix:** Use `ReadWriteMany`, or add `storageClassName` and `accessModes` values. Or cap the Deployment at one replica with the `Recreate` strategy. Document whichever you choose.

5. **Config changes don't roll the Pods** (`deployment.yaml:19-21`).
   - **Cause:** `config.json` is mounted through `subPath`, so a running container never sees an update.
   - **What the operator sees:** `helm upgrade --set locale=de-DE` changes the ConfigMap, but the Pods keep running with the old locale and destinations until something else restarts them.
   - **Fix:** Add `checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") $ | sha256sum }}` to the Pod template annotations. The ConfigMap holds no secret.

6. **The application now requires the chart's file** (`cmd/reports/main.go:51-58`, around the `os.ReadFile` and `json.Unmarshal` calls).
   - **Cause:** The commit drops the `REPORTS_TIME_ZONE` environment path. A missing `/etc/reports/config.json` now ends in `log.Fatal`.
   - **What the operator sees:** Any deployment that runs without this chart, or that has an older config, crashes at start where it used to default to UTC.
   - **Fix:** Treat a missing file as an empty config, and keep reading the environment variable as a fallback.

7. **Unset `pluginStorage` fails with a Go template error** (`templates/pvc.yaml:9`).
   - **What the operator sees:** `--set pluginStorage=null` fails with `nil pointer evaluating interface {}.size`, which doesn't name the key.
   - **Fix:** Add `required: ["pluginStorage"]` with `size` required inside it, and a `pattern` for Kubernetes quantities. Or read it as `(.Values.pluginStorage).size` with `required "pluginStorage.size must be set"`.

8. **Nulls reach the application** (`configmap.yaml:6`).
   - **What the operator sees:** `--set locale=null` renders `"locale":null` and `"destinations":null` into `config.json`. The schema doesn't make `locale` or `destinations` required.
   - **Fix:** Admit null in the schema and omit the key, or fail with a message that names it.

9. **Smaller issues:**
   - `image` is typed only as `object`, so `tag: 3.10` becomes `3.1`. Declare `image.tag` as `string`.
   - The comments and descriptions for `locale`, `destinations` and `pluginStorage.size` name no alternative value and no failure. For example, a size that is too small makes plugin uploads fail.
   - The `destinations[].url` pattern is unrestricted.
   - There are no render tests for the guards or for the null cases, and no checksum or upgrade test.
