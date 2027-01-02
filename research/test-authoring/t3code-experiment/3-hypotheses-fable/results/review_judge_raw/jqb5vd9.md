# Final review

Skills loaded: `test-authoring` (with `references/javascript/vitest.md`). Owner skills not installed: `jsdoc-authoring`, `english-developer-style`, `change-description-authoring`, and `root-cause-fix`; items that cite them file only what the form itself states.

## Item 1: comments consistent with the code and with each other

none. Checked manually across `apps/web/src/composer-rich-text-doc.ts` because `scripts/comment-drift.py` parses only JVM languages: the unchanged comments on `codePairCaretPlugin` (`apps/web/src/composer-rich-text-doc.ts:63-64`) and `ComposerCodeExtension` (`apps/web/src/composer-rich-text-doc.ts:147-150`) remain true of the updated code, the added inline comment in `handleTextInput` (`apps/web/src/composer-rich-text-doc.ts:91-92`) explains why closing-first pairs cannot use input rules without narrating the change or restating a callee contract, and `tick` is already used in `base` (`apps/web/src/composer-rich-text-doc.test.ts:1112`).

## Item 2: claimed cases covered

none. Every case claimed by `TASK.md`, commit `80e1a510`, and `describe("when the opening backtick is typed last", ...)` is covered by a named test in the tree, the change adds no commands to run, and both changed hunks (`apps/web/src/composer-rich-text-doc.ts` and `apps/web/src/composer-rich-text-doc.test.ts`) stay within the claimed fix (there is no open pull request):

| Claimed case | Covering test |
| --- | --- |
| Opening backtick typed last formats a plain, single-line pair as inline code (`TASK.md`, commit `80e1a510`) | `inline code entry > when the opening backtick is typed last > formats start-of-paragraph text as inline code` (and the 5 other rows of `formats $name as inline code`) |
| Opposite order (closing backtick typed last) formats as inline code (`TASK.md`) | `inline code entry > formats a filled pair after "", leaves following text plain, and keeps the normal input rule` |
| Caret stays at the start of the code so typing continues inside it (`TASK.md`) | `inline code entry > when the opening backtick is typed last > formats $name as inline code` (`selection.from`) and `inline code entry > when the opening backtick is typed last > keeps the caret at the start of the span so immediate typing continues inside code` |
| Code blocks keep their existing behavior (`TASK.md`) | `inline code entry > when the opening backtick is typed last > keeps delimiters literal for text inside a code block` |
| Marked text keeps its existing behavior (`TASK.md`) | `inline code entry > when the opening backtick is typed last > keeps delimiters literal for bold text inside the span`, `... existing inline code inside the span`, and `... a bold closing backtick` (active/leading marks at the caret are filed under Item 3) |
| Doubled delimiters keep their existing behavior (`TASK.md`) | `inline code entry > when the opening backtick is typed last > keeps delimiters literal for doubled closing backticks`, `... a span preceded by a single backtick`, and `... a span preceded by two backticks` |
| Hard breaks keep their existing behavior (`TASK.md`) | `inline code entry > when the opening backtick is typed last > keeps delimiters literal for a hard break inside the span` |
| Chips keep their existing behavior (`TASK.md`) | `inline code entry > when the opening backtick is typed last > keeps delimiters literal for a mention chip inside the span` and `... formats a span immediately after a mention chip as inline code` |
| Single-line pair only (`TASK.md`) | `inline code entry > when the opening backtick is typed last > keeps delimiters literal for a closing backtick on a later paragraph` |
| Undo restores closing-only text and redo restores code (`TASK.md`) | `inline code entry > when the opening backtick is typed last > reverts to closing-only text on undo, then restores inline code on redo` |
| Text typed afterward stays plain (`TASK.md`) | `inline code entry > when the opening backtick is typed last > leaves text typed after the formatted span plain` |
| Editable delimiter markers remain visible while focused (`TASK.md`) | `apps/web/src/components/ComposerPromptEditorTiptap.input.browser.test.tsx` — `shows the backticks on either side of inline code it is editing` |

## Item 3: boundaries, partitions, and the negative control

Rule the bug broke (`test-authoring` §4): typing a single opening backtick before plain, single-line text followed by a single closing backtick in a non-code textblock formats that span as inline code with the caret at the start of the code (so immediate typing continues inside inline code), while leaving code blocks, marked text, doubled delimiters, hard breaks, chips, cross-paragraph spans, empty pairs, and non-empty selections unchanged.

Controls that stay green on `base` are present (closing-last and filled-pair tests in `inline code entry`, plus the 13 negative cases in `when the opening backtick is typed last`). Boundaries for span length (`0`, `1`, `> 1`), backtick runs before (`0`, `1`, `2`) and after (`0`, `1`, `2`), and marks inside or trailing after the span are covered. However, the axis of **marks at or immediately before the caret** is untested and exposes two defects caused by the change (bucket: from the diff / judgment, `test-authoring` §4, §10):

1. **Substantive — `apps/web/src/composer-rich-text-doc.ts:112` (`tr.addStoredMark(type.create())`)**: When a plain closing-first span immediately follows marked text (such as `**bold**hello\`` with the caret stepped out to plain text at position 5, `storedMarks = []`), `tr.setSelection(TextSelection.create(tr.doc, from))` on line 111 clears `tr.storedMarks` to `null`. Line 112 (`tr.addStoredMark(type.create())`) then initializes stored marks from `tr.selection.$head.marks()`, which takes `nodeBefore`'s inclusive `bold` mark. Because `ComposerCodeExtension` sets `excludes: "code"` (`apps/web/src/composer-rich-text-doc.ts:152`), `addStoredMark` sets `storedMarks` to `[bold, code]` instead of `[code]`.
   - **What goes wrong if declined**: Typing immediately after the opening backtick (`**bold**` + type `` `say  `` before `hello\``) produces `**bold`say `**`hello`` (`bold+code` on `"say "`) instead of `**bold**`say hello``, and `stepCaretAcrossStyledEdge` (`apps/web/src/composer-rich-text-doc.ts:1515`) returns `null` at that boundary because `[bold, code]` matches neither `before` (`[bold]`) nor `after` (`[code]`).
   - **Request**: Replace `tr.addStoredMark(type.create())` with `tr.setStoredMarks([type.create()])`, and add a test for a plain span immediately after leading bold text (stepped out of bold) followed by immediate typing at the caret.

2. **Substantive — `apps/web/src/composer-rich-text-doc.ts:102` (`nodesBetween(from, end + 1, ...)` check)**: `handleTextInput` checks marks only on nodes strictly after `from` (`[from, end + 1)`) and never checks active marks at the caret (`view.state.storedMarks ?? $from.marks()`).
   - **What goes wrong if declined**: Typing `` ` `` while the caret is inside an active mark before plain `hello\`` violates the rule that marked text keeps its existing behavior: at the end of `<code>a</code>hello\`` (`$from.marks() = [code]`, caret at 2), typing `` ` `` deletes the closing backtick after `hello` and merges `hello` into `<code>ahello</code>` instead of inserting a literal backtick inside `code`; inside `**bold**hello\`` (`$from.marks() = [bold]`, caret at 5) or with `storedMarks = [bold]` at caret 1 before `hello\``, typing `` ` `` formats `hello\`` instead of keeping delimiters literal.
   - **Request**: Return `false` in `handleTextInput` when `(view.state.storedMarks ?? $from.marks()).length > 0`, and add tests for typing `` ` `` before `hello\`` while inside `code` (`<code>a</code>hello\`` at caret 2), while inside `bold` (`**bold**hello\`` at caret 5 without stepping out), and with `storedMarks = [bold]` at caret 1.

## Item 3a: level, placement, and the environment

The new tests run at the smallest level (in-process `Editor` with `ComposerCodeExtension`, no DOM mount or server), sit beside the existing `inline code entry` tests in `apps/web/src/composer-rich-text-doc.test.ts`, and reuse `editorFor()` and `type()`. One placement/sharing violation (bucket: from the diff, `test-authoring` §7 principle 4 and §9):

- **Substantive — `apps/web/src/composer-rich-text-doc.test.ts:1419`** (`inline code entry > when the opening backtick is typed last > keeps delimiters literal when replacing a non-empty selection`, duplicating `inline code entry > when the opening backtick is typed last > keeps delimiters literal for $name` at lines 1260–1417): The standalone test repeats the exact setup, act (`editorFor()`, `setContent`, `setTextSelection`, `type(editor, "`")`), and three `expect.soft` assertions of the parameterized test right above it, differing only in passing `{ from: 1, to: 2 }` instead of a number to `setTextSelection` (which accepts `number | { from: number; to: number }`). Under `test-authoring` §7 principle 4 (*The form follows the assertions*), a test of the change whose act and assertions match a parameterized test of the same change belongs as a row of that test.
  - **What goes wrong if declined**: The duplicated act and assertion block can drift from `keeps delimiters literal for $name` on future edits and forces readers to compare both bodies to see that only the selection range differs.
  - **Request**: Merge `keeps delimiters literal when replacing a non-empty selection` into `keeps delimiters literal for $name` as another row (widening `caret` to `selection: number | { from: number; to: number }`).

## Item 4: names by content, not by position

none. Checked every added `describe` title, `it` title, `$name` row id, assertion message, and inline comment across both changed files; all refer to cases by content rather than by position or ordinal.

## Item 5: the failure report

none. Checked every added `expect` and `expect.soft` call and `it.each` template in `apps/web/src/composer-rich-text-doc.test.ts:1119-1436` against `test-authoring` §7 and `references/javascript/vitest.md`: multi-field assertions use `expect.soft` with equality matchers and field/stage labels, boolean assertions (`undo()`, `redo()`) carry method-name messages, and parameterized titles interpolate `$name` rather than an index.

## Item 6: what the writer says it verified

- **Substantive — `TASK.md:11`** ("Validation against upstream main at `6ed47b538`: ... Changed-file lint and formatting pass. Web typecheck passes...") and commit `80e1a510` (subject-only commit message, single commit carrying code and tests together): Neither `TASK.md` nor commit `80e1a510` states evidence that the new unit tests in `apps/web/src/composer-rich-text-doc.test.ts` can fail — there is no red run on `base` and no mutation verdict scoped to the diff. Lint, formatting, and typecheck are consistency gates rather than red-run evidence, and the Chromium recording exercises the browser UI manually rather than the new unit tests (bucket: a run of the suite, `test-authoring` §1, §10).
  - **What goes wrong if declined**: No evidence establishes that the added unit tests fail on `base` with the reported symptom (literal delimiters) rather than passing trivially.
  - **Request**: State the failing output of the new tests in `apps/web/src/composer-rich-text-doc.test.ts` on `base` (with file, test names, and failure showing literal delimiters), or a mutation verdict scoped to the diff.

## Item 7: siblings of the change

none. Checked call sites of `codePairCaretPlugin` (only `ComposerCodeExtension.addProseMirrorPlugins` at `apps/web/src/composer-rich-text-doc.ts:162`), consumers of `ComposerCodeExtension` (`apps/web/src/components/ComposerPromptEditorTiptap.tsx:847`, shared by web and Electron composers; `apps/mobile` uses a separate native plain-text composer), the sibling `appendTransaction` handler in `codePairCaretPlugin` (which already checks marks on both backticks via `nodesBetween(pair.from, pair.to)` and removes rather than adds stored `code`), and `docs/internals/composer-editors.md` and `docs/user/composer.md` (neither states the old closing-first bug as current behavior).

## Item 8: cases added at one site

none. One non-test member (`codePairCaretPlugin` in `apps/web/src/composer-rich-text-doc.ts`) changed in `base..HEAD`, with 1 commit, stopped at the three-change screen.

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `tr.addStoredMark(type.create())` inherits `nodeBefore`'s marks (such as `bold`), producing `bold+code` on immediate typing after leading marked text | Substantive | `apps/web/src/composer-rich-text-doc.ts:112` | 3 |
| `handleTextInput` does not check active marks at the caret (`storedMarks ?? $from.marks()`), formatting `hello\`` even while inside `code` or `bold` | Substantive | `apps/web/src/composer-rich-text-doc.ts:102` | 3 |
| Standalone non-empty-selection test repeats the act and assertions of `keeps delimiters literal for $name` instead of joining it as a row | Substantive | `apps/web/src/composer-rich-text-doc.test.ts:1419` | 3a |
| Neither `TASK.md` nor commit `80e1a510` states a red run of the new unit tests on `base` or a mutation verdict | Substantive | `TASK.md:11` | 6 |

Note: `scripts/comment-drift.py` supports only JVM languages and produced no output for TypeScript, so comment-drift (Item 1) and history (Item 8) checks were done manually from `git diff base HEAD` and `git log`; the uninstalled owner skills (`jsdoc-authoring`, `english-developer-style`, `change-description-authoring`, `root-cause-fix`) were not loaded.
