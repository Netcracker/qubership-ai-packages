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
| a string built from values | `{{ printf "%v:%v" .Values.image.repository .Values.image.tag \| quote }}` |
| an integer the chart needs to build the manifest, such as a container or Service port, that the schema types as `integer` and lists in `required` | `{{ .Values.port \| int }}` |
| such an integer, in a string field such as an annotation | `{{ .Values.maxBatch \| int64 \| quote }}` |
| an integer that only reaches the environment of a program with its own default, typed `["integer", "null"]` and not `required` | the `env` entry inside `{{- if not (kindIs "invalid" .Values.timeout) }}`, its value `{{ .Values.timeout \| int64 \| quote }}` |
| an int or a string, such as `maxSurge` or `targetPort`, a boolean, or a fractional number | `{{ .Values.maxSurge \| toJson }}` |
| a map or a list | `{{- toYaml .Values.resources \| nindent 12 }}` |
| a JSON document in a string, such as a value under ConfigMap `data` | `{{ .Values.providers \| toJson \| quote }}` |
| a value with no usable default | `{{ required "auth.issuerURL must be set" .Values.auth.issuerURL \| quote }}` |

`required` over a nested key reports its message only where every map above the key exists: with no `auth` in the
values, `.Values.auth.issuerURL` fails first with `nil pointer evaluating interface {}.issuerURL`. So `values.yaml`
keeps the parent map, empty if need be, and `values.schema.json` lists each map above the key in the `required` of the
map that holds it, since an operator's `auth: null` removes the map before the template runs and the schema then fails
naming `auth`. A key that only one mode needs is required inside the `if` of that mode.

Why the other forms fail:

- `'{{ .Values.x }}'` and `"{{ .Values.x }}"` end the YAML scalar wherever the value holds that quote character. The
  render then fails with a YAML parse error such as `did not find expected key`, naming the template file and a line
  of the rendered output but not the key; where a space and `#` follow the quote character, the render succeeds and
  drops the rest of the value as a comment. With `quote`, the render succeeds, and a value the field cannot hold is
  rejected by the API server with a message that names the field. An unset key renders `""` between hand-written
  quotes and nothing through `quote`, which YAML reads as null; where an install may leave unset a key the schema
  types as string and the field rejects null, write `{{ .Values.x | default "" | quote }}`.
- A bare `{{ .Values.x }}` fails the render on a value holding a colon followed by a space, silently drops everything
  after a space followed by `#`, and turns a string such as `0123` or `1e3` into a number.
- Helm reads a number in a values file as a float and prints 1000000 and above, and a fraction below 0.0001, in exponent
  form: `num: 1000000` renders as `1e+06` and `num: 0.00001` as `1e-05` through `quote` or bare interpolation, while
  `--set num=1000000` renders `1000000`. `int64` prints decimal digits whichever way the value came in, exactly up to
  2^53 (9007199254740992); a larger integer reaches the chart exactly only as a string or through `--set`.
- `printf "%s"` renders an unset value as `%!s(<nil>)` and a number as `%!s(float64=1.25)`, where `quote` and bare
  interpolation render nothing and `1.25`. Use `%v`. Pass a value that has to be set through `required` before
  `printf`. Do not reach for `default ""` to hide an unset value: `default` also replaces `false` and `0`, so an
  operator's `false` renders as an empty string. Where `false` or `0` is a valid value, test whether the key is set
  with `hasKey`.

`int` and `int64` turn a value they cannot parse, such as `2s`, into `0`, and an unset key into `0` as well. A values
file or `--set` that sets a key to `null` removes it before the schema is checked where the chart's `values.yaml` gives
the key a default; for a key `values.yaml` leaves out, the null reaches the schema. `type: integer` in the schema
refuses `2s`; what an unset key does depends on who needs the value. Where the chart needs it to build the manifest, as
a port it also writes into `containerPort` or a probe, the schema lists the key in `required` and the cast is enough.
Where the value only reaches a program that has a default of its own, the key is not `required` and its type is
`["integer", "null"]`, so an operator's null passes whether or not `values.yaml` lists the key, and the template leaves
the entry out for an unset key, with an `if` around it that tests `kindIs "invalid"` (a plain `if` also drops `0`) or a
helper that prints nothing for a null value, so the program falls back to its default; a chart refuses no value the
program accepts (§5). A value the schema cannot type, such as a duration that has to parse, is checked in a helper that
`fail`s with the key's name.

A key whose field takes a string and whose value an operator may write as a number, such as an image tag, a version,
or a numeric ID, has `"type": "string"` in `values.schema.json`. Helm parses `tag: 1.10` as the number 1.1 before any
template runs, and `quote` renders `"1.1"`; with the type, the render fails and names the key.

`scripts/check-chart.mjs`, in the directory that holds this file, checks the templates of a chart for this section
and §2. It needs only Node 22 or later:

```bash
node <directory of this skill>/scripts/check-chart.mjs [--json] [<chart directory or template file>...]
```

With no path, it checks every chart under the current directory, outside directories whose names start with a dot,
`node_modules`, and symlinked directories. A chart is a directory that holds a `Chart.yaml`, or werf's main chart, a
`.helm` directory with `templates/` that may have none. A chart brings every file Helm reads as its templates, those of
the subcharts kept unpacked under `charts/` included, except `NOTES.txt` and the paths `.helmignore` matches, matched as
Helm matches them, with Go's `filepath.Match`. A library chart, one whose `Chart.yaml` sets `type` to `library`, quoted
or not, brings only the files whose names start with `_`; where `type` is written so that the script cannot read it,
such as a block scalar or a value on the next line, the script says so on stderr and checks every template. A file
reached through several arguments or symlinks is checked once. A packaged subchart under `charts/` and a chart in a
directory whose name starts with a dot, such as werf's `.helm`, are not read, and the script names each on stderr;
unpack the one and pass the other as a path. An unpacked subchart is checked like the chart around it, because Helm
renders it; the findings in a vendored chart that the team does not maintain are fixed upstream, and §6 says how CI
keeps them from failing a change that does not write those lines. The script prints each finding as `file:line:col:
rule: action`, then once for each rule that fired, what goes wrong and the fix; `--json` prints one record per finding
with the whole message, and `--help` prints the usage, what a run reads, and the exit statuses. It exits 1 on a finding,
and 2 on an unknown option, a path it cannot read, a `.helmignore` rule on which Helm fails to load the chart (`**`, an
unclosed `[`, a trailing backslash), named with its file and line, or a packaged chart passed as a path. An action is
checked in the YAML scalar where it renders, so `{{-` and `-}}` count: `a: prefix-` followed by a line `{{- .Values.a
}}` is one longer scalar. A later line continues a plain scalar when it is deeper than the key of a mapping value that
starts on the key's line, or than the dash of a list entry that has no key, such as `- --flag=`. It reports:

- an action between hand-written quotes, unless the action prints only a string literal without that quote character,
  such as the escape `{{ "{{" }}`;
- an action that is a whole YAML value and whose last function is not one of these: a function of the table above other
  than `toYaml`, a function that returns an integer or a boolean (`int`, `len`, `add`, `eq`), a digest or base64
  function (`sha256sum`, `b64enc`), `indent` over one of them, or `nindent` over one of them or over YAML text:
  `toYaml`, `include`, `tpl`, `.Files.Get`, or a `.AsConfig` or `.AsSecrets` of `.Files.Glob`. After text of the same
  field, `nindent` passes only where its width is no deeper than the field's key, or than the dash of a list entry that
  has no key: a deeper line folds into the scalar, so `a: prefix{{ .Values.a | quote | nindent 2 }}` is reported as part
  of a longer scalar. YAML text, and `indent` over it, also passes on a line of its own, where it writes whole lines and
  joins no scalar beside it, unless a `{{-` joins it to a plain scalar that is still open and the action is written
  deeper than that scalar's node, its key or the dash of a list entry with no key: `a: prefix-` followed by an indented
  line `{{- include "x" . }}` is one longer scalar. A result of `float64`, `round`, `ceil`, `floor`, or a float
  arithmetic function such as `addf` is reported with a message of its own;
- an action that is a mapping key or part of one (`bare-key`), unless it ends in `quote` or another function of that
  list; inside a longer key only an integer or a boolean passes. The fix is `| quote`, or one `printf ... | quote` for
  the whole key;
- an action inside a longer plain scalar, such as `--level={{ .Values.level }}`, unless it prints an integer or a
  boolean;
- a `printf` verb other than `%v` over an argument whose type the script cannot show the verb takes. A field of
  `.Values`, a variable, the dot inside `with` or `range`, and `index` are all of unknown type; literals, the functions
  above, and the fields of `.Release`, `.Chart`, and `.Template` have a known one. A `*` width or precision over an
  argument that is not an integer is reported too, and the fix is `int`;
- a `printf` or `print` that appends `/` and a path, written in the format or as a string literal, to a value whose last
  name holds the word `url`, `uri`, or `endpoint`, outside the helper of §2;
- an action the script cannot parse (`unparsed-action`), such as one with an unclosed parenthesis or quote; nothing else
  in the action is checked, and `helm template` prints the exact error.

Review still has to catch what the script skips: the YAML rules skip the lines of a block scalar (`|` or `>`), whose
content is another format; the lines of a helper that build a string outside any YAML field; a URL in a value whose name
holds none of those words, such as `issuer`; a path that a nested call builds, such as `(printf "/%v" .Values.p)`; YAML
text that a `{{-` joins to an open scalar from a line written at or left of that scalar's node, where the script assumes
the helper's output starts with a line break; an action inside text on the line below a key that ends its line, such as
`args:` followed by an indented line `-addresses={{ .Values.host }}`, which the script does not check; a `nindent` at
the start of a line whose width is not a literal, or that is written at or left of the node of the scalar above; and a
value whose place in the YAML depends on which branch of an `if`, `with`, or `range` renders, or that follows a `define`
in the same template, since the script reads the branches and the helper bodies one after another as one text. A render
test (§6) covers the branches the values it sets turn on.

A line that holds `{{/* check-chart:ignore <rule>: <reason> */}}` is exempt from the rules the mark names, separated by
commas, and from no other; a mark that names no rule, an unknown one, one that cannot be marked (`unparsed-action`,
`float-value`, `ignore-mark`), or no reason is reported. Each other rule's message names the one restriction in
`values.schema.json` under which its line may be marked, and the reason names that restriction. For the YAML rules it is
an `enum` whose every member renders unchanged, or, between quotes, a `pattern` of plain characters such as
`^[A-Za-z0-9._/:-]*$`; for `printf-verb` and `url-printf` it is the type, `required`, or `pattern` the message states. A
pattern that excludes only the characters known to break a value misses others, and the value is whatever the operator
writes, so a belief about the values in use is not a reason. A deployment that renders with `--skip-schema-validation`
(§5) does not apply the schema, so there the line is fixed, not marked. In CI, run the file `apm install` deploys, such
as `.claude/skills/helmchart-authoring/scripts/check-chart.mjs` for Claude Code, in a job that runs `apm install` first,
on Node 22 or later (on GitHub Actions, after `actions/setup-node`). A copy committed to the repository keeps the rules
of the version it was copied from, and CI then disagrees with the agent after the package updates.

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
url: {{ include "mychart.joinURL" (list (required "auth.issuerURL must be set" .Values.auth.issuerURL) "/token") | quote }}
```

`printf "%s/path"` at each call site doubles the slash when the operator's value ends in one, and two call sites drift
apart as soon as one of them trims it. Keep `required` on the base at each call site: an unset base renders
`<nil>/path` and an empty one `/path`, both renders succeed, and the application fails at start. A path cannot follow a
query or a fragment, so give the base URL's key `"pattern": "^[^?#]*$"` in the schema.

## 3. Mounts

**When an application reads a whole directory and refuses entries it does not recognize, back that directory with a
volume that adds no entries of its own.** Never mount the root of a file system on a disk volume there. The root of an
ext4 file system holds `lost+found`, and the file-system check that runs after an unclean shutdown recreates it even
after someone deletes it, so the application stops starting right after a crash. A ConfigMap, Secret, or projected
volume holds only `..data`, a `..<timestamp>` directory, and a symlink per key: mount it whole where the application
skips names that start with a dot and follows symlinks. Otherwise mount each file through `subPath`, or a subdirectory
of a persistent volume through `subPath`. A directory the application only writes to, or reads by fixed file names,
needs none of this.

**A path the chart mounts comes from one source.** The template writes the path in `mountPath` and passes the same
value to the application, if the application takes it at all. A values key that reaches only the application, or only
the mount, makes the application read a file that does not exist; give the path no values key, or render the one key
into both places.

**Know when a mounted file changes under a running container.**

- A ConfigMap or Secret mounted whole is updated in every running Pod after the kubelet's next sync, including the
  old Pods of a rollout. A container that restarts in an old Pod reads the new files.
- A file mounted through `subPath`, and a value passed through `env` or `envFrom`, stays as it was when the container
  started. A container that restarts in an old Pod reads the current ConfigMap or Secret, so during a rollout old
  replicas can start with the new configuration. Where the old revision cannot read the new configuration, give the
  ConfigMap a new name with each change, such as one suffixed with a checksum of its content, or keep it readable by
  both revisions.
- A file that an init container or an entrypoint copies into an `emptyDir` lives as long as the Pod, not the container.
  A Secret entry removed later stays in the copy across container restarts, so text that tells the operator how to
  apply a change says to recreate the Pod (`kubectl rollout restart`), not to restart the container.

Where the application reads a mounted ConfigMap only at start, or reads it through `subPath` or `env`, put a checksum of
the rendered content on the Pod template, so that an upgrade that changes the file rolls the Pods. This holds for a
ConfigMap that can change; one with `immutable: true` rejects the update whatever the Pod carries, so give it a new name
with each change, as above, and the Pod template changes with the name:

```yaml
      annotations:
        checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . | sha256sum }}
```

The path form resolves against the chart being rendered; a named template in a library chart hashes the output of the
library's own named template instead, `{{ include "mylib.configmap" . | sha256sum }}`. Do not hash the rendered data of
a Secret: anyone who can read the Pod template can test guesses of a short password against the digest. Roll the Pods
on a Secret change with a value the operator changes with the secret, such as a revision key, with a digest of values
that are not secret, such as the name of an externally managed Secret, or with a reloader. A digest of a Secret is
acceptable only where every value in it is generated with high entropy, such as a random key.

An application that watches a file mounted whole and reloads it needs no checksum. A StatefulSet or DaemonSet with
`updateStrategy: OnDelete` keeps its Pods when the Pod template changes; text that tells the operator how to apply a
change to one says to delete its Pods, one at a time where availability matters.

## 4. Values: keys, defaults, and their descriptions

**Every key the chart documents reaches a template.** A key in `values.yaml`, in the schema, or in the chart's README
that no template renders is accepted and has no effect, and nothing tells the operator that their setting was ignored.
Check a new key by rendering the chart twice, with the toggles that guard the key on, once with the key at its default
and once at another valid value of its type, and compare the two renders; they differ at the resource and field the key
controls:

```bash
diff <(helm template . --set metrics.enabled=true) \
     <(helm template . --set metrics.enabled=true --set metrics.port=9191)
```

**A removed or renamed key fails the render.** A values file that still sets the old key otherwise renders with the
chart's default in its place, and an upgrade silently changes what that install gets, such as a memory limit that drops
to the default. `additionalProperties: false` rejects an unknown key only on the object that declares it, so close the
object that held the key, whether that is the root or an object below it. Helm validates the root after it merges the
dependencies into it, so a closed root declares every key Helm puts there: `global` (`{"type": "object"}`), which Helm
passes to every chart; the name, or the alias, of each dependency, under which Helm validates the subchart's values;
`tags`, where a dependency lists tags; and each key an `import-values` entry copies into the parent. A render with the
default values fails on a dependency name or an imported key the root leaves out. Where the object cannot be closed,
such as a map passed through `toYaml` or a root that a platform adds keys to, add a helper that lists the removed keys
by their full path and `fail`s naming each one that is set and the key that replaced it. Include it from a template that
every render evaluates and that renders no manifest, such as `templates/validate-values.yaml` holding only the include.
A library chart renders no file of its own, only the named templates other charts include, so there the guard is a named
template that each of the library's entry-point helpers includes.

A key that keeps its name and changes its shape, a list that becomes a map or the reverse, is removed too: rename it, or
type it in the schema so that a values file in the old shape fails naming it. The release note of a removed key tells an
operator who upgrades with `--reuse-values` to use `--reset-then-reuse-values` or to pass their values files again:
`--reuse-values` keeps the old chart's defaults, the removed key among them, and the render then fails for every
install, including the ones that never set the key.

**Shape a new value that the operator overrides in parts as a map keyed by name, not as a list,** where the order of
the entries does not matter. Helm merges maps key by key across `-f base.yaml -f site.yaml` and `--set`, and replaces a
list whole, so an operator who changes one entry of a list has to repeat every other entry, and a later values file
drops what an earlier one added. An operator removes a default entry of such a map with `name: null`; an empty map
`{}` keeps every default, where an empty list cleared them, so the key's comment and schema description say how to
remove an entry. `range` over a map visits the keys in sorted order, so an ordered chain stays a list: `args`, a list
of filters, and `env` where a value refers to another variable through `$(NAME)`, which Kubernetes resolves only
against the entries before it.

**The comment and the schema description of a values key change in the same commit as the template.** They are what
the operator reads, and a parameter UI that renders the schema shows only the description. Text that still describes
removed behavior is an install instruction someone follows. For a key with a default, the text names the situation
that calls for another value and what the operator observes when the value is wrong (the render error, the Pod state,
or the log line); a key whose default always fits needs only a description of what it sets. Helm takes defaults only
from `values.yaml` and ignores a `default` in the schema, which a parameter UI still shows, so the schema gives a key no
`default` or the one `values.yaml` has.

**A default that keeps its spelling and changes its meaning is a breaking change.** An install that never set the key
gets the new behavior on upgrade. Name the key, the old and new behavior, and the step that restores the old one in
the release note; what the note carries is `change-description-authoring`.

## 5. A check in the chart does not replace one in the application

Where the chart and the application it deploys are maintained together, a `required`, a `fail`, or a schema rule
rejects a mistake at render, earlier than the application would. A deployment without the chart runs none of them, and
one with `--skip-schema-validation` skips the schema. So a chart change does not remove or relax a check in the
application because the chart now makes it, and a template does not apply a default or a normalization that the
application depends on, such as a trailing slash trimmed in a helper, unless the application applies it too. The
reverse holds as well: the chart may refuse a value earlier than the application would, and never refuses one the
application accepts, such as an unset variable for which the application has a default. A value
that the chart computes for its own manifests and never passes to the application is outside this rule.

## 6. Check the chart

- **Every `fail` and `required` guard has a render test that expects the failure,** and every values file the
  repository ships (resource profiles, examples, test values) has a test that it still renders. A guard's test starts
  from values that render, changes only the key the guard checks, and asserts text of the guard's own message, so that
  the test fails when the guard is deleted and another guard or the schema still rejects the input. Where the schema
  rejects that value too, Helm reports the schema error before any template runs, so render with
  `--skip-schema-validation`, the mode in which the guard is the only check. `helm lint` and
  schema validation say nothing when a guard is deleted or edited into a no-op, and only the render of a shipped
  values file shows a guard that rejects a key the chart still uses.
- **A key whose schema type stands in for a guard (§1) has a render test that sets it to null,** with `--set
  <key>=null`. Where the chart needs the value, the render fails naming the key; where it only reaches a program with
  its own default, the render has no entry for it. A cast such as `int` renders the removed key as `0`, so a schema edit
  that drops the key from `required`, or a template that loses its `if`, otherwise ships unnoticed.
- **A test of how a template renders a value decodes the render with Helm's YAML parser and compares the value with the
  input.** A grep or awk over the rendered text reads `'a''b'` and `"a'b"` as different values and an escaped quote as a
  quote. Set a string key to text that holds an apostrophe, a double quote, a backslash, a colon followed by a space,
  and a space followed by `#`, such as `a'b"c\d: #e`, through `--set-json`, since `--set` splits on commas and reads
  backslashes itself, and assert that the decoded field equals it. A key whose schema `enum` or `pattern` refuses such
  text gets its widest admitted value instead. To decode, copy the render into a throwaway chart and parse it there with
  `fromYaml`; a document that does not parse comes back as a map holding only `Error`, so assert there is none:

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
  decoded . --set-json 'name="a'\''b\"c\\d: #e"' | jq -r '.docs[] | select(.kind == "ConfigMap") | .data.name'
  ```

- **A change that rewrites how values render with no value meant to change,** such as a new quoting or a type-fixing
  function, compares the decoded render with the base commit's for the default values and a few values an operator
  ordinarily sets: the two are equal, and the comparison counts only where both `decoded` calls return 0. A diff of the
  rendered text shows every line the quoting changed and hides the one value that changed with them. A field the change
  means to change is left out of that comparison and tested on its own.
- **Render each branch that a toggle in the values selects,** including the ones no CI job installs, and compare the
  render with the toggle on against the render with it off, as §4 compares a key's values: a branch that renders
  nothing leaves the two equal. A template branch that no render reaches is not checked by `helm lint`, kubeconform,
  or a schema.
- **Run `scripts/check-chart.mjs` of §1** over the chart. A change fixes the findings on the lines it writes. A finding
  on a line the change does not touch is reported, in the change description or an issue, and neither fixed nor marked
  in passing; where such findings keep the script out of CI, fail the job only on findings the base commit does not
  have: run it with `--json` on both and compare the records by rule and action text.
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
