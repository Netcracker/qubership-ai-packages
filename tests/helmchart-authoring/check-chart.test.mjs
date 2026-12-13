import { describe, test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { chmodSync, mkdtempSync, mkdirSync, writeFileSync, symlinkSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import process from "node:process";
import { fileURLToPath } from "node:url";

const SCRIPT = join(
  dirname(fileURLToPath(import.meta.url)),
  "../../agent-packages/helmchart-authoring/.apm/skills/helmchart-authoring/scripts/check-chart.mjs",
);
const { checkTemplate } = await import(SCRIPT);

// Each finding as "<source line> → <rule>", so one comparison shows every finding and the line it is on.
function findings(template) {
  const lines = template.split("\n");
  return checkTemplate(template).map((f) => `${lines[f.line - 1].trim()} → ${f.rule}`);
}

describe("check-chart", () => {
  test("a value is reported as quoted only when the template writes the quotes", () => {
    const template = [
      "a: '{{ .Values.a }}'",
      'b: "{{ .Values.b }}"',
      "c: 'prefix-{{ .Values.c }}'",
      "- '{{ $v }}'",
      'd: ["{{ .Values.d }}"]',
      'k: "abc',
      '  {{ .Values.k }}"',
      "e: {{ .Values.e | quote }}",
      "# f: '{{ .Values.f }}'",
      "g: it's {{ .Values.g }}",
      'h: "say \\"hi\\" {{ .Values.h }}"',
      "i: 'it''s {{ .Values.i }}'",
      '{"j":"{{ .Values.j }}"}',
    ].join("\n");
    assert.deepEqual(findings(template), [
      "a: '{{ .Values.a }}' → quoted-interpolation",
      'b: "{{ .Values.b }}" → quoted-interpolation',
      "c: 'prefix-{{ .Values.c }}' → quoted-interpolation",
      "- '{{ $v }}' → quoted-interpolation",
      'd: ["{{ .Values.d }}"] → quoted-interpolation',
      '{{ .Values.k }}" → quoted-interpolation',
      "g: it's {{ .Values.g }} → bare-in-scalar",
      'h: "say \\"hi\\" {{ .Values.h }}" → quoted-interpolation',
      "i: 'it''s {{ .Values.i }}' → quoted-interpolation",
      '{"j":"{{ .Values.j }}"} → quoted-interpolation',
    ]);
  });

  test("a quoted action that prints only a literal without the quote character is not reported", () => {
    const template = [
      "summary: 'Instance {{ \"{{\" }} $labels.instance {{ \"}}\" }} down'",
      'a: "x {{ `{{` }} y"',
      "b: 'x {{ \"it's\" }} y'",
      'c: "x {{ "a\\\\b" }} y"',
    ].join("\n");
    assert.deepEqual(findings(template), [
      "b: 'x {{ \"it's\" }} y' → quoted-interpolation",
      'c: "x {{ "a\\\\b" }} y" → quoted-interpolation',
    ]);
  });

  test("a whole value in a YAML field is reported unless its last function fixes the type", () => {
    const template = [
      "a: {{ .Values.a }}",
      "- {{ $v }}",
      "{{- range .Values.items }}",
      "name: {{ .name }}",
      "{{- end }}",
      'maxSurge: {{ .Values.maxSurge | default "25%" }}',
      "sq: {{ .Values.sq | squote }}",
      'fullname: {{ include "mychart.fullname" . }}',
      "port:",
      "  {{ .Values.port }}",
      "s: {{ .Values.s | quote }}",
      "i: {{ .Values.i | int }}",
      "j: {{ .Values.j | int64 | quote }}",
      "k: {{ .Values.k | toJson }}",
      'on: {{ eq .Values.mode "on" }}',
      "pw: {{ .Values.pw | b64enc }}",
      "n: {{ .Release.Revision }}",
      "c: x {{/* a note */}}",
      "port2:",
      "  {{ .Values.port | int }}",
      "{{- $v := .Values.v }}",
      "enabled: {{ if .Values.x }}true{{ else }}false{{ end }}",
      "z: {{ $z := 1 }}{{ $z | int }}",
      "inIf: {{ if .Values.x }}{{ .Values.inIf }}{{ end }}",
      "assigned: {{ $c := .Values.c }}{{ $c }}",
      '{"data":{"j1":{{ .Values.j1 }}}}',
      '{"j2":{{ .Values.j2 | quote }}}',
      "{",
      '  "j3":{{ .Values.j3 }},',
      "}",
      "url:{{ .Values.u }}",
      '"list": [',
      "  {{ .Values.l1 }},",
      "  {{ .Values.l2 | quote }},",
      "  foo-{{ .Values.l3 }},",
      "]",
      "args:",
      "  [ {{ .Values.l4 }} ]",
      '"top":{{ .Values.top }}',
    ].join("\n");
    assert.deepEqual(findings(template), [
      "a: {{ .Values.a }} → bare-value",
      "- {{ $v }} → bare-value",
      "name: {{ .name }} → bare-value",
      'maxSurge: {{ .Values.maxSurge | default "25%" }} → bare-value',
      "sq: {{ .Values.sq | squote }} → bare-value",
      'fullname: {{ include "mychart.fullname" . }} → bare-value',
      "{{ .Values.port }} → bare-value",
      "inIf: {{ if .Values.x }}{{ .Values.inIf }}{{ end }} → bare-value",
      "assigned: {{ $c := .Values.c }}{{ $c }} → bare-value",
      '{"data":{"j1":{{ .Values.j1 }}}} → bare-value',
      '"j3":{{ .Values.j3 }}, → bare-value',
      "{{ .Values.l1 }}, → bare-value",
      "foo-{{ .Values.l3 }}, → bare-in-scalar",
      "[ {{ .Values.l4 }} ] → bare-value",
    ]);
  });

  test("a whole value that ends in a hash or an encoding is reported unless YAML reads the text back unchanged", () => {
    const template = [
      'checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . | sha256sum }}',
      "sha1: {{ .Values.x | sha1sum }}",
      "sha512: {{ .Values.x | sha512sum }}",
      "json: {{ .Values.x | mustToJson }}",
      "decoded: {{ .Values.x | b64dec }}",
      "adler: {{ .Values.x | adler32sum }}",
    ].join("\n");
    assert.deepEqual(findings(template), [
      "decoded: {{ .Values.x | b64dec }} → bare-value",
      "adler: {{ .Values.x | adler32sum }} → bare-value",
    ]);
  });

  test("an action in a mapping key is reported as a key unless its last function fixes the type", () => {
    const template = [
      "{{ $k }}: x",
      "m:",
      "  {{ .Values.nested }}: {{ .Values.v | quote }}",
      "prefix-{{ .Values.part }}: x",
      "{ {{ .Values.inFlow }}: x }",
      "{{ $k | quote }}: x",
      "port-{{ .Values.port | int }}: x",
      "value: {{ .Values.value }}",
      "{{ .Values.base }}{{ if .Values.suffixed }}-suffix{{ end }}: x",
    ].join("\n");
    assert.deepEqual(findings(template), [
      "{{ $k }}: x → bare-key",
      "{{ .Values.nested }}: {{ .Values.v | quote }} → bare-key",
      "prefix-{{ .Values.part }}: x → bare-key",
      "{ {{ .Values.inFlow }}: x } → bare-key",
      "value: {{ .Values.value }} → bare-value",
      "{{ .Values.base }}{{ if .Values.suffixed }}-suffix{{ end }}: x → bare-key",
    ]);
  });

  test("an action inside a longer plain scalar is reported unless it prints an integer or a boolean", () => {
    const template = [
      "image: {{ .Values.repo }}:{{ .Values.tag }}",
      "- --log-level={{ .Values.logLevel }}",
      "- --port={{ .Values.port | int }}",
      "msg: hello {{ .Values.name }}",
      "- {{ .Values.level | quote }}",
      'image2: {{ printf "%v:%v" .Values.repo .Values.tag | quote }}',
      "g: it's {{ .Values.g | quote }}",
      "- --enabled={{ eq .Values.mode \"on\" }}",
    ].join("\n");
    assert.deepEqual(findings(template), [
      "image: {{ .Values.repo }}:{{ .Values.tag }} → bare-in-scalar",
      "image: {{ .Values.repo }}:{{ .Values.tag }} → bare-in-scalar",
      "- --log-level={{ .Values.logLevel }} → bare-in-scalar",
      "msg: hello {{ .Values.name }} → bare-in-scalar",
      "g: it's {{ .Values.g | quote }} → bare-in-scalar",
    ]);
  });

  test("a plain scalar continued on a deeper line is checked as one scalar, and nindent starts a line of its own", () => {
    const template = [
      "arg: --level=",
      "    {{ .Values.level }}",
      "    {{ .Values.lq | quote }}",
      "containers:",
      "  - name: app",
      '    {{- include "mychart.env" . | nindent 4 }}',
      "  - name: sidecar",
      '    {{ include "mychart.extra" . }}',
      "w: x",
      "{{ .Values.w }}",
      "args:",
      "  - --flag=",
      "   {{ .Values.flag | quote }}",
      "  - name: n",
      "    {{ .Values.sibling }}",
    ].join("\n");
    assert.deepEqual(findings(template), [
      "{{ .Values.level }} → bare-in-scalar",
      "{{ .Values.lq | quote }} → bare-in-scalar",
      "{{ .Values.flag | quote }} → bare-in-scalar",
    ]);
  });

  test("an action is checked in the scalar that its trim markers join it to", () => {
    const template = [
      "a: prefix-",
      "{{- .Values.a }}",
      "b: prefix-",
      "{{- if .Values.on }}",
      "{{- .Values.b }}",
      "{{- end }}",
      "c: {{ .Values.c1 | int }}",
      "{{- .Values.c2 }}",
      "d: prefix-{{ .Values.d1 | int -}}",
      "{{ .Values.d2 }}",
      "e: {{ .Values.e1 | quote }}",
      "{{- .Values.e2 | quote }}",
      "f:",
      "{{- .Values.f }}",
      "labels:",
      '  {{- include "mychart.labels" . | nindent 4 }}',
      "{{- if .Values.g }}",
      "g: {{ .Values.g | quote }}",
      "{{- end }}",
      "env:",
      '  {{- include "mychart.env" . | indent 2 }}',
      '  {{- include "mychart.extraEnv" . | indent 2 }}',
      "h: {{ .Values.h | quote }}",
      '{{- include "mychart.more" . }}',
      "i: {{ .Values.i | quote }}",
      "{{- if not .Values.ok }}",
      '{{- fail "ok is required" }}',
      "{{- end }}",
      "{{ if.Values.j -}}",
      "j: {{ .Values.j | quote }}",
      "{{- end }}",
      "containers:",
      "  - name: app",
      '    {{- include "mychart.env" . | nindent 4 }}',
      "      {{ .Values.k }}",
      "k: v",
      '  {{- include "mychart.deeper" . | nindent 2 }}',
      "    {{ .Values.k2 }}",
      "l: prefix-",
      '  {{- include "mychart.value" . }}',
      "m: prefix-",
      "  {{- toYaml .Values.m }}",
      "n: prefix-",
      '  {{- .Files.Get "n.txt" }}',
      "securityContext:",
      "  {{- if .Values.drop }}",
      "  drop:",
      "    - ALL",
      "  {{- else -}}",
      "  {{ toYaml .Values.securityContext | nindent 2 }}",
      "  {{- end }}",
    ].join("\n");
    assert.deepEqual(findings(template), [
      "{{- .Values.a }} → bare-in-scalar",
      "{{- .Values.b }} → bare-in-scalar",
      "{{- .Values.c2 }} → bare-in-scalar",
      "{{ .Values.d2 }} → bare-in-scalar",
      "e: {{ .Values.e1 | quote }} → bare-in-scalar",
      "{{- .Values.e2 | quote }} → bare-in-scalar",
      "{{- .Values.f }} → bare-value",
      '{{- include "mychart.deeper" . | nindent 2 }} → bare-in-scalar',
      "{{ .Values.k2 }} → bare-in-scalar",
      '{{- include "mychart.value" . }} → bare-in-scalar',
      "{{- toYaml .Values.m }} → bare-in-scalar",
      '{{- .Files.Get "n.txt" }} → bare-in-scalar',
    ]);
  });

  test("a nindent ends the scalar before it only when its text is no deeper than the node of that scalar", () => {
    const template = [
      "a: prefix{{ .Values.a | quote | nindent 2 }}",
      "m:",
      "  b: text{{ toYaml .Values.b | nindent 2 }}",
      "args:",
      "  - --c={{ .Values.c | quote | nindent 4 }}",
      "  - --d={{ toYaml .Values.d | nindent 2 }}",
      "  - name: e{{ toYaml .Values.e | nindent 4 }}",
      "  - name: f{{ .Values.f | quote | nindent 5 }}",
      "g: prefix-",
      "    {{- .Values.g | quote | nindent 2 }}",
      "h: prefix-",
      "    {{- .Values.h | quote | nindent $width }}",
      'i: prefix-{{ quote (printf "| nindent %v" .Values.i) }}',
      "j: prefix-",
      '{{- quote (printf "| nindent %v" .Values.j) }}',
      "k: prefix-{{ .Values.k | nindent 0 | trim }}",
      "l: prefix{{ nindent 2 (quote .Values.l) }}",
      "n: prefix{{ quote (nindent 0 .Values.n) }}",
      "o: prefix{{ .Values.o | quote | nindent $width }}",
      'p: "closed"{{ .Values.p | quote | nindent 2 }}',
      "nested:",
      "  - - --q={{ .Values.q | quote | nindent 5 }}",
      "  - - --r={{ toYaml .Values.r | nindent 4 }}",
      "s:",
      '      {{- include "mychart.none" . | nindent 2 -}}',
      "      t: prefix{{ .Values.t | quote | nindent 4 }}",
      "securityContext:",
      '{{- include "mychart.securityContext" . | nindent 2 }}',
      "  {{ toYaml .Values.extra | indent 2 | trim }}",
      "labels:",
      '  {{- include "mychart.labels" . | nindent 4 }}',
      "  {{- with .Values.labels }}",
      "    {{- toYaml . | nindent 4 -}}",
      "  {{- end }}",
    ].join("\n");
    assert.deepEqual(findings(template), [
      "a: prefix{{ .Values.a | quote | nindent 2 }} → bare-in-scalar",
      "- --c={{ .Values.c | quote | nindent 4 }} → bare-in-scalar",
      "- name: f{{ .Values.f | quote | nindent 5 }} → bare-in-scalar",
      "{{- .Values.g | quote | nindent 2 }} → bare-in-scalar",
      'i: prefix-{{ quote (printf "| nindent %v" .Values.i) }} → bare-in-scalar',
      '{{- quote (printf "| nindent %v" .Values.j) }} → bare-in-scalar',
      "k: prefix-{{ .Values.k | nindent 0 | trim }} → bare-in-scalar",
      "l: prefix{{ nindent 2 (quote .Values.l) }} → bare-in-scalar",
      "n: prefix{{ quote (nindent 0 .Values.n) }} → bare-in-scalar",
      "o: prefix{{ .Values.o | quote | nindent $width }} → bare-in-scalar",
      "- - --q={{ .Values.q | quote | nindent 5 }} → bare-in-scalar",
      '{{- include "mychart.none" . | nindent 2 -}} → bare-key',
      "t: prefix{{ .Values.t | quote | nindent 4 }} → bare-in-scalar",
    ]);
  });

  test("an else starts from the scalar its if stood in when the if is on an earlier line", () => {
    const template = [
      "{{- if .Values.peer -}}",
      "- group: a",
      "  namespace: {{ .Values.namespace }}",
      "{{- else -}}",
      "- group: b",
      "{{- end }}",
      "open: text",
      "{{- if .Values.x }}",
      "more: 1",
      "{{- else -}}",
      "{{ .Values.joined | quote }}",
      "{{- end }}",
    ].join("\n");
    assert.deepEqual(findings(template), [
      "namespace: {{ .Values.namespace }} → bare-value",
      "{{ .Values.joined | quote }} → bare-in-scalar",
    ]);
  });

  test("each branch of an if starts from the quote the if stood in", () => {
    const template = [
      'a: "{{ if .Values.x }}x"',
      '{{ else }}{{ .Values.a }}"',
      "{{ end }}",
      'b: "{{ if .Values.x }}x"',
      "{{ else }}",
      '{{ .Values.b }}"',
      "{{ end }}",
      'c: "{{ if .Values.x }}x"{{ else }}{{ .Values.c }}"{{ end }}',
      'd: {{ if .Values.x }}"x"{{ else }}{{ .Values.d | quote }}{{ end }}',
    ].join("\n");
    assert.deepEqual(findings(template), [
      '{{ else }}{{ .Values.a }}" → quoted-interpolation',
      '{{ .Values.b }}" → quoted-interpolation',
      'c: "{{ if .Values.x }}x"{{ else }}{{ .Values.c }}"{{ end }} → quoted-interpolation',
    ]);
  });

  test("an action in a branch of an if is checked with the text of its branch and the text around the if", () => {
    const template = [
      "a: {{ if .Values.x }}{{ .Values.a1 | quote }}{{ else }}{{ .Values.a2 | quote }}{{ end }}",
      "b: {{ if .Values.x }}{{ .Values.b1 }}{{ else }}none{{ end }}",
      "c: {{ if .Values.x }}{{ .Values.c1 | quote }}{{ else }}{{ .Values.c2 | quote }}{{ end }}-suffix",
      "d: prefix-{{ if .Values.x }}{{ .Values.d1 | quote }}{{ end }}",
      "{{ if .Values.x }}{{ .Values.text }}{{ else }}e: fallback{{ end }}",
    ].join("\n");
    assert.deepEqual(findings(template).map((f) => f.split(" → ")[1] + " on " + f.slice(0, 2)), [
      "bare-value on b:",
      "bare-in-scalar on c:",
      "bare-in-scalar on c:",
      "bare-in-scalar on d:",
    ]);
  });

  test("each branch of an if starts from the flow depth the if saw", () => {
    const template = [
      "{{- if .Values.x }}",
      'args: ["a",',
      "{{- else }}",
      'args: ["b",',
      "{{- end }}",
      '  "c"]',
      "port:",
      "  {{ .Values.port }}",
      "{{ .Values.w }}",
      "x: [ {{- if .Values.a }}",
      "{{- else }}",
      "{{ .Values.q }},",
      "{{- end }}",
      "]",
      "y: [",
      "  1 ] {{- if .Values.a }}",
      "{{- else }}",
      "{{ .Values.yy }}-z",
      "{{- end }}",
    ].join("\n");
    assert.deepEqual(findings(template), [
      "{{ .Values.port }} → bare-value",
      "{{ .Values.q }}, → bare-value",
    ]);
  });

  test("a value whose last function returns a float is reported as a float", () => {
    const template = [
      "a: {{ .Values.a | float64 }}",
      "b: {{ .Values.b | ceil }}",
      "c: {{ round .Values.c 2 }}",
      "d: {{ .Values.d | float64 | toJson }}",
      "e: {{ .Values.e | float64 | int }}",
      "f: {{ add1f .Values.f }}",
    ].join("\n");
    assert.deepEqual(findings(template), [
      "a: {{ .Values.a | float64 }} → float-value",
      "b: {{ .Values.b | ceil }} → float-value",
      "c: {{ round .Values.c 2 }} → float-value",
      "f: {{ add1f .Values.f }} → float-value",
    ]);
  });

  test("nindent makes YAML text a field value and indent keeps the kind of what it indents, through the pipe or as its argument", () => {
    const template = [
      "a: {{- toYaml .Values.a | nindent 4 }}",
      "b: {{- .Values.b | toYaml | nindent 4 }}",
      "c: {{- $.Values.c | toJson | nindent 4 }}",
      "d: {{- (toYaml .Values.d) | nindent 4 }}",
      "e: {{- nindent 4 (toYaml .Values.e) }}",
      'f: {{- include "mychart.labels" . | nindent 4 }}',
      "g: {{- .Values.g | int | indent 2 }}",
      "h: {{- .Values.h | nindent 4 }}",
      "i: {{- .Values.i | toString | nindent 4 }}",
      "j: {{- nindent 4 .Values.j }}",
      'k: {{- toJson .Values.k | trimAll "\\"" | nindent 4 }}',
      "labels:",
      '  {{- include "mychart.labels" . | nindent 4 }}',
      "spec:",
      '  {{ include "mychart.spec" . }}',
      "data:",
      '{{ .Files.Get "app.ini" | indent 2 }}',
      "conf:",
      '{{ (.Files.Glob "conf/*").AsConfig | indent 2 }}',
      "secrets:",
      '  {{- (.Files.Glob "s/*").AsSecrets | nindent 2 }}',
      "other:",
      '{{ (.Files.Glob "conf/*").Other | indent 2 }}',
      "l: {{ toYaml .Values.l }}",
      "m: {{ .Values.m | mustToYaml }}",
      'n: {{ include "mychart.labels" . | indent 4 }}',
      "o: {{ .Values.o | toJson | indent 2 }}",
      "resources:",
      "{{ toYaml .Values.resources | indent 2 }}",
    ].join("\n");
    assert.deepEqual(findings(template), [
      "h: {{- .Values.h | nindent 4 }} → bare-value",
      "i: {{- .Values.i | toString | nindent 4 }} → bare-value",
      "j: {{- nindent 4 .Values.j }} → bare-value",
      'k: {{- toJson .Values.k | trimAll "\\"" | nindent 4 }} → bare-value',
      '{{ (.Files.Glob "conf/*").Other | indent 2 }} → bare-value',
      "l: {{ toYaml .Values.l }} → bare-value",
      "m: {{ .Values.m | mustToYaml }} → bare-value",
      'n: {{ include "mychart.labels" . | indent 4 }} → bare-value',
    ]);
  });

  test("in a helper, only lines that are YAML fields are checked", () => {
    const template = [
      '{{- define "mychart.fullname" -}}',
      "{{ .Release.Name }}-{{ .Chart.Name }}",
      "name: {{ .Values.name }}",
      "label: {{ .Values.label | quote }}",
      "{{- end -}}",
      '{{- define "mychart.name" -}}',
      "{{- default .Chart.Name .Values.nameOverride | trunc 63 }}",
      "{{- end -}}",
      '{{- define "mychart.capabilities" -}}',
      "drop:",
      "  - ALL",
      "{{- end -}}",
      '{{- define "mychart.resources" -}}',
      "  {{- if .Values.resources }}",
      "    {{- toYaml .Values.resources | nindent 4 }}",
      "  {{- end }}",
      "{{- end -}}",
    ].join("\n");
    assert.deepEqual(findings(template), ["name: {{ .Values.name }} → bare-value"]);
  });

  test("a block scalar's lines are skipped up to the next line indented no deeper than its key", () => {
    const template = [
      "data:",
      "  config.json: |",
      '    {"url": "{{ .Values.url }}"}',
      "",
      '    {"other": "{{ .Values.other }}"}',
      "{{ .Values.extra | indent 4 }}",
      '    {"after": "{{ .Values.after }}"}',
      "  plain: {{ .Values.plain }}",
      "steps:",
      "  - script: |",
      "      echo {{ .Values.cmd }}",
      "    image: {{ .Values.image }}",
      "    env: '{{ .Values.env }}'",
      "  - |",
      "    {{ .Values.inItem }}",
      "  - {{ .Values.nextItem }}",
    ].join("\n");
    assert.deepEqual(findings(template), [
      "plain: {{ .Values.plain }} → bare-value",
      "image: {{ .Values.image }} → bare-value",
      "env: '{{ .Values.env }}' → quoted-interpolation",
      "- {{ .Values.nextItem }} → bare-value",
    ]);
  });

  test("a printf verb is reported over an argument whose type it may not take, wherever the printf stands", () => {
    const template = [
      'a: {{ printf "%s:%s" .Values.repo .Values.tag | quote }}',
      'b: {{ printf "%v:%v" .Values.repo .Values.tag | quote }}',
      'c: {{ printf "%s-config" (include "mychart.fullname" .) | quote }}',
      'd: {{ printf "%s-config" $name | quote }}',
      'e: {{ printf "%s" (required "e is required" .Values.e) | quote }}',
      'g: {{ include "x" (printf "%s" .Values.g) | quote }}',
      'h: {{ .Values.h | printf "%s" | quote }}',
      'i: {{ .Values.i | toString | printf "%s" | quote }}',
      'j: {{ printf "%d" .Values.j | quote }}',
      'k: {{ printf "%d" (.Values.k | int64) | quote }}',
      'k2: {{ printf "%d" (.Values.k2 | toString) | quote }}',
      'f: {{ printf "%.2f" (.Values.f | float64) | quote }}',
      'f2: {{ printf "%.2f" (.Values.f2 | toString) | quote }}',
      'l: {{ printf "%[1]v-%[1]s" .Values.l | quote }}',
      'm: {{ printf "%s" (index .Values "m-n") | quote }}',
      'n: {{ printf "%s-%s" .Release.Name .Chart.Name | quote }}',
      'o: {{ printf "%s" (.Values.o | sha512sum) | quote }}',
      'p: {{ printf "%s" (.Values.p | toPrettyJson) | quote }}',
      'q: {{ printf "%t" (eq .Values.q "b") | quote }}',
      'r: {{ printf "%*s" 5 .Values.r | quote }}',
      's: {{ printf "%[2]*[1]d" .Values.s 5 | quote }}',
      't: {{ printf "\\x25d" .Values.t | quote }}',
      'w1: {{ printf "%q" 65 | quote }}',
      'w2: {{ printf "%x" (float64 1.5) | quote }}',
      'w3: {{ printf "%b" (float64 1.5) | quote }}',
      'w4: {{ printf "%o" (float64 1.5) | quote }}',
      'w5: {{ printf "%q" true | quote }}',
      "w6: {{ printf \"%d\" 'a' | quote }}",
      "w7: {{ printf \"%s\" 'a' | quote }}",
      '{{- $p := .Values.port }}{{ $u := printf "%d" .Values.port }}',
      '{{- $w = printf "%d" .Values.port }}',
      'u: {{ printf "%d" $p | quote }}',
      '{{ with .Values.tag }}v: {{ printf "%s" . | quote }}{{ end }}',
      '{{- with printf "%d" .Values.port }}{{ end }}',
      '{{- if eq (printf "%d" .Values.port) "1" }}{{ end }}',
    ].join("\n");
    assert.deepEqual(findings(template), [
      'a: {{ printf "%s:%s" .Values.repo .Values.tag | quote }} → printf-verb',
      'a: {{ printf "%s:%s" .Values.repo .Values.tag | quote }} → printf-verb',
      'd: {{ printf "%s-config" $name | quote }} → printf-verb',
      'e: {{ printf "%s" (required "e is required" .Values.e) | quote }} → printf-verb',
      'g: {{ include "x" (printf "%s" .Values.g) | quote }} → printf-verb',
      'h: {{ .Values.h | printf "%s" | quote }} → printf-verb',
      'j: {{ printf "%d" .Values.j | quote }} → printf-verb',
      'k2: {{ printf "%d" (.Values.k2 | toString) | quote }} → printf-verb',
      'f2: {{ printf "%.2f" (.Values.f2 | toString) | quote }} → printf-verb',
      'l: {{ printf "%[1]v-%[1]s" .Values.l | quote }} → printf-verb',
      'm: {{ printf "%s" (index .Values "m-n") | quote }} → printf-verb',
      'r: {{ printf "%*s" 5 .Values.r | quote }} → printf-verb',
      's: {{ printf "%[2]*[1]d" .Values.s 5 | quote }} → printf-verb',
      't: {{ printf "\\x25d" .Values.t | quote }} → printf-verb',
      'w4: {{ printf "%o" (float64 1.5) | quote }} → printf-verb',
      'w5: {{ printf "%q" true | quote }} → printf-verb',
      "w7: {{ printf \"%s\" 'a' | quote }} → printf-verb",
      '{{- $p := .Values.port }}{{ $u := printf "%d" .Values.port }} → printf-verb',
      '{{- $w = printf "%d" .Values.port }} → printf-verb',
      'u: {{ printf "%d" $p | quote }} → printf-verb',
      '{{ with .Values.tag }}v: {{ printf "%s" . | quote }}{{ end }} → printf-verb',
      '{{- with printf "%d" .Values.port }}{{ end }} → printf-verb',
      '{{- if eq (printf "%d" .Values.port) "1" }}{{ end }} → printf-verb',
    ]);
  });

  test("a path joined to a value named as a URL is reported outside the joinURL helper", () => {
    const template = [
      'a: {{ printf "%v/auth/token" .Values.issuerURL | quote }}',
      'b: {{ printf "%v/api" .Values.server.endpoint | quote }}',
      'c: {{ printf "%v/auth" (.Values.issuerURL | toString | trimSuffix "/") | quote }}',
      'd: {{ printf "%v/%v" .Values.issuerURL .Values.path | quote }}',
      'e: {{ printf "%v/api" (index .Values "issuerURL") | quote }}',
      'f: {{ printf "%v/x" .Values.apiURLPrefix | quote }}',
      'g: {{ print .Values.issuerURL "/token" | quote }}',
      '{{ printf "%v/%v" $base $path }}',
      'h: {{ printf "%v/config.yaml" .Values.configDir | quote }}',
      'i: {{ printf "%v/32" .Values.ipAddress | quote }}',
      'j: {{ printf "%v/certs" .Values.securityDir | quote }}',
      'k: {{ include "mychart.joinURL" (list .Values.issuerURL "/auth") | quote }}',
      'l: {{ printf "%v%v" .Values.issuerURL "/token" | quote }}',
      'm: {{ printf "%v%v" .Values.name "/token" | quote }}',
      'n: {{ printf "%v-%v" .Values.issuerURL "/token" | quote }}',
      'o: {{ printf "%v%*v" .Values.issuerURL 5 "/token" | quote }}',
      'p: {{ printf "%v%*v" .Values.issuerURL 20 "/token" | quote }}',
      'q: {{ printf "%v%-*v" .Values.issuerURL 20 "/token" | quote }}',
      'r: {{ printf "%v%20v" .Values.issuerURL "/token" | quote }}',
      's: {{ printf "%v%.*v" .Values.issuerURL 0 "/token" | quote }}',
      't: {{ printf "%v%.*v" .Values.issuerURL 3 "/token" | quote }}',
      'u: {{ printf "%v%*v" .Values.issuerURL $w "/token" | quote }}',
      'v1: {{ printf "%v%6.1s" .Values.issuerURL "/token" | quote }}',
      'v2: {{ printf "%v%x" .Values.issuerURL "/token" | quote }}',
      'v3: {{ printf "%v%#v" .Values.issuerURL "/token" | quote }}',
      'v4: {{ printf "%v%4s" .Values.issuerURL "/t😀" | quote }}',
      'v5: {{ printf "%v%#s" .Values.issuerURL "/token" | quote }}',
      '{{- $token := printf "%v/auth/token" .Values.issuerURL }}',
      '{{- with $u := printf "%v/auth" .Values.issuerURL }}{{ end }}',
    ].join("\n");
    assert.deepEqual(findings(template), [
      'a: {{ printf "%v/auth/token" .Values.issuerURL | quote }} → url-printf',
      'b: {{ printf "%v/api" .Values.server.endpoint | quote }} → url-printf',
      'c: {{ printf "%v/auth" (.Values.issuerURL | toString | trimSuffix "/") | quote }} → url-printf',
      'd: {{ printf "%v/%v" .Values.issuerURL .Values.path | quote }} → url-printf',
      'e: {{ printf "%v/api" (index .Values "issuerURL") | quote }} → url-printf',
      'f: {{ printf "%v/x" .Values.apiURLPrefix | quote }} → url-printf',
      'g: {{ print .Values.issuerURL "/token" | quote }} → url-printf',
      'l: {{ printf "%v%v" .Values.issuerURL "/token" | quote }} → url-printf',
      'o: {{ printf "%v%*v" .Values.issuerURL 5 "/token" | quote }} → url-printf',
      'q: {{ printf "%v%-*v" .Values.issuerURL 20 "/token" | quote }} → url-printf',
      't: {{ printf "%v%.*v" .Values.issuerURL 3 "/token" | quote }} → url-printf',
      'u: {{ printf "%v%*v" .Values.issuerURL $w "/token" | quote }} → url-printf',
      'u: {{ printf "%v%*v" .Values.issuerURL $w "/token" | quote }} → printf-verb',
      'v5: {{ printf "%v%#s" .Values.issuerURL "/token" | quote }} → url-printf',
      '{{- $token := printf "%v/auth/token" .Values.issuerURL }} → url-printf',
      '{{- with $u := printf "%v/auth" .Values.issuerURL }}{{ end }} → url-printf',
    ]);
  });

  test("a field read from a group's result is one printf argument, named by its last field", () => {
    const template = [
      'a: {{ printf "%v/token" (.Values.auth).issuerURL | quote }}',
      'b: {{ printf "%v/token" ((.Values.a).auth).baseUrl | quote }}',
      'c: {{ printf "%v/token" (.Values.auth).name | quote }}',
    ].join("\n");
    assert.deepEqual(findings(template), [
      'a: {{ printf "%v/token" (.Values.auth).issuerURL | quote }} → url-printf',
      'b: {{ printf "%v/token" ((.Values.a).auth).baseUrl | quote }} → url-printf',
    ]);
  });

  test("an ignore mark exempts only the rules it names, on the line that holds it", () => {
    const template = [
      "a: '{{ .Values.a }}' {{/* check-chart:ignore quoted-interpolation: the schema pattern ^[a-z0-9-]*$ */}}",
      "b: '{{ .Values.b }}'",
      "c: '{{ .Values.c }}' {{/* check-chart:ignore bare-value: names another rule */}}",
      "e: '{{ printf \"%s\" .Values.e }}' {{/* check-chart:ignore quoted-interpolation: a schema pattern */}}",
      "f: '{{ printf \"%s\" .Values.f }}' {{/* check-chart:ignore quoted-interpolation, printf-verb: a string pattern */}}",
      "d: '{{ .Values.d }}' # check-chart:ignore quoted-interpolation: in a YAML comment",
    ].join("\n");
    assert.deepEqual(findings(template), [
      "b: '{{ .Values.b }}' → quoted-interpolation",
      "c: '{{ .Values.c }}' {{/* check-chart:ignore bare-value: names another rule */}} → quoted-interpolation",
      "e: '{{ printf \"%s\" .Values.e }}' {{/* check-chart:ignore quoted-interpolation: a schema pattern */}} → printf-verb",
      "d: '{{ .Values.d }}' # check-chart:ignore quoted-interpolation: in a YAML comment → quoted-interpolation",
    ]);
  });

  test("a mark that names no rule, a rule that cannot be marked, or no reason is reported and exempts nothing", () => {
    const template = [
      "a: '{{ .Values.a }}' {{/* check-chart:ignore quoted-interpolation: the schema pattern ^[a-z0-9-]*$ */}}",
      "g: '{{ .Values.g }}' {{/* check-chart:ignore: names no rule */}}",
      "h: '{{ .Values.h }}' {{/* check-chart:ignore quoted-interpolation */}}",
      "i: '{{ .Values.i }}' {{/* check-chart:ignore unparsed-action: cannot be marked */}}",
      "k: {{ .Values.k | float64 }} {{/* check-chart:ignore float-value: cannot be marked */}}",
      "j: '{{ .Values.j }}' {{/* check-chart:ignore no-such-rule: unknown */}}",
      "l: '{{ .Values.l }}' {{/* check-chart:ignore quoted-interpolation: */}}",
    ].join("\n");
    assert.deepEqual(findings(template), [
      "g: '{{ .Values.g }}' {{/* check-chart:ignore: names no rule */}} → quoted-interpolation",
      "g: '{{ .Values.g }}' {{/* check-chart:ignore: names no rule */}} → ignore-mark",
      "h: '{{ .Values.h }}' {{/* check-chart:ignore quoted-interpolation */}} → quoted-interpolation",
      "h: '{{ .Values.h }}' {{/* check-chart:ignore quoted-interpolation */}} → ignore-mark",
      "i: '{{ .Values.i }}' {{/* check-chart:ignore unparsed-action: cannot be marked */}} → quoted-interpolation",
      "i: '{{ .Values.i }}' {{/* check-chart:ignore unparsed-action: cannot be marked */}} → ignore-mark",
      "k: {{ .Values.k | float64 }} {{/* check-chart:ignore float-value: cannot be marked */}} → float-value",
      "k: {{ .Values.k | float64 }} {{/* check-chart:ignore float-value: cannot be marked */}} → ignore-mark",
      "j: '{{ .Values.j }}' {{/* check-chart:ignore no-such-rule: unknown */}} → quoted-interpolation",
      "j: '{{ .Values.j }}' {{/* check-chart:ignore no-such-rule: unknown */}} → ignore-mark",
      "l: '{{ .Values.l }}' {{/* check-chart:ignore quoted-interpolation: */}} → quoted-interpolation",
      "l: '{{ .Values.l }}' {{/* check-chart:ignore quoted-interpolation: */}} → ignore-mark",
    ]);
  });

  test("two marks on one line exempt the rules of both", () => {
    const template = [
      "a: x-{{ .Values.a }}-{{ printf \"%d\" .Values.n }} {{/* check-chart:ignore bare-in-scalar: enum */}}" +
        " {{/* check-chart:ignore printf-verb: required integer */}}",
      "b: x-{{ .Values.b }}-{{ printf \"%d\" .Values.n }} {{/* check-chart:ignore bare-in-scalar: enum */}}",
    ].join("\n");
    assert.deepEqual(findings(template).map((f) => f.split(" → ")[1] + " on " + f.slice(0, 2)), [
      "printf-verb on b:",
    ]);
  });

  // Each row is sized so that work proportional to the number of actions takes a fraction of a second, and work
  // proportional to its square, as when every action revisits the ones before it, takes fifteen seconds or more.
  for (const [layout, count, piece] of [
    ["side by side", 100000, "{{ .Values.x | int }}"],
    ["each after a character of text", 100000, "x{{ .Values.x | int }}"],
    ["each in an if with an else", 20000, "{{ if .Values.c }}{{ .Values.x | int }}{{ else }}0{{ end }}"],
  ]) {
    test(`a scalar of many actions, ${layout}, is checked in time proportional to their number`, () => {
      const started = performance.now();
      assert.deepEqual(checkTemplate("a: " + piece.repeat(count)), []);
      const seconds = (performance.now() - started) / 1000;
      assert.ok(seconds < 5, `checkTemplate took ${seconds.toFixed(1)} s for ${count} actions`);
    });
  }

  test("a long run of spaces before a {{- action is trimmed in time proportional to its length", () => {
    const started = performance.now();
    assert.deepEqual(checkTemplate("a: " + " ".repeat(200000) + "x{{- .Values.x | int }}"), []);
    const seconds = (performance.now() - started) / 1000;
    assert.ok(seconds < 5, `checkTemplate took ${seconds.toFixed(1)} s for 200000 spaces`);
  });

  test("a finding after a multi-line comment is reported on its own line", () => {
    const template = [
      "{{- /*",
      "a comment",
      "over three lines */ -}}",
      "{{- /* a */",
      "-}}",
      "a: {{ .Values.a }}",
    ].join("\n");
    assert.deepEqual(findings(template), ["a: {{ .Values.a }} → bare-value"]);
  });

  test("an action that does not parse is reported, and the actions after it are checked", () => {
    const template = [
      "a: {{ .Values.a) }}",
      "{{- $v := (.Values.v)) }}",
      "b: {{ (.Values.b }}",
      'e1: {{ printf "\\U0011ffff" | quote }}',
      'e2: {{ (printf "\\ud800") | quote }}',
      'e3: {{ printf "\\777" | quote }}',
      'e4: {{ printf "\\q" | quote }}',
      "e5: {{ 'ab' | int }}",
      "e6: {{ '' | int }}",
      'e7: {{ printf "\\u12" | quote }}',
      'e8: {{ printf "\\x" | quote }}',
      'e9: {{ printf "\\xzz" | quote }}',
      'e10: {{ printf "\\8" | quote }}',
      'e11: {{ printf "\\12" | quote }}',
      'ok: {{ printf "\\u00e9\\x41\\101\\"\\\\" | quote }}',
      "c: {{ .Values.c }}",
    ].join("\n");
    assert.deepEqual(findings(template), [
      "a: {{ .Values.a) }} → unparsed-action",
      "{{- $v := (.Values.v)) }} → unparsed-action",
      "b: {{ (.Values.b }} → unparsed-action",
      'e1: {{ printf "\\U0011ffff" | quote }} → unparsed-action',
      'e2: {{ (printf "\\ud800") | quote }} → unparsed-action',
      'e3: {{ printf "\\777" | quote }} → unparsed-action',
      'e4: {{ printf "\\q" | quote }} → unparsed-action',
      "e5: {{ 'ab' | int }} → unparsed-action",
      "e6: {{ '' | int }} → unparsed-action",
      'e7: {{ printf "\\u12" | quote }} → unparsed-action',
      'e8: {{ printf "\\x" | quote }} → unparsed-action',
      'e9: {{ printf "\\xzz" | quote }} → unparsed-action',
      'e10: {{ printf "\\8" | quote }} → unparsed-action',
      'e11: {{ printf "\\12" | quote }} → unparsed-action',
      "c: {{ .Values.c }} → bare-value",
    ]);
  });
});

describe("check-chart command", () => {
  const CHART_YAML = "apiVersion: v2\nname: chart\nversion: 0.1.0\n";

  // A temporary directory holding `files`, a map from a path to its content.
  function tree(t, files) {
    const dir = mkdtempSync(join(tmpdir(), "check-chart-"));
    t.after(() => rmSync(dir, { recursive: true, force: true }));
    for (const [path, content] of Object.entries(files)) {
      mkdirSync(dirname(join(dir, path)), { recursive: true });
      writeFileSync(join(dir, path), content);
    }
    return dir;
  }

  function run(cwd, args, script = SCRIPT) {
    return spawnSync(process.execPath, [script, ...args], { cwd, encoding: "utf8" });
  }

  // The `file:line:col: rule` prefix of each finding line of the text output.
  function reported(stdout) {
    return stdout.split("\n").filter((l) => /^\S+:\d+:\d+: /.test(l)).map((l) => /^(\S+:\d+:\d+: [\w-]+)/.exec(l)[1]);
  }

  test("a chart with findings exits 1, names each one, and explains each rule once after them", (t) => {
    const dir = tree(t, {
      "chart/Chart.yaml": CHART_YAML,
      "chart/templates/cm.yaml": "data:\n  a: '{{ .Values.a }}'\n  b: '{{ .Values.b }}'\n",
    });
    const result = run(dir, ["chart"]);
    assert.equal(result.status, 1, result.stderr);
    assert.deepEqual(reported(result.stdout), [
      "chart/templates/cm.yaml:2:7: quoted-interpolation",
      "chart/templates/cm.yaml:3:7: quoted-interpolation",
    ]);
    assert.equal(result.stdout.split("\nquoted-interpolation: A template action").length - 1, 1, result.stdout);
  });

  test("every file Helm reads as a template is checked, and NOTES.txt and what .helmignore excludes are not", (t) => {
    const bare = "a: {{ .Values.a }}\n";
    const dir = tree(t, {
      "chart/Chart.yaml": CHART_YAML,
      "chart/.helmignore": "# fixtures\ntemplates/fixtures/\n*.bak\n",
      "chart/templates/_helpers.tpl": bare,
      "chart/templates/cm.json": bare,
      "chart/templates/sub/cm.yaml": bare,
      "chart/templates/NOTES.txt": bare,
      "chart/templates/fixtures/cm.yaml": bare,
      "chart/templates/old.yaml.bak": bare,
      "chart/charts/sub/Chart.yaml": CHART_YAML,
      "chart/charts/sub/templates/cm.yaml": bare,
      "chart/charts/sub/templates/fixtures/cm.yaml": bare,
      "chart/charts/_off/Chart.yaml": CHART_YAML,
      "chart/charts/_off/templates/cm.yaml": bare,
      "chart/charts/.hidden/Chart.yaml": CHART_YAML,
      "chart/charts/.hidden/templates/cm.yaml": bare,
    });
    const result = run(dir, ["chart"]);
    assert.equal(result.status, 1, result.stderr);
    assert.deepEqual(reported(result.stdout), [
      "chart/templates/_helpers.tpl:1:4: bare-value",
      "chart/templates/cm.json:1:4: bare-value",
      "chart/templates/sub/cm.yaml:1:4: bare-value",
      "chart/charts/sub/templates/cm.yaml:1:4: bare-value",
      "chart/charts/sub/templates/fixtures/cm.yaml:1:4: bare-value",
    ]);
  });

  test("a library chart is checked only in the templates whose names start with _", (t) => {
    const bare = "a: {{ .Values.a }}\n";
    const dir = tree(t, {
      "lib/Chart.yaml": CHART_YAML + "type: library\n",
      "lib/templates/_cm.tpl": bare,
      "lib/templates/cm.yaml": bare,
      "commented/Chart.yaml": CHART_YAML + "type: library # shared helpers\n",
      "commented/templates/cm.yaml": bare,
      "quoted/Chart.yaml": CHART_YAML + "type: 'library' # shared helpers\n",
      "quoted/templates/cm.yaml": bare,
      "doubleQuotedKey/Chart.yaml": CHART_YAML + '"type": library\n',
      "doubleQuotedKey/templates/cm.yaml": bare,
      "singleQuotedKey/Chart.yaml": CHART_YAML + "'type': \"library\"\n",
      "singleQuotedKey/templates/cm.yaml": bare,
      "tagged/Chart.yaml": CHART_YAML + "type: !!str library\n",
      "tagged/templates/cm.yaml": bare,
      "other/Chart.yaml": CHART_YAML + "type: library#x\n",
      "other/templates/cm.yaml": bare,
      "nested/Chart.yaml": CHART_YAML + "annotations:\n  type: library\n",
      "nested/templates/cm.yaml": bare,
    });
    const result = run(dir, ["lib", "commented", "quoted", "doubleQuotedKey", "singleQuotedKey", "tagged", "other", "nested"]);
    assert.equal(result.status, 1, result.stderr);
    assert.equal(result.stderr, "");
    assert.deepEqual(reported(result.stdout), [
      "lib/templates/_cm.tpl:1:4: bare-value",
      "other/templates/cm.yaml:1:4: bare-value",
      "nested/templates/cm.yaml:1:4: bare-value",
    ]);
  });

  // The spellings of a chart's type that the script does not read: Helm takes each as type: library.
  for (const [spelling, chartYaml] of [
    ["a folded block scalar", CHART_YAML + "type: >-\n  library\n"],
    ["a value on the next line", CHART_YAML + "type:\n  library\n"],
    ["an anchored value", CHART_YAML + "type: &type library\n"],
    ["a flow mapping", "{apiVersion: v2, name: chart, version: 0.1.0, type: library}\n"],
  ]) {
    test(`a chart whose type is written as ${spelling} is checked in every template and named on stderr`, (t) => {
      const dir = tree(t, { "chart/Chart.yaml": chartYaml, "chart/templates/cm.yaml": "a: {{ .Values.a }}\n" });
      const result = run(dir, ["chart"]);
      assert.equal(result.status, 1, result.stderr);
      assert.equal(
        result.stderr,
        "check-chart: chart/Chart.yaml: cannot read the chart's type, as it is not written on a line of its own, " +
          "such as type: library; every template is checked, as in an application chart. In a library chart, the " +
          "findings outside the files whose names start with _ do not apply\n",
      );
      assert.deepEqual(reported(result.stdout), ["chart/templates/cm.yaml:1:4: bare-value"]);
    });
  }

  // Each row: what the pattern shows of Go's filepath.Match, which Helm matches .helmignore with, the files under
  // templates/, and those of them Helm still renders.
  for (const [rule, pattern, files, rendered] of [
    ["? matches one character", "?.yaml", ["a.yaml", "ab.yaml"], ["ab.yaml"]],
    ["a class matches one character of its set", "[a-c].yaml", ["b.yaml", "d.yaml"], ["d.yaml"]],
    ["a class that starts with ^ matches a character outside its set", "[^a].yaml", ["a.yaml", "b.yaml"], ["a.yaml"]],
    ["a backslash takes * as itself", "\\*.yaml", ["*.yaml", "a.yaml"], ["a.yaml"]],
    ["a backslash in a class takes the next character as itself", "[\\d].yaml", ["5.yaml", "d.yaml"], ["5.yaml"]],
    ["a range whose ends are reversed matches nothing", "[z-a].yaml", ["a.yaml", "m.yaml"], ["a.yaml", "m.yaml"]],
    ["* does not match a slash", "templates/*.yaml", ["a.yaml", "sub/a.yaml"], ["sub/a.yaml"]],
    ["a class matches a slash", "templates/sub[/x]a.yaml", ["b.yaml", "sub/a.yaml", "subxa.yaml"], ["b.yaml"]],
    ["a pattern without a slash matches the base name", "a*.yaml", ["b.yaml", "sub/ab.yaml"], ["b.yaml"]],
    ["a * takes as much as the rest of the pattern needs", "*a*b.yaml", ["xaxb.yaml", "xaxc.yaml"], ["xaxc.yaml"]],
    ["a syntax error after the point where \"abc\" stops matching is not an error", "zzz*[", ["a.yaml"], ["a.yaml"]],
    ["a byte order mark before the first rule is dropped", "\uFEFFa.yaml", ["a.yaml", "b.yaml"], ["b.yaml"]],
  ]) {
    test(`.helmignore ${JSON.stringify(pattern)}: ${rule}`, (t) => {
      const dir = tree(t, {
        "Chart.yaml": CHART_YAML,
        ".helmignore": pattern + "\n",
        ...Object.fromEntries(files.map((f) => [`templates/${f}`, "a: {{ .Values.a }}\n"])),
      });
      const result = run(dir, ["."]);
      assert.equal(result.stderr, "");
      assert.deepEqual(reported(result.stdout), rendered.map((f) => `templates/${f}:1:4: bare-value`));
    });
  }

  test("a negated .helmignore rule ignores every path it does not match", (t) => {
    const bare = "a: {{ .Values.a }}\n";
    const dir = tree(t, {
      "all/Chart.yaml": CHART_YAML,
      "all/.helmignore": "!*\n",
      "all/templates/cm.yaml": bare,
      "yaml/Chart.yaml": CHART_YAML,
      "yaml/.helmignore": "!*.yaml\n",
      "yaml/templates/cm.yaml": bare,
    });
    const result = run(dir, ["all", "yaml"]);
    assert.equal(result.stderr, "");
    assert.deepEqual(reported(result.stdout), ["all/templates/cm.yaml:1:4: bare-value"]);
  });

  test("a .helmignore pattern with many * is matched without trying every split of the name", (t) => {
    const dir = tree(t, {
      "Chart.yaml": CHART_YAML,
      ".helmignore": "*a*a*a*a*a*a*a*a*a*a*a*a*b\n",
      [`templates/${"a".repeat(60)}.yaml`]: "a: {{ .Values.a }}\n",
    });
    // A matcher that backtracks over every * needs hours here.
    const result = spawnSync(process.execPath, [SCRIPT, "."], { cwd: dir, encoding: "utf8", timeout: 30000 });
    assert.equal(result.error?.code, undefined, "check-chart did not finish in 30 s");
    assert.deepEqual(reported(result.stdout), [`templates/${"a".repeat(60)}.yaml:1:4: bare-value`]);
  });

  const SYNTAX_ERROR = ' with "syntax error in pattern": a [ class is not closed, a range has no end, as in [a-], ' +
    "or the pattern ends in a backslash";
  for (const [what, helmignore, message] of [
    ["a class that is not closed", "# fixtures\n[abc\n", `bad/.helmignore:2: Helm rejects "[abc"${SYNTAX_ERROR}`],
    ["a range with no end", "[a-]\n", `bad/.helmignore:1: Helm rejects "[a-]"${SYNTAX_ERROR}`],
    ["a trailing backslash", "x\\\n", `bad/.helmignore:1: Helm rejects "x\\"${SYNTAX_ERROR}`],
    ["**", "*.bak\n\nx/**\n", 'bad/.helmignore:3: Helm does not support ** in "x/**"'],
  ]) {
    test(`a .helmignore rule with ${what} exits 2 with a message that names the file, the line, and the rule`, (t) => {
      const dir = tree(t, {
        "bad/Chart.yaml": CHART_YAML,
        "bad/.helmignore": helmignore,
        "bad/templates/cm.yaml": "a: {{ .Values.a }}\n",
        "good/Chart.yaml": CHART_YAML,
        "good/templates/cm.yaml": "a: {{ .Values.a }}\n",
      });
      const result = run(dir, ["bad", "good"]);
      assert.equal(result.status, 2, result.stderr);
      assert.equal(result.stderr, `check-chart: ${message}\n`);
      assert.deepEqual(reported(result.stdout), ["good/templates/cm.yaml:1:4: bare-value"]);
    });
  }

  test("templates and subcharts reached through symlinks are checked, and a symlink cycle ends", (t) => {
    const bare = "a: {{ .Values.a }}\n";
    const dir = tree(t, {
      "chart/Chart.yaml": CHART_YAML,
      "chart/templates/cm.yaml": "a: {{ .Values.a | quote }}\n",
      "shared/cm.yaml": bare,
      "sub/Chart.yaml": CHART_YAML,
      "sub/templates/cm.yaml": bare,
    });
    symlinkSync(join(dir, "shared"), join(dir, "chart", "templates", "linked"));
    symlinkSync(join(dir, "chart", "templates"), join(dir, "chart", "templates", "loop"));
    mkdirSync(join(dir, "chart", "charts"));
    symlinkSync(join(dir, "sub"), join(dir, "chart", "charts", "sub"));
    const result = run(dir, ["chart"]);
    assert.equal(result.status, 1, result.stderr);
    assert.deepEqual(reported(result.stdout), [
      "chart/templates/linked/cm.yaml:1:4: bare-value",
      "chart/charts/sub/templates/cm.yaml:1:4: bare-value",
    ]);
  });

  // A chart whose templates/a and templates/b are symlinks to one directory that holds x.yaml.
  function linkedTwice(t, helmignore) {
    const dir = tree(t, {
      "chart/Chart.yaml": CHART_YAML,
      "chart/.helmignore": helmignore,
      "chart/templates/cm.yaml": "a: {{ .Values.a | quote }}\n",
      "shared/x.yaml": "a: {{ .Values.a }}\n",
    });
    symlinkSync(join(dir, "shared"), join(dir, "chart", "templates", "a"));
    symlinkSync(join(dir, "shared"), join(dir, "chart", "templates", "b"));
    return dir;
  }

  test("a file that .helmignore excludes under one symlink is checked under the other", (t) => {
    const result = run(linkedTwice(t, "templates/a/x.yaml\n"), ["chart"]);
    assert.equal(result.stderr, "");
    assert.deepEqual(reported(result.stdout), ["chart/templates/b/x.yaml:1:4: bare-value"]);
  });

  test("a file reached through two symlinks is reported once, under the first path", (t) => {
    const result = run(linkedTwice(t, ""), ["chart"]);
    assert.equal(result.stderr, "");
    assert.deepEqual(reported(result.stdout), ["chart/templates/a/x.yaml:1:4: bare-value"]);
  });

  test("a template named by several arguments is reported once", (t) => {
    const dir = tree(t, { "chart/Chart.yaml": CHART_YAML, "chart/templates/cm.yaml": "a: {{ .Values.a }}\n" });
    const result = run(dir, ["chart", "chart/templates/cm.yaml", "./chart/", "."]);
    assert.equal(result.stderr, "");
    assert.deepEqual(reported(result.stdout), ["chart/templates/cm.yaml:1:4: bare-value"]);
    assert.match(result.stdout, /^check-chart: 1 finding\(s\) in 1 file\(s\)\./m);
  });

  test("with no path, every chart under the current directory is checked, and a dot directory holding a chart is named on stderr", (t) => {
    const bare = "a: {{ .Values.a }}\n";
    const dir = tree(t, {
      "deploy/app/Chart.yaml": CHART_YAML,
      "deploy/app/templates/cm.yaml": bare,
      "deploy/app/examples/inner/Chart.yaml": CHART_YAML,
      "deploy/app/examples/inner/templates/cm.yaml": bare,
      ".hidden/Chart.yaml": CHART_YAML,
      ".hidden/templates/cm.yaml": bare,
      "node_modules/pkg/Chart.yaml": CHART_YAML,
      "node_modules/pkg/templates/cm.yaml": bare,
    });
    symlinkSync(join(dir, "node_modules", "pkg"), join(dir, "linked"));
    const result = run(dir, []);
    assert.equal(result.status, 1, result.stderr);
    assert.equal(
      result.stderr,
      "check-chart: .hidden is not searched, as its name starts with a dot; pass it as a path to check it\n",
    );
    assert.deepEqual(reported(result.stdout), [
      "deploy/app/templates/cm.yaml:1:4: bare-value",
      "deploy/app/examples/inner/templates/cm.yaml:1:4: bare-value",
    ]);
  });

  test("--json prints each finding with its rule, line, and a message that names the argument", (t) => {
    const dir = tree(t, {
      "chart/Chart.yaml": CHART_YAML,
      "chart/templates/cm.yaml": [
        'a: {{ printf "%d" .Values.port | quote }}',
        'b: {{ printf "%v/token" .Values.issuerURL | quote }}',
        'c: {{ printf "%*v" .Values.width "x" | quote }}',
        'd: {{ printf "%.*f" .Values.digits 1.5 | quote }}',
      ].join("\n"),
    });
    const result = run(dir, ["--json", "chart"]);
    assert.equal(result.status, 1, result.stderr);
    const records = JSON.parse(result.stdout);
    assert.deepEqual(records.map((r) => [r.rule, r.line, r.message.split(". ")[0]]), [
      ["printf-verb", 1, 'printf "%d" formats .Values.port with %d'],
      ["url-printf", 2, 'printf "%v/token" appends a path to .Values.issuerURL'],
      ["printf-verb", 3, 'printf "%*v" takes .Values.width as a * width, which has to be an int'],
      ["printf-verb", 4, 'printf "%.*f" takes .Values.digits as a * precision, which has to be an int'],
    ]);
  });

  test("--json gives each finding the last line of its action, which expr alone does not show for printf", (t) => {
    const dir = tree(t, {
      "chart/Chart.yaml": CHART_YAML,
      "chart/templates/cm.yaml": [
        'url: {{ printf "%v/token"',
        "       .Values.issuerURL | quote }}",
        "size: {{ .Values.size",
        "        | toString }}",
        "name: {{ .Values.name }}",
        "q: '{{ .Values.q",
        "   }}'",
        "u: {{ .Values.u | quote)",
        "   }}",
        "m: {{/* check-chart:ignore",
        "   */}}",
      ].join("\n"),
    });
    const result = run(dir, ["--json", "chart"]);
    assert.equal(result.status, 1, result.stderr);
    const records = JSON.parse(result.stdout);
    assert.deepEqual(records.map((r) => [r.rule, r.line, r.endLine]).sort((x, y) => x[1] - y[1]), [
      ["url-printf", 1, 2],
      ["bare-value", 3, 4],
      ["bare-value", 5, 5],
      ["quoted-interpolation", 6, 7],
      ["unparsed-action", 8, 9],
      ["ignore-mark", 10, 11],
    ]);
  });

  test("a clean chart exits 0 and prints nothing", (t) => {
    const dir = tree(t, { "chart/Chart.yaml": CHART_YAML, "chart/templates/cm.yaml": "a: {{ .Values.a | quote }}\n" });
    const result = run(dir, ["chart"]);
    assert.equal(result.status, 0, result.stdout + result.stderr);
    assert.equal(result.stdout, "");
  });

  test("a directory with no Chart.yaml exits 2 and says what to pass", (t) => {
    const dir = tree(t, { "README.md": "" });
    const result = run(dir, ["."]);
    assert.equal(result.status, 2, result.stderr);
    assert.equal(
      result.stderr,
      "check-chart: no Chart.yaml under . outside directories whose names start with a dot, node_modules, and " +
        "symlinked directories; pass a chart directory, such as werf's .helm, or a template file\n",
    );
  });

  test("werf's .helm with templates/ and no Chart.yaml is a chart: named on stderr from the root, checked as a path or from inside", (t) => {
    const dir = tree(t, {
      ".helm/templates/cm.yaml": "a: {{ .Values.a }}\n",
      ".other/templates/cm.yaml": "a: {{ .Values.a }}\n",
      "app/templates/cm.yaml": "a: {{ .Values.a }}\n",
      "chart/Chart.yaml": CHART_YAML,
      "chart/templates/cm.yaml": "a: {{ .Values.a | quote }}\n",
    });
    const fromRoot = run(dir, []);
    assert.equal(fromRoot.status, 0, fromRoot.stderr);
    assert.equal(
      fromRoot.stderr,
      "check-chart: .helm is not searched, as its name starts with a dot; pass it as a path to check it\n",
    );
    assert.deepEqual(reported(run(dir, [".helm"]).stdout), [".helm/templates/cm.yaml:1:4: bare-value"]);
    assert.deepEqual(reported(run(join(dir, ".helm"), []).stdout), ["templates/cm.yaml:1:4: bare-value"]);
    assert.equal(run(dir, ["app"]).status, 2);
  });

  test("a template file passed as a path is checked alone, as the template of a chart", (t) => {
    const dir = tree(t, {
      "chart/Chart.yaml": CHART_YAML,
      "chart/templates/cm.yaml": "a: {{ .Values.a }}\n",
      "chart/templates/other.yaml": "b: {{ .Values.b }}\n",
    });
    const result = run(dir, ["--json", "chart/templates/cm.yaml"]);
    assert.equal(result.status, 1, result.stderr);
    assert.deepEqual(JSON.parse(result.stdout).map((r) => [r.file, r.rule, r.line, r.col]), [
      ["chart/templates/cm.yaml", "bare-value", 1, 4],
    ]);
  });

  test("a packaged chart passed as a path exits 2 and says to unpack it", (t) => {
    const dir = tree(t, { "chart-0.1.0.tgz": "not read" });
    const result = run(dir, ["chart-0.1.0.tgz"]);
    assert.equal(result.status, 2, result.stderr);
    assert.equal(
      result.stderr,
      "check-chart: chart-0.1.0.tgz is a packaged chart; unpack it with tar -xzf and pass the directory\n",
    );
  });

  test("a packaged subchart is named on stderr as not read unless .helmignore excludes it, and the chart's own templates are checked", (t) => {
    const dir = tree(t, {
      "chart/Chart.yaml": CHART_YAML,
      "chart/templates/cm.yaml": "a: {{ .Values.a }}\n",
      "chart/charts/sub-0.1.0.tgz": "not read",
      "chart/charts/legacy-1.0.0.tgz": "ignored",
      "chart/.helmignore": "charts/legacy-1.0.0.tgz\n",
    });
    const result = run(dir, ["chart"]);
    assert.equal(result.status, 1, result.stderr);
    assert.equal(
      result.stderr,
      "check-chart: chart/charts/sub-0.1.0.tgz is a packaged subchart; unpack it to check its templates\n",
    );
    assert.deepEqual(reported(result.stdout), ["chart/templates/cm.yaml:1:4: bare-value"]);
  });

  test("each message names the fix, and the condition for a mark on every rule a mark may name", (t) => {
    const dir = tree(t, {
      "chart/Chart.yaml": CHART_YAML,
      "chart/templates/cm.yaml": [
        "a: '{{ .Values.a }}'",
        "b: {{ .Values.b }}",
        "c: x-{{ .Values.c }}",
        "d: {{ .Values.d | float64 }}",
        'e: {{ printf "%d" .Values.e | quote }}',
        'f: {{ printf "%v/token" .Values.issuerURL | quote }}',
        "g: {{ .Values.g | quote) }}",
        "h: {{ .Values.h | quote }} {{/* check-chart:ignore: names no rule */}}",
        'i: {{ template "x.name" . }}',
        "{{ .Values.j }}: x",
      ].join("\n"),
    });
    const result = run(dir, ["--json", "chart"]);
    assert.equal(result.status, 1, result.stderr);
    const fix = {
      "quoted-interpolation": "keep the empty text or leave the entry out",
      "bare-value": "write include with the same arguments, and pipe that",
      "bare-in-scalar": "Render the whole scalar in one action",
      "float-value": "End it with | toJson",
      "printf-verb": "toString for %s, int64 for %d, float64 for %f, %e, and %g. A * width or precision that is not an " +
        "integer prints %!(BADWIDTH) or %!(BADPREC), and %v does not repair it: convert that argument with int",
      "url-printf": "Join the two in the one helper of helmchart-authoring §2",
      "unparsed-action": "helm template reports the exact error",
      "ignore-mark": "{{/* check-chart:ignore bare-value: <reason> */}}",
      "bare-key": "End it with | quote; where text surrounds the action, render the whole key in one action",
    };
    // The restriction a mark rests on, for each rule a mark may name; the other rules carry no mark sentence.
    const mark = {
      "quoted-interpolation": "admits only strings that render unchanged between the quotes",
      "bare-value": "gives the key an enum and each member renders unchanged",
      "bare-in-scalar": "gives every key in the scalar an enum",
      "printf-verb": "lists it, and each map above it, in required",
      "url-printf": "a pattern that rejects a trailing slash",
      "bare-key": "each member renders unchanged as this key",
    };
    const records = JSON.parse(result.stdout);
    assert.deepEqual([...new Set(records.map((r) => r.rule))], Object.keys(fix));
    // For each rule, the expected text its message lacks, and a mark sentence where it should have none.
    const missing = Object.fromEntries(records.map((r) => [r.rule, [
      ...[fix[r.rule], ...(r.rule in mark ? ["Mark the line only where", mark[r.rule]] : [])]
        .filter((text) => !r.message.includes(text)),
      ...(!(r.rule in mark) && r.message.includes("Mark the line only where") ? ["(unexpected mark sentence)"] : []),
    ]]));
    assert.deepEqual(missing, Object.fromEntries(Object.keys(fix).map((rule) => [rule, []])));
  });

  test("an unknown option exits 2 and names the option before the usage line", (t) => {
    const dir = tree(t, { "chart/Chart.yaml": CHART_YAML, "chart/templates/cm.yaml": "a: {{ .Values.a }}\n" });
    const result = run(dir, ["-x", "chart"]);
    assert.equal(result.status, 2, result.stderr);
    assert.equal(
      result.stderr,
      "check-chart: unknown option -x\n" +
        "usage: node check-chart.mjs [--json] [<chart directory or template file>...]\n" +
        "       node check-chart.mjs --help\n",
    );
    assert.equal(result.stdout, "");
  });

  for (const flag of ["--help", "-h"]) {
    test(`${flag} prints the usage and the exit statuses to stdout and exits 0`, (t) => {
      const dir = tree(t, { "chart/Chart.yaml": CHART_YAML, "chart/templates/cm.yaml": "a: {{ .Values.a }}\n" });
      const result = run(dir, [flag, "chart"]);
      assert.equal(result.status, 0, result.stderr);
      assert.equal(result.stderr, "");
      assert.equal(
        result.stdout.split("\n")[0],
        "usage: node check-chart.mjs [--json] [<chart directory or template file>...]",
      );
      assert.match(result.stdout, /^Exit status: 0 when nothing is found, 1 when something is, 2 on an unknown option/m);
    });
  }

  test("a path that does not exist exits 2, names it, and the paths after it are still checked", (t) => {
    const dir = tree(t, { "chart/Chart.yaml": CHART_YAML, "chart/templates/cm.yaml": "a: {{ .Values.a }}\n" });
    const result = run(dir, ["nochart", "chart"]);
    assert.equal(result.status, 2, result.stderr);
    assert.equal(result.stderr, "check-chart: nochart does not exist\n");
    assert.deepEqual(reported(result.stdout), ["chart/templates/cm.yaml:1:4: bare-value"]);
  });

  test("a template that cannot be read exits 2, names it, and the other templates are still checked", (t) => {
    const dir = tree(t, {
      "chart/Chart.yaml": CHART_YAML,
      "chart/templates/cm.yaml": "a: {{ .Values.a }}\n",
    });
    symlinkSync(join(dir, "missing.yaml"), join(dir, "chart", "templates", "dangling.yaml"));
    const result = run(dir, ["chart"]);
    assert.equal(result.status, 2, result.stderr);
    assert.match(result.stderr, /^check-chart: cannot read \S*chart\/templates\/dangling\.yaml: ENOENT$/m);
    assert.deepEqual(reported(result.stdout), ["chart/templates/cm.yaml:1:4: bare-value"]);
  });

  // chmod 000 does not stop root from reading a directory.
  const asRoot = process.getuid?.() === 0;

  test("a directory that cannot be read exits 2, names it, and the rest of the chart is still checked", { skip: asRoot }, (t) => {
    const bare = "a: {{ .Values.a }}\n";
    const dir = tree(t, {
      "chart/Chart.yaml": CHART_YAML,
      "chart/templates/a/locked/cm.yaml": bare,
      "chart/templates/b.yaml": bare,
      "chart/charts/sub/Chart.yaml": CHART_YAML,
      "chart/charts/sub/templates/cm.yaml": bare,
    });
    const locked = join(dir, "chart", "templates", "a", "locked");
    chmodSync(locked, 0);
    const result = run(dir, ["chart"]);
    chmodSync(locked, 0o755);
    assert.equal(result.status, 2, result.stderr);
    assert.match(result.stderr, /^check-chart: cannot read \S*chart\/templates\/a\/locked: EACCES$/m);
    assert.deepEqual(reported(result.stdout), [
      "chart/templates/b.yaml:1:4: bare-value",
      "chart/charts/sub/templates/cm.yaml:1:4: bare-value",
    ]);
  });

  // Helm loads no chart whose .helmignore it cannot read, and the type of a chart is all the script takes from its
  // Chart.yaml.
  for (const [file, checked] of [
    [".helmignore", ["next/templates/cm.yaml:1:4: bare-value"]],
    ["Chart.yaml", ["locked/templates/cm.yaml:1:4: bare-value", "next/templates/cm.yaml:1:4: bare-value"]],
  ]) {
    test(`a ${file} that cannot be read exits 2, names it, and the charts after it are still checked`, { skip: asRoot }, (t) => {
      const bare = "a: {{ .Values.a }}\n";
      const dir = tree(t, {
        "locked/Chart.yaml": CHART_YAML,
        "locked/.helmignore": "*.bak\n",
        "locked/templates/cm.yaml": bare,
        "next/Chart.yaml": CHART_YAML,
        "next/templates/cm.yaml": bare,
      });
      chmodSync(join(dir, "locked", file), 0);
      const result = run(dir, ["locked", "next"]);
      assert.equal(result.status, 2, result.stderr);
      assert.equal(result.stderr, `check-chart: cannot read locked/${file}: EACCES\n`);
      assert.deepEqual(reported(result.stdout), checked);
    });
  }

  test("with no path, a directory that cannot be read exits 2 and the charts beside it are still checked", { skip: asRoot }, (t) => {
    const dir = tree(t, {
      "a/locked/x": "",
      "b/Chart.yaml": CHART_YAML,
      "b/templates/cm.yaml": "a: {{ .Values.a }}\n",
    });
    const locked = join(dir, "a", "locked");
    chmodSync(locked, 0);
    const result = run(dir, []);
    chmodSync(locked, 0o755);
    assert.equal(result.status, 2, result.stderr);
    assert.match(result.stderr, /^check-chart: cannot read \S*a\/locked: EACCES$/m);
    assert.deepEqual(reported(result.stdout), ["b/templates/cm.yaml:1:4: bare-value"]);
  });

  test("the script runs when started through a symlink, as an installed skill is", (t) => {
    const dir = tree(t, { "chart/Chart.yaml": CHART_YAML, "chart/templates/cm.yaml": "data:\n  a: '{{ .Values.a }}'\n" });
    const link = join(dir, "check-chart.mjs");
    symlinkSync(SCRIPT, link);
    const result = run(dir, ["chart"], link);
    assert.equal(result.status, 1, result.stderr);
    assert.deepEqual(reported(result.stdout), ["chart/templates/cm.yaml:2:7: quoted-interpolation"]);
  });
});
