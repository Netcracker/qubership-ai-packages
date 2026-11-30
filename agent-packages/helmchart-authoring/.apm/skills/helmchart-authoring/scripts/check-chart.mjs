#!/usr/bin/env node
// Checks how the templates of a Helm chart render values into YAML (helmchart-authoring §1 and §2).
//
// Usage: node check-chart.mjs [--json] [<chart directory or template file>...]
// With no path, checks every chart under the current directory, at any depth, outside directories whose names start
// with a dot, node_modules, and symlinked directories. A chart is a directory that holds a Chart.yaml, or werf's main
// chart: a directory named .helm that holds templates/ and may have no Chart.yaml. A chart brings the files under its
// templates/ and those of the subcharts it keeps unpacked under charts/, read as Helm's loader reads them: every file
// but NOTES.txt (only the files whose names start with _ in a library chart; no subchart whose name starts with _ or
// .), through symlinks, minus the paths the chart's .helmignore matches. Exit status: 0 when nothing is
// found, 1 when something is, 2 on a usage error, a file that cannot be read, or a packaged chart passed as a path.
// A packaged subchart under charts/ and a chart in a directory whose name starts with a dot are not read, and stderr
// names each. Node built-ins only, so it runs with `node` alone.

import { readFileSync, readdirSync, statSync, existsSync, realpathSync } from "node:fs";
import { join, relative, basename, resolve } from "node:path";
import process from "node:process";
import { pathToFileURL } from "node:url";

const CONTROL_KEYWORDS = new Set(["if", "else", "end", "range", "with", "define", "block", "break", "continue"]);

// The type of a value, for the YAML-field rule and the printf rule. `kind` is the Go type printf sees. `yaml` says
// where the text the value prints keeps the type the template meant: "scalar" as a whole field value, "block" only on
// a line of its own, as YAML text that can span lines, and "none" nowhere.
const INT = { kind: "int", yaml: "scalar" };
const FLOAT = { kind: "float", yaml: "none" };
const BOOL = { kind: "bool", yaml: "scalar" };
const ENCODED = { kind: "string", yaml: "scalar" };
const TEXT = { kind: "string", yaml: "block" };
const STRING = { kind: "string", yaml: "none" };
const UNKNOWN = { kind: "unknown", yaml: "none" };

// What each Go template and Sprig function returns. ENCODED is text that YAML reads back as the value it encodes. A
// float is not one: 1000000.0 prints as 1e+06, and 0.00001 as 1e-05. A function missing from the table returns a
// value of unknown type.
const RESULT = new Map(
  [
    [INT, "int int64 atoi len add add1 sub mul div mod max min biggest toDecimal"],
    [FLOAT, "float64 round ceil floor addf add1f subf mulf divf maxf minf"],
    [BOOL, "eq ne lt le gt ge not empty has hasKey hasPrefix hasSuffix contains kindIs typeIs typeIsLike deepEqual " +
      "regexMatch mustRegexMatch semverCompare isAbs"],
    [ENCODED, "quote toJson mustToJson toRawJson mustToRawJson toPrettyJson mustToPrettyJson " +
      "b64enc sha1sum sha256sum sha512sum"],
    // toYaml writes a map or a list over several lines, which YAML reads as the field's value only after a line break.
    [TEXT, "include tpl template toYaml mustToYaml"],
    [STRING, "toString squote printf print println lower upper title untitle trim trimAll trimPrefix trimSuffix trunc " +
      "abbrev abbrevboth replace join cat repeat substr nospace initials kebabcase snakecase camelcase swapcase " +
      "shuffle wrap wrapWith plural b64dec b32enc b32dec adler32sum regexReplaceAll regexReplaceAllLiteral regexFind " +
      "base dir ext clean urlquery urlJoin uuidv4 randAlpha randAlphaNum randAscii randNumeric htpasswd " +
      "derivePassword genPrivateKey"],
  ].flatMap(([type, names]) => names.split(" ").map((name) => [name, type])),
);

// Helm's built-in objects whose type is fixed, written with or without a leading $.
const BUILTIN = new Map([
  ...[".Release.Name", ".Release.Namespace", ".Release.Service", ".Chart.Name", ".Chart.Version", ".Chart.AppVersion",
    ".Template.Name", ".Template.BasePath", ".Capabilities.KubeVersion.Version",
    ".Capabilities.KubeVersion.Major", ".Capabilities.KubeVersion.Minor"].map((name) => [name, STRING]),
  [".Release.Revision", INT],
  [".Release.IsInstall", BOOL],
  [".Release.IsUpgrade", BOOL],
]);

// The Go types each printf verb takes; a verb missing here, such as %v or %T, takes any type. A * width or precision
// takes an int.
const VERB_KINDS = {
  s: ["string"], q: ["string", "int"], x: ["int", "string", "float"], X: ["int", "string", "float"],
  d: ["int"], b: ["int", "float"], o: ["int"], O: ["int"], c: ["int"], U: ["int"], "*": ["int"],
  t: ["bool"],
  e: ["float"], E: ["float"], f: ["float"], F: ["float"], g: ["float"], G: ["float"],
};

// Words of a value's name that make url-printf treat the value as a URL.
const URL_WORDS = new Set(["url", "uri", "endpoint"]);

const IGNORE_MARK = "check-chart:ignore";
const SENTINEL = "\u0001";
// Markers for the control actions that open a branch, start another branch, and close it.
const OPEN = "\u0002";
const ELSE = "\u0003";
const END = "\u0004";
const BRANCH_MARK = { if: OPEN, with: OPEN, range: OPEN, define: OPEN, block: OPEN, else: ELSE, end: END };

// What each rule finds, the fix, and the only condition under which a line may carry an ignore mark naming the rule.
// The condition is a restriction values.schema.json puts on the key, since the value is whatever the operator writes.
// The text output prints each once, after the findings.
const RULES = {
  "quoted-interpolation":
    "A template action between hand-written quotes ends the YAML scalar wherever the value holds that quote " +
    "character: the render fails with a YAML parse error that does not name the key, or, where a space and # follow " +
    "the quote, succeeds and drops the rest of the value. Drop the quotes and end the action with | quote; for text " +
    'around the value, build the whole scalar in one action, such as {{ printf "prefix-%v" .Values.x | quote }} ' +
    '(helmchart-authoring §1). The quotes rendered "" for an unset key, and quote renders nothing, which YAML reads ' +
    'as null: where an install may leave unset a key the schema types as string, write {{ .Values.x | default "" | ' +
    "quote }}. Mark the line only where values.schema.json admits only strings that render unchanged between the " +
    "quotes, such as with the pattern ^[A-Za-z0-9._/:-]*$.",
  "bare-value":
    "The action is the whole YAML value, and its last function does not fix the type YAML reads: \": \" in the value " +
    'fails the render, " #" cuts it short, and text such as 0123 or 1e3 turns into a number. End it with | quote for ' +
    "a string field; | toJson for a boolean, an int-or-string field, or a fractional number; | int for an integer " +
    "that the schema types as integer and lists as required; toYaml or include piped into nindent for a map or a " +
    "list. Check any other integer in a helper that fails naming the key (helmchart-authoring §1). A {{ template }} " +
    "action takes no pipe: write include with the same arguments, and pipe that. Mark the line only where " +
    "values.schema.json gives the key an enum and each member renders unchanged as this value; a pattern admits " +
    "text such as *x, which fails the render, or true and null, which read as another type.",
  "bare-in-scalar":
    "The action is part of a longer plain scalar, which YAML reads as a whole: \": \" in a value fails the render, " +
    '" #" cuts it short, and the whole scalar can read as a number. A | quote on this action alone writes quote ' +
    "characters into the middle of the value. Render the whole scalar in one action, such as " +
    '{{ printf "%v:%v" .Values.image.repository .Values.image.tag | quote }} or ' +
    '{{ printf "--log-level=%v" .Values.logLevel | quote }} (helmchart-authoring §1). Mark the line only where ' +
    "values.schema.json gives every key in the scalar an enum and each combination renders the scalar unchanged.",
  "float-value":
    "The action ends in a function that returns a float, and a float whose magnitude is 1000000 or more, or below " +
    "0.0001 and not zero, prints in exponent form (1e+06, 1e-05), which a field that takes an integer rejects. End " +
    "it with | toJson for a field that takes a fractional number, or | int for an integer (helmchart-authoring §1). " +
    "The line cannot be marked: a bound on the keys does not bound what arithmetic or round returns.",
  "printf-verb":
    "printf prints an argument of a type its verb does not take as %!d(float64=8080) or %!s(<nil>), and the render " +
    "succeeds. A number from a values file arrives as a float64, one from --set as an int64, and an unset value as " +
    "nil; a variable, the dot inside with or range, and an index carry whatever type the value had. Use %v, or " +
    "convert the argument first: toString for %s, int64 for %d. Pass a value that may be unset through required " +
    "before printf (helmchart-authoring §1). Mark the line only where the argument always has the type the verb " +
    "takes: " +
    "for %s, values.schema.json types it as a string and lists it, and each map above it, in required; no schema " +
    "type makes a values-file number an integer for %d.",
  "url-printf":
    "The format appends a path to a value whose name holds the word url, uri, or endpoint, so a value that ends in a " +
    "slash renders a double slash. Join the two in the one helper of helmchart-authoring §2, which trims the slashes, " +
    "and keep required on the base URL. Mark the line only where the value is not a URL, or where values.schema.json " +
    "gives it a pattern that rejects a trailing slash.",
  "unparsed-action":
    "check-chart cannot parse the action: a parenthesis or a quote is not closed, a ) has no matching (, a " +
    "string or character literal holds an escape Go rejects, a character literal holds other than one character, " +
    "or the action has no closing }}. helm template reports the exact error. Nothing else in the action is checked.",
  "ignore-mark":
    "The comment is not an ignore mark check-chart can apply: a mark names the rules it exempts and gives a reason, " +
    "as in {{/* check-chart:ignore bare-value: <reason> */}}, and exempts only those rules' findings on its line. " +
    "unparsed-action, float-value, and ignore-mark cannot be marked.",
};

// The rules a mark may name.
const UNMARKABLE = ["unparsed-action", "float-value", "ignore-mark"];
const MARKABLE = new Set(Object.keys(RULES).filter((r) => !UNMARKABLE.includes(r)));

class ReadError extends Error {}

// Returns every template action in the template source `text`, in source order. `start` and `end` are offsets into
// `text`, end exclusive, so text.slice(start, end) is `raw`, the action with its delimiters. `line` and `col` are the
// one-based line and column of its {{. `inner` is the text between the delimiters, without the - trim markers and
// surrounding whitespace. `isComment` is set for {{/* */}}, and `closed` is false where no }} ends the action.
export function scanActions(text) {
  const actions = [];
  let i = 0;
  let line = 1;
  let lineStart = 0;
  while (true) {
    const open = text.indexOf("{{", i);
    if (open < 0) break;
    for (let k = i; k < open; k++) {
      if (text[k] === "\n") { line++; lineStart = k + 1; }
    }
    const startLine = line;
    const col = open - lineStart + 1;
    let j = open + 2;
    let quote = null;
    let close = -1;
    const isComment = /^-?\s*\/\*/.test(text.slice(j, j + 8));
    while (j < text.length) {
      const c = text[j];
      if (isComment) {
        if (text.startsWith("*/", j)) {
          close = text.indexOf("}}", j);
          // The closing trim marker can sit on a later line than the */.
          for (let k = j; k < (close < 0 ? text.length : close); k++) {
            if (text[k] === "\n") { line++; lineStart = k + 1; }
          }
          break;
        }
      } else if (quote) {
        if (c === "\\" && quote !== "`") { j++; } else if (c === quote) { quote = null; }
      } else if (c === '"' || c === "`" || c === "'") {
        quote = c;
      } else if (text.startsWith("}}", j)) {
        close = j;
        break;
      }
      if (c === "\n") { line++; lineStart = j + 1; }
      j++;
    }
    const closed = close >= 0;
    if (!closed) close = text.length;
    const raw = text.slice(open, Math.min(close + 2, text.length));
    const inner = text.slice(open + 2, close).replace(/^-\s/, "").replace(/^-$/, "").replace(/\s-$/, "").trim();
    actions.push({ start: open, end: Math.min(close + 2, text.length), line: startLine, col, raw, inner, isComment, closed });
    i = close + 2;
  }
  return actions;
}

// Decodes the escapes of a Go string or character literal whose quote is `quote`, or returns null where Go rejects one:
// an unknown escape, an octal value above 255, or a code point that is a surrogate or above U+10FFFF.
function unescapeGo(s, quote) {
  const named = { n: "\n", t: "\t", r: "\r", a: "\x07", b: "\b", f: "\f", v: "\v", "\\": "\\", [quote]: quote };
  let valid = true;
  const value = s.replace(/\\(x[0-9a-fA-F]{2}|u[0-9a-fA-F]{4}|U[0-9a-fA-F]{8}|[0-7]{3}|.)/gs, (_, e) => {
    const code = /^(x..|u.{4}|U.{8})$/.test(e) ? parseInt(e.slice(1), 16) : /^[0-7]{3}$/.test(e) ? parseInt(e, 8) : null;
    if (code === null) {
      if (!(e in named)) valid = false;
      return named[e] ?? e;
    }
    const limit = e[0] === "x" || /^[0-7]/.test(e) ? 0xff : 0x10ffff;
    if (code > limit || (code >= 0xd800 && code <= 0xdfff && /^[uU]/.test(e))) { valid = false; return ""; }
    return String.fromCodePoint(code);
  });
  return valid ? value : null;
}

// Splits an action into tokens: string literals, character literals, parenthesized groups, pipes, and words. `broken`
// is set where a quote or a parenthesis is not closed, a ) has no matching (, a literal holds an escape Go rejects, a
// character literal holds other than one character, or a group's own text is broken.
function tokenize(src) {
  const known = tokenized.get(src);
  if (known) return known;
  const result = tokenizeText(src);
  tokenized.set(src, result);
  return result;
}

// Each action text tokenized while checking one template; checkTemplate clears it. A nested group is tokenized once,
// not once per enclosing level.
const tokenized = new Map();

function tokenizeText(src) {
  const tokens = [];
  let broken = false;
  let i = 0;
  while (i < src.length) {
    const c = src[i];
    if (/\s/.test(c)) { i++; continue; }
    if (c === '"' || c === "`" || c === "'") {
      let j = i + 1;
      while (j < src.length && src[j] !== c) { if (src[j] === "\\" && c !== "`") j++; j++; }
      if (j >= src.length) broken = true;
      const body = src.slice(i + 1, Math.min(j, src.length));
      const value = c === "`" ? body : unescapeGo(body, c);
      // A single-quoted token is a Go character constant, an integer, and holds exactly one character.
      if (value === null || (c === "'" && [...value].length !== 1)) broken = true;
      tokens.push({ kind: c === "'" ? "char" : "string", text: src.slice(i, j + 1), value: value ?? body });
      i = j + 1;
    } else if (c === "(") {
      let depth = 1;
      let j = i + 1;
      let quote = null;
      while (j < src.length && depth > 0) {
        const d = src[j];
        if (quote) { if (d === "\\" && quote !== "`") j++; else if (d === quote) quote = null; }
        else if (d === '"' || d === "`" || d === "'") quote = d;
        else if (d === "(") depth++;
        else if (d === ")") depth--;
        j++;
      }
      const inner = src.slice(i + 1, depth > 0 ? j : j - 1);
      if (depth > 0 || tokenize(inner).broken) broken = true;
      tokens.push({ kind: "group", text: src.slice(i, j), inner });
      i = j;
    } else if (c === ")") {
      broken = true;
      i++;
    } else if (c === "|") {
      tokens.push({ kind: "pipe", text: "|" });
      i++;
    } else {
      let j = i + 1;
      while (j < src.length && !/[\s|()"`']/.test(src[j])) j++;
      tokens.push({ kind: "word", text: src.slice(i, j) });
      i = j;
    }
  }
  return { tokens, broken };
}

function commands(tokens) {
  const result = [[]];
  for (const t of tokens) {
    if (t.kind === "pipe") result.push([]);
    else result[result.length - 1].push(t);
  }
  return result.filter((cmd) => cmd.length > 0);
}

function isFunctionName(word) {
  return /^[A-Za-z_][A-Za-z0-9_]*$/.test(word) && !["true", "false", "nil"].includes(word);
}

// Classifies an action as "control", "assign", "comment", or "output".
export function classify(action) {
  if (action.isComment) return "comment";
  const first = action.inner.split(/\s+/, 1)[0];
  if (CONTROL_KEYWORDS.has(first)) return "control";
  if (/^\$[A-Za-z0-9_]*(\s*,\s*\$[A-Za-z0-9_]*)?\s*:?=/.test(action.inner)) return "assign";
  return "output";
}

// The type of one operand: a literal, a group, a built-in object, a file read through .Files, or a value of unknown
// type, which a field of .Values, a variable, and the dot all are.
function operandType(token) {
  if (token.kind === "string") return STRING;
  if (token.kind === "char") return INT;
  if (token.kind === "group") return resultType(token.inner);
  if (token.kind !== "word") return UNKNOWN;
  const text = token.text;
  if (/^-?\d+$/.test(text)) return INT;
  if (/^-?(\d+\.\d*|\.\d+|\d+[eE][-+]?\d+)$/.test(text)) return FLOAT;
  if (text === "true" || text === "false") return BOOL;
  const name = text.replace(/^\$(?=\.)/, "");
  if (BUILTIN.has(name)) return BUILTIN.get(name);
  if (/\.Files\.Get$|\.AsConfig$|\.AsSecrets$/.test(name)) return TEXT;
  return UNKNOWN;
}

// The type of what the command at index `c` of a pipeline returns. nindent and indent take the text they indent through
// the pipe or as their last argument. nindent starts it on a line of its own, so YAML text becomes a field value;
// indent keeps the kind of its input.
function commandType(cmds, c) {
  const cmd = cmds[c];
  const head = cmd[0];
  // A field read from a group's result, as in (.Files.Glob "conf/*").AsConfig, is the type of that field.
  if (head.kind === "group" && cmd[1]?.kind === "word" && /^\.(AsConfig|AsSecrets)$/.test(cmd[1].text)) return TEXT;
  if (head.kind !== "word" || !isFunctionName(head.text)) return operandType(head);
  if (head.text === "nindent" || head.text === "indent") {
    const input = c > 0 ? commandType(cmds, c - 1) : cmd.length > 1 ? operandType(cmd[cmd.length - 1]) : UNKNOWN;
    if (input.yaml === "none") return STRING;
    return head.text === "indent" && input.yaml === "block" ? TEXT : ENCODED;
  }
  return RESULT.get(head.text) ?? UNKNOWN;
}

// The type of what a pipeline returns.
function resultType(src) {
  const cmds = commands(tokenize(src).tokens);
  return cmds.length === 0 ? UNKNOWN : commandType(cmds, cmds.length - 1);
}

// The pipeline of an action, without the keyword of a control action and the variables it declares or assigns.
function pipelineOf(inner) {
  return inner
    .replace(/^else\s+/, "")
    .replace(/^(?:(?:if|with|range)\b|(?:template|block)\s+(?:"(?:[^"\\]|\\.)*"|`[^`]*`))\s*/, "")
    .replace(/^\$[A-Za-z0-9_]*(?:\s*,\s*\$[A-Za-z0-9_]*)?\s*:?=\s*/, "");
}

// The verbs of a printf format, each with the index of the argument it formats, following explicit [n] indexes as Go's
// fmt does. A * width or precision is a verb of its own, "*", that formats the argument it consumes.
function verbs(format) {
  const result = [];
  let next = 0;
  let i = 0;
  const argIndex = () => {
    const m = /^\[(\d+)\]/.exec(format.slice(i));
    if (m) { next = Number(m[1]) - 1; i += m[0].length; }
  };
  // A width or a precision: a number, the index of the argument a * takes, or null when absent.
  const widthOrPrecision = () => {
    argIndex();
    if (format[i] === "*") {
      result.push({ verb: "*", arg: next, end: ++i });
      return { star: next++ };
    }
    const digits = /^[0-9]*/.exec(format.slice(i))[0];
    i += digits.length;
    return digits === "" ? null : Number(digits);
  };
  while (i < format.length) {
    if (format[i++] !== "%") continue;
    const start = i - 1;
    if (format[i] === "%") { i++; continue; }
    let flags = "";
    while ("-+# 0".includes(format[i] ?? "x")) flags += format[i++];
    const width = widthOrPrecision();
    let precision = null;
    if (format[i] === ".") { i++; precision = widthOrPrecision() ?? 0; }
    argIndex();
    if (i >= format.length) break;
    result.push({ verb: format[i], arg: next++, start, end: ++i, flags, width, precision });
  }
  return result;
}

// Whether verb `w` writes the string literal `path`, which starts with /, with that / first. Only %s and %v print a
// string as itself, and %#v quotes it; the precision truncates it and the width pads it on the left unless the - flag is set,
// both counted in characters. A * whose argument is not an integer literal counts as a value that keeps the / first.
function writesFirst(w, path, args) {
  if ((w.verb !== "s" && w.verb !== "v") || (w.verb === "v" && w.flags.includes("#"))) return false;
  const value = (n) => {
    if (typeof n === "number" || n === null) return n;
    const t = args[n.star + 1]?.token;
    return t?.kind === "word" && /^\d+$/.test(t.text) ? Number(t.text) : null;
  };
  const precision = value(w.precision);
  const width = value(w.width);
  const length = [...path].length;
  const written = precision === null ? length : Math.min(length, precision);
  if (written === 0) return false;
  return w.flags.includes("-") || width === null || width <= written;
}

// The last name a token refers to: the last segment of a field or variable, or the last key an index call reads.
// `.Values.auth.issuerURL` and `(index .Values "issuerURL")` both give issuerURL.
function lastName(src) {
  let name = "";
  for (const cmd of commands(tokenize(src).tokens)) {
    const isIndex = cmd[0].kind === "word" && cmd[0].text === "index";
    for (const t of cmd) {
      if (t.kind === "group") { name = lastName(t.inner) || name; continue; }
      const field = t.kind === "word" ? /[.$]([A-Za-z_][A-Za-z0-9_]*)$/.exec(t.text) : null;
      if (field) name = field[1];
      else if (t.kind === "string" && isIndex) name = t.value;
    }
  }
  return name;
}

// Whether a name holds the word url, uri, or endpoint: issuerURL, apiURLPrefix, and server_endpoint all do.
function isUrlName(name) {
  return name
    .replace(/([A-Z]+)([A-Z][a-z])/g, "$1 $2")
    .replace(/([a-z0-9])([A-Z])/g, "$1 $2")
    .toLowerCase()
    .split(/[\s_-]+/)
    .some((w) => URL_WORDS.has(w));
}

// Finds the printf and print commands of every pipeline of an action, including a declaration or a control head, and
// reports a verb over an argument whose type the verb may not take, and a path appended to a URL.
function printfFindings(inner) {
  const findings = [];
  const visit = (src) => {
    const cmds = commands(tokenize(src).tokens);
    // The last name in each prefix of the pipeline, so a piped argument's name is found without re-reading the prefix.
    const names = [];
    cmds.forEach((cmd, c) => {
      names[c] = lastName(cmd.map((t) => t.text).join(" ")) || (c > 0 ? names[c - 1] : "");
    });
    cmds.forEach((cmd, c) => {
      for (const t of cmd) if (t.kind === "group") visit(t.inner);
      const head = cmd[0];
      if (head.kind !== "word" || (head.text !== "printf" && head.text !== "print")) return;
      const args = cmd.slice(1).map((t) => ({ text: t.text, type: operandType(t), token: t }));
      // A pipe passes the value of the commands before it as the last argument.
      if (c > 0) {
        args.push({
          // Built only for a finding: a long pipeline would otherwise rebuild its whole prefix at each printf.
          get text() { return cmds.slice(0, c).map((p) => p.map((t) => t.text).join(" ")).join(" | "); },
          name: names[c - 1], type: commandType(cmds, c - 1), token: null,
        });
      }
      if (head.text === "print") {
        args.forEach((arg, k) => {
          const after = args[k + 1]?.token;
          if (after?.kind === "string" && after.value.startsWith("/") && isUrlName(arg.name ?? lastName(arg.text))) {
            findings.push({ rule: "url-printf", expr: "print", arg: arg.text });
          }
        });
        return;
      }
      if (args[0]?.token?.kind !== "string") return;
      const format = args[0].token.value;
      const expr = `printf ${args[0].text}`;
      const all = verbs(format);
      // The index of the next entry that formats an argument, skipping the * entries that read a width or precision.
      const nextVerb = [];
      for (let j = all.length - 1, n = -1; j >= 0; j--) {
        nextVerb[j] = n;
        if (all[j].verb !== "*") n = j;
      }
      all.forEach((v, j) => {
        const arg = args[v.arg + 1];
        if (!arg) return;
        const kinds = VERB_KINDS[v.verb];
        if (kinds && !kinds.includes(arg.type.kind)) {
          findings.push({ rule: "printf-verb", expr, arg: arg.text, verb: v.verb });
        }
        if (v.verb === "*" || !isUrlName(arg.name ?? lastName(arg.text))) return;
        // The path follows the value in the format, or is the argument of the next verb when that verb starts right
        // after this one and writes the path first: a * entry between them only reads its width or precision.
        const after = all[nextVerb[j]];
        const nextArg = after?.start === v.end ? args[after.arg + 1]?.token : null;
        const path = nextArg?.kind === "string" && nextArg.value.startsWith("/") ? nextArg.value : null;
        if (format.startsWith("/", v.end) || (path !== null && writesFirst(after, path, args))) {
          findings.push({ rule: "url-printf", expr, arg: arg.text });
        }
      });
    });
  };
  visit(pipelineOf(inner));
  const seen = new Set();
  return findings.filter((f) => !seen.has(`${f.rule} ${f.arg}`) && seen.add(`${f.rule} ${f.arg}`));
}

// Reads a comment action as an ignore mark, {{/* check-chart:ignore <rule>[,<rule>...]: <reason> */}}. Returns null for
// a comment that does not start with check-chart:ignore, the set of rules for a mark, and "invalid" for a mark that
// names no rule, a rule that cannot be marked, or no reason.
function ignoreMark(inner) {
  const body = /^\/\*\s*(.*?)\s*\*\/$/s.exec(inner)?.[1] ?? "";
  if (!body.startsWith(IGNORE_MARK)) return null;
  const m = /^check-chart:ignore\s+([a-z-]+(?:\s*,\s*[a-z-]+)*)\s*:(.*)$/s.exec(body);
  if (m === null || m[2].trim() === "") return "invalid";
  const rules = m[1].split(",").map((r) => r.trim());
  return rules.every((r) => MARKABLE.has(r)) ? new Set(rules) : "invalid";
}

// Whether a quoted action prints only a string literal that cannot end the quoted scalar, such as the Helm escape
// {{ "{{" }}.
function isSafeLiteral(inner, quote) {
  const { tokens } = tokenize(inner);
  return tokens.length === 1 && tokens[0].kind === "string" &&
    !tokens[0].value.includes(quote) && !/[\n\\]/.test(tokens[0].value);
}

// Checks the source text of one template, as Helm reads it from the file, and returns its findings, each with its rule,
// the one-based line and column of the action's {{, and the action. They are sorted by line, then column.
export function checkTemplate(text) {
  tokenized.clear();
  const findings = [];
  const outputs = [];
  // The rules each line's ignore marks exempt, by line.
  const marked = new Map();
  let skeleton = "";
  let pos = 0;
  for (const a of scanActions(text)) {
    skeleton += text.slice(pos, a.start);
    pos = a.end;
    if (a.isComment) {
      const mark = ignoreMark(a.inner);
      if (mark === "invalid") findings.push({ rule: "ignore-mark", line: a.line, col: a.col, expr: a.raw });
      else if (mark !== null) marked.set(a.line, new Set([...(marked.get(a.line) ?? []), ...mark]));
      continue;
    }
    const unparsed = !a.closed || tokenize(a.inner).broken;
    if (unparsed) findings.push({ rule: "unparsed-action", line: a.line, col: a.col, expr: a.raw });
    const kind = classify(a);
    if (kind === "output") {
      outputs.push({ ...a, unparsed });
      skeleton += SENTINEL;
    } else if (kind === "control") {
      skeleton += BRANCH_MARK[a.inner.split(/\s+/, 1)[0]] ?? "";
    }
    if (!unparsed) {
      for (const f of printfFindings(a.inner)) findings.push({ ...f, line: a.line, col: a.col });
    }
  }
  skeleton += text.slice(pos);

  let next = 0;
  let block = null;
  // `branches` holds the flow depth at each open if, with, or range: every branch starts from the depth at the column
  // of the action that opened the block, so a [ that each branch opens and one closing ] shares is counted once.
  let state = { quote: null, keyAbove: false, flow: 0, plain: null, branches: [] };
  for (const raw of skeleton.split("\n")) {
    // The line without the branch markers, and each marker with the column it stands at in that line.
    const marks = [];
    let line = "";
    for (const c of raw) {
      if (c === OPEN || c === ELSE || c === END) marks.push({ at: line.length, mark: c });
      else line += c;
    }
    const count = line.split(SENTINEL).length - 1;
    const lineOutputs = outputs.slice(next, next + count);
    next += count;
    const indent = line.length - line.trimStart().length;
    const content = line.replaceAll(SENTINEL, "").trim();
    const skip = () => {
      for (const m of marks) state.flow = branchFlow(m.mark, state.flow, state.branches);
    };
    if (block !== null) {
      if (content === "" || indent > block) { skip(); continue; }
      block = null;
    }
    if (line.trim() === "") { skip(); continue; }
    const result = scanLine(line, lineOutputs, state, marks);
    findings.push(...result.findings);
    block = result.block;
    state = result.state;
  }
  return findings.filter((f) => !marked.get(f.line)?.has(f.rule)).sort((a, b) => a.line - b.line || a.col - b.col);
}

// The flow depth after the branch marker `mark`: an if, with, or range saves the depth, an else restores it, and an
// end drops it.
function branchFlow(mark, flow, branches) {
  if (mark === OPEN) branches.push(flow);
  else if (mark === ELSE && branches.length > 0) return branches[branches.length - 1];
  else if (mark === END) branches.pop();
  return flow;
}

// Checks one line of the template with each output action replaced by a sentinel character; `lineOutputs` holds the
// actions those sentinels stand for, in order, and `marks` the branch markers taken out of the line, each with the
// column it stood at. `state` carries from the line above a quoted scalar left open, whether that line ended in a key
// whose value starts on a later line, the depth of the flow collections ([ ] and { }) still open, and the indentation
// of a field whose plain scalar ran to the end of its line, or null.
// Returns the findings for the line's actions, the column of the key whose block scalar the line opens or null, and the
// state for the next line.
function scanLine(line, lineOutputs, state, marks = []) {
  const positions = [];
  const onlyActions = line.replaceAll(SENTINEL, "").trim() === "";
  const indent = line.length - line.trimStart().length;
  // A deeper line after a field whose plain scalar ran to the end of its line continues that scalar, unless it starts
  // an item or a key of its own, or starts with an action that nindent ends, which writes a line break first.
  const startsWithBreak = line.trimStart().startsWith(SENTINEL) && /(^|\|)\s*nindent\b[^|]*$/.test(lineOutputs[0].inner);
  const continues = state.plain !== null && state.quote === null && state.flow === 0 && indent > state.plain &&
    !/^\s*-(\s|$)/.test(line) && !/:(\s|$)/.test(line) && !startsWithBreak;
  let structural = /^\s*-(\s|$)/.test(line) || (state.keyAbove && onlyActions) || continues;
  let quote = state.quote;
  let flow = state.flow;
  let scalar = [];
  let scalarHasText = continues;
  let commentAt = line.length;
  // Where the last quoted scalar closed: inside a flow collection, a : right after it ends a JSON-like key, as in
  // {"a":1}.
  let closedAt = -2;
  let k = 0;
  const endScalar = () => { scalar = []; scalarHasText = false; };
  let m = 0;
  for (let i = 0; i < line.length; i++) {
    while (m < marks.length && marks[m].at <= i) flow = branchFlow(marks[m++].mark, flow, state.branches);
    const c = line[i];
    if (c === SENTINEL) {
      const p = {
        action: lineOutputs[k++], quote, inFlow: flow > 0,
        alone: quote === null && scalar.length === 0 && !scalarHasText,
      };
      if (quote === null) {
        // Only the first action of a scalar can still be alone: every later one starts with alone false.
        if (scalar.length > 0) scalar[0].alone = false;
        scalar.push(p);
      }
      positions.push(p);
      continue;
    }
    if (quote === "'") {
      if (c === "'" && line[i + 1] === "'") i++;
      else if (c === "'") { quote = null; closedAt = i; }
      continue;
    }
    if (quote === '"') {
      if (c === "\\") i++;
      else if (c === '"') { quote = null; closedAt = i; }
      continue;
    }
    if (/\s/.test(c)) continue;
    const atStart = scalar.length === 0 && !scalarHasText;
    if (c === "#" && (i === 0 || /\s/.test(line[i - 1]))) { commentAt = i; break; }
    if ((c === "'" || c === '"') && atStart) { quote = c; continue; }
    if (c === ":" && (i + 1 === line.length || /\s/.test(line[i + 1]) || (flow > 0 && closedAt === i - 1))) { structural = true; endScalar(); continue; }
    if (c === "-" && atStart && (i + 1 === line.length || /\s/.test(line[i + 1]))) continue;
    if ((c === "[" || c === "{") && atStart) { flow++; continue; }
    if (flow > 0 && (c === "]" || c === "}" || c === ",")) { if (c !== ",") flow--; endScalar(); continue; }
    scalarHasText = true;
    if (scalar.length > 0) scalar[0].alone = false;
  }

  while (m < marks.length) flow = branchFlow(marks[m++].mark, flow, state.branches);
  const findings = [];
  for (const p of positions) {
    const a = p.action;
    if (!a || a.unparsed) continue;
    if (p.quote !== null) {
      if (!isSafeLiteral(a.inner, p.quote)) {
        findings.push({ rule: "quoted-interpolation", line: a.line, col: a.col, expr: a.raw });
      }
      continue;
    }
    // Inside [ ] or { } every element is a YAML value of its own, whatever the line starts with.
    if (!structural && !p.inFlow) continue;
    const type = resultType(a.inner);
    // Inside a longer plain scalar only an integer or a boolean is safe: | quote there writes quote characters into
    // the value.
    const safe = p.alone
      ? type.yaml === "scalar" || (type.yaml === "block" && onlyActions)
      : type.kind === "int" || type.kind === "bool";
    if (safe) continue;
    const rule = !p.alone ? "bare-in-scalar" : type.kind === "float" ? "float-value" : "bare-value";
    findings.push({ rule, line: a.line, col: a.col, expr: a.raw });
  }

  const before = line.slice(0, commentAt).replaceAll(SENTINEL, "x").trimEnd();
  let block = null;
  const opener = /(?:^|:\s+|-\s+)[|>][-+0-9]*$/.test(before) && quote === null ? /^(\s*)((?:-\s+)*)(.*)$/.exec(before) : null;
  if (opener) {
    // Under `- |` the block belongs to the item, and under `- key: |` or `key: |` to the key.
    const items = opener[2];
    block = /^[|>]/.test(opener[3]) && items !== ""
      ? opener[1].length + items.trimEnd().lastIndexOf("-")
      : opener[1].length + items.length;
  }
  const keyAbove = block === null && quote === null && flow === 0 && /:$/.test(before);
  const open = structural && block === null && quote === null && flow === 0 && commentAt === line.length &&
    (scalar.length > 0 || scalarHasText);
  // The column of the field's key: a line that continues the value is deeper than the key, not than the line's dash.
  const plain = !open ? null : continues ? state.plain : /^\s*(?:-\s+)*/.exec(line)[0].length;
  return { findings, block, state: { quote, keyAbove, flow, plain, branches: state.branches } };
}

// The rules of a chart's .helmignore, matched as Helm's loader matches them (pkg/ignore/rules.go in Helm 4.3): a rule
// without a slash matches the base name, one with a slash the path from the chart's root, a trailing slash matches
// only a directory, and a negated rule ignores every path it does not match. Helm adds templates/.?* to every chart.
function ignoreRules(chart) {
  const file = join(chart, ".helmignore");
  const lines = existsSync(file) ? readFileSync(file, "utf8").split(/\r?\n/) : [];
  const rules = [];
  for (const raw of [...lines, "templates/.?*"]) {
    let rule = raw.trim();
    if (rule === "" || rule.startsWith("#")) continue;
    if (rule.includes("**")) throw new ReadError(`${file}: Helm does not support ** in "${rule}"`);
    const negate = rule.startsWith("!");
    if (negate) rule = rule.slice(1);
    const dirOnly = rule.endsWith("/");
    if (dirOnly) rule = rule.slice(0, -1);
    const anchored = rule.startsWith("/");
    if (anchored) rule = rule.slice(1);
    const re = globToRegExp(rule);
    const whole = anchored || rule.includes("/");
    rules.push({ negate, dirOnly, matches: (path) => re.test(whole ? path : basename(path)) });
  }
  return (path, isDir) => {
    for (const r of rules) {
      if (r.negate) {
        if ((r.dirOnly && !isDir) || !r.matches(path)) return true;
      } else if (!(r.dirOnly && !isDir) && r.matches(path)) {
        return true;
      }
    }
    return false;
  };
}

// A regular expression for a pattern of Go's filepath.Match: * and ? stop at a slash, [...] is a class.
function globToRegExp(glob) {
  let re = "";
  for (let i = 0; i < glob.length; i++) {
    const c = glob[i];
    const end = c === "[" ? glob.indexOf("]", i + 2) : -1;
    if (c === "*") re += "[^/]*";
    else if (c === "?") re += "[^/]";
    else if (end > 0) { re += `[${glob.slice(i + 1, end)}]`; i = end; }
    else if (c === "\\" && i + 1 < glob.length) re += `\\${glob[++i]}`;
    else re += c.replace(/[.*+?^${}()|[\]\\/]/g, "\\$&");
  }
  return new RegExp(`^${re}$`);
}

// The template files of a chart and of the subcharts it keeps unpacked under charts/, read as Helm's loader reads
// them. The chart's .helmignore applies to the whole tree, subcharts included, as in Helm, which reads no .helmignore
// of a subchart. A directory reached twice through symlinks is read once. A path that cannot be read goes to
// `onError`, and the walk goes on. A packaged subchart, which Helm also renders, goes to `onSkip`.
function chartTemplates(root, onError, onSkip) {
  const ignored = ignoreRules(root);
  const files = [];
  const visited = new Set();
  const isDirectory = (path) => {
    try {
      return statSync(path).isDirectory();
    } catch (e) {
      onError(`cannot read ${path}: ${e.code ?? e.message}`);
      return null;
    }
  };
  const entries = (dir) => {
    try {
      const real = realpathSync(dir);
      if (visited.has(real)) return [];
      visited.add(real);
      return readdirSync(dir).sort();
    } catch (e) {
      onError(`cannot read ${dir}: ${e.code ?? e.message}`);
      return [];
    }
  };
  const walkTemplates = (dir, rel, library) => {
    for (const name of entries(dir)) {
      const path = join(dir, name);
      const isDir = isDirectory(path);
      if (isDir === null || ignored(`${rel}/${name}`, isDir)) continue;
      if (isDir) walkTemplates(path, `${rel}/${name}`, library);
      else if (name !== "NOTES.txt" && (!library || name.startsWith("_"))) files.push(path);
    }
  };
  const walkChart = (dir, rel) => {
    const chartYaml = join(dir, "Chart.yaml");
    let library = false;
    try {
      library = existsSync(chartYaml) && /^type:\s*(["']?)library\1(\s+#.*)?\s*$/m.test(readFileSync(chartYaml, "utf8"));
    } catch (e) {
      onError(`cannot read ${chartYaml}: ${e.code ?? e.message}`);
    }
    const prefix = rel === "" ? "" : `${rel}/`;
    const templates = join(dir, "templates");
    if (existsSync(templates) && !ignored(`${prefix}templates`, true)) {
      walkTemplates(templates, `${prefix}templates`, library);
    }
    const charts = join(dir, "charts");
    if (!existsSync(charts) || ignored(`${prefix}charts`, true)) return;
    for (const name of entries(charts)) {
      const path = join(charts, name);
      // Helm loads no subchart whose name starts with _ or . (pkg/chart/v2/loader/load.go in Helm 4.3).
      if (/^[_.]/.test(name)) continue;
      if (PACKAGED.test(name) && isDirectory(path) === false) {
        if (ignored(`${prefix}charts/${name}`, false)) continue;
        onSkip(`${path} is a packaged subchart; unpack it to check its templates`);
        continue;
      }
      if (isDirectory(path) && !ignored(`${prefix}charts/${name}`, true) && existsSync(join(path, "Chart.yaml"))) {
        walkChart(path, `${prefix}charts/${name}`);
      }
    }
  };
  walkChart(root, "");
  return files;
}

// A packaged chart, as helm package writes it.
const PACKAGED = /\.tgz$/;

// Whether a directory is a chart: it holds a Chart.yaml, or it is werf's main chart, a .helm directory with templates/
// that needs no Chart.yaml. The name is taken from the resolved path, so "." inside .helm counts.
function isChartDir(dir) {
  return existsSync(join(dir, "Chart.yaml")) ||
    (basename(resolve(dir)) === ".helm" && existsSync(join(dir, "templates")));
}

// The charts under a directory, at any depth. A chart's own templates/ and charts/ are read with the chart. A
// directory that cannot be read goes to `onError`, and the search goes on. A directory whose name starts with a dot
// is not searched; one that is a chart, such as werf's .helm, goes to `onSkip`.
function findCharts(dir, onError, onSkip) {
  const isChart = isChartDir(dir);
  const result = isChart ? [dir] : [];
  let list;
  try {
    list = readdirSync(dir, { withFileTypes: true });
  } catch (e) {
    onError(`cannot read ${dir}: ${e.code ?? e.message}`);
    return result;
  }
  for (const entry of list) {
    if (!entry.isDirectory() || entry.name === "node_modules") continue;
    const path = join(dir, entry.name);
    if (entry.name.startsWith(".")) {
      if (isChartDir(path)) {
        onSkip(`${path} is not searched, as its name starts with a dot; pass it as a path to check it`);
      }
      continue;
    }
    if (isChart && (entry.name === "charts" || entry.name === "templates")) continue;
    result.push(...findCharts(path, onError, onSkip));
  }
  return result;
}

// One line for a finding: the action with its whitespace collapsed, and what a printf rule found in it.
function summary(f) {
  const expr = f.expr.replace(/\s+/g, " ");
  if (f.rule === "printf-verb") return `${expr} formats ${f.arg} with %${f.verb}`;
  if (f.rule === "url-printf") return `${expr} appends a path to ${f.arg}`;
  return expr;
}

function main(argv) {
  const json = argv.includes("--json");
  const paths = argv.filter((a) => a !== "--json");
  if (paths.some((p) => p.startsWith("-"))) {
    process.stderr.write("usage: node check-chart.mjs [--json] [<chart directory or template file>...]\n");
    return 2;
  }
  let status = 0;
  const files = [];
  const onError = (message) => {
    process.stderr.write(`check-chart: ${message}\n`);
    status = 2;
  };
  const onSkip = (message) => process.stderr.write(`check-chart: ${message}\n`);
  for (const p of paths.length > 0 ? paths : ["."]) {
    if (!existsSync(p)) {
      onError(`${p} does not exist`);
      continue;
    }
    let isFile;
    try {
      isFile = statSync(p).isFile();
    } catch (e) {
      onError(`cannot read ${p}: ${e.code ?? e.message}`);
      continue;
    }
    if (isFile && PACKAGED.test(p)) {
      onError(`${p} is a packaged chart; unpack it with tar -xzf and pass the directory`);
      continue;
    }
    if (isFile) { files.push(p); continue; }
    // A search that could not read a directory has said so already; one that read everything and found no chart says
    // what to pass.
    let unreadable = false;
    const charts = findCharts(p, (message) => { unreadable = true; onError(message); }, onSkip);
    if (charts.length === 0 && !unreadable) {
      onError(`no Chart.yaml under ${p} outside directories whose names start with a dot, node_modules, and ` +
        "symlinked directories; pass a chart directory, such as werf's .helm, or a template file");
      continue;
    }
    for (const chart of charts) {
      try {
        files.push(...chartTemplates(chart, onError, onSkip));
      } catch (e) {
        onError(e instanceof ReadError ? e.message : `cannot read ${e.path ?? chart}: ${e.code ?? e.message}`);
      }
    }
  }
  const report = [];
  for (const file of files) {
    let text;
    try {
      text = readFileSync(file, "utf8");
    } catch (e) {
      process.stderr.write(`check-chart: cannot read ${file}: ${e.code ?? e.message}\n`);
      status = 2;
      continue;
    }
    for (const f of checkTemplate(text)) report.push({ file: relative(process.cwd(), file) || file, ...f });
  }
  if (json) {
    const records = report.map((r) => ({ ...r, message: `${summary(r)}. ${RULES[r.rule]}` }));
    process.stdout.write(JSON.stringify(records, null, 2) + "\n");
  } else if (report.length > 0) {
    for (const r of report) process.stdout.write(`${r.file}:${r.line}:${r.col}: ${r.rule}: ${summary(r)}\n`);
    process.stdout.write("\n");
    for (const rule of new Set(report.map((r) => r.rule))) process.stdout.write(`${rule}: ${RULES[rule]}\n`);
    process.stdout.write(
      `\ncheck-chart: ${report.length} finding(s) in ${new Set(report.map((r) => r.file)).size} file(s). ` +
      `A line that holds {{/* ${IGNORE_MARK} <rule>: <reason> */}} is exempt from that rule; add one only under ` +
      "the condition the rule states, and name the restriction in the reason. A deployment that renders with " +
      "--skip-schema-validation does not apply the schema, so there no schema restriction holds.\n");
  }
  return status !== 0 ? status : report.length > 0 ? 1 : 0;
}

if (process.argv[1] && import.meta.url === pathToFileURL(realpathSync(process.argv[1])).href) {
  process.exitCode = main(process.argv.slice(2));
}
