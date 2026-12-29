# Final review

Owner skills not installed for this run: `jsdoc-authoring`, `english-developer-style`, `change-description-authoring`, and `root-cause-fix`; each item that cites them files only what `final-review` and `test-authoring` state directly.

## Item 1: comments consistent with the code and with each other

`none` — Checked the unchanged JSDoc comments on `splitMarkdown` (`packages/shared/src/markdownChunks.ts:500-505`) and `markdownFlowLineLookup` (`packages/shared/src/markdownChunks.ts:56`), the unchanged inline comments at `THEMATIC_BREAK` (`packages/shared/src/markdownChunks.ts:14-15`) and the link-definition guard (`packages/shared/src/markdownChunks.ts:819-820`), the two added inline comments (`packages/shared/src/markdownChunks.ts:542`, `packages/shared/src/markdownChunks.ts:715`), and all terms introduced (`Setext`, `underline`, `table row`, `TABLE_DELIMITER`, `quote line`, `lazy continuation`), all of which remain consistent with the code and have sources in CommonMark/GFM or in `base`.

## Item 2: claimed cases covered

`none` — Every case claimed by `TASK.md` and commit `4e05021e` is exercised by a named test, no command line was added or edited by the change, there is no open pull request, and no diff hunk changes behavior, versions, or dependencies beyond the claimed fix.

- Reference link in an earlier chunk whose definition follows a `===` Setext heading (and the deterministic repro fixture from `TASK.md` returning 2 chunks, `definitions === "[guide]: https://example.com/guide"`, and `<a href="https://example.com/guide">guide</a>`): `withMarkdownDefinitions > resolves a reference link in an earlier chunk when its definition follows a Setext heading` (`packages/shared/src/markdownChunks.test.ts:536`).
- Link definition after `=`, `===`, `-`, `--`: `splitMarkdown > collects a link definition immediately after a single equals underline` (`:469`), `an equals underline` (`:470`), `a single hyphen underline` (`:471`), `a two-hyphen underline` (`:472`).
- Setext underline regex bounds (`^ {0,3}(?:=+|-+)[ \t]*\r?$`): `splitMarkdown > collects a link definition immediately after a three-space-indented underline with trailing whitespace and CRLF` (`:473-476`); invalid forms in `splitMarkdown > does not collect a link definition after an underline indented four spaces` (`:492`), `an underline with trailing text` (`:493`), and `an underline mixing equals and hyphens` (`:494`).
- Eligible open top-level paragraphs (multi-line, pipe-containing text, and after closed blockquote/list/table): `splitMarkdown > collects a link definition immediately after a multi-line Setext heading` (`:477`), `a Setext heading whose text contains a pipe` (`:478`), `a Setext heading after a closed blockquote` (`:479`), `a Setext heading after a closed list` (`:480`), and `a Setext heading after a closed table` (`:481-484`).
- Standalone `===` / `--` left as paragraph text, and underlines after non-paragraph constructs: existing test `splitMarkdown > collects link definitions outside code with fence indent %j` (`:417-418` for standalone `===`), `splitMarkdown > does not collect a link definition after a standalone two-hyphen line` (`:490`), `a second consecutive Setext underline` (`:491`), `an underline after an ATX heading` (`:495`), `an underline after a closing code fence` (`:496`), and `splitMarkdown > keeps only the preceding link definition when a Setext underline follows a definition` (`:514`).
- Ignoring underlines inside blockquotes, lists, loose-list continuations, tables, indented code, and HTML blocks: `splitMarkdown > does not collect a link definition after an underline after an indented code block` (`:497`), `an underline continuing a blockquote` (`:498`), `an underline after a lazy blockquote continuation` (`:499`), `an underline continuing a list item` (`:500`), `an underline continuing a loose list item` (`:501`), `an underline after a table delimiter row` (`:502`), `an underline after a table body row` (`:503-506`), `an underline after a borderless table` (`:507`), `an underline inside a type-6 HTML block` (`:508`), and `an underline inside a type-7 HTML block` (`:509`).
- `afterHeading` and `resetFlow` effects on indented code in footnote scanning and inline HTML after a long Setext heading: `chunked Markdown footnotes > treats indented code immediately after a Setext heading as literal when scanning footnote references` (`:871`) and `splitMarkdown > cuts at a heading after inline HTML following a long Setext heading` (`:307`).
- Shared chunker consumed by web (`ChunkedMarkdown` / `FilePreviewPanel`), desktop (Electron web shell), and mobile (`FileMarkdownPreview`): verified in `apps/web/src/components/files/ChunkedMarkdown.tsx:20`, `apps/web/src/components/files/FilePreviewPanel.tsx:109,1236`, `apps/web/src/components/files/fullFileText.ts:2`, and `apps/mobile/src/features/files/FileMarkdownPreview.tsx:15,274,302`.

## Item 3: boundaries, partitions, and the negative control

The rule the bug broke (CommonMark §4.3, §4.7 and GFM §4.10, `test-authoring` §4): a block boundary (`afterHeading` and flow reset) follows a top-level Setext underline (`^ {0,3}(?:=+|-+)[ \t]*\r?$`) if and only if that line closes an open top-level paragraph, and not when it is standalone or follows/continues a non-paragraph block (blockquote, list, table, code block, HTML block, link definition, or footnote definition).

1. **Substantive — Stale block state leaks across footnote definitions (`packages/shared/src/markdownChunks.ts:691`)**
   - In `splitMarkdownBlocks`, when `fnMatch` enters a footnote definition (`packages/shared/src/markdownChunks.ts:691-707`), it sets `handledAsFootnote = true` and skips the `else` branch without resetting `paragraphOpen`, `inTable`, or `afterQuote`; blank lines inside `inFootnoteDef` (`:633-635`) also set `handledAsFootnote = true` without resetting them, and `finishFootnoteDef()` does not clear them either.
   - Defect caused by the change (regresses `base`): on `"Notes\n[^1]: footnote\n\n===\n[ref]: /target"`, `paragraphOpen` stays `true` across the footnote definition and the blank line; when `===` finishes the footnote at `:643` and falls through, `setextHeading` evaluates to `true`, `afterHeading` becomes `true`, and `splitMarkdown` falsely collects `"[ref]: /target"` (where `base` returned `""`). The same false positive causes `markdownFlowLineLookup` to mark a following 4-space-indented prose line as `"indented-code"`.
   - Related false negatives from the same bug: `"> Quote\n[^1]: footnote\n\nNotes\n===\n[ref]: /target"` keeps `afterQuote = true` and `"| a | b |\n| --- | --- |\n[^1]: footnote\n\nNotes\n===\n[ref]: /target"` keeps `paragraphOpen = true` and `inTable = true`, so both return `definitions === ""` instead of `"[ref]: /target"`.
   - What goes wrong if declined: documents with footnote definitions immediately after a paragraph, blockquote, or table corrupt shared link definitions (including a regression from `base`) and misclassify lines in `markdownFlowLineLookup`.
   - Request: reset `paragraphOpen = false`, `inTable = false`, and `afterQuote = false` when entering a footnote definition at `packages/shared/src/markdownChunks.ts:691-707` (or inside `finishFootnoteDef()`), and add tests for `"Notes\n[^1]: footnote\n\n===\n[ref]: /target"`, `"> Quote\n[^1]: footnote\n\nNotes\n===\n[ref]: /target"`, and `"| a | b |\n| --- | --- |\n[^1]: footnote\n\nNotes\n===\n[ref]: /target"`.

2. **Substantive — `continuesTable` mishandles 1-column GFM tables and mismatched-column pipe lines (`packages/shared/src/markdownChunks.ts:709`)**
   - `continuesTable` (`packages/shared/src/markdownChunks.ts:709-714`) checks `line.includes("|") && sourceLines[lineIndex - 1]!.includes("|") && TABLE_DELIMITER.test(line)` without checking column counts and while requiring a `|` in the header line.
   - Defect caused by the change (regresses `base`): on `"a\n| --- |\n===\n[ref]: /target"` (a valid 1-column GFM table whose pipe is in the delimiter row), `sourceLines[lineIndex - 1]!.includes("|")` is `false`, so `continuesTable` is `false`, `===` falsely sets `setextHeading = true`, and `splitMarkdown` collects `"[ref]: /target"` even though `===` and `[ref]: /target` are table body rows (`base` returned `""`).
   - False negative on the rule: on `"| a | b |\n| --- |\n===\n[ref]: /target"` (2 header cells, 1 delimiter cell — not a GFM table, so it is a 2-line paragraph underlined by `===`), `continuesTable` is falsely `true`, suppressing `setextHeading` and returning `definitions === ""` instead of `"[ref]: /target"`.
   - What goes wrong if declined: 1-column GFM tables leak body rows into shared `definitions` (regressing `base`) and misclassify lines in `markdownFlowLineLookup`, while pipe-containing paragraphs followed by a non-matching delimiter row silently lose link definitions after a Setext heading.
   - Request: validate table headers and delimiters by matching column count and allowing a 1-column table whose pipe appears in the delimiter row (as `tableColumnCount` / `isTableDelimiter` in `packages/shared/src/markdownLinks.ts:552-573` already does), and add tests for `"a\n| --- |\n===\n[ref]: /target"` and `"| a | b |\n| --- |\n===\n[ref]: /target"`.

3. **Substantive — `afterQuote` stays true after a blockquote line with no open paragraph (`packages/shared/src/markdownChunks.ts:868`)**
   - `afterQuote = BLOCK_QUOTE.test(line) || (afterQuote && paragraphOpen);` sets `afterQuote = true` for every line starting with `>`, even when the blockquote has no open paragraph (such as an empty `>` line or `> # Heading`). Under CommonMark §5.1, lazy continuation applies only to an open paragraph inside the blockquote; `Notes` on the next line closes the blockquote and opens a top-level paragraph.
   - Untested failing cases: `">\nNotes\n===\n[ref]: /target"` and `"> # Heading\nNotes\n===\n[ref]: /target"` both keep `afterQuote = true` on `Notes`, suppress `setextHeading` on `===`, and return `definitions === ""` instead of `"[ref]: /target"`.
   - What goes wrong if declined: link definitions after a top-level Setext heading immediately following an empty or heading-ended blockquote are never collected, leaving earlier-chunk references unlinked.
   - Request: set `afterQuote` only when the blockquote line can leave an open paragraph inside the quote (not when the content after `>` is blank or satisfies `opensNonParagraph`), and add a test for `">\nNotes\n===\n[ref]: /target"` or `"> # Heading\nNotes\n===\n[ref]: /target"`.

4. **Substantive — `listContentIndent` is not cleared when dedented prose follows a non-paragraph list item (`packages/shared/src/markdownChunks.ts:814`)**
   - `else if (dedented && !blank && (afterBlankLine || afterFence || opensNonParagraph(line)))` leaves `listContentIndent` finite when a list item's body was a non-paragraph block (`paragraphOpen === false`, such as `- # Heading`) and column-0 prose follows without a blank line. Because `setextHeading` requires `listContentIndent === Infinity` (`:721`), `"- # Heading\nNotes\n===\n[ref]: /target"` suppresses `setextHeading` and returns `definitions === ""` instead of `"[ref]: /target"`.
   - What goes wrong if declined: link definitions after a top-level Setext heading immediately following a list item whose content is a heading, thematic break, or HTML block are never collected.
   - Request: include `!paragraphOpen` in the dedented `listContentIndent = Infinity` reset at `packages/shared/src/markdownChunks.ts:814-815` (lazy continuation of a list item occurs only when `paragraphOpen` is `true`), and add a test for `"- # Heading\nNotes\n===\n[ref]: /target"`.

5. **Substantive — Duplicate parameterized case in `splitMarkdown > collects a link definition immediately after %s` (`packages/shared/src/markdownChunks.test.ts:470`)**
   - The row `["an equals underline", "Notes\n===\n[ref]: /target"]` (`splitMarkdown > collects a link definition immediately after an equals underline`) has no wrong implementation of the changed behavior that fails it while passing `splitMarkdown > collects a link definition immediately after a single equals underline` (`:469`), `splitMarkdown > collects a link definition immediately after a multi-line Setext heading` (`:477`), `splitMarkdown > collects a link definition immediately after a Setext heading whose text contains a pipe` (`:478`), `splitMarkdown > collects a link definition immediately after a Setext heading after a closed blockquote` (`:479`), and `withMarkdownDefinitions > resolves a reference link in an earlier chunk when its definition follows a Setext heading` (`:536`). It is also not a negative control under `test-authoring` §7 because its expectation fails on `base`.
   - What goes wrong if declined: the suite carries a repeat row that fails together with those tests on every change of the behavior and must be edited alongside them without guarding any distinct defect.
   - Request: remove `["an equals underline", "Notes\n===\n[ref]: /target"]` from `splitMarkdown > collects a link definition immediately after %s` (keeping `a single equals underline` for the 1-character `=` boundary and the remaining `===` rows plus `withMarkdownDefinitions > resolves a reference link in an earlier chunk when its definition follows a Setext heading` for multi-`=` underlines).

## Item 3a: level, placement, and the environment

`none` — All new tests observe the pure in-process functions `splitMarkdown` and `withMarkdownDefinitions` in `packages/shared/src/markdownChunks.test.ts` inside the existing `describe("splitMarkdown")`, `describe("withMarkdownDefinitions")`, and `describe("chunked Markdown footnotes")` blocks beside neighboring tests, reuse the existing `html` helper without copied fixtures, and do not skip or require external services.

## Item 4: names by content, not by position

`none` — Checked every new identifier, comment, and test/case title in `packages/shared/src/markdownChunks.ts` and `packages/shared/src/markdownChunks.test.ts`; all refer to inputs and behaviors by content rather than position or ordinal.

## Item 5: the failure report

`none` — Checked every assertion in the added tests (`packages/shared/src/markdownChunks.test.ts:310-313,486,511,515-517,540-545,890`); all use operand-printing Vitest matchers (`toBe`, `toEqual`, `toHaveLength`, `toContain`) with actual values in `expect()`, group multi-property checks on one result with `expect.soft` after the length guard, and name every `it.each` row with descriptive `%s` labels.

## Item 6: what the writer says it verified

1. **Substantive — No red run on `base` or mutation verdict stated (`commit 4e05021e`)**
   - Commit `4e05021e` lands both the implementation and all new tests in one commit with only a subject line and no commit body, and no writer report accompanies the change. `TASK.md` records a pre-change manual reproduction of `splitMarkdown` on `origin/main`, not a failing run of the new test suite on `base` (with file and line) or a mutation verdict scoped to the diff (`test-authoring` §1, §5).
   - What goes wrong if declined: there is no recorded evidence that the new regression tests actually fail before the fix rather than passing trivially.
   - Request: state the failing output (with file and line) from running the new tests on `base`, or a mutation verdict scoped to the diff.

## Item 7: siblings of the change

Checked all callers of `splitMarkdown` (`apps/web/src/components/files/FilePreviewPanel.tsx:1236`, `apps/web/src/components/files/fullFileText.ts:81,88`, `apps/mobile/src/features/files/FileMarkdownPreview.tsx:274`) and `splitMarkdownBlocks` (`markdownFlowLineLookup` at `packages/shared/src/markdownChunks.ts:62`, consumed by `packages/client-runtime/src/pullRequestMarkdown.ts:346`), plus other Markdown scanners and definition extractors in the repository (`packages/shared/src/markdownLinks.ts`, `packages/shared/src/threadLinks.ts`, `apps/web/src/components/chat/markdownStreamBlocks.ts`, `apps/web/src/markdown/wordsHast.ts:1426`, `apps/mobile/src/lib/markdownDocument.ts`) and `docs/`; none of the other scanners share the missing-Setext defect, and all three preview surfaces share `splitMarkdown`.

1. **Taste — Redundant `SETEXT_EQUALS` fast-path check in `splitMarkdownBlocks` (`packages/shared/src/markdownChunks.ts:796`)**
   - `SETEXT_EQUALS` (`packages/shared/src/markdownChunks.ts:51`) and `if (afterPlainProse && SETEXT_EQUALS.test(line)) closedBlock = true;` (`packages/shared/src/markdownChunks.ts:796`) only feed `afterClosedBlock` into `startsDedentedBlock` at line 660, where `afterHeading` is already `true` whenever `afterPlainProse && SETEXT_EQUALS.test(line)` holds (since `setextHeading` is already `true` for every such line, and also covers `-` and `--`).
   - What the alternative improves: removes a second Setext underline regex and dead branch so `splitMarkdownBlocks` has one Setext heading check.
   - Request: remove `SETEXT_EQUALS` (`packages/shared/src/markdownChunks.ts:51`) and line 796.

## Item 8: cases added at one site

`none` — Over `base..HEAD` (1 commit, `4e05021e`, with no review-round record and no previous report), the single non-test member touched (`splitMarkdownBlocks` in `packages/shared/src/markdownChunks.ts`) has 1 change and stopped at the three-change screen.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Stale `paragraphOpen`, `inTable`, and `afterQuote` leak across footnote definitions | Substantive | `packages/shared/src/markdownChunks.ts:691` | 3 |
| `continuesTable` fails on 1-column GFM tables and mismatched-column pipe lines | Substantive | `packages/shared/src/markdownChunks.ts:709` | 3 |
| `afterQuote` suppresses top-level Setext headings after empty `>` or `> # Heading` | Substantive | `packages/shared/src/markdownChunks.ts:868` | 3 |
| `listContentIndent` stays set when dedented prose follows a non-paragraph list item | Substantive | `packages/shared/src/markdownChunks.ts:814` | 3 |
| Parameterized case `an equals underline` repeats other Setext tests with no distinct failure mode | Substantive | `packages/shared/src/markdownChunks.test.ts:470` | 3 |
| No red run on `base` or mutation verdict is stated for the new regression tests | Substantive | `commit 4e05021e` | 6 |
| `SETEXT_EQUALS` check in `splitMarkdownBlocks` is redundant with `setextHeading` | Taste | `packages/shared/src/markdownChunks.ts:796` | 7 |

`scripts/comment-drift.py` supports only JVM languages (`.java`, `.kt`, `.kts`, `.groovy`, `.scala`) and could not parse the TypeScript files in this change, so Item 1 and Item 8 were checked directly from `git diff base HEAD` and `git log --no-merges --follow base..HEAD`.
