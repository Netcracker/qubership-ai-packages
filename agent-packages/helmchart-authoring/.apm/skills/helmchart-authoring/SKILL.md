---
name: helmchart-authoring
description: "Load before writing, editing, or reviewing a Helm chart: a template under `templates/`, a helper in `_helpers.tpl`, `values.yaml` or a values file the chart ships, or `values.schema.json`. A coding task reaches this point as soon as it adds, renames, or removes a values key, changes how a template renders a value, or adds or moves a volume mount: load it before the first template line. Also load to judge whether a chart change breaks an install that upgrades with its own values files, or to add a render check for a chart in CI."
---

# Authoring Helm charts

The reader of a chart is the operator who installs and upgrades it with values files of their own, often several
merged together, and who never reads the templates. Two properties serve that reader: a value the operator sets
either reaches the manifest as set or fails the render with a message naming the key, and an upgrade never changes
what an existing values file means without a failure or a release note saying so. The rules below hold for every
template, helper, values file, and schema of a chart, whether you write it or review it.

Wording of comments, schema descriptions, and `fail` messages belongs to the developer-style skill of the language they
are written in (`english-developer-style` for English). What a `fail` or `required` message carries belongs to
`telemetry-authoring`.

## 1. Render each scalar through a function that fixes its YAML type

A template writes a value into YAML through a function that decides the type of the result, never by pasting text
between hand-written quotes and never bare. The rule covers YAML scalars. Text inside a block scalar (`|` or `>`) is a
file of another format, such as a properties file or a JSON document, and a value there follows that format's rules:
`toJson` for a value in JSON. In a properties file a backslash starts an escape, a line break ends the entry, and
leading whitespace is dropped, and Helm has no function that escapes a value for that format, so give the key a schema
`pattern` that admits none of the three; where the reader decodes the file as ISO-8859-1, as
`Properties.load(InputStream)` does, the pattern admits only ASCII, since a UTF-8 character such as `é` reads back as
two other characters. `quote` there writes quote characters into the file.

| The field takes | Write |
| --- | --- |
| a string | `{{ .Values.serviceName \| quote }}` |
| a string built from values | `{{ printf "%v:%v" (.Values.image).repository ((.Values.image).tag \| default .Chart.AppVersion) \| quote }}` |
| an integer the chart needs to build the manifest, such as a container port, that the schema types as `integer` and lists in `required` | `{{ .Values.port \| int }}` |
| such an integer, in a string field such as an annotation | `{{ .Values.maxBatch \| int64 \| quote }}` |
| an integer that only reaches a consumer with its own default, a program's environment or an optional Kubernetes field such as `replicas`, typed `["integer", "null"]` and not `required` | the entry inside `{{- if not (kindIs "invalid" .Values.x) }}`, its value `{{ .Values.x \| int64 \| quote }}` in an `env` entry or `{{ .Values.x \| int }}` in an integer field |
| an int or a string, such as `maxSurge` or `targetPort`, a boolean, or a fractional number | `{{ .Values.maxSurge \| toJson }}` |
| a map or a list, except a map whose entries an operator removes with null (§4) | `{{- toYaml .Values.resources \| nindent 12 }}` |
| a JSON document in a string, such as a value under ConfigMap `data` | `{{ .Values.providers \| toJson \| quote }}` |
| a string with no usable default | `{{ required "auth.issuerURL must be set" (.Values.auth).issuerURL \| quote }}` |

Where a template tests whether a nested key is set, with `required`, `kindIs`, `default`, or an `if` or `with` on the
key, it reads the key through each map above it that `values.schema.json` does not both list in `required` and type as
`object` alone, and through every map where the schema does not check the values the template reads (below), in
parentheses: `(.Values.auth).issuerURL`, `((.Values.a).b).c`. That gives nil where `auth` is missing, so the test sees
an unset key; the plain `.Values.auth.issuerURL` fails first with `nil pointer evaluating interface {}.issuerURL`, and
the test never runs. A key that only one mode needs is required inside the `if` of that mode.

Why the other forms fail:

- `'{{ .Values.x }}'` and `"{{ .Values.x }}"` end the YAML scalar wherever the value holds that quote character. The
  render then fails with a YAML parse error such as `did not find expected key`, naming the template file and a line of
  the rendered output but not the key; where a space and `#` follow the quote character, the render succeeds and drops
  the rest of the value as a comment. With `quote`, the render succeeds, and a value the field cannot hold is rejected
  by the API server with a message that names the field. An unset key renders `""` between hand-written quotes and
  nothing through `quote`, which YAML reads as null; where an install may leave unset a key the schema types as string,
  the field rejects null, and unset means empty text, write `{{ .Values.x | default "" | quote }}`; where the consumer
  has a default of its own, leave the entry out (below).
- A bare `{{ .Values.x }}` fails the render on a value holding a colon followed by a space, silently drops everything
  after a space followed by `#`, and turns a string such as `0123` or `1e3` into a number.
- Helm reads a number in a values file as a float and prints 1000000 and above, and a fraction below 0.0001, in
  exponent form: `num: 1000000` renders as `1e+06` and `num: 0.00001` as `1e-05` through `quote`, `printf "%v"`, or bare
  interpolation, while `--set num=1000000` renders `1000000`. `int64` prints decimal digits whichever way the value came
  in, exactly up to 2^53 (9007199254740992); a larger integer reaches the chart exactly only as a string or through
  `--set`.
- `printf "%s"` renders an unset value as `%!s(<nil>)` and a number as `%!s(float64=1.25)`, where `quote` and bare
  interpolation render nothing and `1.25`. Use `%v`. Pass a value that has to be set through `required` before `printf`,
  and leave out the text around an optional one when it is unset, or give an optional string `default ""` where unset
  means empty: `%v` renders an unset value as `<nil>`. Where `false` or `0` is a valid value, do not hide an unset value
  with `default ""`, which replaces them too, so an operator's `false` renders as an empty string; test whether the key
  is set with `kindIs "invalid"`, as below.

`int` and `int64` turn a value they cannot parse, such as `2s`, into `0`, and an unset key into `0` as well. A values
file or `--set` that sets a key to `null` removes it before the schema is checked where the `values.yaml` of the chart
that owns the key gives it a default other than null; for another key, the null can reach the schema. `type: integer` in
the schema refuses `2s`; what an unset key does depends on who needs the value. Where the chart needs it to build the
manifest and has no fallback of its own, as a port it also writes into `containerPort` or a probe, the schema lists the
key and each map above it in `required`, inside the mode that needs it, and types each such map as `object` alone, and
the cast is enough. Where the value only reaches a consumer that has a default of its own, a program or Kubernetes for
an optional field such as a Deployment's `replicas`, the key is not `required` and its schema admits null in its `type`,
as `["integer", "null"]` does, and in its `enum` where it has one, so an operator's null passes whether or not
`values.yaml` lists the key, and the template leaves the entry out for an unset key, with an `if` around it that tests
`kindIs "invalid"` (a plain `if` also drops `0` and `false`, and `hasKey` passes a key set to null, which the cast then
renders as `0`) or a helper that prints nothing for a null value, so the consumer falls back to its default (§5). A key
for which the template computes a fallback, such as a Service port that defaults to the container port, admits null the
same way and renders the fallback. A value the schema cannot type, such as a duration that has to parse, is checked in a
helper that `fail`s with the key's name. Where the schema does not check the values a template reads, as where the
chart's own deployments render with `--skip-schema-validation`, or in a library chart's helper, which reads the values
of the chart that includes it while the library's schema checks only its own, what the chart needs from the schema, such
as a `required` key, a closed object, or a type a cast relies on, also has a template guard.

A key whose value is text that an operator may write as a number, such as an image tag, a version, or a numeric ID, has
`"type": "string"` in `values.schema.json`, or `["string", "null"]` where its consumer has a default of its own (above)
or the template computes one, such as `.Chart.AppVersion` for an image tag. Helm parses `tag: 1.10` as the number 1.1
before any template runs, and `quote` renders `"1.1"`; with the type, the render fails and names the key.

`scripts/check-chart.mjs`, in the directory that holds this file, checks the templates of a chart for this section
and §2. It needs only Node 22 or later:

```bash
node <directory of this skill>/scripts/check-chart.mjs [--json] [<chart directory or template file>...]
```

With no path, it checks every chart under the current directory; `--help` prints what a run reads and the exit statuses.
It checks the subcharts kept unpacked under `charts/` as well, because Helm renders them; the findings in a vendored
chart that the team does not maintain, including those a change that updates the chart brings in, are reported and fixed
upstream, and the CI comparison of §6 leaves that chart's directory out. A packaged subchart under `charts/` and a chart
in or below a directory whose name starts with a dot, such as werf's `.helm`, are not read; the script names on stderr a
packaged subchart and a dot directory that is itself a chart, and says nothing of a chart deeper below one. Unpack the
one and pass the other as a path. Each finding prints as `file:line:col: rule: action`, and each rule that fired then
prints what goes wrong and the fix. The script exits 1 on a finding, and 2 on an error it names, such as a path it
cannot read or a `.helmignore` rule on which Helm fails to load the chart.

Review still has to catch what the script skips: its YAML rules read no line of a block scalar (`|` or `>`), whose
content is another format; the lines of a helper that build a string outside any YAML field; a URL in a value whose name
holds none of the words `url`, `uri`, and `endpoint`, such as `issuer`; a path that a nested call builds, such as
`(printf "/%v" .Values.p)`; YAML text that a `{{-` joins to an open scalar from a line written at or left of that
scalar's node (its key, or the dash of a list entry with no key), where the script assumes the helper's output starts
with a line break; an action inside text on the line below a key that ends its line, such as `args:` followed by an
indented line `-addresses={{ .Values.host }}`, which the script does not check; a `nindent` at the start of a line whose
width is not a literal, or that is written at or left of the node of the scalar above; and a value whose place in the
YAML depends on which branch of an `if`, `with`, or `range` renders, or that follows a `define` in the same template,
since the script reads the branches and the helper bodies one after another as one text. A render test (§6) covers the
branches the values it sets turn on.

A line that holds `{{/* check-chart:ignore <rule>: <reason> */}}` is exempt from the rules the mark names, separated by
commas, and from no other; a mark that names no rule, an unknown one, one that cannot be marked (`unparsed-action`,
`float-value`, `ignore-mark`), or no reason is reported. Each other rule's message states when its line may be marked,
and the reason names that condition. For a finding on how a value renders in YAML, it is a restriction in
`values.schema.json`: an `enum` whose every member renders unchanged, or, between quotes, a `pattern` of plain
characters such as `^[A-Za-z0-9._/:-]*$`. A pattern that excludes only the characters known to break a value misses
others, and the value is whatever the operator writes, so a belief about the values in use is not a reason. A deployment
that renders with `--skip-schema-validation` does not apply the schema, so there a line whose mark rests on the schema
is fixed, not marked. In CI, install the package in the job, with `apm install --target claude` where the repository's
`apm.yml` lists it and with `apm install --target claude
Netcracker/qubership-ai-packages/agent-packages/helmchart-authoring#<ref>` where it does not, as when developers get it
globally through an umbrella package, with a release tag as `<ref>` and a dependency-update rule that moves it forward,
and run the file it deploys, `.claude/skills/helmchart-authoring/scripts/check-chart.mjs`, on Node 22 or later (on
GitHub Actions, after `actions/setup-node`). A copy committed to the repository keeps the rules of the version it was
copied from, and CI then disagrees with the agent after the package updates.

## 2. Join a base URL and a path in one helper

Where a template appends a path to a URL from the values, join them in one helper that leaves exactly one slash between
the two, and call it from every place that builds such a URL:

```yaml
{{- define "mychart.joinURL" -}}
{{- $base := regexReplaceAll "/+$" (index . 0 | toString) "" -}}
{{- $path := regexReplaceAll "^/+" (index . 1 | toString) "" -}}
{{- printf "%v/%v" $base $path -}}
{{- end -}}
```

```yaml
url: {{ include "mychart.joinURL" (list (required "auth.issuerURL must be set" (.Values.auth).issuerURL) "/token") | quote }}
```

`printf "%s/path"` at each call site doubles the slash when the operator's value ends in one, and two call sites drift
apart as soon as one of them trims it. Keep `required` at each call site on a base the application needs, and leave the
entry out for an unset or empty base the application can run without, with an `if` on the base, which drops both: an
unset base renders `<nil>/path` and an empty one `/path`, both renders succeed, and the application fails at start. A
path cannot follow a query or a fragment, so give the base URL's key `"pattern": "^[^?#]*$"` in the schema.

## 3. Mounts

**When an application reads a whole directory and refuses entries it does not recognize, back that directory with a
volume that adds no entries of its own.** Never mount the root of a file system on a disk volume there. The root of an
ext4 file system holds `lost+found`, and the file-system check that runs after an unclean shutdown recreates it even
after someone deletes it, so the application stops starting right after a crash. A ConfigMap, Secret, or projected
volume holds only `..data`, a `..<timestamp>` directory, and a symlink per key: mount it whole where the application
skips names that start with a dot and follows symlinks. Otherwise mount each file through `subPath`, or a subdirectory
of a persistent volume through `subPath`. A directory the application only writes to, or reads by fixed file names,
needs none of this.

**A path the chart mounts comes from one source.** The template writes the path in `mountPath` and builds the path it
passes to the application, if the application takes one, from the same value, such as that directory joined with a file
name. A values key that reaches only the application, or only the mount, makes the application read a file that does
not exist; give the path no values key, or render the one key into both places.

**Know when a mounted file changes under a running container.**

- A ConfigMap or Secret mounted whole is updated in every running Pod some time after the change, including the
  old Pods of a rollout. A container that restarts in an old Pod reads the new files once the update reaches it.
- A ConfigMap or Secret file mounted through `subPath`, and a value passed through `env` or `envFrom`, stays as it was
  when the container started. A container that restarts in an old Pod can read the new ConfigMap or Secret.
- A file that an init container or an entrypoint copies into an `emptyDir` lives as long as the Pod, not the
  container. A Secret entry removed later stays in the copy across container restarts, so text that tells the operator
  how to apply a change says to recreate the Pod (`kubectl rollout restart`, or deleting the Pods under `OnDelete`,
  below), not to restart the container.

So in the first two cases, and where an entrypoint copies the files at every container start, the old Pods of a rollout
can read the new configuration. Where the old revision cannot read it, give the ConfigMap a new name with each change,
such as one suffixed with a checksum of its content, or keep it readable by both revisions. Helm deletes the old name at
upgrade, so with a new name an old replica whose `env` or `envFrom` names it without `optional: true` fails to start
when it restarts before the rollout ends; such a ConfigMap keeps its name, stays mutable, and stays readable by both
revisions instead.

Where a consumer of a ConfigMap picks up a change only when its container or its Pod starts, as one that reads the file
only at start, through `subPath`, `env`, or `envFrom`, or from a copy an init container makes, put a checksum of the
rendered content on the Pod template of the Deployment, StatefulSet, or DaemonSet, so that an upgrade that changes the
file rolls the Pods; a ConfigMap the chart does not render rolls the Pods as an externally managed Secret does, below.
The checksum holds for a ConfigMap that can change; one with `immutable: true` rejects the update whatever the Pod
carries, so give it a new name with each change where the paragraph above allows one, and the Pod template changes with
the name:

```yaml
      annotations:
        checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") $ | sha256sum }}
```

The path form resolves against the chart being rendered; a named template in a library chart hashes the output of the
library's own named template instead, `{{ include "mylib.configmap" . | sha256sum }}`. Do not hash the rendered data of
a Secret: anyone who can read the Pod template can test guesses of a short password against the digest. Roll the Pods
on a Secret change with a value the operator changes with the secret, such as a revision key, with a digest of values
that are not secret, such as the name of an externally managed Secret, or with a reloader. A Secret rotated in place
outside the chart keeps its name, so a digest of the name does not roll the Pods for it. A digest of a Secret is
acceptable only where every value in it is generated with high entropy, such as a random key.

A ConfigMap or Secret that every consumer reads from a whole mount and reloads when it changes needs no checksum,
revision key, or reloader to roll the Pods. A StatefulSet or DaemonSet with `updateStrategy: {type: OnDelete}` keeps its
Pods when the Pod template changes; text that tells the operator how to apply a change to one says to delete its Pods,
one at a time where availability matters.

## 4. Values: keys, defaults, and their descriptions

**Every key the chart documents reaches a template.** A key in `values.yaml`, in the schema, or in the chart's README
that no template renders is accepted and has no effect, and nothing tells the operator that their setting was ignored. A
key Helm reads itself, such as the `condition` of a dependency or a key under `tags`, reaches the render through Helm
and counts. Check a new key by rendering the chart twice, with the toggles set to the branch that reads the key, once
with the key at its default, or at a valid value where it has none, and once at another valid value of its type, and
compare the two renders; they differ at the resource or field the key controls:

```bash
a=$(helm template . --set metrics.enabled=true) &&
  b=$(helm template . --set metrics.enabled=true --set metrics.port=9191) &&
  diff <(printf '%s\n' "$a") <(printf '%s\n' "$b")
```

**A removed or renamed key fails the render.** A values file that still sets the old key otherwise renders with the
chart's default in its place, and an upgrade silently changes what that install gets, such as a memory limit that drops
to the default. `additionalProperties: false` rejects an unknown key only on the object that declares it, so close the
object that held the key, whether that is the root or an object below it. Helm validates the root after it merges the
dependencies into it, so a closed root declares every key Helm puts there: `global` (`{"type": "object"}`), which Helm
passes to every chart; the name, or the alias, of each dependency, under which Helm validates the subchart's values;
`tags`, where a dependency lists tags; each key an `import-values` entry copies into the parent; and, in a chart that is
itself a dependency, the key its parent's `condition` names, such as `enabled`. A render with the default values fails
on a dependency name or an imported key the root leaves out. Where the object cannot be closed, such as a map passed
through `toYaml` or a root that a platform adds keys to, or where the chart's deployments skip the schema (§1), add a
helper that lists the removed keys by their full path and `fail`s naming each one that is set and the key that replaced
it. Include it from a template that every render evaluates and that renders no manifest, such as
`templates/validate-values.yaml` holding only the include. A library chart renders no file of its own, only the named
templates other charts include, so there the guard is a named template that each of the library's entry-point helpers
includes.

A key that keeps its name and changes its shape, a list that becomes a map or the reverse, is removed too: rename it, or
type it in the schema so that a values file in the old shape fails naming it. The release note of a removed key, and
of a new key whose render fails or goes wrong without its default, tells an operator who upgrades with `--reuse-values`
to use `--reset-then-reuse-values`, or, where they set the removed key, to pass their corrected values files with
`--reset-values`, since both other modes keep the values they set: `--reuse-values` renders the new templates with the
old chart's defaults in place of the new `values.yaml`, so a removed key that the old `values.yaml` set stays and fails
the render for every install, including the ones that never set the key, and a new key has no default.

**Shape a new value that the operator overrides in parts as a map keyed by name, not as a list,** where the order of the
entries does not matter. Helm merges maps key by key across `-f base.yaml -f site.yaml` and `--set`, and a list in a
later values file replaces the earlier one whole, so an operator who changes one entry of a list has to repeat every
other entry, and a later values file drops what an earlier one added. An operator removes a default entry of such a map
with `name: null`. A null on an entry that an earlier values file added reaches the schema and the template, so the
schema of an entry admits null, and the template renders the map through a `range` that skips a null entry (`kindIs
"invalid"`), not through `toYaml`, which writes it as null. An empty map `{}` keeps every default, where an empty list
cleared them, so the key's comment and schema description say how to remove an entry. `range` over a map visits the keys
in sorted order, so an ordered chain stays a list: `args`, a list of filters, and `env` where a value refers to another
entry of the list through `$(NAME)`, which Kubernetes resolves only against the entries before it.

**The comment and the schema description of a values key change in the same commit as the template** that changes what
the key does. They are what the operator reads, and a parameter UI that renders the schema shows only the description.
Text that still describes removed behavior is an install instruction someone follows. For a key with a default,
including a null for which the template or the consumer (§1) uses a value of its own, and for each default entry of a
map keyed by name, the comment and, where the chart has a schema, the description each name the situation that calls for
another value, unless the default fits every install. For a key or default entry whose wrong value passes schema
validation and rendering and whose manifest the Kubernetes API accepts, the same texts name the failure that follows,
such as a Pod that does not become ready or an error the application logs. Leave the symptom out for entries the chart
passes through whose purpose the operator chooses, such as those in `extraEnv`, `podAnnotations`, `sidecars`, or
`extraVolumes`: the failure depends on what the operator writes; a default entry the chart puts there follows the two
sentences above. Where the schema declares a map as a property but gives a key or default entry inside it no property of
its own, such as a limit inside a `resources` map passed through `toYaml`, the map's description carries that text. Helm
takes defaults only from `values.yaml` and ignores a `default` in the schema, which a parameter UI still shows, so the
schema gives a key no `default` or the one `values.yaml` has.

**A default that keeps its spelling and changes its meaning is a breaking change.** An install that never set the key
gets the new behavior on upgrade. So is a new key that the render requires: every install that reaches the requirement
and leaves the key unset fails on upgrade, so where a default reproduces what the previous version did, the key takes
that default. Name the key, the old and new behavior, and the step that restores the old one in the release note; what
the note carries is `change-description-authoring`.

## 5. A check in the chart does not replace one in the application

Where the chart and the application it deploys are maintained together, a `required`, a `fail`, or a schema rule rejects
a mistake at render, earlier than the application would. A deployment without the chart runs none of them, and one with
`--skip-schema-validation` skips the schema (§1). So a chart change does not remove or relax a check in the application
because the chart now makes it, and an application change does not drop a default or a normalization because the chart
now supplies it, such as a port that `values.yaml` sets. The reverse holds as well: the chart may refuse a value earlier
than the application would, and never refuses one the application accepts and the chart can render as set, such as an
unset variable for which the application has a default. A value that the chart computes for its own manifests and never
passes to the application is outside this rule.

## 6. Check the chart

- **Every requirement a `fail` or `required` guard enforces has a render test that expects the failure,** one for the
  guards of one key that one render reaches at several call sites, and every values file the repository ships for an
  install (resource profiles, examples) has a test that it still renders, an overlay together with the files it is
  layered on; a values file written to fail a guard is that guard's test. A guard's test starts from a render that
  succeeds, changes only the input that triggers the guard, such as a key or `--api-versions`, and asserts text of the
  guard's own message, so that the test fails when the guard is deleted and another guard or the schema still rejects
  the input. Where the schema rejects that value too, Helm reports the schema error before any template runs, so render
  with `--skip-schema-validation`, the mode in which the guard is the only check. `helm lint` and schema validation say
  nothing when a guard is deleted or edited into a no-op, and only the render of a shipped values file shows a guard
  that rejects a key the chart still uses.
- **A key whose schema type stands in for a guard (§1) has a render test that sets it to null,** with `--set
  <key>=null` in the branch that reads the key, as §4 renders a new key, and, for a key `values.yaml` leaves out, one
  that omits it. Where the chart needs the value, the render fails naming the key; where it only reaches a consumer with
  its own default, the render has no entry for it; where the template computes a fallback, such as `.Chart.AppVersion`
  for an image tag, the render holds the fallback. A second test sets the key to a value of another type through
  `--set-json`, such as `'num="2s"'` for an integer or a number for a string, since `--set` keeps `1.10` a string, and
  expects the schema's error at that key, such as `at '/num'`. A cast such as `int` renders the removed key as `0`, so a
  schema edit that drops the key from `required`, or a template that loses its `if`, otherwise ships unnoticed.
- **A test of how a template renders a value decodes the render with Helm's YAML parser and compares the field with
  the value it should hold, the input itself where the template passes it through.** A grep or awk over the rendered
  text reads `'a''b'` and `"a'b"` as different values and an escaped quote as a quote. Set a string key to text that
  holds an apostrophe, a double quote, a backslash, a colon followed by a space, and a space followed by `#`, such as
  `a'b"c\d: #e`, through `--set-json`, since `--set` splits on commas and reads backslashes itself, and assert the
  decoded field. A key whose schema or template guards refuse such text gets the most demanding value both admit
  instead. To decode, copy the render into a throwaway chart and parse it there with `fromYaml`:

  ```bash
  decoded() { # <chart> [helm args...]: the render as {"docs": [...]}, parsed by Helm's YAML reader
    local d; d=$(mktemp -d); mkdir "$d/templates"
    local out s=0
    helm template t "$@" > "$d/render.yaml" || s=$?
    [ "$s" -eq 0 ] || { rm -rf "$d"; return "$s"; }
    printf 'apiVersion: v2\nname: decoder\nversion: 0.0.0\n' > "$d/Chart.yaml"
    printf '%s\n' '{{- $docs := list }}' \
      '{{- range regexSplit "(?m)^---$" (.Files.Get "render.yaml") -1 }}' \
      '{{- if trim . }}{{ $docs = append $docs (fromYaml .) }}{{ end }}' \
      '{{- end }}' '{{- toJson (dict "docs" $docs) }}' > "$d/templates/decoded.yaml"
    out=$(helm template d "$d") || s=$?
    rm -rf "$d"; [ "$s" -eq 0 ] || return "$s"
    printf '%s\n' "${out##*$'\n'}"
  }
  set -o pipefail # the render's failure fails the line; jq -e exits 1 when the field differs
  decoded . --set-json 'name="a'\''b\"c\\d: #e"' |
    jq -e --arg want 'a'\''b"c\d: #e' \
      '[.docs[] | select(.kind == "ConfigMap" and .metadata.name == "t-settings") | .data.name] == [$want]'
  ```

- **A change that rewrites how values render with no value meant to change,** such as a new quoting or a type-fixing
  function, compares the decoded render with the base commit's for the default values, with the keys that have no usable
  default set, and a few values an operator ordinarily sets: the two are equal, and the comparison counts only where
  both `decoded` calls return 0. A diff of the rendered text shows every line the quoting changed and hides the one
  value that changed with them. A field the change means to change is left out of that comparison and tested on its own,
  and so is a field that differs between two renders of the base commit, such as a generated password.
- **Render each branch that a toggle in the values selects,** including the ones no CI job installs, and compare the
  render with the toggle on against the render with it off, as §4 compares a key's values: each resource and field the
  toggle's branches render holds its expected value in each render. A template branch that no render reaches is not
  checked by `helm lint`, kubeconform, or a schema.
- **Read the comment and the schema description of each key and default map entry the change adds, or whose default or
  effect it changes, against §4,** one text at a time, and point to the words that name the situation and the symptom
  where §4 asks for them; add what is missing, or report it in a review.
- **Run `scripts/check-chart.mjs` of §1** over the chart. A change fixes the findings on the lines it writes and those
  the base commit's run lacks, outside a vendored chart (§1). A finding the base commit already has, on a line the
  change does not touch, is reported, in the change description or an issue, and neither fixed nor marked in passing.
  Where such findings keep the script out of CI, the job fails only on two kinds of finding in its `--json` output. One
  is a finding whose action holds a line the change adds or alters, as `git diff --unified=0` against the base commit
  lists them; the action runs from `line` to `endLine`. The other is a finding the base commit's run lacks, compared by
  file, rule, and `expr`, since a change to a line around an action can expose a finding on it. Make both runs and the
  diff from the repository root so that the paths match, and match a renamed file to its base path (`git diff -M`). A
  run that exits 2 fails the job.
- **Read the log of a Job test hook with `kubectl logs job/<name>`,** and keep the hook's delete policy at the default
  `before-hook-creation`, so the Job still exists when CI reads the log; `hook-succeeded` and `hook-failed` delete it
  first. `helm test --logs` reads Pod hooks only: Helm 4.3 and later skip a Job, and earlier versions, Helm 4.0 to 4.2
  included, fail with `unable to get pod`.

Which of these checks a change owes, and at which level, is `test-authoring`.

## Related skills

- `adr-authoring`: a decision record about what an operator can and cannot configure through a chart's values.
- `qubership-templates-guide` and `qubership-workflow-conventions`, from the `qubership-workflow-hub-usage` package: the
  GitHub Actions workflows that lint, test, and release a chart, starting from the catalog templates for chart lint and
  chart release.
- `test-authoring`: which tests a chart change owes.
- `telemetry-authoring`: what a `fail` or `required` message carries.
- `change-description-authoring`: the release note of a breaking change to the values.
