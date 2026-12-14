I found nine problems in `HEAD~1..HEAD`, most severe first. I didn't change any repo files. To check them I rendered and linted the chart with Helm 4.3 using layered `-f` files, ran `go vet`, and ran a copy of `main.go` in the scratchpad with its paths pointed at a temporary directory. Without a cluster, the Kubernetes runtime behaviour (#2, #3, #6, #7) is reasoned from how Kubernetes works, not observed.

### 1. The renderer crashes on startup when the new plugin volume has a `lost+found` directory
**Where:** `cmd/reports/main.go:42-44` together with `charts/reports/templates/deployment.yaml:28-30`.

`loadPlugins` treats any entry that doesn't end in `.json` and doesn't start with `.` as fatal. The plugin directory is now the root of a freshly provisioned PVC. Many common block-storage provisioners (EBS, GCE PD, Ceph RBD) format the volume ext4, which leaves a `lost+found` directory at the root.

**What the operator sees:** after install or upgrade, every pod goes into CrashLoopBackOff with `/etc/reports/plugins: unexpected entry "lost+found"`. I reproduced this exact error with the copied binary. Because the pods never become Ready, an operator can't even `kubectl cp` a plugin into a running pod to work around it.

**Fix:** skip directories (`e.IsDir()`) and other non-regular files in `loadPlugins`, and only fail or warn on regular files that aren't `.json`. Alternatively, mount the PVC with `subPath: plugins` so the app never sees the filesystem root.

### 2. Two replicas share a ReadWriteOnce volume
**Where:** `charts/reports/templates/pvc.yaml:6` and `deployment.yaml:6` (default `replicaCount: 2`).

The PVC is ReadWriteOnce, and every replica of the Deployment mounts it.

**What the operator sees:** any pod scheduled on a second node stays Pending or ContainerCreating with a `Multi-Attach error`. The same thing happens on each rolling update when the new pod lands on another node, so `helm upgrade --wait` hangs or times out. With the default of 2 replicas, a fresh install is often degraded straight away.

**Fix:** make the access mode and storage class configurable and require ReadWriteMany (or ReadOnlyMany for the pods) when `replicaCount > 1`, failing the render otherwise. Or don't use a shared PVC at all: ship plugins in a ConfigMap or image, or use an init container that pulls them.

### 3. Upgrading silently drops every plugin, including the default `pdf.json`
**Where:** `values.yaml:21-24`, the old `pluginFiles` key, and `configmap.yaml`.

The plugins ConfigMap is deleted and replaced by an empty PVC. Nothing migrates the old contents, and any `pluginFiles:` the operator still sets is silently ignored. I confirmed `helm lint` and `helm template` accept it without a warning.

**What the operator sees:** if #1 doesn't crash the pods, the logs say `with 0 plugins` and the PDF rendering they had in 3.1.0 is gone. The operator has to `kubectl cp` each file back into the pod and then restart it, because plugins are only read at startup. `kubectl cp` also only works if the image contains `tar`.

**Fix:** keep `pluginFiles` as a seed. An init container can copy the ConfigMap's files onto the volume if they're missing. At minimum, fail the render when `.Values.pluginFiles` is set, with a migration message, and document that a restart is needed after `kubectl cp`.

### 4. Setting `replicas` is silently ignored
**Where:** `deployment.yaml:6` and `values.schema.json:4`.

**What the operator sees:** someone upgrading with `replicas: 5` in a values file, or `--set replicas=1`, gets 2 pods with no error. Lint passes and the render shows `replicas: 2`. This scales production clusters down, or up, without warning. The schema's `required: ["replicaCount"]` never catches it, because `values.yaml` already supplies a default.

**Fix:** accept the old key as an alias (`{{ .Values.replicaCount | default .Values.replicas }}`), or fail on it with `{{ if hasKey .Values "replicas" }}{{ fail "replicas was renamed to replicaCount" }}{{ end }}`. Adding `"additionalProperties": false` to the schema would also turn unknown keys into errors.

### 5. The documented `-f base.yaml -f site.yaml` pattern loses the shared destinations
**Where:** `values.yaml:14-17`.

Helm replaces lists; it doesn't merge them. I rendered with a base file containing two destinations and a site file containing one, and the resulting `config.json` held only the site's destination.

**What the operator sees:** reports stop going to the shared destinations, such as the archive, with no error.

**Fix:** make `destinations` a map keyed by name (for example `destinations: {archive: {url: ...}}`), which Helm deep-merges. Change the schema and template to match, or remove the advice from the comment.

### 6. Changing `timeZone`, `locale` or `destinations` no longer restarts the pods
**Where:** `deployment.yaml:19-21` and `configmap.yaml`.

Before this commit, the time zone was an env var in the pod template, so changing it rolled the pods. Now only the ConfigMap changes and the pod template stays the same. The file is mounted with `subPath`, which kubelet never refreshes, and the binary reads it only once at startup anyway.

**What the operator sees:** `helm upgrade --set timeZone=Europe/Berlin` reports success, but the pods keep rendering in the old zone and to the old destinations until something else restarts them.

**Fix:** add `checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . | sha256sum }}` to the pod template annotations.

### 7. Chart and image version weren't bumped, so the 3.1.0 image gets the new chart
**Where:** `Chart.yaml:5-6` and `values.yaml:3` (`tag: "3.1.0"`).

The chart changes values and templates in a breaking way but is still versioned 3.1.0, the same as the released chart (`cdec6f0 Release 3.1.0`). The default image is still 3.1.0, and that image reads `REPORTS_TIME_ZONE`, not `config.json`.

**What the operator sees:** with the default tag, the old binary gets no env var, so `time.LoadLocation("")` falls back to UTC. Non-UTC sites render at the wrong time with no error, and destinations and locale are ignored. Publishing a second, different 3.1.0 chart also collides with the existing one in chart repositories and caches.

**Fix:** bump the chart to a new major version (it has breaking value changes) and `appVersion` and `image.tag` to the release that contains the new binary. Add upgrade notes.

### 8. An empty destination list makes the renderer do nothing
**Where:** `main.go:68`.

**What the operator sees:** with `destinations: []` or `null`, the pod is healthy but renders and logs nothing at all.

**Fix:** fail at startup when there are no destinations, or log a warning. In the schema, add `"minItems": 1`, make `destinations` required, and validate `locale` and `url`.

### 9. Uninstalling deletes the uploaded plugins; storage class can't be chosen
**Where:** `pvc.yaml:3-9`.

**What the operator sees:** `helm uninstall` deletes the PVC and every plugin uploaded with `kubectl cp`. There's also no way to set a storage class.

**Fix:** add the annotation `helm.sh/resource-policy: keep` (or make it opt-in), and add `pluginStorage.storageClassName` and `accessModes` values.

The lost-plugin and crash problems (#1–#3) come from moving plugins onto the PVC, so consider keeping plugins in a ConfigMap. The rest is the version bump (#7), compatibility shims for the renamed or removed keys (#3, #4), a config checksum annotation (#6), and fixing how `destinations` merges (#5).
