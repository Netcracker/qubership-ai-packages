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
      "{{ $k }}: x",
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
      "{{ $k | quote }}: x",
      "c: x {{/* a note */}}",
      "port2:",
      "  {{ .Values.port | int }}",
      "{{- $v := .Values.v }}",
      "enabled: {{ if .Values.x }}true{{ else }}false{{ end }}",
      "z: {{ $z := 1 }}{{ $z | int }}",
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
      "{{ $k }}: x → bare-value",
      "sq: {{ .Values.sq | squote }} → bare-value",
      'fullname: {{ include "mychart.fullname" . }} → bare-value',
      "{{ .Values.port }} → bare-value",
      '{"data":{"j1":{{ .Values.j1 }}}} → bare-value',
      '"j3":{{ .Values.j3 }}, → bare-value',
      "{{ .Values.l1 }}, → bare-value",
      "foo-{{ .Values.l3 }}, → bare-in-scalar",
      "[ {{ .Values.l4 }} ] → bare-value",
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
    ].join("\n");
    assert.deepEqual(findings(template), [
      "{{ .Values.level }} → bare-in-scalar",
      "{{ .Values.lq | quote }} → bare-in-scalar",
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

  test("text that builds a string in a helper is not reported, and a field inside the helper is", () => {
    const template = [
      '{{- define "mychart.fullname" -}}',
      "{{ .Release.Name }}-{{ .Chart.Name }}",
      "name: {{ .Values.name }}",
      "{{- end -}}",
    ].join("\n");
    assert.deepEqual(findings(template), ["name: {{ .Values.name }} → bare-value"]);
  });

  test("the lines of a block scalar are skipped, and the field after it is checked again", () => {
    const template = [
      "data:",
      "  config.json: |",
      '    {"url": "{{ .Values.url }}"}',
      "",
      "    {{ .Values.other }}",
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
      '{{- with .Values.tag }}v: {{ printf "%s" . | quote }}{{ end }}',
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
      '{{- with .Values.tag }}v: {{ printf "%s" . | quote }}{{ end }} → printf-verb',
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
      '{{- printf "%v/%v" $base $path -}}',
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
      "other/Chart.yaml": CHART_YAML + "type: library#x\n",
      "other/templates/cm.yaml": bare,
    });
    const result = run(dir, ["lib", "commented", "quoted", "other"]);
    assert.equal(result.status, 1, result.stderr);
    assert.deepEqual(reported(result.stdout), [
      "lib/templates/_cm.tpl:1:4: bare-value",
      "other/templates/cm.yaml:1:4: bare-value",
    ]);
  });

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

  test("with no path, every chart under the current directory is checked, and a dot directory holding a chart is named on stderr", (t) => {
    const bare = "a: {{ .Values.a }}\n";
    const dir = tree(t, {
      "deploy/app/Chart.yaml": CHART_YAML,
      "deploy/app/templates/cm.yaml": bare,
      "deploy/app/examples/inner/Chart.yaml": CHART_YAML,
      "deploy/app/examples/inner/templates/cm.yaml": bare,
      ".hidden/Chart.yaml": CHART_YAML,
      ".hidden/templates/cm.yaml": bare,
    });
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
      "chart/templates/cm.yaml": 'a: {{ printf "%d" .Values.port | quote }}\nb: {{ printf "%v/token" .Values.issuerURL | quote }}\n',
    });
    const result = run(dir, ["--json", "chart"]);
    assert.equal(result.status, 1, result.stderr);
    const records = JSON.parse(result.stdout);
    assert.deepEqual(records.map((r) => [r.rule, r.line, r.message.split(". ")[0]]), [
      ["printf-verb", 1, 'printf "%d" formats .Values.port with %d'],
      ["url-printf", 2, 'printf "%v/token" appends a path to .Values.issuerURL'],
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
      ].join("\n"),
    });
    const result = run(dir, ["--json", "chart"]);
    assert.equal(result.status, 1, result.stderr);
    const fix = {
      "quoted-interpolation": 'write {{ .Values.x | default "" | quote }}',
      "bare-value": "write include with the same arguments, and pipe that",
      "bare-in-scalar": "Render the whole scalar in one action",
      "float-value": "End it with | toJson",
      "printf-verb": "convert the argument first: toString for %s, int64 for %d",
      "url-printf": "Join the two in the one helper of helmchart-authoring §2",
      "unparsed-action": "helm template reports the exact error",
      "ignore-mark": "{{/* check-chart:ignore bare-value: <reason> */}}",
    };
    // The restriction a mark rests on, for each rule a mark may name; the other rules carry no mark sentence.
    const mark = {
      "quoted-interpolation": "admits only strings that render unchanged between the quotes",
      "bare-value": "gives the key an enum and each member renders unchanged",
      "bare-in-scalar": "gives every key in the scalar an enum",
      "printf-verb": "lists it, and each map above it, in required",
      "url-printf": "a pattern that rejects a trailing slash",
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

  test("an unknown flag exits 2 with the usage line", (t) => {
    const dir = tree(t, { "README.md": "" });
    const result = run(dir, ["-x"]);
    assert.equal(result.status, 2, result.stderr);
    assert.match(result.stderr, /^usage: node check-chart\.mjs \[--json\]/);
  });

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
