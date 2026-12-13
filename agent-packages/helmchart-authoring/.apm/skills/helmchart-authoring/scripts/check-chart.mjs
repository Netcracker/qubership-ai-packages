#!/usr/bin/env node
// Checks how the templates of a Helm chart render values into YAML (helmchart-authoring §1 and §2).
//
// USAGE holds the command line, what a run reads, and the exit statuses; --help prints it. Node built-ins only, so it
// runs with `node` alone.

import { readFileSync, readdirSync, statSync, existsSync, realpathSync } from "node:fs";
import { join, relative, basename, resolve } from "node:path";
import process from "node:process";
import { pathToFileURL } from "node:url";

const USAGE = `usage: node check-chart.mjs [--json] [<chart directory or template file>...]
       node check-chart.mjs --help

Checks how the templates of a Helm chart render values into YAML (helmchart-authoring §1 and §2).

With no path, checks every chart under the current directory, at any depth, outside directories whose names start
with a dot, node_modules, and symlinked directories. A chart is a directory that holds a Chart.yaml, or werf's main
chart: a directory named .helm that holds templates/ and may have no Chart.yaml. A chart brings the files under its
templates/ and those of the subcharts it keeps unpacked under charts/, read as Helm's loader reads them: every file
but NOTES.txt (only the files whose names start with _ in a library chart; no subchart whose name starts with _ or
.), through symlinks, minus the paths the chart's .helmignore matches. A file reached through several paths is
checked once. A packaged subchart under charts/ and a chart in a directory whose name starts with a dot are not
read, and stderr names each.

  --json      print the findings as a JSON array, each with its file, line, col, the last line of the action
              (endLine), rule, action text (expr), and message
  --help, -h  print this text and exit

Exit status: 0 when nothing is found, 1 when something is, 2 on an unknown option, a path that cannot be read, a
.helmignore pattern Helm rejects, or a packaged chart passed as a path.
`;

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
// float is not one: Go prints 3.0 as 3, which YAML reads as an integer, and 1000000.0 as 1e+06, which a field that
// takes an integer rejects. A function missing from the table returns a value of unknown type.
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

// The Go types each printf verb that check-chart checks takes. A verb missing here, such as %v, %T, or %p, is not
// checked. "*" stands for a * width or precision, which takes an int.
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
// Markers for a define and for the end that closes it: an OPEN and an END between which the text is a helper's body.
const DEFINE = "\u0005";
const DEFINE_END = "\u0006";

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
    "as null: where an install may leave the key unset, keep the empty text or leave the entry out as " +
    "helmchart-authoring §1 says for the key. Mark the line only where values.schema.json admits only strings " +
    "that render unchanged between the quotes, such as with the pattern ^[A-Za-z0-9._/:-]*$.",
  "bare-value":
    "The action is the whole YAML value, and its last function does not fix the type YAML reads: \": \" in the value " +
    'fails the render, " #" cuts it short, and text such as 0123 or 1e3 turns into a number. End it with | quote for ' +
    "a string field; | toJson for a boolean, an int-or-string field, or a fractional number; | int for an integer " +
    "the chart needs, which the schema types as integer and lists as required; for an integer that only reaches a " +
    "consumer with its own default, such as a program's environment or a field such as replicas, an if that leaves " +
    "the entry out when kindIs \"invalid\", with | int64 | quote in an env value and | int in an integer field; " +
    "toYaml or include piped into nindent for a map or a list (helmchart-authoring §1). A {{ template }} " +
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
  "bare-key":
    "The action is a YAML mapping key, or part of one, and its last function does not fix the text YAML reads: " +
    '": " in the value fails the render, " #" cuts the key short, and text such as 0123, 1e3, or true reads as a ' +
    "number or a boolean, which Kubernetes stores as another key (83, 1000). End it with | quote; where text " +
    "surrounds the action, render the whole key in one action, such as " +
    '{{ printf "%v-config" .Values.name | quote }}: (helmchart-authoring §1). Mark the line only where ' +
    "values.schema.json gives the value an enum and each member renders unchanged as this key.",
  "float-value":
    "The action ends in a function that returns a float, and a float whose magnitude is 1000000 or more, or below " +
    "0.0001 and not zero, prints in exponent form (1e+06, 1e-05), which a field that takes an integer rejects. End " +
    "it with | toJson for a field that takes a fractional number, or | int for an integer (helmchart-authoring §1). " +
    "The line cannot be marked: a bound on the keys does not bound what arithmetic or round returns.",
  "printf-verb":
    "printf prints an argument of a type its verb does not take as %!d(float64=8080) or %!s(<nil>), and the render " +
    "succeeds. A number from a values file arrives as a float64, one from --set as an int64, and an unset value as " +
    "nil; a variable, the dot inside with or range, and an index carry whatever type the value had. Use %v, or " +
    "convert the argument first: toString for %s, int64 for %d, float64 for %f, %e, and %g. A * width or precision " +
    "that is not an integer prints %!(BADWIDTH) or %!(BADPREC), and %v does not repair it: convert that argument " +
    "with int. Pass a value the chart needs through required before printf, and leave out the text " +
    "that prints a value the chart can do without when it is unset (helmchart-authoring §1). " +
    "Mark the line only where the argument always has the type the verb " +
    "takes: " +
    "for %s, values.schema.json types it as a string and lists it, and each map above it, in required; no schema " +
    "type makes a values-file number an integer for %d.",
  "url-printf":
    "The format appends a path to a value whose name holds the word url, uri, or endpoint, so a value that ends in a " +
    "slash renders a double slash. Join the two in the one helper of helmchart-authoring §2, which trims the slashes, " +
    "and keep required on a base URL the application needs (helmchart-authoring §2). Mark the line only where " +
    "the value is not a URL, or where values.schema.json gives it a pattern that rejects a trailing slash.",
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
// `trimLeft` and `trimRight` are set where the action opens with {{- or closes with -}}, which make Go's
// text/template drop the spaces, tabs, and line breaks of the template text before or after the action.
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
    const body = text.slice(open + 2, close);
    const inner = body.replace(/^-\s/, "").replace(/^-$/, "").replace(/\s-$/, "").trim();
    const trimLeft = /^-[ \t\r\n]/.test(body);
    const trimRight = closed && /[ \t\r\n]-$/.test(body);
    actions.push({
      start: open, end: Math.min(close + 2, text.length), line: startLine, col, raw, inner, isComment, closed,
      trimLeft, trimRight,
    });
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

// Splits an action into tokens: string literals, character literals, parenthesized groups, fields read from a group's
// result such as (.Values.auth).issuerURL, pipes, and words. `broken`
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
      // Go reads a field chain written right after the ) from the group's result: one operand, named by its last field.
      const chain = depth > 0 ? "" : /^(\.[A-Za-z_][A-Za-z0-9_]*)+/.exec(src.slice(j))?.[0] ?? "";
      if (chain) tokens.push({ kind: "field", text: src.slice(i, j + chain.length), inner, chain });
      else tokens.push({ kind: "group", text: src.slice(i, j), inner });
      i = j + chain.length;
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

// The keyword a control action starts with, or null for another action. As in Go, the keyword ends at the first
// character that is not a letter, so {{ if.Values.x }} and {{ if(eq .a .b) }} are an if.
function controlKeyword(inner) {
  const word = /^[A-Za-z]+(?![A-Za-z0-9_])/.exec(inner)?.[0];
  return CONTROL_KEYWORDS.has(word) ? word : null;
}

// Classifies an action as "control", "assign", "comment", "fail", or "output". An action that ends in fail stops the
// render and prints nothing.
export function classify(action) {
  if (action.isComment) return "comment";
  if (controlKeyword(action.inner) !== null) return "control";
  if (/^\$[A-Za-z0-9_]*(\s*,\s*\$[A-Za-z0-9_]*)?\s*:?=/.test(action.inner)) return "assign";
  const last = commands(tokenize(action.inner).tokens).at(-1);
  return last?.[0].kind === "word" && last[0].text === "fail" ? "fail" : "output";
}

// The type of one operand: a literal, a group, a built-in object, a file read through .Files, or a value of unknown
// type, which a field of .Values, a variable, and the dot all are.
function operandType(token) {
  if (token.kind === "string") return STRING;
  if (token.kind === "char") return INT;
  if (token.kind === "group") return resultType(token.inner);
  if (token.kind === "field") return /\.(AsConfig|AsSecrets)$/.test(token.chain) ? TEXT : UNKNOWN;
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
// fmt does. A * width or precision is a verb of its own, "*", that formats the argument it consumes and carries its
// `role`, "width" or "precision".
function verbs(format) {
  const result = [];
  let next = 0;
  let i = 0;
  const argIndex = () => {
    const m = /^\[(\d+)\]/.exec(format.slice(i));
    if (m) { next = Number(m[1]) - 1; i += m[0].length; }
  };
  // A width or a precision: a number, the index of the argument a * takes, or null when absent.
  const widthOrPrecision = (role) => {
    argIndex();
    if (format[i] === "*") {
      result.push({ verb: "*", role, arg: next, end: ++i });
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
    const width = widthOrPrecision("width");
    let precision = null;
    if (format[i] === ".") { i++; precision = widthOrPrecision("precision") ?? 0; }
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
      if (t.kind === "field") { name = t.chain.slice(t.chain.lastIndexOf(".") + 1); continue; }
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
      for (const t of cmd) if (t.kind === "group" || t.kind === "field") visit(t.inner);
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
          findings.push({ rule: "printf-verb", expr, arg: arg.text, verb: v.verb, ...(v.role && { role: v.role }) });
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
// The length of `text` without the spaces, tabs, and line breaks at its end, found by a scan back from the end, so
// that a long run of whitespace costs time in proportion to its length.
function trimmedLength(text) {
  let end = text.length;
  while (end > 0 && " \t\r\n".includes(text[end - 1])) end--;
  return end;
}

export function checkTemplate(text) {
  tokenized.clear();
  const findings = [];
  const outputs = [];
  // The rules each line's ignore marks exempt, by line.
  const marked = new Map();
  // The skeleton is the template text as Helm renders it around the actions: {{- and -}} drop the whitespace beside
  // them, which joins lines. Three trims are left out, where the rendered text is not one line with its neighbor: at
  // a define and its end, whose body renders where it is included; before an output that ends in nindent, which
  // writes a line break of its own; and after a key's colon, so that the action is still checked as that key's
  // value.
  let skeleton = "";
  let pos = 0;
  let trimNext = false;
  // The keyword of each control block still open, which tells the end of a define from another end.
  const blocks = [];
  // The source lines that hold text outside the actions, and the line the text after the last action starts on.
  const textLines = new Set();
  let textFrom = 1;
  const noteText = (segment) => segment.split("\n").forEach((part, n) => {
    if (part.trim() !== "") textLines.add(textFrom + n);
  });
  for (const a of scanActions(text)) {
    let before = text.slice(pos, a.start);
    pos = a.end;
    noteText(before);
    const lastLine = a.line + a.raw.split("\n").length - 1;
    textFrom = lastLine;
    const keyword = a.isComment ? null : controlKeyword(a.inner);
    const closes = keyword === "end" ? blocks.pop() : null;
    if (BRANCH_MARK[keyword] === OPEN) blocks.push(keyword);
    const isDefine = keyword === "define" || closes === "define";
    if (trimNext) before = before.replace(/^[ \t\r\n]+/, "");
    const textEnd = trimmedLength(before);
    const keepsBreak = isDefine || (keyword === null && !a.isComment && nindentWidth(a.inner) !== null) ||
      (textEnd < before.length && before[textEnd - 1] === ":");
    if (a.trimLeft && !keepsBreak) before = before.slice(0, textEnd);
    trimNext = a.trimRight && !isDefine;
    skeleton += before;
    if (a.isComment) {
      const mark = ignoreMark(a.inner);
      if (mark === "invalid") {
        findings.push({ rule: "ignore-mark", line: a.line, endLine: lastLine, col: a.col, expr: a.raw });
      }
      else if (mark !== null) marked.set(a.line, new Set([...(marked.get(a.line) ?? []), ...mark]));
      continue;
    }
    const unparsed = !a.closed || tokenize(a.inner).broken;
    if (unparsed) findings.push({ rule: "unparsed-action", line: a.line, endLine: lastLine, col: a.col, expr: a.raw });
    const kind = classify(a);
    if (kind === "output") {
      outputs.push({ ...a, unparsed, lastLine });
      skeleton += SENTINEL;
    } else if (kind === "control") {
      skeleton += keyword === "define" ? DEFINE : closes === "define" ? DEFINE_END : BRANCH_MARK[keyword] ?? "";
    }
    if (!unparsed) {
      for (const f of printfFindings(a.inner)) findings.push({ ...f, line: a.line, endLine: lastLine, col: a.col });
    }
  }
  skeleton += trimNext ? text.slice(pos).replace(/^[ \t\r\n]+/, "") : text.slice(pos);
  noteText(text.slice(pos));
  for (const o of outputs) o.ownLines = !textLines.has(o.line) && !textLines.has(o.lastLine);

  let next = 0;
  // The column of the key whose block scalar (| or >) the lines being read belong to, or null outside one.
  let blockScalar = null;
  // `branches` holds the flow depth and the open quote at each open if, with, or range: every branch starts from the
  // state at the column of the action that opened the block, so a [ or a quote that each branch opens and one closing
  // ] or quote shares is counted once.
  let state = { quote: null, keyAbove: false, flow: 0, plain: null, branches: [] };
  for (const raw of skeleton.split("\n")) {
    // The line without the branch markers, and each marker with the column it stands at in that line.
    const marks = [];
    let line = "";
    // Whether a helper's body starts or ends on the line, before its text or after some of it.
    let helperEdgeFirst = false;
    let helperEdgeLater = false;
    for (const c of raw) {
      if (c === DEFINE || c === DEFINE_END) {
        marks.push({ at: line.length, mark: c === DEFINE ? OPEN : END });
        if (line.trim() === "") helperEdgeFirst = true;
        else helperEdgeLater = true;
      } else if (c === OPEN || c === ELSE || c === END) marks.push({ at: line.length, mark: c });
      else line += c;
    }
    // A helper's body is text of its own: no line of it continues a scalar or a key of the text around it.
    const leaveHelper = (s) => { s.keyAbove = false; s.plain = null; };
    if (helperEdgeFirst) leaveHelper(state);
    const count = line.split(SENTINEL).length - 1;
    const lineOutputs = outputs.slice(next, next + count);
    next += count;
    const indent = line.length - line.trimStart().length;
    const content = line.replaceAll(SENTINEL, "").trim();
    const skip = () => {
      for (const m of marks) {
        ({ flow: state.flow, quote: state.quote } =
          branchState(m.mark, { flow: state.flow, quote: state.quote }, state.branches));
      }
    };
    if (blockScalar !== null) {
      if (content === "" || indent > blockScalar) { skip(); continue; }
      blockScalar = null;
    }
    if (line.trim() === "") { skip(); continue; }
    const result = scanLine(line, lineOutputs, state, marks);
    findings.push(...result.findings);
    blockScalar = result.blockScalar;
    state = result.state;
    if (helperEdgeLater) leaveHelper(state);
  }
  return findings.filter((f) => !marked.get(f.line)?.has(f.rule)).sort((a, b) => a.line - b.line || a.col - b.col);
}

// The width of the nindent that an output action ends in, which writes a line break before the text it indents: null
// where the last command of the pipeline is not nindent, and NaN where its width is not an integer literal.
function nindentWidth(inner) {
  const last = commands(tokenize(inner).tokens).at(-1);
  if (last?.[0].kind !== "word" || last[0].text !== "nindent") return null;
  return last[1]?.kind === "word" && /^\d+$/.test(last[1].text) ? Number(last[1].text) : NaN;
}

// Records that something follows the actions of the plain scalar that `group` and the groups before it hold. A group
// already marked has marked the groups before it.
function markJoined(group) {
  for (const pending = [group]; pending.length > 0;) {
    const g = pending.pop();
    if (g.joined) continue;
    g.joined = true;
    pending.push(...g.before);
  }
}

// Records that the plain scalar that `group` and the groups before it hold is a mapping key.
function markKey(group) {
  for (const pending = [group]; pending.length > 0;) {
    const g = pending.pop();
    if (g.key) continue;
    g.key = true;
    pending.push(...g.before);
  }
}

// The flow depth and the open quote after the branch marker `mark`, given those before it in `at`: an if, with, or
// range saves them, an else restores what its block saved, and an end drops them.
function branchState(mark, at, branches) {
  if (mark === OPEN) branches.push(at);
  else if (mark === ELSE && branches.length > 0) return branches[branches.length - 1];
  else if (mark === END) branches.pop();
  return at;
}

// Checks one line of the template with each output action replaced by a sentinel character; `lineOutputs` holds the
// actions those sentinels stand for, in order, and `marks` the branch markers taken out of the line, each with the
// column it stood at. `state` carries from the line above a quoted scalar left open, whether that line ended in a key
// whose value starts on a later line, the depth of the flow collections ([ ] and { }) still open, and in `plain` the
// column of the node whose plain scalar ran to the end of its line, or null.
// Returns the findings for the line's actions, `blockScalar`, the column of the key whose block scalar the line opens
// or null, and the state for the next line.
function scanLine(line, lineOutputs, state, marks = []) {
  const positions = [];
  const onlyActions = line.replaceAll(SENTINEL, "").trim() === "";
  const [start, lead, dashes] = /^(\s*)((?:-\s+)*)/.exec(line);
  const indent = lead.length;
  // A line written deeper than the node whose plain scalar ran to the end of the line above continues that scalar,
  // unless it starts an item or a key of its own, or starts with an action that nindent ends and whose text is not
  // known to be deeper than the node: nindent writes a line break and that indentation first. A line written at or
  // left of the node starts no continuation, whatever width its nindent writes.
  const firstWidth = line.trimStart().startsWith(SENTINEL) ? nindentWidth(lineOutputs[0].inner) : null;
  const startsWithBreak = firstWidth !== null && !(firstWidth > state.plain);
  const continues = state.plain !== null && state.quote === null && state.flow === 0 && indent > state.plain &&
    !/^\s*-(\s|$)/.test(line) && !/:(\s|$)/.test(line) && !startsWithBreak;
  let structural = /^\s*-(\s|$)/.test(line) || (state.keyAbove && onlyActions) || continues;
  let quote = state.quote;
  let flow = state.flow;
  // The column of the node the open plain scalar belongs to; YAML folds a line into the scalar only when the line is
  // deeper than this. It is the key's column for a mapping value, the dash's column for a sequence entry that has no
  // key, and the width of the nindent for text that a nindent action started.
  let column = continues ? state.plain
    : dashes === "" ? indent
    : indent + dashes.trimEnd().lastIndexOf("-");
  // Whether a nindent action started the node: text that follows it on the line stands at that width or deeper, not
  // at the indentation of the template line.
  let startedByNindent = false;
  // The actions and the text of the plain scalar being read are a chain of groups, so that a later character marks
  // every action before it in one step. `content` says whether the scalar holds anything yet, `before` lists the
  // groups the scalar ran through to reach this one, and markJoined and markKey set `joined` and `key`.
  const newGroup = (before, content) => ({ before, content, joined: false, key: false });
  let group = newGroup([], continues);
  const endScalar = () => { group = newGroup([], false); };
  let commentAt = line.length;
  // Where the last quoted scalar closed: inside a flow collection, a : right after it ends a JSON-like key, as in
  // {"a":1}.
  let closedAt = -2;
  let k = 0;
  // For each if, with, or range this line opens: the group it stands in, whether the line is a field so far, and the
  // groups its branches ended in.
  const opened = new Map();
  // Passes a branch marker. Besides the flow depth and the quote, each branch starts from the plain scalar its if
  // stood in, and the text after the end continues the scalar of every branch. For an if on an earlier line, all
  // that is known is whether a scalar was open there.
  const passMark = (mark) => {
    const entry = state.branches.at(-1);
    const block = mark === OPEN ? null : opened.get(entry);
    ({ flow, quote } = branchState(mark, { flow, quote }, state.branches));
    if (mark === OPEN) {
      state.branches.at(-1).inScalar = group.content;
      opened.set(state.branches.at(-1), { group, structural, structuralAfter: structural, ends: [] });
      group = newGroup([group], group.content);
    } else if (block) {
      block.ends.push(group);
      block.structuralAfter ||= structural;
      if (mark === ELSE) {
        group = newGroup([block.group], block.group.content);
        structural = block.structural;
      } else {
        group = newGroup(block.ends, block.ends.some((g) => g.content));
        structural = block.structuralAfter;
      }
    } else if (mark === ELSE && entry) {
      group = newGroup([], entry.inScalar ?? false);
    }
  };
  let m = 0;
  for (let i = 0; i < line.length; i++) {
    while (m < marks.length && marks[m].at <= i) passMark(marks[m++].mark);
    const c = line[i];
    if (c === SENTINEL) {
      const action = lineOutputs[k++];
      // An action that prints YAML text from source lines of its own is taken to write whole lines: the helper it
      // includes decides the line breaks around its text, so it joins no scalar beside it. The exception is one
      // written deeper than the node of a scalar still open, which is how a continuation of that scalar is written.
      const printsYamlText = !action.unparsed && resultType(action.inner).yaml === "block";
      const writtenAsContinuation = group.content && action.col - 1 > column;
      if (quote === null && !continues && action.ownLines && printsYamlText && !writtenAsContinuation) continue;
      // The line break of a nindent ends the scalar before the action unless its text is deeper than the scalar's
      // node, or the width is not a literal and so not known to be shallower.
      const width = quote === null ? nindentWidth(action.inner) : null;
      if (width !== null && (!group.content || width <= column)) {
        endScalar();
        if (!Number.isNaN(width)) { column = width; startedByNindent = true; }
      }
      const p = { action, quote, inFlow: flow > 0, structural, first: !group.content, group };
      if (quote === null) {
        if (group.content) markJoined(group);
        group.content = true;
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
    const atStart = !group.content;
    if (c === "#" && (i === 0 || /\s/.test(line[i - 1]))) { commentAt = i; break; }
    if ((c === "'" || c === '"') && atStart) { quote = c; continue; }
    if (c === ":" && (i + 1 === line.length || /\s/.test(line[i + 1]) || (flow > 0 && closedAt === i - 1))) {
      // The plain scalar this colon ends is a mapping key, and what follows is that key's value.
      markKey(group);
      structural = true;
      if (flow === 0 && !startedByNindent) column = start.length;
      endScalar();
      continue;
    }
    if (c === "-" && atStart && (i + 1 === line.length || /\s/.test(line[i + 1]))) continue;
    if ((c === "[" || c === "{") && atStart) { flow++; continue; }
    if (flow > 0 && (c === "]" || c === "}" || c === ",")) { if (c !== ",") flow--; endScalar(); continue; }
    markJoined(group);
    group.content = true;
  }

  while (m < marks.length) passMark(marks[m++].mark);
  const findings = [];
  for (const p of positions) {
    const a = p.action;
    if (!a || a.unparsed) continue;
    if (p.quote !== null) {
      if (!isSafeLiteral(a.inner, p.quote)) {
        findings.push({ rule: "quoted-interpolation", line: a.line, endLine: a.lastLine, col: a.col, expr: a.raw });
      }
      continue;
    }
    // Inside [ ] or { } every element is a YAML value of its own, whatever the line starts with.
    if (!p.structural && !p.group.key && !p.inFlow) continue;
    const type = resultType(a.inner);
    // The action is alone when it is the whole scalar. Inside a longer plain scalar only an integer or a boolean is
    // safe: | quote there writes quote characters into the value.
    const alone = p.first && !p.group.joined;
    const safe = alone ? type.yaml === "scalar" : type.kind === "int" || type.kind === "bool";
    if (safe) continue;
    const rule = p.group.key ? "bare-key"
      : !alone ? "bare-in-scalar"
      : type.kind === "float" ? "float-value"
      : "bare-value";
    findings.push({ rule, line: a.line, endLine: a.lastLine, col: a.col, expr: a.raw });
  }

  const before = line.slice(0, commentAt).replaceAll(SENTINEL, "x").trimEnd();
  let blockScalar = null;
  const blockScalarHeader = /(?:^|:\s+|-\s+)[|>][-+0-9]*$/.test(before) && quote === null
    ? /^(\s*)((?:-\s+)*)(.*)$/.exec(before)
    : null;
  if (blockScalarHeader) {
    // Under `- |` the block scalar belongs to the item, and under `- key: |` or `key: |` to the key.
    const [, space, items, rest] = blockScalarHeader;
    blockScalar = /^[|>]/.test(rest) && items !== ""
      ? space.length + items.trimEnd().lastIndexOf("-")
      : space.length + items.length;
  }
  const keyAbove = blockScalar === null && quote === null && flow === 0 && /:$/.test(before);
  const open = structural && blockScalar === null && quote === null && flow === 0 && commentAt === line.length &&
    group.content;
  // A later line continues the scalar when it is deeper than the scalar's node: the key of a mapping value, or the
  // dash of a sequence entry that has no key.
  const plain = open ? column : null;
  return { findings, blockScalar, state: { quote, keyAbove, flow, plain, branches: state.branches } };
}

// The rules of a chart's .helmignore, read and matched as Helm's loader does (pkg/ignore/rules.go in Helm 4.3): a rule
// without a slash matches the base name, one with a slash the path from the chart's root, a trailing slash matches
// only a directory, and a negated rule ignores every path it does not match. Helm adds templates/.?* to every chart.
// Throws a ReadError that names the file, the line, and the pattern for a rule on which Helm fails to load the chart.
function ignoreRules(chart) {
  const file = join(chart, ".helmignore");
  const lines = existsSync(file) ? readFileSync(file, "utf8").split(/\r?\n/) : [];
  const rules = [];
  [...lines, "templates/.?*"].forEach((raw, n) => {
    let rule = raw.trim();
    if (rule === "" || rule.startsWith("#")) return;
    if (rule.includes("**")) throw new ReadError(`${file}:${n + 1}: Helm does not support ** in "${rule}"`);
    // Helm checks the syntax with the same call, on a name that is not empty.
    if (globMatch(rule, "abc") === null) {
      throw new ReadError(
        `${file}:${n + 1}: Helm rejects "${rule}" with "syntax error in pattern": a [ class is not closed, a range ` +
        "has no end, as in [a-], or the pattern ends in a backslash");
    }
    const negate = rule.startsWith("!");
    if (negate) rule = rule.slice(1);
    const dirOnly = rule.endsWith("/");
    if (dirOnly) rule = rule.slice(0, -1);
    const anchored = rule.startsWith("/");
    if (anchored) rule = rule.slice(1);
    const whole = anchored || rule.includes("/");
    // Helm reads a pattern that fails only now, on this path, as one that does not match.
    rules.push({ negate, dirOnly, matches: (path) => globMatch(rule, whole ? path : basename(path)) === true });
  });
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

// Whether `name` matches `pattern` as Go's filepath.Match decides it with / as the separator, or null where Go
// returns ErrBadPattern. A * matches any run of characters but a slash and ? any one of them; [...] is a class of
// characters and ranges, negated by a leading ^, and matches a slash too; a backslash takes the next character as
// itself. As in Go, a * takes the shortest run that lets the text up to the next * match and is never revisited, so
// the time is bounded by the two lengths multiplied, and a syntax error after the point where the match failed is
// not found.
function globMatch(pattern, name) {
  const p = [...pattern];
  const n = [...name];
  let pi = 0;
  let ni = 0;
  while (pi < p.length) {
    let star = false;
    while (p[pi] === "*") { pi++; star = true; }
    // The chunk is the pattern up to the next * outside a class.
    let end = pi;
    for (let inClass = false; end < p.length; end++) {
      if (p[end] === "\\") { if (end + 1 < p.length) end++; }
      else if (p[end] === "[") inClass = true;
      else if (p[end] === "]") inClass = false;
      else if (p[end] === "*" && !inClass) break;
    }
    const chunk = p.slice(pi, end);
    pi = end;
    if (star && chunk.length === 0) return !n.includes("/", ni);
    const last = pi === p.length;
    // The last chunk has to end where the name ends.
    const fits = (at) => at >= 0 && (!last || at === n.length);
    let after = chunkMatch(chunk, n, ni);
    if (after === BAD_PATTERN) return null;
    for (let skip = ni; star && !fits(after) && skip < n.length && n[skip] !== "/"; skip++) {
      after = chunkMatch(chunk, n, skip + 1);
      if (after === BAD_PATTERN) return null;
    }
    if (!fits(after)) return false;
    ni = after;
  }
  return ni === n.length;
}

const NO_MATCH = -1;
const BAD_PATTERN = -2;

// Matches `chunk`, a pattern without *, against the characters of `name` from index `ni`, and returns the index after
// the match, NO_MATCH, or BAD_PATTERN. As in Go, the chunk is read to its end after the match has failed, so a syntax
// error anywhere in it is found.
function chunkMatch(chunk, name, ni) {
  let failed = false;
  let k = 0;
  // The code point of the class character at `k`, escaped or not, moving `k` past it, or null where the class is
  // malformed or the chunk ends in it.
  const classChar = () => {
    if (k >= chunk.length || chunk[k] === "-" || chunk[k] === "]") return null;
    if (chunk[k] === "\\" && ++k >= chunk.length) return null;
    const c = chunk[k++].codePointAt(0);
    return k >= chunk.length ? null : c;
  };
  while (k < chunk.length) {
    failed ||= ni >= name.length;
    const c = chunk[k];
    if (c === "[") {
      const r = failed ? -1 : name[ni++].codePointAt(0);
      k++;
      const negated = chunk[k] === "^";
      if (negated) k++;
      let match = false;
      for (let ranges = 0; !(chunk[k] === "]" && ranges > 0); ranges++) {
        const lo = classChar();
        if (lo === null) return BAD_PATTERN;
        let hi = lo;
        if (chunk[k] === "-") {
          k++;
          hi = classChar();
          if (hi === null) return BAD_PATTERN;
        }
        match ||= lo <= r && r <= hi;
      }
      k++;
      failed ||= match === negated;
    } else if (c === "?") {
      if (!failed) failed = name[ni++] === "/";
      k++;
    } else {
      if (c === "\\" && ++k >= chunk.length) return BAD_PATTERN;
      if (!failed) failed = chunk[k] !== name[ni++];
      k++;
    }
  }
  return failed ? NO_MATCH : ni;
}

// The top-level `type` of a Chart.yaml written as a block mapping, the way charts are: the key plain or quoted, and
// the value a plain or quoted scalar on the key's line, after a !!str tag or before a comment where it has one.
// Returns "" where the file has no such key, and null for a spelling this reader cannot tell the value of: a flow
// mapping, a block scalar, an anchor, an alias, another tag, or a value on a later line.
function chartType(text) {
  const lines = text.replace(/^\uFEFF/, "").split(/\r?\n/);
  const first = lines.find((l) => l.trim() !== "" && !/^\s*#|^(---|%)/.test(l));
  if (first?.trimStart().startsWith("{")) return null;
  for (const line of lines) {
    const m = /^(?:type|"type"|'type')\s*:(?:\s+(.*))?$/.exec(line);
    if (!m) continue;
    const value = (m[1] ?? "").replace(/^!!str\s+/, "");
    const quoted = /^(["'])(.*?)\1\s*(?:#.*)?$/.exec(value);
    if (quoted) return quoted[2];
    const plain = value.replace(/(^|\s)#.*$/, "").trim();
    return plain === "" || /^[|>&*!"'[{]/.test(plain) ? null : plain;
  }
  return "";
}

// The template files of a chart and of the subcharts it keeps unpacked under charts/, read as Helm's loader reads
// them. The chart's .helmignore applies to the whole tree, subcharts included, as in Helm, which reads no .helmignore
// of a subchart. A directory reached through a symlink is read under each path that leads to it, since .helmignore
// matches paths, and a symlink that leads back to a directory the walk is inside is not followed. A path that cannot
// be read goes to `onError`, and the walk goes on. A packaged subchart, which Helm also renders, and a Chart.yaml
// whose type the script cannot tell go to `onSkip`.
function chartTemplates(root, onError, onSkip) {
  const ignored = ignoreRules(root);
  const files = [];
  // The real paths of the directories the walk is inside, to end a symlink cycle.
  const inside = new Set();
  const isDirectory = (path) => {
    try {
      return statSync(path).isDirectory();
    } catch (e) {
      onError(`cannot read ${path}: ${e.code ?? e.message}`);
      return null;
    }
  };
  // Calls `visit` with the name of each entry of `dir`, in order.
  const forEntries = (dir, visit) => {
    let real;
    let names;
    try {
      real = realpathSync(dir);
      if (inside.has(real)) return;
      names = readdirSync(dir).sort();
    } catch (e) {
      onError(`cannot read ${dir}: ${e.code ?? e.message}`);
      return;
    }
    inside.add(real);
    names.forEach(visit);
    inside.delete(real);
  };
  const walkTemplates = (dir, rel, library) => {
    forEntries(dir, (name) => {
      const path = join(dir, name);
      const isDir = isDirectory(path);
      if (isDir === null || ignored(`${rel}/${name}`, isDir)) return;
      if (isDir) walkTemplates(path, `${rel}/${name}`, library);
      else if (name !== "NOTES.txt" && (!library || name.startsWith("_"))) files.push(path);
    });
  };
  const walkChart = (dir, rel) => {
    const chartYaml = join(dir, "Chart.yaml");
    let library = false;
    try {
      const type = existsSync(chartYaml) ? chartType(readFileSync(chartYaml, "utf8")) : "";
      if (type === null) {
        onSkip(`${chartYaml}: cannot read the chart's type, as it is not written on a line of its own, such as ` +
          "type: library; every template is checked, as in an application chart. In a library chart, the findings " +
          "outside the files whose names start with _ do not apply");
      }
      library = type === "library";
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
    forEntries(charts, (name) => {
      const path = join(charts, name);
      // Helm loads no subchart whose name starts with _ or . (pkg/chart/v2/loader/load.go in Helm 4.3).
      if (/^[_.]/.test(name)) return;
      if (PACKAGED.test(name) && isDirectory(path) === false) {
        if (ignored(`${prefix}charts/${name}`, false)) return;
        onSkip(`${path} is a packaged subchart; unpack it to check its templates`);
        return;
      }
      if (isDirectory(path) && !ignored(`${prefix}charts/${name}`, true) && existsSync(join(path, "Chart.yaml"))) {
        walkChart(path, `${prefix}charts/${name}`);
      }
    });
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
  if (f.verb === "*") return `${expr} takes ${f.arg} as a * ${f.role}, which has to be an int`;
  if (f.rule === "printf-verb") return `${expr} formats ${f.arg} with %${f.verb}`;
  if (f.rule === "url-printf") return `${expr} appends a path to ${f.arg}`;
  return expr;
}

function main(argv) {
  if (argv.includes("--help") || argv.includes("-h")) {
    process.stdout.write(USAGE);
    return 0;
  }
  const json = argv.includes("--json");
  const paths = argv.filter((a) => a !== "--json");
  const unknown = paths.find((p) => p.startsWith("-"));
  if (unknown !== undefined) {
    process.stderr.write(`check-chart: unknown option ${unknown}\n${USAGE.split("\n\n", 1)[0]}\n`);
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
  // The real path of each file read, so that a file passed twice or reached through two paths is reported once, under
  // the first of them.
  const read = new Set();
  for (const file of files) {
    let real = resolve(file);
    try {
      real = realpathSync(file);
    } catch {
      // The read below reports a path that does not resolve.
    }
    if (read.has(real)) continue;
    read.add(real);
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
