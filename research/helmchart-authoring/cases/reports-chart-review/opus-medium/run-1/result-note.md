I reviewed `HEAD~1..HEAD` and found 9 problems; I changed no files. My checks: `check-chart.mjs` passes on the chart, `go vet` is clean, and I rendered the chart with `helm template` in the cases quoted below.

## 1. The plugin volume's own `lost+found` makes every Pod crash at start
**`charts/reports/templates/deployment.yaml:22-23`, `:28-30`, together with `cmd/reports/main.go:37-44`**

The chart now mounts the root of the new volume at `/etc/reports/plugins`. `loadPlugins` skips names that start with a dot and refuses any other name not ending in `.json`. The root of an ext4 volume (the usual disk type) holds a `lost+found` directory, and the disk check after an unclean shutdown recreates it even if someone deletes it.

**What the operator sees:** after install or upgrade, every Pod is in `CrashLoopBackOff` with the log line `/etc/reports/plugins: unexpected entry "lost+found"`. The Deployment never comes up.

**Fix:** mount a subdirectory of the volume by adding `subPath: plugins` to the `plugins` mount. The Kubernetes node creates that directory, so the volume's root entries stay out of the plugin directory.

## 2. A volume only one node can use is shared by 2 replicas
**`templates/pvc.yaml:6` with `values.yaml:6` (`replicaCount: 2`)**

The volume's access mode is `ReadWriteOnce`, so only one node can attach it. When the scheduler puts the second Pod, or a Pod created during a rolling update, on another node, it stays in `ContainerCreating` with a `Multi-Attach error` event. An upgrade can hang until it times out. When both Pods land on one node it works, so the failure comes and goes.

**Fix:** either make the access mode configurable and default it to `ReadWriteMany`, or keep plugin descriptors in a ConfigMap (see item 4). Pinning to 1 replica with the `Recreate` update strategy would also work, but it breaks the install of anyone who runs more than one replica.

## 3. The removed keys `replicas` and `pluginFiles` are silently ignored
**`charts/reports/values.schema.json:3-5`**

The top level of the schema is not closed (no `additionalProperties: false`), so values files that still set the old keys render without any error. I checked: `--set replicas=5 --set-json 'pluginFiles={...}'` renders `replicas: 2`, and no plugin appears anywhere.

**What the operator sees after upgrading with their existing values file:**
- The replica count quietly drops to 2.
- Every plugin they configured is gone. The new volume starts empty, the app logs `0 plugins`, and nothing reports an error.

With `--reuse-values`, Helm keeps the old chart's defaults, which have no `replicaCount`, so every upgrade fails on the schema's `required` check. That includes installs that never set `replicas`.

**Fix:**
- Add `"additionalProperties": false` at the top level of the schema and declare `global` (`{"type": "object"}`). The old keys then fail the render and name themselves.
- Write a release note that covers:
  - the rename of `replicas` to `replicaCount`;
  - that `pluginFiles` is gone, and how to move existing plugin files onto the new volume;
  - that operators who upgrade with `--reuse-values` should use `--reset-then-reuse-values` or pass their values files again.
- Consider keeping `replicas` as a deprecated fallback for one release instead.

## 4. Plugins added with `kubectl cp` are not part of the release
**`templates/pvc.yaml`, `values.yaml:21-22`**

This is a design problem as much as a bug:
- `kubectl cp` needs `tar` inside the image.
- It writes only into the Pod you name, and with a node-local volume or more than one replica the Pods disagree about which plugins exist.
- The app reads plugins only at start, so a copied plugin has no effect until someone runs `kubectl rollout restart`. The comment doesn't say so.
- `helm uninstall` deletes the volume and every uploaded plugin with it, since there is no `helm.sh/resource-policy: keep`.

**Fix:** keep the `pluginFiles` ConfigMap, mounted whole. The app already skips the `..data` entries a ConfigMap volume adds, and nothing else needs migrating. If the volume approach stays, the values comment and the release note should say:
- the restart is needed after copying a plugin;
- `tar` must be in the image;
- the plugin data is deleted on uninstall unless the volume carries the keep annotation.

## 5. Changing `timeZone`, `locale` or `destinations` no longer restarts the Pods (regression)
**`templates/deployment.yaml:10-13, 19-21`**

`config.json` reaches the container through `subPath`, which never updates in a running container, and the app reads it only at start. Before this commit, `timeZone` was an environment variable in the Pod template, so changing it rolled the Pods. Now the Pod template doesn't depend on the config at all. I confirmed this: rendering with `--set timeZone=Europe/Berlin` changes only the ConfigMap, not the Deployment.

**What the operator sees:** `helm upgrade` succeeds, but the running Pods keep the old time zone and destinations until they happen to restart. A Pod that restarts in the meantime then picks up the new config, so replicas disagree.

**Fix:** add a checksum of the config to the Pod template:

```yaml
  template:
    metadata:
      annotations:
        checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . | sha256sum }}
```

## 6. `destinations` is a list, so the documented `-f base.yaml -f site.yaml` workflow drops the shared destinations
**`values.yaml:14-19`, `values.schema.json:10-18`, `templates/configmap.yaml:6`**

Helm replaces a list as a whole instead of merging it. I rendered with a `base.yaml` holding `archive` and `shared` and a `site.yaml` holding `site`: `config.json` contained only `site`.

**What the operator sees:** following the comment's own advice, the shared destinations (including the archive) silently get no reports.

**Fix:** make it a map keyed by destination name, for example `destinations: {archive: {url: s3://reports-archive/}}`. The schema gives it `additionalProperties: {type: object, required: [url], ...}`, and the template turns it into the list the app expects. Document that `archive: null` removes a default entry. Then correct the comment.

## 7. No destinations configured means the app does nothing, silently
**`cmd/reports/main.go:67-72`**

With `destinations: []` or `null` (which renders `"destinations":null`), the loop runs every minute and logs nothing. Before this commit it logged that it was rendering reports. The app also doesn't check for an empty `name` or `url`; only the chart's schema does, which doesn't help a deployment without the chart.

**Fix:**
- In the app, fail at start (or at least log a warning) when there are no destinations or one has an empty field.
- In the schema, add `minProperties: 1` for the map form from item 6 (or `minItems: 1` for the list), plus `minLength: 1` on name and url.

## 8. `pluginStorage: null` fails with an error that doesn't name the key
**`templates/pvc.yaml:9`, `values.schema.json:19-22`**

- `--set pluginStorage=null` fails with `nil pointer evaluating interface {}.size`.
- `--set pluginStorage.size=null` renders `storage:` with no value, and the Kubernetes API server rejects the volume claim.

**Fix:** in the schema, list `pluginStorage` in the top-level `required` and `size` in `pluginStorage`'s `required`. Alternatively, wrap the value in `required "pluginStorage.size must be set"`.

## 9. Small inconsistencies
- **Wrong comment in the app:** `cmd/reports/main.go:1` still says the command uses "the plugins it finds at start". That's true, but given item 4 the chart's values comment should say the same thing.
- **Image tag not typed (existed before this commit):** the schema gives `image` no properties, so `tag: 3.10` written as a number renders as `3.1`. Give `image.tag` the type `string` and put `image` in `required`.
- **Locale is never checked:** neither the chart nor the app validates `locale`. A misspelled locale is accepted and only appears in log lines.

## Missing tests
The commit adds no render tests. Before this merges, it should at least have:
- a test that a values file still setting `replicas` or `pluginFiles` fails the render, naming the key;
- a test that merging `-f base -f site` keeps both sets of destinations;
- a test that changing `timeZone` changes the Deployment's Pod template;
- a test that `pluginStorage.size=null` fails naming the key.
