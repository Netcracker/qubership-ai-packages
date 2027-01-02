# Final review: format inline code when the opening backtick is typed last

- **Change reviewed**: `base..HEAD` (`9ed8e420..cd5f6be1`) in `apps/web/src/composer-rich-text-doc.ts` and `apps/web/src/composer-rich-text-doc.test.ts`.
- **Inputs**: diff `base..HEAD`, `TASK.md`, commit message of `cd5f6be1`. There is no open pull request and no previous report.
- **Skills**: `test-authoring` (with `references/javascript/vitest.md` for `vite-plus/test`) is installed. The doc-comment skill (`jsdoc-authoring`), `english-developer-style`, `change-description-authoring`, and `root-cause-fix` are not installed, so items governed by those skills file only what `final-review` itself states.

## Item 1: comments consistent with the code and with each other

1. **Uncommented arbitrary-looking insert-then-delete transaction (`apps/web/src/composer-rich-text-doc.ts:107-109`) — Substantive**
   - **Code**:
     ```ts
     const tr = insert()
       .delete(end + 1, end + 2)
       .delete(from, from + 1);
     ```
   - **Issue**: Calling `insert()` (which inserts a backtick at `from`, shifting the closing backtick to `end + 1..end + 2`) only to delete both `[end + 1, end + 2)` and `[from, from + 1)` in the same transaction looks arbitrary beside `view.state.tr.delete(end, end + 1)` and carries no comment.
   - **Request**: Add a concise comment answering why the transaction starts from `insert()` and immediately deletes `[from, from + 1)` (for example, if ProseMirror's default input transaction attaches metadata or `scrollIntoView()` behavior that `view.state.tr` lacks), or simplify it to `view.state.tr.delete(end, end + 1)` if nothing relies on `insert()`.
   - **If declined**: A future maintainer cannot tell whether `insert()` preserves a subtle ProseMirror transaction contract or is accidental dead work, risking either breaking that contract when simplifying or carrying confusing `+1` offset math.

2. **Header comment on `codePairCaretPlugin` omits the new opening-backtick-last path (`apps/web/src/composer-rich-text-doc.ts:63-64`) — Taste**
   - **Text**: `// Input rules only see text before the caret, so filling an already typed` / `// pair needs a separate exit handler. Only typed pairs opt into that handler.` (with lines `92-93` repeating `Input rules cannot recognize that pair because they only read before the caret.`).
   - **Issue**: Every sentence of lines `63-64` remains true of the exit handler (`appendTransaction`), and lines `92-93` explain the new branch where it runs, but the header comment on `codePairCaretPlugin` still describes only one of the plugin's two behaviors while lines `92-93` repeat the input-rule rationale.
   - **Request**: Update lines `63-64` to cover both paths (exit handler for filled typed pairs, and immediate formatting when the opening backtick is typed before an existing closing backtick) and drop the repeated input-rule sentence at lines `92-93`.
   - **What the alternative improves**: A reader scanning `codePairCaretPlugin` sees both responsibilities at the function header without reading the same rationale twice.

Other comments checked: `ComposerCodeExtension` (`apps/web/src/composer-rich-text-doc.ts:147-164`) stays accurate; lines `92-93` do not narrate the change or restate a callee's contract; no coined terms were introduced (`tick` is already used in `apps/web/src/composer-rich-text-doc.test.ts:1112`, and `codeTexts` uses existing terms).

## Item 2: claimed cases covered

Claimed cases from `TASK.md` and the commit message of `cd5f6be1`:

| Claimed case | Covering test |
| --- | --- |
| Opening backtick typed last formats a plain, single-line pair as inline code | `inline code entry > when the opening backtick is typed last > formats start-of-paragraph text as inline code` (plus single-character, mid-line, after mention chip, up to first closing backtick, and before trailing bold rows) |
| Caret stays at the start of the code so typing continues inside it | `inline code entry > when the opening backtick is typed last > formats $name as inline code` (checks `selection.from`) and `inline code entry > when the opening backtick is typed last > keeps the caret at the start of the span so immediate typing continues inside code` |
| Typing delimiters in the opposite order (closing last) formats text as code | Existing `inline code entry > formats a filled pair after %j, leaves following text plain, and keeps the normal input rule` (`apps/web/src/composer-rich-text-doc.test.ts:1032`) |
| Separate from empty pairs filled afterward (#17435) | Existing `inline code entry` tests (`apps/web/src/composer-rich-text-doc.test.ts:1032-1117`) and `inline code entry > when the opening backtick is typed last > keeps delimiters literal for an empty backtick pair` |
| Separate from formatting a selected range (#14870) | `inline code entry > when the opening backtick is typed last > keeps delimiters literal when replacing a non-empty selection` |
| Code blocks keep their existing behavior | `inline code entry > when the opening backtick is typed last > keeps delimiters literal for text inside a code block` |
| Marked text keeps its existing behavior | `inline code entry > when the opening backtick is typed last > keeps delimiters literal for bold text inside the span`, `... for existing inline code inside the span`, and `... for a bold closing backtick` |
| Doubled delimiters keep their existing behavior | `inline code entry > when the opening backtick is typed last > keeps delimiters literal for doubled closing backticks`, `... for a span preceded by a single backtick`, and `... for a span preceded by two backticks` |
| Hard breaks keep their existing behavior | `inline code entry > when the opening backtick is typed last > keeps delimiters literal for a hard break inside the span` |
| Chips keep their existing behavior | `inline code entry > when the opening backtick is typed last > keeps delimiters literal for a mention chip inside the span` (and `formats a span immediately after a mention chip as inline code`) |
| Single-line pair only (cross-paragraph stays literal) | `inline code entry > when the opening backtick is typed last > keeps delimiters literal for a closing backtick on a later paragraph` |
| Undo restores original closing-only text and redo restores code | `inline code entry > when the opening backtick is typed last > reverts to closing-only text on undo, then restores inline code on redo` |
| Text typed afterward stays plain | `inline code entry > when the opening backtick is typed last > leaves text typed after the formatted span plain` |
| Existing editable delimiter markers remain visible while focused | Existing `apps/web/src/components/ComposerPromptEditorTiptap.input.browser.test.tsx:411` (`shows the backticks on either side of inline code it is editing`) |

Findings: `none`. Every case claimed by `TASK.md` and the commit message is covered by a named test, the diff adds no commands, contains no hunks outside the claimed change, and has no open pull request to check.

## Item 3: boundaries, partitions, and the negative control

**Rule the bug broke** (`test-authoring` §4): in the rich-text composer outside code blocks, typing a single opening backtick before a plain single-line span terminated by a single closing backtick formats that span as plain inline code and leaves the caret at its start so immediate typing continues inside plain inline code, while leaving code blocks, marked text, doubled delimiters, hard breaks, chips, empty pairs, multi-line pairs, and selection replacements literal.

**Axes**: span length and content (0, 1, multi-char, hard break, chip, marked text, multi-paragraph, unclosed, multiple closing backticks); closing delimiter context (plain, marked, doubled, trailing marked text); opening delimiter context (start of paragraph, plain text, chip, 1–2 backticks, **preceding marked text**, **adjacent inline code mark**); selection and block type (collapsed vs range, paragraph vs code block). The negative controls (closing-last input rule, filled empty pairs, and all literal-delimiter cases that stay green on `base`) are present, and the length-0/length-1 and backtick-count boundaries (0, 1, 2) are covered. Two cases on the opening/closing boundary axis expose defects caused by the change:

1. **`tr.addStoredMark(type.create())` leaks preceding marks into immediate typing after marked text (`apps/web/src/composer-rich-text-doc.ts:113`) — Substantive**
   - **Code**: `tr.setSelection(TextSelection.create(tr.doc, from));` followed by `tr.addStoredMark(type.create());`
   - **Issue**: `tr.setSelection(...)` clears `tr.storedMarks` to `null`. When `from` sits immediately after a marked text node (such as `**bold**hello\`` at caret `5`, even after stepping out of bold with `storedMarks = []`), `tr.addStoredMark(type.create())` evaluates `code.addToSet(tr.selection.$head.marks())`. At `parentOffset > 0`, ProseMirror's `$head.marks()` reads `nodeBefore.marks` (`[bold]`), and because `ComposerCodeExtension` sets `excludes: "code"` (line `152`), `code` does not exclude `bold`. `tr.storedMarks` therefore becomes `[bold, code]`, so typing `"say "` produces `**bold\`say \`**\`hello\`` instead of `**bold**\`say hello\``. The test suite checks trailing bold text (`hello\`**world**`) but never leading bold text (`**bold**hello\``).
   - **Request**: Replace `tr.addStoredMark(type.create())` with `tr.setStoredMarks([type.create()])` at `apps/web/src/composer-rich-text-doc.ts:113`, and add a test typing `` "`say " `` at caret `5` in `[{ type: "text", text: "bold", marks: [{ type: "bold" }] }, { type: "text", text: "hello`" }]` asserting serialized Markdown `"**bold**\`say hello\`"` and `codeTexts` `["say hello"]`.
   - **If declined**: Continuing to type after opening-backtick-last formatting immediately following bold, italic, or strikethrough text silently applies that preceding mark inside the new inline code span and splits the span.

2. **Opening backtick adjacent to an existing inline `code` span silently merges the two spans (`apps/web/src/composer-rich-text-doc.ts:85-105`) — Substantive**
   - **Code**: `const before = $from.nodeBefore?.text ?? "";` / `if (before.endsWith("`")) return false;` and `const match = /^([^`\n]+)`(?!`)/.exec(after);` / `view.state.doc.nodesBetween(from, end + 1, ...)`.
   - **Issue**: An existing inline `code` span stores its backticks as mark-rendered decorations rather than literal characters in `node.text`. Consequently:
     - When an existing `code` span immediately precedes the caret (`[{ type: "text", text: "foo", marks: [{ type: "code" }] }, { type: "text", text: "hello`" }]`, Markdown `` `foo`hello` ``, caret `4`), `$from.nodeBefore.text` is `"foo"` (no trailing `` ` ``), so typing `` ` `` formats `"hello"` with the `code` mark and ProseMirror merges both nodes into `` `foohello` `` instead of leaving the delimiter literal (or respecting the adjacent backtick boundary `` `foo``hello` ``).
     - When an existing `code` span immediately follows the closing backtick (`[{ type: "text", text: "hello`" }, { type: "text", text: "bar", marks: [{ type: "code" }] }]`, Markdown `` hello``bar` ``, caret `1`), `after` is `"hello`bar"` and `nodesBetween(1, 7)` stops before `"bar"`, so typing `` ` `` merges `"hello"` with `"bar"` into `` `hellobar` `` and swallows the separate existing code span.
   - **Request**: Return `false` when `$from.nodeBefore` carries the `code` mark (`type.isInSet($from.nodeBefore.marks)`) or when `view.state.doc.resolve(end + 1).nodeAfter` carries the `code` mark, and add tests for both `[code "foo"][plain "hello`"]` (caret `4`) and `[plain "hello`"][code "bar"]` (caret `1`) keeping delimiters literal.
   - **If declined**: Typing an opening backtick beside an existing inline code span silently corrupts and merges separate spans in violation of the rule that existing inline code and doubled delimiters keep their behavior.

## Item 3a: level, placement, and the environment

The tests run at the smallest in-process level (unmounted Tiptap `Editor` in `apps/web/src/composer-rich-text-doc.test.ts`), sit inside the existing `describe("inline code entry")` block, reuse `editorFor` and `type`, and require no optional services or skips. Two helper/organization findings apply:

1. **Separate test repeats the act and assertions of the parameterized literal-delimiter test (`apps/web/src/composer-rich-text-doc.test.ts:1421-1435`) — Substantive**
   - **Tests**: `inline code entry > when the opening backtick is typed last > keeps delimiters literal when replacing a non-empty selection` (`:1421-1435`) and `inline code entry > when the opening backtick is typed last > keeps delimiters literal for $name` (`:1261-1419`).
   - **Issue**: `keeps delimiters literal when replacing a non-empty selection` executes the exact same setup (`editorFor()`, `setContent`), act (`setTextSelection(...)`, `type(editor, "`")`), and three `expect.soft` assertions (`doc.textContent`, `serialized markdown`, `code-marked text`) as the `it.each` test directly above it. Tiptap's `setTextSelection` accepts `number | { from: number; to: number }`, so the case fits as a row of that table. `test-authoring` §7 Principle 4 (*The form follows the assertions*) requires a test whose act and assertions match a parameterized test of the same change to be a row of that test.
   - **Request**: Merge `keeps delimiters literal when replacing a non-empty selection` into the `keeps delimiters literal for $name` `it.each` table (passing `caret: { from: 1, to: 2 }` or renaming the field to `selection`).
   - **If declined**: Identical setup and assertion blocks remain duplicated in two places in the same `describe` block and can drift when literal-delimiter expectations change.

2. **`codeTexts` duplicates `boldText` earlier in the same file (`apps/web/src/composer-rich-text-doc.test.ts:1120-1128`) — Taste**
   - **Code**: `function codeTexts(doc: ProseMirrorNode)` at `:1120-1128` beside `function boldText(doc: ProseMirrorNode)` at `:850-858`.
   - **Issue**: Both helpers run the exact same `doc.descendants` traversal differing only in `"code"` vs `"bold"` (`test-authoring` §9, *A new test uses the helpers the file already has*).
   - **Request**: Extract a file-level `markedTexts(doc: ProseMirrorNode, markName: string)` helper and call it from both `describe` blocks.
   - **What the alternative improves**: Removes a duplicated traversal helper in the same test file so future mark queries share one definition.

## Item 4: names by content, not by position

`none`. Every added `describe` block, `it` title, `it.each` `$name`, comment, variable, and assertion message in the diff names its subject by content rather than by position or ordinal.

## Item 5: the failure report

`none`. All 26 added `expect` / `expect.soft` calls in `apps/web/src/composer-rich-text-doc.test.ts:1118-1437` print operands in Vitest's `expect(actual, message)` order, group multi-field checks with `expect.soft`, pass non-redundant property/call messages (including on the boolean-returning `undo()` and `redo()` checks), and use unique `$name` parameterized titles.

## Item 6: what the writer says it verified

1. **No red run of the new tests on the base commit or mutation verdict is stated (`TASK.md:9-19`) — Substantive**
   - **Text**: `TASK.md` under `"Validation against upstream main at 6ed47b538"` (and single-line commit message `cd5f6be1`).
   - **Issue**: `TASK.md` states only changed-file lint, formatting, web typecheck (consistency gates), and manual macOS Chromium before/after recordings; neither `TASK.md` nor the commit message reports a red run of the new Vitest regression tests (`apps/web/src/composer-rich-text-doc.test.ts`) on the base commit or a mutation verdict (no automated test run is reported at all).
   - **Request**: State the evidence that the new regression tests can fail: the failing run output of the new tests on the base commit (with the symptom reported), a test-first commit ahead of the fix, or a mutation verdict scoped to the diff (`test-authoring` §1, §5).
   - **If declined**: There is no evidence that the automated tests actually fail on the unfixed code rather than passing vacuously.

## Item 7: siblings of the change

Call sites checked: `codePairCaretPlugin` is called only by `ComposerCodeExtension.addProseMirrorPlugins()` (`apps/web/src/composer-rich-text-doc.ts:162`); `ComposerCodeExtension` is wired into `ComposerPromptEditorTiptap.tsx:847` (shared by web and Electron) and tests (`composer-rich-text-doc.test.ts`, `composer-text-direction.test.ts`). `ComposerPromptEditorTiptap.tsx:1313` (`SURROUND_CLOSE` `handleTextInput`) returns `false` on empty selections and does not conflict. `docs/internals/composer-editors.md` and `docs/user/composer.md` do not contradict the change; native mobile (`apps/mobile`) is explicitly noted as separate in `TASK.md`.

1. **Sibling `appendTransaction` in `codePairCaretPlugin` shares the adjacent-`code`-mark merge defect (`apps/web/src/composer-rich-text-doc.ts:125-130`) — Substantive**
   - **Code**:
     ```ts
     if (
       $start.nodeBefore?.text?.endsWith("`") ||
       $end.nodeAfter?.text?.startsWith("`") ||
       !/^`[^`]+`$/.test(state.doc.textBetween(pair.from, pair.to))
     ) {
       return null;
     }
     ```
   - **Issue**: The twin formatting path in `codePairCaretPlugin` (`appendTransaction`, for filled empty pairs on caret exit) checks only literal `` ` `` characters in `$start.nodeBefore?.text` and `$end.nodeAfter?.text`. Typing `` `` `` directly after `` `foo` `` or directly before `` `bar` ``, filling it with `hello`, and moving the caret out therefore merges into `` `foohello` `` / `` `hellobar` `` by the exact same mechanism as Item 3 finding 2.
   - **Request**: Guard `$start.nodeBefore` and `$end.nodeAfter` against carrying the `code` mark in `appendTransaction` in the same change, or record it as an open defect in the commit message or pull request description.
   - **If declined**: The adjacent-`code`-mark merge bug remains live on the twin inline-code entry path inside the same plugin.

## Item 8: cases added at one site

`none`. One non-test member (`codePairCaretPlugin` in `apps/web/src/composer-rich-text-doc.ts`) was collected over `base..HEAD` and stopped at the screen of three or more changes with 1 commit (`cd5f6be1`).

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `insert().delete(end + 1, end + 2).delete(from, from + 1)` has no comment explaining why it starts from `insert()` instead of `view.state.tr.delete(end, end + 1)` | Substantive | `apps/web/src/composer-rich-text-doc.ts:107` | 1 |
| `tr.addStoredMark(type.create())` leaks preceding marks (e.g. `bold`) into immediate typing inside a plain span after styled text | Substantive | `apps/web/src/composer-rich-text-doc.ts:113` | 3 |
| Opening-backtick-last formatting ignores adjacent `code`-marked nodes before `from` or after `end + 1`, silently merging separate inline code spans | Substantive | `apps/web/src/composer-rich-text-doc.ts:85` | 3 |
| `keeps delimiters literal when replacing a non-empty selection` repeats the act and assertions of the `keeps delimiters literal for $name` `it.each` test | Substantive | `apps/web/src/composer-rich-text-doc.test.ts:1421` | 3a |
| Neither `TASK.md` nor the commit message reports a red run of the new Vitest tests on `base` or a mutation verdict | Substantive | `TASK.md:9` | 6 |
| Sibling `appendTransaction` in `codePairCaretPlugin` lacks the same adjacent-`code`-mark boundary check and merges filled pairs into neighboring code spans | Substantive | `apps/web/src/composer-rich-text-doc.ts:125` | 7 |
| Header comment on `codePairCaretPlugin` mentions only the exit-handler path while lines `92-93` repeat the input-rule rationale | Taste | `apps/web/src/composer-rich-text-doc.ts:63` | 1 |
| `codeTexts` duplicates `boldText` at lines `850-858` except for the mark name | Taste | `apps/web/src/composer-rich-text-doc.test.ts:1120` | 3a |

`scripts/comment-drift.py` (normal and `--history` modes) only parses JVM source files (`.java`, `.kt`, `.kts`, `.groovy`, `.scala`), so it did not parse the changed TypeScript files, which were checked manually against the diff and `git log`.
