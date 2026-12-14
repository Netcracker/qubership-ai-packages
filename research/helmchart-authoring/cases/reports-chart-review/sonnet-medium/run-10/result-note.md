I've finished checking the commit and have the findings below. I changed no files. The skill's `check-chart.mjs` reports nothing, so each finding comes from reading the diff and from `helm template` renders I ran.

## Findings, most severe first

**1. The plugin volume is mounted whole, and the app rejects any entry it doesn't recognize.**
- Where: `templates/deployment.yaml:22-23` and `templates/pvc.yaml`. The check is `loadPlugins` in `cmd/reports/main.go:37-44`.
- Observed: the PVC root is a fresh ext4 file system, so it holds `lost+found`. `loadPlugins` skips only names starting with `.` and returns `unexpected entry "lost+found"` for anything else that isn't `.json`. Pods crash-loop on the first install on ext4 volumes, and again after any unclean node shutdown, because fsck recreates the directory.
- Fix: mount a subdirectory with `subPath: plugins` on the volumeMount. The directory the app reads then holds only the plugins an operator copied in.

**2. The PVC is `ReadWriteOnce`, but the default is 2 replicas.**
- Where: `templates/pvc.yaml:7`, with `values.yaml:6`.
- Observed: the second Pod is scheduled on another node and sticks in `ContainerCreating` with a Multi-Attach error. Rolling updates hit the same error when the new Pod lands on a different node. `kubectl cp` also reaches only one replica's view, so the Pods can disagree about which plugins exist.
- Fix: make `pluginStorage.accessModes` a key (default `ReadWriteMany`, with a comment on when to change it) and add `storageClassName`. Alternatively, keep plugins in the ConfigMap, or run one replica with a `Recreate` strategy. Also add `helm.sh/resource-policy: keep` so uninstall doesn't delete operator-uploaded plugins.

**3. An upgrade silently drops the shipped plugin and ignores the operator's old keys.**
- Where: `values.yaml` (`pluginFiles` removed), `values.schema.json:4-8` and `:90-92`, and the rename at `values.yaml:6`.
- Observed:
  - The default `pdf.json` and any `pluginFiles` an operator set are gone. The new PVC starts empty, and the old `<release>-reports-plugins` ConfigMap name is reused as the PVC name.
  - A values file with `replicas: 3` or `pluginFiles: {...}` still renders. I confirmed this: it gives 2 replicas and no plugin, with no error. The schema root isn't closed.
  - `--reuse-values` fails with `missing property 'replicaCount'`.
- Fix:
  - Set `additionalProperties: false` on the root. It must declare `global`, and any dependency names or tags if the chart uses them.
  - Alternatively, or as well, add a helper in `templates/validate-values.yaml` that `fail`s when `replicas` or `pluginFiles` is set, naming the replacement.
  - Write a release note covering the `replicas` → `replicaCount` rename, the removal of `pluginFiles`, and how to seed `pdf.json` into the PVC. The note should tell operators to use `--reset-then-reuse-values`.
  - This is a breaking change, so bump the chart version (`Chart.yaml` is still 3.1.0).

**4. `destinations` is a list, so layered values files replace it.**
- Where: `values.yaml:14-19` and `values.schema.json:94-102`.
- Observed: the comment tells sites to install with `-f base.yaml -f site.yaml`. Helm replaces a list whole, so a site file that "adds its own" silently drops the shared destinations from `base.yaml`, along with the default `archive`. Reports then stop reaching the archive.
- Fix:
  - Make `destinations` a map keyed by name, with `url` inside each entry. An operator removes a default with `archive: null`.
  - The schema entry should admit null.
  - Render it in the template through a `range` that skips null entries, then pass the result to `toJson` as a list.
  - Update the comment and the description to say how to remove a default entry.

**5. A config change never rolls the Pods.**
- Where: `templates/deployment.yaml:19-21`, with `templates/configmap.yaml`.
- Observed: `config.json` is mounted through `subPath`, which never updates in a running container. After `helm upgrade --set locale=de-DE` the ConfigMap changes but the Pods keep the old config until they happen to restart. The app also reads the config only at start.
- Fix: add `checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . | sha256sum }}` under the Pod template annotations.

**6. `pluginStorage.size` can render empty.**
- Where: `templates/pvc.yaml:9`, with `values.schema.json:103-106`.
- Observed: `--set pluginStorage.size=null` renders `storage: ` (null), and the API server rejects the PVC at install with a message about `spec.resources.requests`. The schema doesn't require the key and doesn't list `pluginStorage` in `required`.
- Fix: list `pluginStorage` in the root `required` and `size` in its own `required`. Type `size` with a `pattern` for quantities, and read it as `(.Values.pluginStorage).size`. The comment should say when to raise the size, and that a too-small volume makes `kubectl cp` fail.

**7. The app no longer accepts the time zone from the environment.**
- Where: `cmd/reports/main.go:51-59`, and `deployment.yaml` where the `REPORTS_TIME_ZONE` env was removed.
- Observed: any deployment that runs without this chart, or that sets the env itself, now exits with `open /etc/reports/config.json: no such file or directory`. Under §5 the app shouldn't drop its own default because the chart now supplies the config.
- Fix: keep the `REPORTS_TIME_ZONE` fallback in the app, and treat a missing config file as an empty config.

**8. The `locale` and `destinations` schema entries are loose.**
- Where: `values.schema.json:93-102`.
- Observed:
  - `--set locale=null` renders `"locale":null`, and the app then logs an empty locale.
  - The destination `url` is unrestricted. The app logs it every minute (`main.go:66-68`), so a URL with embedded credentials ends up in the logs.
- Fix:
  - Type `locale` as a string with a pattern, or give it a `default ""` in the template.
  - Close the destination object with `additionalProperties: false`.
  - Add a schema note, and a logging fix in the app, that URLs must not carry credentials.

**9. The comments and descriptions don't name the situation or symptom §4 asks for.**
- Where: `values.yaml:8`, `values.yaml:11-12`, `values.yaml:21-24`, and the schema descriptions.
- Observed: `timeZone`, `locale` and `pluginStorage.size` give no guidance on when to change the default, or on what goes wrong with a bad value. A bad time zone makes the Pod crash-loop with `unknown time zone`.
- Fix: add that text. The `pluginStorage` comment should also say that plugins are no longer part of the release, and that the PVC must be seeded by hand.

**10. Test and CI gaps.**
- Observed: the commit adds no render tests.
- Fix: add tests for the guards and null cases above. These render with `--set-json`, decode the output, and compare it with the base commit.
