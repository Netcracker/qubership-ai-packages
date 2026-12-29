# Final review: Setext underlines in `splitMarkdown`

Range: `base..HEAD` (one commit, `0c66440d`). Outcomes below were traced by hand through the code; nothing was run.
`S` stands for `packages/shared/src/markdownChunks.ts`, `T` for `packages/shared/src/markdownChunks.test.ts`.

## Item 1: comments consistent with the code and with each other

None. Read: the two added comments (`S:542`, `S:715`), the comment on `THEMATIC_BREAK` (`S:14`), the comment on where a
definition may start (`S:821`), the doc comment of `splitMarkdown`, and the comment on `inIndentedCode`; each is still
true, and the added terms (`lazy continuation`, `underline`) are CommonMark's.

## Item 2: claimed cases covered

| Claimed case (task statement, commit title) | Test |
| --- | --- |
| Reference in an earlier chunk, definition after `Notes` / `===` in a later one | `resolves a reference link in an earlier chunk when its definition follows a Setext heading` |
| `===`, `=`, `-`, `--` underlines | `collects a link definition immediately after …`: `an equals underline`, `a single equals underline`, `a single hyphen underline`, `a two-hyphen underline` |
| Up to three spaces of indent, trailing whitespace, CRLF | `… a three-space-indented underline with trailing whitespace and CRLF` |
| Standalone `===` stays text | existing `collects link definitions outside code with fence indent …` (`[p]: /paragraph-text`) |
| Standalone `--` stays text | `does not collect a link definition after a standalone two-hyphen line` |
| Blockquotes, lists, loose-list continuations, tables, indented code, HTML blocks | the rows of `does not collect a link definition after …` named for each |

No command is documented.

**Finding 2.1, substantive. `S:726-732`: a behavior change that no sentence claims.** Adding `setextHeading` to the
condition that calls `resetFlow` changes how HTML is parsed and where a document is cut, not which definitions are
collected. After a 9000-character paragraph and `===`, a later `<span>` is no longer ambiguous, so the next heading
becomes a cut point; `cuts at a heading after inline HTML following a long Setext heading` asserts this. The commit
message is a title about link definitions, and the task statement mentions only `afterHeading`. If declined, someone who
bisects a changed cut lands on a commit that says nothing about cuts.
Request: a sentence in the commit body that claims the new cut behavior and names that test, or the hunk and its test
moved to a change of their own.

## Item 3: boundaries, partitions, and the negative control

The rule: a definition may directly follow a Setext heading, and an underline makes a heading only when it closes an open
top-level paragraph. Its axes are the underline's form, the block the previous line belongs to, and the state left by
earlier blocks. The form has its boundaries (one character, three and four spaces, mixed characters, trailing text), and
the block axis has both outcomes. The gaps are in the state.

**Finding 3.1, substantive. `S:716-722`, with `S:856-868`: a footnote definition leaves the paragraph state stale.**
`paragraphOpen`, `inTable`, and `afterQuote` are updated only in the branch that a footnote line skips
(`handledAsFootnote`), and the blank line after the footnote skips it too. `finishFootnoteDef()` at `S:645` is followed
by `afterBlankLine = true`, but none of the three is reset. Until this change a stale `paragraphOpen` did not decide
whether a definition is collected. Now:

| Input | Expected | Result |
| --- | --- | --- |
| `Intro\n[^1]: Note\n\n===\n[ref]: /target` | `""`: `===` opens a paragraph after a blank line | `[ref]: /target`; the base commit gives `""`, so the change caused this |
| `\| a \| b \|\n\| --- \| --- \|\n\| 1 \| 2 \|\n[^1]: Note\n\nNotes\n===\n[ref]: /target` | `[ref]: /target` | `""`: `inTable` survives, the reported symptom |
| `> Quote\nlazy\n[^1]: Note\n\nNotes\n===\n[ref]: /target` | `[ref]: /target` | `""`: `afterQuote` survives, the reported symptom |

If declined, literal text becomes a shared definition that can make `[ref]` a link in every chunk, and a heading after
such a footnote still loses its definitions.
Request: close the paragraph, table, and quote state when a footnote definition starts or ends, and add the three inputs
as rows of the two parameterized tests.

**Finding 3.2, substantive. `S:720-721`: a container whose last line is not a paragraph still blocks the heading.** A
line is a lazy continuation only where the container's paragraph is open. `afterQuote` is set by any `>` line, and
`listContentIndent` stays finite after any item, so in these inputs `Notes` is wrongly taken for a continuation:

- `> # Title\nNotes\n===\n[ref]: /target`
- `- # Title\nNotes\n===\n[ref]: /target`

CommonMark reads `Notes` / `===` as a top-level heading in both, so the definition is `[ref]: /target`; the code gives
`""`, as the base commit does. The tests hold only containers that end in an open paragraph. If declined, the reported
symptom remains here and nothing says so.
Request: track whether the container's paragraph is open and add both inputs as rows of `collects a link definition
immediately after %s`, or name both as an open defect in the pull request description.

**Finding 3.3, substantive. `S:709-714`: a delimiter row with another column count is taken for a table.** GFM requires
the header and the delimiter row to have the same number of cells. `continuesTable` checks only that both lines contain a
pipe, so `a | b | c\n--- | ---\n===\n[ref]: /target` is treated as a table and gives `""`. It is a paragraph closed by
`===`, and the definition should be collected. Every table row of the tests has matching counts. If declined, the
reported symptom remains for this input, unrecorded.
Request: compare the cell counts and add the input as a row of `collects a link definition immediately after %s`, or name
it as an open defect in the pull request description.

## Item 3a: level, placement, and the environment

None. All tests are in-process, sit in the `describe` block of the unit they exercise, use the `html` helper where they
render, and need no optional service.

## Item 4: names by content, not by position

None. Checked every added test title, row name, and comment; each names its input.

## Item 5: the failure report

None. The added assertions are `toBe`, `toEqual`, `toHaveLength`, and `toContain` on values, the several assertions on one
split use `expect.soft` after the length check, and each parameterized row has a content name.

## Item 6: what the writer says it verified

The task statement records the reported input on the base commit: `definitions === ""` and a literal `Read [guide].`. No
run of the added tests on the base commit and no mutation verdict is stated.

## Item 7: siblings of the change

`splitMarkdownBlocks` has two callers, both read: `splitMarkdown` (web and mobile previews) and `markdownFlowLineLookup`
(used by `packages/client-runtime/src/pullRequestMarkdown.ts`). In the second, a heading underlined with `-` or `--` now
starts a block boundary as one with `===` did, which is right. The other Setext patterns in the repository
(`markdownLinks.ts`, `threadLinks.ts`, `markdownStreamBlocks.ts`) do not collect definitions.

**Finding 7.1, substantive. `S:684`: a single-hyphen underline still opens a list for the footnote scan.** The change makes
indented code directly after a `===` heading literal, through `afterHeading` at `S:685`. For `Notes\n-\n    code[^a]` the
underline matches `LIST_ITEM_START`, so `inList` becomes true, `inIndentedCode` stays false, and `[^a]` counts as a
reference. With the document of `treats indented code immediately after a Setext heading as literal when scanning footnote
references` and `-` in place of `===`, `chunkRefs.flat()` is `["1", "a"]`, not `["1"]`. `setextHeading` is computed after
this decision and does not reach it. If declined, a footnote mentioned only in code is listed in the footnotes section
whenever the heading above it is underlined with one hyphen.
Request: keep a Setext underline from setting `inList`, and run that test over both `===` and `-`.

## Item 8: cases added at one site

None: the range has one commit, so no member reaches three changes, and no record of review rounds was handed over.

## Findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| 3.1 A footnote definition leaves the paragraph, table, and quote state stale | Substantive | `packages/shared/src/markdownChunks.ts:716` | 3 |
| 7.1 A single-hyphen underline still opens a list for the footnote scan | Substantive | `packages/shared/src/markdownChunks.ts:684` | 7 |
| 3.2 A quote or list item with no open paragraph blocks the heading after it | Substantive | `packages/shared/src/markdownChunks.ts:720` | 3 |
| 3.3 A delimiter row with another column count is taken for a table | Substantive | `packages/shared/src/markdownChunks.ts:709` | 3 |
| 2.1 The new cut and HTML behavior is not claimed | Substantive | `packages/shared/src/markdownChunks.ts:728` | 2 |

`comment-drift.py` lists nothing for TypeScript, so the comments were found by reading the diff; the doc-comment skill,
`english-developer-style`, `change-description-authoring`, and `root-cause-fix` are not installed, so only what the form
itself states was applied for them.
