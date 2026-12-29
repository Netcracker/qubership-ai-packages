# Final review

Reviewed `git diff base HEAD` (`57a0fc7f`) against `TASK.md` in `packages/shared/src/markdownChunks.ts` and `packages/shared/src/markdownChunks.test.ts`. There is no open pull request and no previous report. The `test-authoring` skill (with `references/javascript/vitest.md`) is installed and applied; the doc-comment skill, `english-developer-style`, `change-description-authoring`, and `root-cause-fix` are not installed, so items citing them file only what this form's own text states.

### Item 1: comments consistent with the code and with each other

none — Manually checked the two added inline comments (`packages/shared/src/markdownChunks.ts:542`, `packages/shared/src/markdownChunks.ts:715`), every unchanged doc and inline comment on and inside the modified `splitMarkdownBlocks` function and its callers (`markdownFlowLineLookup`, `splitMarkdown`, lines 14–15, 57, 497–502, 822–823), and all terms introduced (`SETEXT_UNDERLINE`, `setextHeading`, `TABLE_DELIMITER`, `continuesTable`, `inTable`, `afterQuote`, `underline`, `lazy continuation`, all already established in `base` or CommonMark/GFM); no comment contradicts the code or another comment, narrates the change, restates a callee, or coins a term (the doc-comment skill and `english-developer-style` are not installed).

### Item 2: claimed cases covered

Every case claimed by `TASK.md` and commit `57a0fc7f` is covered by a named test, and no hunk changes behavior outside Setext-heading boundary handling (there is no open pull request):

- Link definition immediately after `=` underline — `splitMarkdown > collects a link definition immediately after %s` (`"a single equals underline"`, `packages/shared/src/markdownChunks.test.ts:469`)
- Link definition immediately after `===` underline — `splitMarkdown > collects a link definition immediately after %s` (`"an equals underline"`, `packages/shared/src/markdownChunks.test.ts:470`)
- Link definition immediately after `-` underline — `splitMarkdown > collects a link definition immediately after %s` (`"a single hyphen underline"`, `packages/shared/src/markdownChunks.test.ts:471`)
- Link definition immediately after `--` underline — `splitMarkdown > collects a link definition immediately after %s` (`"a two-hyphen underline"`, `packages/shared/src/markdownChunks.test.ts:472`)
- Underline regex `^ {0,3}(?:=+|-+)[ \t]*\r?$` (3-space indent, trailing space/tab, CRLF; rejects 4 spaces, trailing text, mixed `=-`) — `splitMarkdown > collects a link definition immediately after %s` (`"a three-space-indented underline with trailing whitespace and CRLF"`, `:473–476`) and `splitMarkdown > does not collect a link definition after %s` (`"an underline indented four spaces"`, `"an underline with trailing text"`, `"an underline mixing equals and hyphens"`, `:492–494`)
- Cross-chunk reference link repro fixture (`Read [guide]. ... Notes\n===\n[guide]: https://example.com/guide\n`, 2 chunks, `definitions`, rendered anchor) — `withMarkdownDefinitions > resolves a reference link in an earlier chunk when its definition follows a Setext heading` (`packages/shared/src/markdownChunks.test.ts:536–546`)
- Standalone `===` and `--` left as paragraph text — existing `splitMarkdown > collects link definitions outside code with fence indent %j` (`===\n[p]: /paragraph-text`, `:417`) and `splitMarkdown > does not collect a link definition after %s` (`"a standalone two-hyphen line"`, `:490`)
- Underlines after non-paragraph blocks (consecutive underline, ATX heading, closing code fence, indented code, link definition) — `splitMarkdown > does not collect a link definition after %s` (`:491`, `:495–497`) and `splitMarkdown > keeps only the preceding link definition when a Setext underline follows a definition` (`:514–518`)
- Underlines inside/continuing blockquotes vs after a closed blockquote — `splitMarkdown > does not collect a link definition after %s` (`:498–499`) and `splitMarkdown > collects a link definition immediately after %s` (`:479`)
- Underlines continuing lists and loose-list continuations vs after a closed list — `splitMarkdown > does not collect a link definition after %s` (`:500–501`) and `splitMarkdown > collects a link definition immediately after %s` (`:480`)
- Underlines inside tables (delimiter row, body row, borderless table) vs pipe-containing heading and closed table — `splitMarkdown > does not collect a link definition after %s` (`:502–507`) and `splitMarkdown > collects a link definition immediately after %s` (`:478`, `:481–484`)
- Underlines inside type-6 and type-7 HTML blocks — `splitMarkdown > does not collect a link definition after %s` (`:508–509`)
- Inline HTML flow reset after a long Setext heading (`resetFlow(lineIndex + 1)`) — `splitMarkdown > cuts at a heading after inline HTML following a long Setext heading` (`:307–314`)
- Indented code after a Setext heading during footnote scanning — `chunked Markdown footnotes > treats indented code immediately after a Setext heading as literal when scanning footnote references` (`:871–891`)

### Item 3: boundaries, partitions, and the negative control

The rule the bug broke (`test-authoring` §4): in CommonMark/GFM, a Setext heading underline (`^ {0,3}(?:=+|-+)[ \t]*\r?$`) closes an eligible open top-level paragraph (and never a standalone line, lazy container continuation, table row, code block, or HTML block), ending the paragraph so a link reference definition, indented code block, or standalone HTML block immediately following it starts a new block. Four defects remain along the axes of this rule (bucket: from the diff / judgment against CommonMark and GFM):

1. **Substantive — `packages/shared/src/markdownChunks.ts:683`** (concerns `chunked Markdown footnotes > treats indented code immediately after a Setext heading as literal when scanning footnote references`, `packages/shared/src/markdownChunks.test.ts:871–891`):
   `inList = LIST_ITEM_START.test(line) || (inList && !afterBlankLine);` runs before `setextHeading` is computed at line 716, and `LIST_ITEM_START` (`/^ {0,3}(?:[-*+]|\d{1,9}[.)])(?:[ \t]|\r?$)/`, line 198) matches a single-hyphen Setext underline (`-` or `- `). On `Notes\n-\n    code[^a]` (with multi-chunk filler and `[^1]:` / `[^a]:`), the `-` underline sets both `inList = true` and `afterHeading = true`; on the next line, `else if (!inList && (first || afterBlankLine || afterHeading))` (line 684) is skipped because `inList` is `true`, so `inIndentedCode` remains `false` and `[^a]` inside indented code is falsely collected as a footnote reference (`["1", "a"]` instead of `["1"]`). The new footnote test covers only `===`, leaving the `-` partition untested (`test-authoring` §4).
   - **What goes wrong if declined:** Footnote-like text inside an indented code block immediately after a `-` Setext heading is counted as a footnote reference, rendering a spurious footnote and shifting footnote numbering and backref targets.
   - **Request:** Update `inList` after `setextHeading` is determined (do not set `inList = true` when a `-` line is a `setextHeading` or fails to open a list item) and cover `Notes\n-\n    code[^a]` alongside `===` in `chunked Markdown footnotes > treats indented code immediately after a Setext heading as literal when scanning footnote references`.

2. **Substantive — `packages/shared/src/markdownChunks.ts:689`** (also lines 632–654, 856–868):
   When a footnote definition starts directly after a paragraph, blockquote, or table (`if (fnMatch)` at line 690), `handledAsFootnote = true` skips the `else` branch that updates `paragraphOpen`, `inTable`, and `afterQuote`; subsequent lines of the footnote definition and its trailing blank lines (`pendingFootnoteBlanks`, line 634) also skip that branch. When `finishFootnoteDef()` closes the footnote definition on the first non-indented line after a blank line (line 644), the loop enters the `else` branch with stale `paragraphOpen`, `inTable`, and `afterQuote` from before the footnote definition.
   - **Regression caused by this change (`test-authoring` §4):** On `"Intro\n[^1]: Footnote\n\n===\n[ref]: /target"` (and `"Intro\n[^1]: Footnote\n\n--\n[ref]: /target"`), `base` returns `definitions === ""` (correct: after the blank line, `===` / `--` is a standalone paragraph), whereas `HEAD` carries stale `paragraphOpen === true` from `"Intro"`, sets `setextHeading = true` and `afterHeading = true`, and wrongly collects `"[ref]: /target"`.
   - **False negatives from the same leak:** On `"> Quote\n[^1]: Footnote\n\nNotes\n===\n[ref]: /target"` and `"| a | b |\n| --- | --- |\n[^1]: Footnote\n\nNotes\n===\n[ref]: /target"`, stale `afterQuote` or `paragraphOpen && inTable` leaks past the footnote definition and blocks `setextHeading`, dropping `"[ref]: /target"`.
   - **What goes wrong if declined:** A standalone `===` or `--` after a footnote definition that followed a paragraph leaks later paragraph text into shared `definitions` (a regression from `base`), and a Setext heading after a footnote definition that followed a blockquote or table fails to resolve its link definitions.
   - **Request:** Reset `paragraphOpen = false`, `inTable = false`, `afterQuote = false`, and `listContentIndent = Infinity` when entering a footnote definition (line 690) or finishing one (`finishFootnoteDef()`), and add tests for `"Intro\n[^1]: Footnote\n\n===\n[ref]: /target"` (expecting `""`) and `"> Quote\n[^1]: Footnote\n\nNotes\n===\n[ref]: /target"` (expecting `"[ref]: /target"`).

3. **Substantive — `packages/shared/src/markdownChunks.ts:868`**:
   `afterQuote = BLOCK_QUOTE.test(line) || (afterQuote && paragraphOpen);` sets `afterQuote = true` for every line starting with `>`, even when the content inside the blockquote cannot leave a paragraph open (such as `> # Heading`, `> ---`, or a blank quote line `>`). Under CommonMark §5.1, lazy continuation applies only to an open paragraph inside a blockquote; therefore, in `"> # Heading\nNotes\n===\n[ref]: /target"` (or `">\nNotes\n===\n[ref]: /target"`), `Notes` closes the blockquote and starts a top-level paragraph, `===` makes it a top-level Setext heading, and `[ref]: /target` is a valid top-level link definition. On `HEAD`, `afterQuote` stays `true` through `Notes`, `!afterQuote` rejects `===`, and `definitions` is `""`.
   - **What goes wrong if declined:** Link definitions immediately after a top-level Setext heading that follows a blockquote ending in a heading, thematic break, or blank quote line (without an intervening blank line) are silently dropped, leaving earlier-chunk links unresolved.
   - **Request:** Set `afterQuote` only when the blockquote line's content after stripping leading `>` markers can leave a paragraph open (non-blank and not `opensNonParagraph`), and add a test for `"> # Heading\nNotes\n===\n[ref]: /target"` expecting `"[ref]: /target"`.

4. **Substantive — `packages/shared/src/markdownChunks.ts:709`** (lines 709–714):
   `continuesTable` checks `line.includes("|") && sourceLines[lineIndex - 1]!.includes("|") && TABLE_DELIMITER.test(line)`, which diverges from GFM (`remark-gfm`, imported on line 1; compare `isTableDelimiter` / `tableColumnCount` in `packages/shared/src/markdownLinks.ts:552–566` and `apps/web/src/markdown-clipboard.test.ts:261`) in both directions:
   - **Regression caused by this change (`test-authoring` §4):** On a pipe-less single-column GFM table `"a\n:---\n===\n[ref]: /target"`, `remark-gfm` parses `a\n:---` as a 1-column table and `===` / `[ref]: /target` as body rows; `base` returns `definitions === ""` (correct), whereas `HEAD` sees `!line.includes("|")`, sets `setextHeading = true` on `===`, and wrongly collects `"[ref]: /target"`.
   - **False negative:** On `"| a | b |\n| --- |\n===\n[ref]: /target"`, the 2-column header and 1-column delimiter do not form a GFM table, so `| a | b |\n| --- |\n===` is a multi-line Setext heading followed by a valid link definition; `HEAD` treats it as a table (`inTable = true`) and returns `definitions === ""`.
   - **What goes wrong if declined:** A pipe-less single-column GFM table containing `===` leaks table body text into shared `definitions` (a regression from `base`), while a multi-line Setext heading containing mismatched pipe lines fails to collect its link definitions.
   - **Request:** Match GFM table delimiter rules in `continuesTable` (accept `/[|:]/.test(line)` with `TABLE_DELIMITER` and compare unescaped column counts between the header and delimiter rows, matching `packages/shared/src/markdownLinks.ts:552–566`) and add tests for `"a\n:---\n===\n[ref]: /target"` (expecting `""`) and `"| a | b |\n| --- |\n===\n[ref]: /target"` (expecting `"[ref]: /target"`).

### Item 3a: level, placement, and the environment

none — All new tests are small in-process unit tests in `packages/shared/src/markdownChunks.test.ts` placed beside the existing tests of the same `describe` blocks, matching their `it.each` / `it` shape, reusing the file's `html` and `joinMarkdownChunks` helpers, and using no mocks or optional external prerequisites (`test-authoring` §3, §7, §9).

### Item 4: names by content, not by position

none — Every added test title, `it.each` case description (`%s`), variable, and inline comment in `packages/shared/src/markdownChunks.ts` and `packages/shared/src/markdownChunks.test.ts` names inputs and scenarios by content rather than by ordinal or position.

### Item 5: the failure report

none — Every assertion in the added tests (`packages/shared/src/markdownChunks.test.ts:310`, `:486`, `:511`, `:515`, `:540–545`, `:890`) uses `toBe`, `toEqual`, `toHaveLength`, or `toContain` in Vitest's `expect(actual)` order with no wrapped boolean comparisons, no index-based case ids, and `expect.soft` for the grouped assertions after the hard `toHaveLength(2)` guard (`test-authoring` §7, `references/javascript/vitest.md`).

### Item 6: what the writer says it verified

- **Substantive — `packages/shared/src/markdownChunks.test.ts:307`** (concerns `splitMarkdown > cuts at a heading after inline HTML following a long Setext heading`, `splitMarkdown > collects a link definition immediately after %s`, `withMarkdownDefinitions > resolves a reference link in an earlier chunk when its definition follows a Setext heading`, and `chunked Markdown footnotes > treats indented code immediately after a Setext heading as literal when scanning footnote references`):
  Commit `57a0fc7f` is a single commit with a subject line only and no body, and neither it nor `TASK.md` records a red run of the test suite on `base` (failing runner output with file and line) or a mutation verdict scoped to the diff (`test-authoring` §1, §5, §10; bucket: a run of the suite). `TASK.md` states only a manual repro observed on `origin/main` for the cross-chunk link fixture, with no base-failure evidence for the HTML-flow, parameterized Setext, or footnote indented-code regression tests.
  - **What goes wrong if declined:** There is no recorded evidence that the newly added regression tests actually fail on `base` for the defects they claim to guard rather than passing vacuously.
  - **Request:** Record the failing test run on `base` (failing output with file and line) or a diff-scoped mutation verdict for the added regression tests.

### Item 7: siblings of the change

Checked all call sites of `splitMarkdownBlocks` (`splitMarkdown` at `packages/shared/src/markdownChunks.ts:505` -> `FilePreviewPanel.tsx:1236`, `fullFileText.ts:81,87`, `FileMarkdownPreview.tsx:274`; and `markdownFlowLineLookup` at `packages/shared/src/markdownChunks.ts:62` -> `pullRequestMarkdown.ts:415`), all other `ATX_HEADING`/`THEMATIC_BREAK` sites inside `markdownChunks.ts` (`opensNonParagraph`, `endsDefinitionRun`, `interruptsFootnoteDefinition`, `HTML_STANDALONE_TAG` flow scan), and sibling Markdown parsers (`markdownStreamBlocks.ts`, `markdownLinks.ts`, `threadLinks.ts`, `apps/mobile/src/lib/markdownDocument.ts`, `apps/web/src/markdown/wordsHast.ts`). None has the same missing-Setext defect; one redundant sibling check remains in `markdownChunks.ts`:

- **Taste — `packages/shared/src/markdownChunks.ts:796`** (and `packages/shared/src/markdownChunks.ts:51`):
  `SETEXT_EQUALS` (`/^ {0,3}=+[ \t]*\r?$/`, line 51) and `if (afterPlainProse && SETEXT_EQUALS.test(line)) closedBlock = true;` (line 796) were an earlier narrow Setext-equals special case for `markdownFlowLineLookup` (`knownLines`). Now that `setextHeading` sets `afterHeading = true` at line 902—which already feeds `startsDedentedBlock` at line 660 (`first || afterBlankLine || afterHeading || afterClosedBlock`)—whenever `afterPlainProse && SETEXT_EQUALS.test(line)` is true, `setextHeading` is already true, making `SETEXT_EQUALS` and line 796 redundant.
  - **What the alternative improves:** Removing `SETEXT_EQUALS` and line 796 keeps Setext underline recognition in one place (`SETEXT_UNDERLINE` / `setextHeading`) instead of maintaining two regexes in the same function; declining leaves no defect.
  - **Request:** Remove `SETEXT_EQUALS` (line 51) and the redundant `if (afterPlainProse && SETEXT_EQUALS.test(line)) closedBlock = true;` branch (line 796).

### Item 8: cases added at one site

none — `git --literal-pathspecs log --no-merges --follow --format='%h %s' base..HEAD -- packages/shared/src/markdownChunks.ts` contains 1 commit (`57a0fc7f`) and there is no previous report or review-rounds record, so 0 non-test members meet the 3-change screen (`root-cause-fix` is not installed).

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Single-hyphen Setext underline (`-`) wrongly sets `inList = true` before `setextHeading`, breaking indented-code footnote scanning | Substantive | `packages/shared/src/markdownChunks.ts:683` | 3 |
| Footnote definition handling skips resetting `paragraphOpen`, `inTable`, and `afterQuote`, leaking stale block state across the footnote and its closing blank line | Substantive | `packages/shared/src/markdownChunks.ts:689` | 3 |
| `afterQuote` is set for every `>` line including non-paragraph blocks (`> # Heading`, `>`), blocking top-level Setext headings immediately after them | Substantive | `packages/shared/src/markdownChunks.ts:868` | 3 |
| `continuesTable` requires pipes on both lines and ignores column counts, regressing on pipe-less single-column colon tables and misclassifying mismatched-column pipe lines | Substantive | `packages/shared/src/markdownChunks.ts:709` | 3 |
| No red test-suite run on `base` or mutation verdict is stated for the added regression tests | Substantive | `packages/shared/src/markdownChunks.test.ts:307` | 6 |
| Redundant `SETEXT_EQUALS` special case for `markdownFlowLineLookup` remains beside `setextHeading` | Taste | `packages/shared/src/markdownChunks.ts:796` | 7 |

`scripts/comment-drift.py` only parses JVM languages (`.java`, `.kt`, `.kts`, `.groovy`, `.scala`) and could not parse TypeScript, so member drift and history were checked manually via `git diff` and `git log`; the doc-comment skill, `english-developer-style`, `change-description-authoring`, and `root-cause-fix` were not installed.
