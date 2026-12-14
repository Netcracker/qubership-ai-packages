I reviewed `HEAD~1..HEAD` and rendered the chart with `helm template`. I changed no files. `check-chart.mjs` reported nothing, so every finding below comes from reading the diff and from renders. The line numbers come from the diff and are approximate.

## Findings, most severe first

**1. The plugin volume's root holds `lost+found`, which makes the renderer crash at start.**
- **Where:** `charts/reports/templates/deployment.yaml:24-25` (the `plugins` mount) and `cmd/reports/main.go:42-44`.
- **Cause:** The PVC is mounted whole at `/etc/reports/plugins`, and `loadPlugins` returns an error for any entry that doesn't start with `.` or end in `.json`. A fresh ext4 volume contains `lost+found`, and the file-system check recreates it after an unclean shutdown. `loadPlugins` returns `unexpected entry "lost+found"`, and `log.Fatal` exits.
- **What the operator sees:** The Pod goes to `CrashLoopBackOff` on first install, or right after a node crash. The log says `/etc/reports/plugins: unexpected entry "lost+found"`.
- **Fix:** Mount a subdirectory of the volume with `subPath: plugins`. Alternatively, make the loader skip `lost+found`, but the mount fix is the real one, because other files an operator copies in would hit the same check.

**2. An upgrade drops the shipped plugin, and the volume starts empty.**
- **Where:** `configmap.yaml` (the removed `pluginFiles` range), `values.yaml`, and `pvc.yaml`.
- **Cause:** `pdf.json` used to come from the ConfigMap. The new PVC is empty, and nothing seeds it.
- **What the operator sees:** After `helm upgrade`, the Pod runs with 0 plugins, and the PDF reports silently stop working. A values file that still sets `pluginFiles` is accepted and ignored (finding 4).
- **Fix:** Seed the default plugin with an init container or a hook Job, or keep a ConfigMap for chart-shipped plugins. State the migration step in the release note.

**3. A new PVC with `ReadWriteOnce` conflicts with `replicaCount: 2`, and nothing protects the data.**
- **Where:** `pvc.yaml:6-9`.
- **Cause:** The volume is `ReadWriteOnce`, and the Deployment has 2 replicas with the default rolling update. It sets no `storageClassName` and no way to choose an access mode. There is no `helm.sh/resource-policy: keep` annotation.
- **What the operator sees:**
  - The second Pod gets stuck in `ContainerCreating` with a Multi-Attach error when the scheduler puts it on another node. Rollouts can hang the same way.
  - `helm uninstall` deletes the PVC and every plugin the operator copied in with `kubectl cp`.
  - Because plugins are no longer in the chart, nothing in a release can restore them.
- **Fix:**
  - Add `pluginStorage.accessMode` and `pluginStorage.storageClass` to the values, with `ReadWriteMany` as the documented choice for more than one replica.
  - Add `pluginStorage.existingClaim` and `pluginStorage.enabled` options.
  - Annotate the PVC with `helm.sh/resource-policy: keep`.
  - Or use a StatefulSet if each replica should have its own volume.

**4. Renamed and removed keys are silently ignored.**
- **Where:** `values.schema.json:3-10` (the root is not closed) and `values.yaml`.
- **Cause:** `replicas` became `replicaCount`, and `pluginFiles` was removed. Neither is guarded.
- **What the operator sees:** I rendered an old values file with `replicas: 5` and `pluginFiles`. It produced `replicas: 2` and no plugins, with no error. An install that upgrades with its old values files silently drops to 2 replicas.
- **Fix:**
  - Set `additionalProperties: false` on the root.
  - Declare `global`, and `tags` if any dependency uses it.
  - Or add a `validate-values.yaml` guard that fails naming `replicas` and `pluginFiles` and their replacements.
  - The release note should say to use `--reset-then-reuse-values`, or `--reset-values` with corrected files. Plain `--reuse-values` keeps the old `replicas` and then fails on the missing `replicaCount`.
  - Better still, don't rename `replicas` at all. The rename gains nothing and costs every operator an edit.

**5. `destinations` is a list, so layering values files loses entries, and the comment is wrong.**
- **Where:** `values.yaml:14-19` and the schema `destinations` (`type: array`).
- **Cause:** The comment says to keep shared destinations in `base.yaml`, add site-specific ones in the site file, and install with `-f base.yaml -f site.yaml`. Helm replaces a list as a whole, so the site file's list discards `base.yaml`'s. I confirmed this: a site file with one destination renders only `site`, and the default `archive` is gone.
- **What the operator sees:** Reports stop reaching the shared destination after the site file is added. Nothing warns them.
- **Fix:**
  - Make `destinations` a map keyed by name, `{archive: {url: ...}}`. Operators remove an entry with `name: null`, and the template emits the list sorted.
  - Document that in the comment and the schema description.
  - If the order matters, keep a list and fix the comment instead.

**6. A config change does not roll the Pods.**
- **Where:** `deployment.yaml:18-20` and `configmap.yaml`.
- **Cause:** `config.json` is mounted through `subPath`, and the app reads it only at start. The Pod template carries no checksum annotation.
- **What the operator sees:** `helm upgrade --set locale=de-DE` updates the ConfigMap, but the running Pods keep `en-US`. The new locale appears only after some unrelated restart.
- **Fix:** Add `checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . | sha256sum }}` to the Pod template annotations. The config is not secret, so hashing it is fine.

**7. `pluginStorage.size` fails with a nil-pointer error and is not validated.**
- **Where:** `pvc.yaml:9` and the schema `pluginStorage` (`values.schema.json`).
- **Cause:** `pluginStorage` is not required, is typed only as `object`, and `size` has no type or pattern. A render with `--set pluginStorage=null` failed with `nil pointer evaluating interface {}.size`. A bad size such as `1 GB` or `1gb` reaches the API server and fails at install.
- **What the operator sees:** A template error naming the file rather than the key, or an API-server rejection.
- **Fix:**
  - List `pluginStorage` and `size` in `required`.
  - Give `size` a `pattern` for Kubernetes quantities, for example `^[0-9]+(\.[0-9]+)?(Ki|Mi|Gi|Ti|Pi|Ei)?$`.
  - Read it as `(.Values.pluginStorage).size` with `required "pluginStorage.size must be set"`.
  - Add a render test for the failure.

**8. The app drops the `REPORTS_TIME_ZONE` fallback, and the config is brittle.**
- **Where:** `cmd/reports/main.go:51-64`, `configmap.yaml:6`, and the schema.
- **Cause:** The app now reads only `/etc/reports/config.json` and exits if the file is missing. The chart removed the env var, and the app dropped its support for it. Anyone running the image without this chart, or with an older chart, has no way to set a time zone and gets a crash.
- **Other problems:**
  - `locale` and `timeZone` are not required in the schema, and `locale` is not checked against anything. A null value reaches the JSON as `"locale": null`, which I confirmed with `--set locale=null`. `destinations[].url` has no pattern, and `name` is not unique-checked.
  - `timeZone: Bogus/Zone` passes the schema, and the app fails only at start with `unknown time zone`.
- **Fix:**
  - Keep the env-var fallback in the app, so `REPORTS_TIME_ZONE` still works when no config file is present.
  - Type `timeZone` and `locale` as strings with a pattern, or add a helper that fails with the key's name.
  - Type `destinations[].url` with a pattern.

## Checked and fine
- `toJson | quote` renders hostile strings correctly. I rendered `timeZone` as `a'b"c\d: #e` and the ConfigMap decodes it unchanged.
- `replicaCount` is required and has a default, so `--set replicaCount=null` fails naming the key.

## Missing tests (§6)
The repository has no render tests, which is why findings 4, 5 and 7 were not caught. Add the following:
- A render test that expects failure for the removed keys, and one for a missing `pluginStorage.size`.
- A null test for the config keys.
- A decoded-render test for the ConfigMap.
- A layered-values test for `destinations`.
- A toggle comparison for the PVC.
