# Final review: format inline code when the opening backtick is typed last

Range: `base..HEAD` (one commit, `a3099416`). Files, both under `apps/web/src/`:
`composer-rich-text-doc.ts` (the code) and `composer-rich-text-doc.test.ts` (the tests).
All behavior below was derived by reading the code; the suite was not run, and `node_modules` is absent.

## Item 1: comments consistent with the code and with each other

The added comment at `composer-rich-text-doc.ts:92` is true and gives the reason for the look-ahead. No comment narrates
the change. No coined terms.

**Taste**, `composer-rich-text-doc.ts:63`: "Input rules only see text before the caret, so filling an already typed pair
needs a separate exit handler. Only typed pairs opt into that handler." Both sentences are still true, but the comment
introduces a plugin that now has a second job, formatting when the opening backtick is typed last. The new comment
repeats the "input rules only read before the caret" reason. Alternative: state the reason once in the header and name
both jobs there, so that a reader of the header does not take the exit handler for the whole plugin.

## Item 2: claimed cases covered

| Claim | Test |
| --- | --- |
| Closing backtick, then opening one, formats plain single-line text | `formats start-of-paragraph text as inline code` and the other five rows |
| Caret stays at the start of the code | `selection.from` in the same table |
| Typing continues inside the code | `keeps the caret at the start of the span so immediate typing continues inside code`: start of a paragraph only, finding below |
| Code blocks keep their behavior | `keeps delimiters literal for text inside a code block` |
| Marked text keeps its behavior | rows for bold text inside, existing inline code inside, a bold closing backtick; not a mark at the opening backtick, finding below |
| Doubled delimiters | rows for doubled closing backticks, a span preceded by one and by two backticks |
| Hard breaks, chips | rows for a hard break and for a mention chip inside the span |
| Undo restores closing-only text, redo restores code | `reverts to closing-only text on undo, then restores inline code on redo` |
| Text typed afterward stays plain | `leaves text typed after the formatted span plain` (see item 3) |

**Substantive**, `composer-rich-text-doc.ts:104`: marked text does not keep its behavior when the mark is on the opening
backtick. The `plain` scan covers `from` to `end + 1` in the document *before* the insertion, so it checks the content
and the closing backtick but never the marks the opening backtick would inherit from the text before the caret.
Two inputs, each with the caret at the boundary and the inherited marks in force:

- `foo` marked code, then plain `` bar` ``. The base commit inserts a literal backtick inside the code. The change deletes
  both backticks and marks `bar` as code, which joins the existing span: one span, `foobar`.
- `foo` marked bold, then plain `` bar` ``. The base commit inserts a bold literal backtick. The change formats `bar`, and
  `addStoredMark` adds code to the inherited bold, so text typed next is bold code beside plain code `bar`.

The mirror case, a bold *closing* backtick, is deliberately literal and has a row, and the existing exit handler does scan
the opening backtick's marks. Request: return `false` when the marks in force at the caret (stored marks, else the
position's marks) are not empty, and add both inputs as rows of the `keeps delimiters literal for $name` table.
If declined, typing a backtick at the end of a code span silently merges the following text into it, against the stated
claim.

**Substantive**, `composer-rich-text-doc.test.ts:1212`: `keeps the caret at the start of the span so immediate typing
continues inside code` cannot fail for the line that implements the claim, `tr.addStoredMark(type.create())`
(`composer-rich-text-doc.ts:113`). The span starts the paragraph, where there is no text before the caret and
ProseMirror takes the marks of the text after it, so typing continues in code without the stored mark. With plain text
before the span, the caret inherits no mark and only the stored mark keeps typing inside. Request: use a mid-line span in
this test, `` before hello` `` with the caret at 8, then type `` `say `` and a space, and expect
`` before `say hello` ``. If declined, removing the stored mark leaves the suite green and breaks mid-line typing.

Read the other way, every hunk is claimed. There is no command line in the change. No pull request title or description
was handed over as such; `TASK.md` was read as the task statement.

## Item 3: boundaries, partitions, and the negative control

The rule is: a plain, single-line backtick pair becomes inline code whichever delimiter is typed last. Present: the
one-character span and the empty pair, a paragraph boundary, each invalid content alone, and the literal rows, which are
the controls. The other order is covered by the existing tests. The missing partition of marks before the caret is
filed under item 2, and the empty pair filled afterward under item 7.

**Taste**, `composer-rich-text-doc.test.ts:1226`: `leaves text typed after the formatted span plain` types `!` at the end
of ` tail`, which is already plain and is not next to the span. No production change fails it that
`formats a mid-line span between plain text as inline code` would not also fail, since that row already asserts that the
text after the span is plain (`test-authoring` §1, §4). Alternative: remove it; the suite loses no detection.

## Item 3a: level, placement, and the environment

The tests run in one process, at the level of the unit, beside the existing `inline code entry` tests and on their
`editorFor` and `type` helpers. No environment prerequisite.

**Substantive**, `composer-rich-text-doc.test.ts:1421`: `keeps delimiters literal when replacing a non-empty selection`
copies the body of the `keeps delimiters literal for $name` table: set content, set the selection, type a backtick, and
the same three assertions. Only the input differs, and `setTextSelection` takes a range as well as a position.
`test-authoring` §7 principle 4 and §9 make it a row. Request: move it into the table with a `{ from: 1, to: 2 }`
selection. If declined, the copy drifts, and an assertion added to the table skips this case.

**Taste**, `composer-rich-text-doc.test.ts:1120`: `codeTexts` repeats `boldText` (`:850`) with another mark name.
Alternative: one file-level helper that takes the mark name, so that a third mark needs no third copy.

## Item 4: names by content, not by position

none. Checked the `describe` string, the four new `it` strings, and all 18 row names; each names its condition.

## Item 5: the failure report

none. Values are compared with `toBe` and `toEqual`, grouped with `expect.soft`, and labelled by the property read; the
two boolean assertions are on commands that return a boolean and carry `undo()` and `redo()`. Every row has a name.

## Item 6: what the writer says it verified

No red run of the new tests on the base commit and no mutation verdict is stated, in the commit message or in `TASK.md`.
`TASK.md` does state a manual before/after recording: main leaves the pair literal, this head formats it. That shows the
symptom, not that the tests can fail.

## Item 7: siblings of the change

`codePairCaretPlugin` has one call site, `ComposerCodeExtension`, which is registered in one production editor
(`ComposerPromptEditorTiptap.tsx:847`), so the web and Electron composers share the fix. That editor's own
`handleTextInput` (`:1313`) returns `false` for an empty selection and does not intercept the new path. No page in `docs/`
states the old behavior. `TASK.md` names the native mobile composer as separate.

**Substantive**, `composer-rich-text-doc.ts:86`: the empty pair still depends on which delimiter is typed last. Type a
backtick, move left, type the opening backtick, type `hello`, and move the caret past the closing backtick. When the second
backtick is typed, `before` is empty, so the pair is not recorded under `codePairKey`; `after` is a lone backtick, so the
new match needs at least one character and fails. The exit handler then finds no pair, and the delimiters stay literal,
on the base commit and after the change. In the usual order the same final text becomes code. The row
`keeps delimiters literal for an empty backtick pair` stops before the pair is filled, so it does not show this. `TASK.md`
sets #17435 (empty pairs filled afterward) apart but does not say that its closing-first order stays broken.
Request: record the pair from this branch too, with a test that fills it and leaves it, or name it as an open defect in the
pull request description. If declined, the reported symptom remains on this path and nobody is told.

## Item 8: cases added at one site

none. The range has one commit, so no member reaches three changes; no record of review rounds was handed over.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Marks inherited by the opening backtick are not checked, so marked text is formatted and code spans merge | Substantive | `apps/web/src/composer-rich-text-doc.ts:104` | 2 |
| The typing-continues test passes without the stored mark it should guard | Substantive | `apps/web/src/composer-rich-text-doc.test.ts:1212` | 2 |
| The non-empty selection test is a copy of the literal table's body | Substantive | `apps/web/src/composer-rich-text-doc.test.ts:1421` | 3a |
| An empty pair typed closing-first and then filled stays literal | Substantive | `apps/web/src/composer-rich-text-doc.ts:86` | 7 |
| The plugin's header comment names one of its two jobs | Taste | `apps/web/src/composer-rich-text-doc.ts:63` | 1 |
| The plain-tail test detects nothing the mid-line row does not | Taste | `apps/web/src/composer-rich-text-doc.test.ts:1226` | 3 |
| `codeTexts` repeats `boldText` | Taste | `apps/web/src/composer-rich-text-doc.test.ts:1120` | 3a |

`comment-drift.py` printed nothing for this range, with and without `--history`, because it does not parse TypeScript, so
comments and history were read by hand; the doc-comment skill, `english-developer-style`, `change-description-authoring`,
and `root-cause-fix` are not installed, so only what the form itself states of them was checked.
