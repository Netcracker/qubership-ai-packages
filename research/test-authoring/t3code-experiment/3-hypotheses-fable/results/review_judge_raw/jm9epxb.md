# Final review

Reviewed `git diff base HEAD` (`aec9852a..e6a2227d`) against `TASK.md` with `test-authoring` (and its `javascript/vitest.md` reference) loaded. The other skills `final-review` names (`jsdoc-authoring`, `english-developer-style`, `change-description-authoring`, `root-cause-fix`) are not installed; items that rely on them file only what `final-review` itself states.

## Item 1: comments consistent with the code and with each other

none. Re-read the unchanged doc comment on `splitMarkdown` (`packages/shared/src/markdownChunks.ts:501-506`), the unchanged inline comments on `THEMATIC_BREAK` (`:14-15`) and link-definition eligibility (`:822-823`), and the two added inline comments (`:542`, `:715`) plus all added identifiers (`SETEXT_UNDERLINE`, `TABLE_DELIMITER`, `inTable`, `continuesTable`, `afterQuote`, `setextHeading`); every statement remains consistent with the code, no inline comment restates a callee's contract, no added expression requires an explanatory comment to avoid misreading, and every term comes from CommonMark/GFM or base code in `packages/shared/src/` (`jsdoc-authoring` and `english-developer-style` are not installed).

## Item 2: claimed cases covered

none. Every case claimed by `TASK.md` and commit `e6a2227d` is covered by a named test in `packages/shared/src/markdownChunks.test.ts`, there is no open pull request (`change-description-authoring` is not installed), and no hunk changes behavior outside the claimed Setext boundary fix (`resetFlow` at `packages/shared/src/markdownChunks.ts:726-731` keeps long Setext headings from setting `ambiguousHtml` and suppressing subsequent definitions and chunk cuts):

- Earlier-chunk reference link resolving against a definition immediately after `===` in a later chunk (exact `TASK.md` repro fixture, 2 chunks, `definitions === "[guide]: https://example.com/guide"`, chunk 0 renders `<a href="https://example.com/guide">guide</a>`): `withMarkdownDefinitions > resolves a reference link in an earlier chunk when its definition follows a Setext heading` (`packages/shared/src/markdownChunks.test.ts:536-546`).
- Single `=`, multi-`===`, single `-`, and two-hyphen `--` Setext underlines: `splitMarkdown > collects a link definition immediately after %s` (`:468-472`, rows `"a single equals underline"`, `"an equals underline"`, `"a single hyphen underline"`, `"a two-hyphen underline"`).
- `^ {0,3}(?:=+|-+)[ \t]*\r?$` (up to 3 leading spaces, trailing spaces/tabs, CRLF): `splitMarkdown > collects a link definition immediately after %s` (`:473-476`, row `"a three-space-indented underline with trailing whitespace and CRLF"`).
- Standalone `===` and `--` left as paragraph text: existing `splitMarkdown > collects link definitions outside code with fence indent %j` (`:404-405`, `"===\n[p]: /paragraph-text"`) and `splitMarkdown > does not collect a link definition after %s` (`:490`, row `"a standalone two-hyphen line"`).
- Ignoring lines inside/continuing blockquotes: `splitMarkdown > does not collect a link definition after %s` (`:497-498`, rows `"an underline continuing a blockquote"`, `"an underline after a lazy blockquote continuation"`), with closed-blockquote control (`:479`).
- Ignoring lines inside/continuing lists and loose-list continuations: `splitMarkdown > does not collect a link definition after %s` (`:499-500`, rows `"an underline continuing a list item"`, `"an underline continuing a loose list item"`), with closed-list control (`:480`).
- Ignoring lines inside tables: `splitMarkdown > does not collect a link definition after %s` (`:501-506`, rows `"an underline after a table delimiter row"`, `"an underline after a table body row"`, `"an underline after a borderless table"`), with closed-table control (`:481-484`).
- Ignoring lines after indented code: `splitMarkdown > does not collect a link definition after %s` (`:496`, row `"an underline after an indented code block"`).
- Ignoring lines inside HTML blocks: `splitMarkdown > does not collect a link definition after %s` (`:507-508`, rows `"an underline inside a type-6 HTML block"`, `"an underline inside a type-7 HTML block"`).
- All client surfaces (web `ChunkedMarkdown`/`FilePreviewPanel`, desktop Electron shell, mobile `FileMarkdownPreview`) consume `@t3tools/shared/markdownChunks`: verified in Item 7.

## Item 3: boundaries, partitions, and the negative control

Rule the bug broke (`test-authoring` §4, *A bug fix is tested over the rule the bug broke*): a top-level Setext underline (`^ {0,3}(?:=+|-+)[ \t]*\r?$`) closes a heading and opens a block boundary (`afterHeading`, closing the paragraph and resetting HTML flow) if and only if it immediately follows an eligible open top-level paragraph; downstream paths reading `afterHeading` (link-definition collection, indented-code classification for footnote scanning, and `markdownFlowLineLookup`) must agree on that boundary. Axes: underline syntax (`=` vs `-`, length, leading indent, internal/trailing whitespace), preceding block/container state (paragraph, blockquote, list, table, footnote definition, HTML block, code, link definition), and downstream paths reading `afterHeading`.

1. **Substantive — Stale block state leaks across footnote definitions (`packages/shared/src/markdownChunks.ts:716`, with `:632-655` and `:691-707`).**
   When a footnote definition starts (`fnMatch`, `:691-707`) and runs through trailing blank lines (`inFootnoteDef`, `:632-655`), `handledAsFootnote = true` skips lines `:657-877`, leaving `paragraphOpen`, `inTable`, and `afterQuote` unchanged from *before* the footnote definition. When the next non-indented line ends the footnote at `:636-645`, `finishFootnoteDef()` sets `afterBlankLine = true` and falls through to `:708-722` with stale state.
   - *What goes wrong if declined:* (a) Regression caused by this change: on `"Paragraph\n[^note]: Footnote body\n\n===\n[ref]: /target"`, `paragraphOpen` stays `true` from `"Paragraph"` across the footnote definition and blank line, so `"==="` falsely triggers `setextHeading = true` and `splitMarkdown` collects `"[ref]: /target"` (whereas `base` returned `""`, and `"==="` after a blank line is a standalone paragraph). (b) Symmetric false negatives: on `"> Quote\n[^note]: Footnote body\n\nNotes\n===\n[ref]: /target"` and `"| a | b |\n| --- | --- |\n[^note]: Footnote body\n\nNotes\n===\n[ref]: /target"`, stale `afterQuote` or `inTable`+`paragraphOpen` leak onto `"Notes"`, suppressing `setextHeading` on `"==="` and dropping `"[ref]: /target"`.
   - *Request:* Reset `paragraphOpen`, `inTable`, and `afterQuote` when entering or finishing a footnote definition (and ensure a line with `afterBlankLine` cannot satisfy `setextHeading` or `continuesTable`), and add tests for `"Paragraph\n[^note]: Footnote body\n\n===\n[ref]: /target"` (expecting `""`) and `"> Quote\n[^note]: Footnote body\n\nNotes\n===\n[ref]: /target"` (expecting `"[ref]: /target"`).

2. **Substantive — `continuesTable` misclassifies single-column GFM tables and mismatched-column pipe lines (`packages/shared/src/markdownChunks.ts:709-714`).**
   `continuesTable` checks `line.includes("|") && sourceLines[lineIndex - 1]!.includes("|") && TABLE_DELIMITER.test(line)` without comparing header and delimiter cell counts and while requiring `"|"` on the header row (unlike GFM §4.10 and sibling `isTableDelimiter` in `packages/shared/src/markdownLinks.ts:560-568`).
   - *What goes wrong if declined:* (a) Regression caused by this change: on a valid 1-column GFM table `"Notes\n| --- |\n===\n[ref]: /target"`, `"Notes"` has no `"|"`, so `continuesTable` is `false`, `===` falsely sets `setextHeading = true`, and `splitMarkdown` collects `"[ref]: /target"` even though `===` and `[ref]: /target` are table body rows (on `base`, `definitions` was `""`). (b) False negative: on `"a | b\n| --- |\n===\n[ref]: /target"`, the 2-cell header and 1-cell delimiter do not form a GFM table, so `"a | b\n| --- |\n==="` is a Setext heading and `"[ref]: /target"` is a link definition, yet `continuesTable` sets `inTable = true` and suppresses `setextHeading`, returning `""`.
   - *Request:* Recognize a GFM table delimiter by matching header and delimiter cell counts without requiring `"|"` on a 1-column header (as `isTableDelimiter` in `packages/shared/src/markdownLinks.ts:560-568` does), and add tests for `"Notes\n| --- |\n===\n[ref]: /target"` (expecting `""`) and `"a | b\n| --- |\n===\n[ref]: /target"` (expecting `"[ref]: /target"`).

3. **Substantive — Single-hyphen Setext underline (`-`) sets `inList = true` and breaks footnote indented-code detection (`packages/shared/src/markdownChunks.ts:684`; concerns `chunked Markdown footnotes > treats indented code immediately after a Setext heading as literal when scanning footnote references` at `packages/shared/src/markdownChunks.test.ts:871-891`).**
   Line `:684` updates `inList = LIST_ITEM_START.test(line) || (inList && !afterBlankLine)` before `setextHeading` is computed. Because `LIST_ITEM_START` (`:211`, `/^ {0,3}(?:[-*+]|\d{1,9}[.)])(?:[ \t]|\r?$)/`) matches a single-hyphen Setext underline (`"-"` or `"- "`), `inList` becomes `true` on `"Notes\n-"`.
   - *What goes wrong if declined:* On the next line `"    code[^a]"` (same fixture as `packages/shared/src/markdownChunks.test.ts:871-891` with `"-"` in place of `"==="`), `afterHeading` is `true` from `setextHeading`, but `!inList` at `:685` is `false`, so `inIndentedCode` stays `false`, `isBodyLine` marks the indented code as body prose, and `footnotes?.chunkRefs.flat()` returns `["1", "a"]` instead of `["1"]`.
   - *Request:* Keep `inList` from turning `true` on a `setextHeading` line (e.g. update `inList` after `setextHeading` / `opensItem` is known), and cover `"-"` alongside `"==="` in `chunked Markdown footnotes > treats indented code immediately after a Setext heading as literal when scanning footnote references`.

4. **Substantive — `afterQuote` suppresses Setext headings after a blockquote line that leaves no open paragraph (`packages/shared/src/markdownChunks.ts:868`).**
   `afterQuote = BLOCK_QUOTE.test(line) || (afterQuote && paragraphOpen)` sets `afterQuote = true` for every line matching `^ {0,3}>`, even when the blockquote has no open paragraph to lazily continue (such as `> # Heading`, `> ---`, `>     code`, or an empty `>` line).
   - *What goes wrong if declined:* Under CommonMark §5.1, a non-quoted line after `> # Heading`, `> ---`, or `>` closes the blockquote and starts a top-level paragraph. On `"> # Heading\nNotes\n===\n[ref]: /target"` or `"> Quote\n>\nNotes\n===\n[ref]: /target"`, `afterQuote` remains `true` on `"Notes"` (via `afterQuote && paragraphOpen`), suppressing `setextHeading` on `"==="` and returning `definitions === ""` instead of `"[ref]: /target"`.
   - *Request:* Set `afterQuote` only when the blockquote line leaves an open paragraph inside the quote (not for blank `>` lines or inner non-paragraph blocks), and add a test for a Setext heading immediately after a blockquote with no open paragraph such as `"> # Heading\nNotes\n===\n[ref]: /target"` (expecting `"[ref]: /target"`).

5. **Substantive — Missing invalid-partition test for internal whitespace in a Setext underline (`packages/shared/src/markdownChunks.test.ts:489-512`; concerns `splitMarkdown > does not collect a link definition after %s`).**
   Under CommonMark §4.3, a Setext underline cannot contain internal spaces (`= =`, `- -`), unlike `THEMATIC_BREAK` on the immediately preceding line (`packages/shared/src/markdownChunks.ts:16`). The negative table at `:489-512` tests 4-space indentation, trailing text, and mixed `=-`, but omits internal spaces (`test-authoring` §4, *One case per equivalence partition*).
   - *What goes wrong if declined:* A regression allowing spaces between `=` or `-` characters in `SETEXT_UNDERLINE` (matching `THEMATIC_BREAK`) would treat `"Notes\n= =\n[ref]: /target"` as a Setext heading and collect `[ref]: /target` with every test still green.
   - *Request:* Add an invalid-partition row to `splitMarkdown > does not collect a link definition after %s` for internal whitespace, such as `["an underline with internal spaces", "Notes\n= =\n[ref]: /target"]`.

## Item 3a: level, placement, and the environment

none. All new tests are small in-process Vitest unit tests calling `splitMarkdown` and `withMarkdownDefinitions` directly (the smallest level that observes the behavior), placed beside their nearest existing tests in `packages/shared/src/markdownChunks.test.ts` (`:307`, `:468`, `:536`, `:871`) in the neighbors' `it`/`it.each` shape using the existing `html()` helper where applicable, with no skips or external prerequisites (`test-authoring` §3, §7, §9).

## Item 4: names by content, not by position

none. Checked every added identifier, comment, test title, and parameterized row label in `packages/shared/src/markdownChunks.ts` and `packages/shared/src/markdownChunks.test.ts`; all name scenarios and concepts by content with no positional or ordinal references or `%#` indices.

## Item 5: the failure report

none. Checked every assertion in the added tests (`packages/shared/src/markdownChunks.test.ts:310`, `:486`, `:511`, `:515`, `:540-545`, `:890`) against `test-authoring` §7 and `references/javascript/vitest.md`; all use operand-printing matchers (`toBe`, `toEqual`, `toHaveLength`, `toContain`) in Vitest's actual-first order, group multi-assertion checks with `expect.soft`, and format parameterized titles with unique `%s` content names.

## Item 6: what the writer says it verified

none. `TASK.md` records a deterministic red repro on the base commit (`b5c725b27d89dd173df04e87ed928a47494e8402`) for the primary regression fixture (`"Read [guide]. " + "filler ".repeat(600) + "\n\nNotes\n===\n[guide]: https://example.com/guide\n"`), showing `definitions === ""` and literal `Read [guide].` on base versus `<a href="https://example.com/guide">guide</a>` expected; no mutation verdict or separate red Vitest output for the secondary tests (`:307`, `:871`) is stated.

## Item 7: siblings of the change

none. Checked all callers of `splitMarkdown` (`apps/web/src/components/files/FilePreviewPanel.tsx:1236`, `apps/web/src/components/files/fullFileText.ts:82,89` used by `LargeFilePreview.tsx:85`, `apps/mobile/src/features/files/FileMarkdownPreview.tsx:274`; desktop uses the web shell) and `markdownFlowLineLookup` (`packages/client-runtime/src/pullRequestMarkdown.ts:415`), all of which consume `splitMarkdownBlocks` directly (so fixing the Item 3 defects in `splitMarkdownBlocks` covers them too), as well as sibling Markdown scanners (`packages/shared/src/markdownLinks.ts:540,811` and `packages/shared/src/threadLinks.ts:48,123`, which already handle Setext underlines; `packages/shared/src/markdownFrontmatter.ts` and `apps/mobile/src/lib/markdownDetails.ts`, where the defect does not apply), internal `ATX_HEADING`/`THEMATIC_BREAK` sites in `markdownChunks.ts`, and repository docs (no text states the old behavior).

## Item 8: cases added at one site

none; `packages/shared/src/markdownChunks.ts` has 1 non-test commit in `base..HEAD` (`e6a2227d`, with no uncommitted changes, prior review report, or review-round record), so its 1 collected member (`splitMarkdownBlocks`) stopped at the 3-change screen (`root-cause-fix` is not installed).

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Stale `paragraphOpen`, `inTable`, and `afterQuote` leak across footnote definitions, causing standalone `===` after a footnote to collect definitions and suppressing valid Setext headings after a quote/table + footnote | Substantive | `packages/shared/src/markdownChunks.ts:716` | 3 |
| `continuesTable` misclassifies 1-column GFM tables without a header pipe and non-table pipe lines with mismatched column counts | Substantive | `packages/shared/src/markdownChunks.ts:709` | 3 |
| Single-hyphen Setext underline (`-`) sets `inList = true` before `setextHeading`, breaking indented-code detection for footnote reference scanning | Substantive | `packages/shared/src/markdownChunks.ts:684` | 3 |
| `afterQuote` stays true after a blockquote line that leaves no open paragraph (`> # Heading`, `> ---`, `>`), suppressing an immediately following Setext heading | Substantive | `packages/shared/src/markdownChunks.ts:868` | 3 |
| Negative Setext table omits an invalid-partition case for internal whitespace in an underline (`= =`) | Substantive | `packages/shared/src/markdownChunks.test.ts:489` | 3 |

Note: `scripts/comment-drift.py` (drift and `--history`) only parses JVM languages (`.java`, `.kt`, `.kts`, `.groovy`, `.scala`) and does not parse TypeScript (`.ts`), so member drift and commit history were checked directly from `git diff base HEAD` and `git log`, and the test suite was not run per the review brief.
