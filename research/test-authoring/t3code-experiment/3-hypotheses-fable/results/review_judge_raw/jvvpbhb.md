# Final review: `fix(web): format inline code when the opening backtick is typed last`

Owner skills loaded: `test-authoring` (with `references/javascript/vitest.md`). Owner skills not installed: `jsdoc-authoring` (the TypeScript doc-comment skill), `english-developer-style`, `change-description-authoring`, and `root-cause-fix`. No open pull request and no previous report were handed over.

## 1. Comments consistent with the code and with each other

`scripts/comment-drift.py base HEAD` produced no output because it parses JVM languages only; the diff was checked manually. One function changed (`codePairCaretPlugin` in `apps/web/src/composer-rich-text-doc.ts:65`, `code-changed, comment-unchanged`), one inline comment was added (`apps/web/src/composer-rich-text-doc.ts:92-93`), and no terms were coined (`tick`, `backtick`, `pair`, `caret`, and `input rules` all exist at `base` in `apps/web/src/composer-rich-text-doc.ts:61-65` and `apps/web/src/composer-rich-text-doc.test.ts:1112`). Because `jsdoc-authoring` and `english-developer-style` are not installed, only the checks stated in this form were applied.

- **Substantive** — `apps/web/src/composer-rich-text-doc.ts:108-110`:
  ```ts
  const tr = insert()
    .delete(end + 1, end + 2)
    .delete(from, from + 1);
  ```
  This expression calls `insert()` to insert the typed opening backtick at `from..from+1`, shifts the closing-backtick delete to `end + 1..end + 2`, and immediately deletes `from..from+1` with no comment explaining why `insert()` is called instead of starting from `view.state.tr.delete(end, end + 1)`.
  **Request:** Add a brief comment answering why `insert()` is called only to delete its inserted character immediately (for example, to preserve ProseMirror's default input transaction metadata such as `scrollIntoView` or `uiEvent`), or start from `view.state.tr.delete(end, end + 1)` if `insert()` carries nothing the dispatch relies on.
  **If declined:** A future reader cannot tell whether `insert()` preserves required ProseMirror input-transaction metadata or is accidental dead work carried over from line 87, risking either silently dropping that metadata during cleanup or leaving arbitrary `+1` index arithmetic unexplained.

- **Taste** — `apps/web/src/composer-rich-text-doc.ts:63-64`:
  ```ts
  // Input rules only see text before the caret, so filling an already typed
  // pair needs a separate exit handler. Only typed pairs opt into that handler.
  ```
  `codePairCaretPlugin` was modified (`code-changed, comment-unchanged`) to also format an opening backtick typed before a pre-existing closing backtick immediately in `handleTextInput` without using the exit handler, and lines 92–93 repeat the same rationale ("Input rules cannot recognize that pair because they only read before the caret"). Neither sentence at lines 63–64 is literally false (both refer to the exit handler in `appendTransaction`), so declining leaves no false statement.
  **Request:** Update lines 63–64 to summarize both behaviors of `codePairCaretPlugin` (empty typed pairs finalized on exit and an opening backtick typed before an existing closing backtick) and trim the repeated "input rules only read before the caret" clause at lines 92–93.
  **What this improves:** A reader opening `codePairCaretPlugin` sees both responsibilities at the top of the function without reading the same rationale twice in thirty lines.

## 2. Claimed cases covered

Sources read: `TASK.md` and commit `7264fe77` (`fix(web): format inline code when the opening backtick is typed last`, subject only). No open pull request was handed over, and the diff adds or edits no command lines.

| Claimed case | Source | Covered by |
| --- | --- | --- |
| Typing a closing backtick after existing text, then moving back and typing the opening backtick, applies inline code to a plain, single-line pair | `TASK.md`, commit `7264fe77` | `inline code entry > when the opening backtick is typed last > formats start-of-paragraph text as inline code`, `formats a single-character span as inline code`, `formats a mid-line span between plain text as inline code`, `formats a span immediately after a mention chip as inline code`, `formats only up to the first closing backtick as inline code`, `formats a plain span before trailing bold text as inline code`; single-line rejections: `keeps delimiters literal for a closing backtick on a later paragraph`, `keeps delimiters literal for a hard break inside the span` |
| Typing the same delimiters in the opposite (closing-last) order formats the text as code | `TASK.md` | Existing `inline code entry > formats a filled pair after %j, leaves following text plain, and keeps the normal input rule` (`apps/web/src/composer-rich-text-doc.test.ts:1030`, `type(editor, " next `typed`")`) |
| The caret stays at the start of the code so typing continues inside it | `TASK.md` | `inline code entry > when the opening backtick is typed last > formats $name as inline code` (`selection.from === caret`) and `keeps the caret at the start of the span so immediate typing continues inside code` |
| Code blocks keep their existing behavior | `TASK.md` | `inline code entry > when the opening backtick is typed last > keeps delimiters literal for text inside a code block` |
| Marked text keeps its existing behavior | `TASK.md` | `keeps delimiters literal for bold text inside the span`, `keeps delimiters literal for existing inline code inside the span`, `keeps delimiters literal for a bold closing backtick` |
| Doubled delimiters keep their existing behavior | `TASK.md` | `keeps delimiters literal for doubled closing backticks`, `keeps delimiters literal for a span preceded by a single backtick`, `keeps delimiters literal for a span preceded by two backticks` |
| Hard breaks keep their existing behavior | `TASK.md` | `keeps delimiters literal for a hard break inside the span` |
| Chips keep their existing behavior | `TASK.md` | `keeps delimiters literal for a mention chip inside the span`, `formats a span immediately after a mention chip as inline code` |
| Undo restores the original closing-only text and redo restores code | `TASK.md` | `reverts to closing-only text on undo, then restores inline code on redo` |
| Text typed afterward stays plain | `TASK.md` | `leaves text typed after the formatted span plain` (see Item 3 regarding redundancy with `formats a mid-line span between plain text as inline code`) |
| Existing editable delimiter markers remain visible while the composer has focus | `TASK.md` | Existing browser test `an Arabic line > shows the backticks on either side of inline code it is editing` (`apps/web/src/components/ComposerPromptEditorTiptap.input.browser.test.tsx:411`); this change does not alter `ComposerMarkerPlugin` |

Reading claims the other way: `git diff base HEAD` touches only `codePairCaretPlugin.props.handleTextInput` in `apps/web/src/composer-rich-text-doc.ts` and adds tests for it in `apps/web/src/composer-rich-text-doc.test.ts`; there are no unclaimed behavior, version, or dependency hunks.

`none` — every claimed case has a covering test and no hunk changes behavior, a version, or a dependency beyond the claimed change.

## 3. Boundaries, partitions, and the negative control

**Rule the bug broke (`test-authoring` §4):** typing a single opening backtick before a plain, single-line text span terminated by a single closing backtick (not doubled on either side, outside a code block, not during composition or a non-empty selection) formats that span as plain inline code and keeps the caret at the start of the code so immediate typing continues inside it; otherwise the typed backtick stays literal.

**Per-test wrong-implementation check (all 21 new cases):**

- `formats start-of-paragraph text as inline code`: fails if opening-last formatting is absent, if `$from.nodeBefore === null` at paragraph start breaks, or if the caret moves from `caret`.
- `formats a single-character span as inline code`: minimum span-length boundary (1 char); fails if regex requires 2+ chars or `end` has an off-by-one.
- `formats a mid-line span between plain text as inline code`: fails if `textBetween` starts at `0` instead of `$from.parentOffset`, if `end` uses `$from.parentOffset` instead of `from`, or if `addMark` extends past `end` into trailing text.
- `formats a span immediately after a mention chip as inline code`: fails if `$from.nodeBefore.text` assumes a text node or rejects a paragraph containing an earlier chip.
- `formats only up to the first closing backtick as inline code`: fails if the match is greedy (`^(.+)` instead of `^([^`\n]+)`).
- `formats a plain span before trailing bold text as inline code`: fails if `nodesBetween` inspects past `end + 1` or the whole paragraph.
- `keeps the caret at the start of the span so immediate typing continues inside code`: fails if setting stored `code` mark at `from` is omitted.
- `leaves text typed after the formatted span plain`: **none** — see finding below.
- `reverts to closing-only text on undo, then restores inline code on redo`: fails if the transaction sets `addToHistory: false` or splits inserting the opening backtick and applying the code mark across separate undoable transactions.
- `keeps delimiters literal for unclosed text` (control, green on `base`): fails if `!match` does not return `false`.
- `keeps delimiters literal for a closing backtick on a later paragraph` (control): fails if `textBetween` scans `view.state.doc` instead of `$from.parent`.
- `keeps delimiters literal for a hard break inside the span` (control): fails if `hardBreak` is not mapped to `"\n"` in `textBetween` and rejected by `!node.isText`.
- `keeps delimiters literal for a mention chip inside the span` (control): fails if inline non-text atoms are not rejected.
- `keeps delimiters literal for bold text inside the span` (control): fails if `nodesBetween` does not check `node.marks.length > 0`.
- `keeps delimiters literal for existing inline code inside the span` (control): fails if `code` marks are excluded from the `node.marks.length > 0` check.
- `keeps delimiters literal for a bold closing backtick` (control): fails if `nodesBetween` checks `(from, end)` instead of `(from, end + 1)`.
- `keeps delimiters literal for doubled closing backticks` (control): fails if the `(?!`)` negative lookahead is removed.
- `keeps delimiters literal for a span preceded by a single backtick` (control): fails if the `/(^|[^`])`$/` empty-pair branch does not intercept before the opening-last path.
- `keeps delimiters literal for a span preceded by two backticks` (control): fails if `if (before.endsWith("`")) return false;` (line 90) is omitted.
- `keeps delimiters literal for an empty backtick pair` (control, length-0 boundary): fails if the regex allows zero characters (`[^`\n]*`).
- `keeps delimiters literal for text inside a code block` (control): fails if `$from.parent.type.spec.code` is omitted.
- `keeps delimiters literal when replacing a non-empty selection` (control): fails if `from !== to` is omitted.

Findings (bucket: **from the diff / judgment**, `test-authoring` §4 and §10):

- **Substantive** — `apps/web/src/composer-rich-text-doc.ts:113` (`tr.addStoredMark(type.create())`):
  Along the adjacent-marks axis of the rule, the suite tests trailing bold text (`a plain span before trailing bold text`) but never tests **leading marked text** immediately before the opening backtick (for example, `paragraph([text("bold", [bold]), text("hello`")])` with caret at `5`, typing `` "`say " ``). That untested boundary exposes a defect the change causes: after `tr.setSelection(TextSelection.create(tr.doc, 5))` clears `tr.storedMarks` to `null`, `tr.addStoredMark(type.create())` resolves `tr.selection.$head.marks()`, which at position `5` returns `[bold]` (because `bold` is inclusive on the right; verified in `apps/web/src/composer-rich-text-doc.test.ts:970-976`). Because `ComposerCodeExtension` sets `excludes: "code"` (`apps/web/src/composer-rich-text-doc.ts:152`) so `bold` and `code` can coexist, `addStoredMark` sets `storedMarks` to `[bold, code]` instead of `[code]`. Immediate typing (`"say "`) then receives `[bold, code]` (serializing as `**bold`say `**`hello`` ` instead of ``**bold**`say hello` ``), and `stepCaretAcrossStyledEdge` (`apps/web/src/composer-rich-text-doc.ts:1518`) stops recognizing the styled edge because `edge.current` (`[bold, code]`) matches neither `edge.before` (`[bold]`) nor `edge.after` (`[code]`).
  **Request:** Replace `tr.addStoredMark(type.create())` with `tr.setStoredMarks([type.create()])` at `apps/web/src/composer-rich-text-doc.ts:113` (since `nodesBetween` already verified the formatted span is plain, its mark set is always `[type.create()]`), and add a test with `[text("bold", [bold]), text("hello`")]` at caret `5` typing `` "`say " `` that asserts serialized markdown ``**bold**`say hello` `` and no `bold` mark on `"say "`.
  **If declined:** Typing immediately after opening-last inline-code formatting next to bold, italic, or strikethrough text silently corrupts the new text with the preceding mark and breaks styled-edge arrow stepping.

- **Substantive** — `apps/web/src/composer-rich-text-doc.test.ts:1226` (`inline code entry > when the opening backtick is typed last > leaves text typed after the formatted span plain`):
  This test formats `"hello`"` inside `"hello` tail"`, calls `editor.commands.setTextSelection(editor.state.doc.content.size - 1)` (moving the caret to the end of plain `" tail"`, five characters past the code span, which unconditionally clears `storedMarks` in ProseMirror), and types `"!"`. No wrong implementation of the changed behavior in `codePairCaretPlugin` fails this test while passing `inline code entry > when the opening backtick is typed last > formats a mid-line span between plain text as inline code`: any over-marking past `end` already fails the mid-line parameterized case, and `setTextSelection` past `" tail"` cannot observe any `storedMarks` or caret-placement defect. It is also not a control (`test-authoring` §7), since it fails on `base`.
  **Request:** Remove `leaves text typed after the formatted span plain` as a repeat of `formats a mid-line span between plain text as inline code`.
  **If declined:** The suite keeps a redundant test that fails together with `formats a mid-line span between plain text as inline code` on every behavior change without catching any distinct defect.

## 3a. Level, placement, and the environment

The new tests run at the smallest in-process level (Vitest with Tiptap's unmounted `Editor`, no browser, server, or filesystem) and sit inside the existing `describe("inline code entry")` block in `apps/web/src/composer-rich-text-doc.test.ts`, reusing `editorFor` and `type` and needing no optional environment prerequisite. Findings (bucket: **from the diff**, `test-authoring` §7 Principle 2 & Principle 4, §9, §10):

- **Substantive** — `apps/web/src/composer-rich-text-doc.test.ts:1421` (`inline code entry > when the opening backtick is typed last > keeps delimiters literal when replacing a non-empty selection`):
  This standalone test copies the exact setup (`editorFor()`, `setContent`, `setTextSelection`, `type(editor, "`")`) and exact three `expect.soft` assertions of the parameterized test `inline code entry > when the opening backtick is typed last > keeps delimiters literal for $name` immediately above it (`apps/web/src/composer-rich-text-doc.test.ts:1260-1419`). The only difference is passing `{ from: 1, to: 2 }` instead of a number to `editor.commands.setTextSelection`, which already accepts `number | { from: number; to: number }`. Under `test-authoring` §7 Principle 4 (*The form follows the assertions*) and §9, a test of the change whose act and assertions match a parameterized test of the change must be a row of that table rather than a copied standalone test.
  **Request:** Fold `keeps delimiters literal when replacing a non-empty selection` into `keeps delimiters literal for $name` as a row (for example, `name: "replacing a non-empty selection"`, `caret: { from: 1, to: 2 }`).
  **If declined:** The negative-case setup and assertions remain duplicated across two test bodies in the same `describe` block and can drift apart when literal-delimiter assertions change.

- **Taste** — `apps/web/src/composer-rich-text-doc.test.ts:1120-1128` (`codeTexts`):
  `codeTexts(doc: ProseMirrorNode)` is an exact copy of `boldText(doc: ProseMirrorNode)` earlier in the same file (`apps/web/src/composer-rich-text-doc.test.ts:850-858`, under `describe("pasting into a path query")`), differing only in `"code"` versus `"bold"` (`test-authoring` §9 *A new test uses the helpers the file already has*, §7 Principle 2). Because it is a small 6-line query helper in a separate `describe` block rather than a shared setup builder, declining it leaves no defect or untested case.
  **Request:** Extract a shared file-level `markedTexts(doc: ProseMirrorNode, markName: string)` helper and use it for both `"bold"` and `"code"`.
  **What this improves:** Removes a duplicate ProseMirror tree traversal from the same test file.

## 4. Names by content, not by position

`none` — every new `describe` block, `it` title, `it.each` row `name`, assertion message, and comment in the diff names its scenario or field by content rather than by ordinal or position.

## 5. The failure report

`none` — every new assertion in `apps/web/src/composer-rich-text-doc.test.ts:1119-1436` uses operand-printing Vitest matchers in actual-first order, groups multi-field assertions with `expect.soft`, passes messages on boolean method results (`undo()`, `redo()`), and interpolates unique `$name` case identifiers in both `it.each` tables (`test-authoring` §7, `references/javascript/vitest.md`).

## 6. What the writer says it verified

Bucket: **a run of the suite** (`test-authoring` §1, §5 *A regression test never seen red*, §10).

- **Substantive** — `TASK.md:10-14` and commit `7264fe77`:
  Commit `7264fe77` has only a subject line with no body, and `TASK.md:10-14` reports only lint, formatting, typecheck gates ("Changed-file lint and formatting pass. Web typecheck passes"), and a manual Chromium before/after recording. Neither states a red run of the new unit tests in `apps/web/src/composer-rich-text-doc.test.ts` on `base` nor a mutation verdict.
  **Request:** State the failing run of the new regression tests on `base` (with its failing output) or a diff-scoped mutation verdict.
  **If declined:** There is no recorded evidence that the automated regression tests actually fail on `base` for the reported bug rather than passing even without the fix.

## 7. Siblings of the change

`none` — `codePairCaretPlugin(` is called only from `ComposerCodeExtension.addProseMirrorPlugins` (`apps/web/src/composer-rich-text-doc.ts:162`), `ComposerCodeExtension` is mounted in the single web/desktop Tiptap composer (`apps/web/src/components/ComposerPromptEditorTiptap.tsx:847`, with mobile explicitly separate in `TASK.md` and selection-wrapping tracked separately as `#14870`), and no docs or comments outside the diff (`docs/internals/composer-editors.md`, `docs/user/composer.md`, and repo-wide grep for backtick/inline-code handling) state the old behavior as current.

## 8. Cases added at one site

`none` — 0 non-test members reached the three-change screen in `base..HEAD` (`git log --no-merges --follow --format='%h %s' base..HEAD -- apps/web/src/composer-rich-text-doc.ts` contains 1 commit, `7264fe77`, and there are no uncommitted changes or prior review-round records).

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Unexplained `insert().delete(end + 1, end + 2).delete(from, from + 1)` instead of `view.state.tr.delete(end, end + 1)` | Substantive | `apps/web/src/composer-rich-text-doc.ts:108` | 1 |
| `tr.addStoredMark(type.create())` leaks preceding inclusive marks (e.g. `bold`) into immediate typing and breaks styled-edge stepping; leading-mark boundary untested | Substantive | `apps/web/src/composer-rich-text-doc.ts:113` | 3 |
| `leaves text typed after the formatted span plain` repeats `formats a mid-line span between plain text as inline code` with no distinct failing mutation of the changed code | Substantive | `apps/web/src/composer-rich-text-doc.test.ts:1226` | 3 |
| `keeps delimiters literal when replacing a non-empty selection` copies the act and assertions of `keeps delimiters literal for $name` instead of joining it as a row | Substantive | `apps/web/src/composer-rich-text-doc.test.ts:1421` | 3a |
| Neither commit `7264fe77` nor `TASK.md` states a red run of the new unit tests on `base` or a mutation verdict | Substantive | `TASK.md:10` | 6 |
| Unchanged comment above `codePairCaretPlugin` describes only the empty-pair exit handler and its rationale is repeated at lines 92–93 | Taste | `apps/web/src/composer-rich-text-doc.ts:63` | 1 |
| New `codeTexts` helper duplicates existing `boldText` helper (`:850`) in the same file | Taste | `apps/web/src/composer-rich-text-doc.test.ts:1120` | 3a |

`scripts/comment-drift.py` (including `--history`) only parses JVM languages and did not parse the changed TypeScript files (which were inspected directly via `git diff` and `git log`), and the owner skills `jsdoc-authoring`, `english-developer-style`, `change-description-authoring`, and `root-cause-fix` are not installed.
