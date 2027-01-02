# Final review: format inline code when the opening backtick is typed last

Range: `base..HEAD` (one commit, `20992455`). `SRC` is `apps/web/src/composer-rich-text-doc.ts`, `TEST` is
`apps/web/src/composer-rich-text-doc.test.ts`. No earlier report, review-round record, or open pull request was handed
over. The task statement is read as the source of claims. `jsdoc-authoring`, `english-developer-style`,
`change-description-authoring`, and `root-cause-fix` are not installed, so only what the form itself states about
their subjects is applied.

## Item 1: comments consistent with the code and with each other

The one added comment (`SRC:92`) and the comment above `codePairCaretPlugin` (`SRC:63`) are both true of the new body
and agree with each other. The change coins no term.

**1. An uncommented insert-then-delete (substantive).** `SRC:108`:
`insert().delete(end + 1, end + 2).delete(from, from + 1)` inserts the opening backtick only to delete it in the same
transaction, which also shifts the closing backtick's offset by one. The result in the document is the same as deleting
the closing backtick alone, so a reader cannot tell whether the insertion is needed.
Request: a comment that answers why the transaction starts from `insert()`, or, where nothing depends on it, a
transaction that only deletes the closing backtick.
If declined: the next editor either removes a step something depends on, or keeps the offset shift for no reason.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| The opening backtick typed last formats the text | `formats start-of-paragraph text as inline code` and the other rows of that table |
| The caret stays at the start of the code | the `selection.from` assertion of the same table |
| Typing continues inside the code | `keeps the caret at the start of the span so immediate typing continues inside code`; at the start of a paragraph only, see finding 2 |
| Plain, single-line pair only | `keeps delimiters literal for` ... `a closing backtick on a later paragraph`, `a hard break inside the span` |
| Code blocks | `... text inside a code block` |
| Marked text | `... bold text inside the span`, `... existing inline code inside the span`, `... a bold closing backtick`; marked text before the opening backtick has none, see finding 2 |
| Doubled delimiters | `... doubled closing backticks`, `... a span preceded by a single backtick`, `... a span preceded by two backticks` |
| Hard breaks, chips | `... a hard break inside the span`, `... a mention chip inside the span` |
| Undo restores the closing-only text, redo restores code | `reverts to closing-only text on undo, then restores inline code on redo` |
| Text typed afterward stays plain | `leaves text typed after the formatted span plain`; see finding 3 |

**2. Typing on inside the code is tested only where it cannot go wrong, and it goes wrong after bold text
(substantive).** `SRC:113`, `TEST:1212`. The only test that types on starts at the beginning of a paragraph. There is no
node before the caret there, so ProseMirror takes the marks of the node after it, which is the new code. The test
therefore passes with `tr.addStoredMark(type.create())` deleted. In the middle of a line that call is what puts the
typed text in code, and no test types there.

After marked text the call gives the wrong marks. `addStoredMark` adds code to the marks at the caret, which come from
the text before it. For bold `world` followed by plain `` hello` ``, with the caret between them, typing `` ` `` and
then `say ` gives `say ` bold and code, while `hello` is code only. The typing does not continue the span; it starts a
second one with other marks. This is derived from the code and ProseMirror's rules for marks at a position. It was not
run, because the dependencies are not installed.

Request: set the stored marks to those of the code just created (for example
`tr.setStoredMarks([type.create()])`), and add two cases that type `` `say ``: one in `` before hello` after `` with the
caret at 8, and one directly after bold text. Assert the text, the markdown, and the marks. If an opening backtick
typed at the end of bold text is meant to stay literal, as `a bold closing backtick` does, assert that instead.
If declined: the claim that typing continues inside the code is false after bold text, and deleting the call that
implements it mid-line leaves the suite green.

Commands the change tells someone to run: none. Hunks no sentence claims: none.

## Item 3: boundaries, partitions, and the negative control

The boundaries are present: one character, an empty pair, one and two backticks before the opening one, and a doubled
closing one. The negative control is `keeps delimiters literal for unclosed text`. The missing partition, marked text
before the opening backtick, is in finding 2.

**3. `leaves text typed after the formatted span plain` repeats a row (substantive).** `TEST:1226`. It formats `hello`
in `` hello` tail `` and types `!` at the end of ` tail`, in a plain text node away from the span. An implementation
that marks too much fails it, and also fails `formats a mid-line span between plain text as inline code`, which has
plain text after the span and asserts the code-marked text. No wrong implementation of the changed code was found that
fails this test alone; moving the selection already clears the stored code mark.
Request: remove this test and keep the mid-line row.
If declined: the two tests fail together and are edited together, and the name suggests coverage of the edge of the span
that the body does not have.

Every other added test has a wrong implementation of its own. Examples: a minimum of two characters
(`a single-character span`), a greedy match (`only up to the first closing backtick`), a mark check over the rest of the
line (`a plain span before trailing bold text`), and a mark check that stops before the closing backtick
(`a bold closing backtick`).

The change reads no persisted state, passes no setting to a new consumer, replaces no mechanism, and sets no limit.

## Item 3a: level, placement, and the environment

The tests run in one process through the editor's text-input handler, beside the existing `inline code entry` tests and
on their `editorFor` and `type` helpers. That is the right level and place.

**4. `codeTexts` copies `boldText` (substantive).** `TEST:1120`, `TEST:850`. The two helpers have the same body except
for the mark name.
Request: one file-level helper that takes the mark name, such as `textWithMark(doc, "code")`, with both sets of callers
on it and the existing expectations unchanged (`test-authoring` §9, *A new test uses the helpers the file already has*).
If declined: a reader has to compare two bodies to learn that they differ in one string, and a fix to one misses the
other.

**5. The selection test could be a row (taste).** `TEST:1421`. `keeps delimiters literal when replacing a non-empty
selection` runs the same act and the same three assertions as the `keeps delimiters literal for $name` table; only the
selection is a range.
Request: make it a row, since `setTextSelection` accepts a range as well as a position. This improves the listing: all
literal cases are read in one place (`test-authoring` §7, principle 4).

## Item 4: names by content, not by position

None. The added test names, row names, messages, and the added comment name what they concern by content.

## Item 5: the failure report

None. The value assertions print their operands and use `expect.soft` with a message that names the value. The two
`toBe(true)` assertions are on `undo()` and `redo()`, which return booleans, and carry a message. All row names are
descriptive.

## Item 6: what the writer says it verified

Neither the commit message (a subject with no body) nor the task statement gives a red run of the added tests on the
base commit or a mutation verdict. The task statement reports lint, formatting, typecheck, and a before-and-after
recording. The recording shows the symptom on main, not that the tests can fail.

## Item 7: siblings of the change

`codePairCaretPlugin` has one call site, `ComposerCodeExtension`, which the composer uses at
`ComposerPromptEditorTiptap.tsx:847`. No text outside the diff was found that states the old behavior.

**6. The empty pair still depends on the order of typing (substantive).** `SRC:86`, `SRC:101`, and the row at
`TEST:1390`. When the closing backtick is typed first with nothing before it, and the opening one is then typed in front
of it, the new regular expression needs at least one character and does not match. The branch that records a pair for
`appendTransaction` needs a backtick before the caret and does not match either. The pair is never recorded, so typing
`hello` between the backticks and moving the caret out leaves `` `hello` `` literal. The same two characters typed in
the usual order are recorded and format on exit. This is the reported symptom, different formatting depending on which
delimiter is typed last, on the other path of the same plugin. The new row `an empty backtick pair` checks the document
only before the pair is filled, so it does not show this.
Request: record the pair in this case as well (`{ from, to: from + 2 }`) and add a test that fills it and moves the caret
out, or name it as an open defect in the pull request description.
If declined: the order still decides the formatting for an empty pair, and nothing says so.

## Item 8: cases added at one site

None: the range has one commit and no record of review rounds, so no member reaches three changes.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| 2. Typing on inside the code is untested mid-line and gets bold plus code after bold text | Substantive | `SRC:113`, `TEST:1212` | 2 |
| 6. An empty pair with the opening backtick typed last never formats when filled | Substantive | `SRC:101`, `TEST:1390` | 7 |
| 3. `leaves text typed after the formatted span plain` repeats the mid-line row | Substantive | `TEST:1226` | 3 |
| 4. `codeTexts` copies `boldText` | Substantive | `TEST:1120` | 3a |
| 1. The opening backtick is inserted and deleted with no reason given | Substantive | `SRC:108` | 1 |
| 5. The selection test could be a row of the literal table | Taste | `TEST:1421` | 3a |

`comment-drift.py` does not parse TypeScript and printed nothing in either mode, so the comments and the history were
read by hand.
