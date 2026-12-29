# Final review

## Item 1: comments consistent with the code and with each other

none. Re-read the unchanged doc comments on `splitMarkdown` (`packages/shared/src/markdownChunks.ts:498-503`) and `markdownFlowLineLookup` (`packages/shared/src/markdownChunks.ts:56`), the unchanged comment on `THEMATIC_BREAK` (`packages/shared/src/markdownChunks.ts:14-15`), the two added inline comments (`packages/shared/src/markdownChunks.ts:542`, `:715`), and the terms introduced by the diff; all remain consistent with the code and existing vocabulary (the doc-comment skill `jsdoc-authoring` and `english-developer-style` are not installed, so only the checks stated in this item were applied).

## Item 2: claimed cases covered

Claimed cases from `TASK.md` and commit `245b8a8d`, each with its covering test in `packages/shared/src/markdownChunks.test.ts`:

- Multi-chunk repro where a reference link in chunk 0 resolves a definition immediately following `===` in chunk 1: `withMarkdownDefinitions > resolves a reference link in an earlier chunk when its definition follows a Setext heading` (`:536-546`).
- Single equals underline (`=`): `splitMarkdown > collects a link definition immediately after a single equals underline` (`:469`).
- Equals underline (`===`): `splitMarkdown > collects a link definition immediately after an equals underline` (`:470`) and `:536-546`.
- Single hyphen underline (`-`): `splitMarkdown > collects a link definition immediately after a single hyphen underline` (`:471`).
- Two-hyphen underline (`--`): `splitMarkdown > collects a link definition immediately after a two-hyphen underline` (`:472`).
- Underline syntax `^ {0,3}(?:=+|-+)[ \t]*\r?$` (indentation 0–3, trailing whitespace, CRLF, and invalid forms): `splitMarkdown > collects a link definition immediately after a three-space-indented underline with trailing whitespace and CRLF` (`:474`), `does not collect a link definition after an underline indented four spaces` (`:492`), `an underline with trailing text` (`:493`), `an underline mixing equals and hyphens` (`:494`).
- Standalone `===` and `--` left as paragraph text: existing `splitMarkdown > collects link definitions outside code with fence indent %j` (`:410-411`) and `splitMarkdown > does not collect a link definition after a standalone two-hyphen line` (`:490`).
- Blockquotes ignored (and closed blockquote allowed): `does not collect a link definition after an underline continuing a blockquote` (`:498`), `an underline after a lazy blockquote continuation` (`:499`), and `collects a link definition immediately after a Setext heading after a closed blockquote` (`:479`).
- Lists and loose-list continuations ignored (and closed list allowed): `does not collect a link definition after an underline continuing a list item` (`:500`), `an underline continuing a loose list item` (`:501`), and `collects a link definition immediately after a Setext heading after a closed list` (`:480`).
- Tables ignored (and closed table allowed): `does not collect a link definition after an underline after a table delimiter row` (`:502`), `an underline after a table body row` (`:504`), `an underline after a borderless table` (`:507`), and `collects a link definition immediately after a Setext heading after a closed table` (`:482`).
- Indented code ignored: `does not collect a link definition after an underline after an indented code block` (`:497`).
- HTML blocks ignored: `does not collect a link definition after an underline inside a type-6 HTML block` (`:508`) and `an underline inside a type-7 HTML block` (`:509`).

Reading the claims the other way, every production hunk in `packages/shared/src/markdownChunks.ts` serves Setext-heading boundary tracking (`SETEXT_UNDERLINE`, `TABLE_DELIMITER`, `inTable`, `afterQuote`, `setextHeading`, `resetFlow`, `paragraphOpen`, `afterHeading`), and no command lines were added to the repository. No open pull request was handed over (`change-description-authoring` is not installed).

## Item 3: boundaries, partitions, and the negative control

**Rule the bug broke** (`test-authoring` §4): a top-level Setext heading underline (`^ {0,3}(?:=+|-+)[ \t]*\r?$`) closes an eligible open top-level paragraph (ending that paragraph so an immediately following link reference definition, Type-7 HTML block, or indented code block starts at a block boundary), and does not do so when no top-level paragraph is open or when the line is inside or continuing a blockquote, list, GFM table, indented code block, fenced/spanning/HTML block, or link/footnote definition.

1. **Substantive — `packages/shared/src/markdownChunks.ts:691-707` (and `finishFootnoteDef` at `:555-572`)**: Starting or finishing a footnote definition leaves `paragraphOpen`, `inTable`, and `afterQuote` unchanged. When a footnote definition follows a paragraph without a blank line and is followed by a blank line and a standalone underline (`"Intro\n[^1]: Footnote\n\n===\n[ref]: /target"` or with `"--"`), `paragraphOpen` remains `true` through `fnMatch` and `pendingFootnoteBlanks`, so `setextHeading` fires on the standalone `===` and wrongly collects `"[ref]: /target"` (a regression compared to `base`, which returned `""`, and also misclassifies a following 4-space indented line in `markdownFlowLineLookup`). Conversely, `"| a | b |\n| --- | --- |\n[^1]: Footnote\n\nNotes\n===\n[ref]: /target"` and `"> Quote\n[^1]: Footnote\n\nNotes\n===\n[ref]: /target"` leak `inTable` and `afterQuote` across the footnote definition and blank line, suppressing a valid Setext heading.
   - **Request**: Reset `paragraphOpen`, `inTable`, and `afterQuote` to `false` (and `listContentIndent` to `Infinity` when dedented) when a footnote definition opens or finishes, and add tests for `"Intro\n[^1]: Footnote\n\n===\n[ref]: /target"` and `"> Quote\n[^1]: Footnote\n\nNotes\n===\n[ref]: /target"`.
   - **If declined**: Standalone `===` / `--` after a footnote definition collects non-definition paragraph lines into shared `definitions` (a new defect caused by the change), and real Setext headings after a blockquote or table followed by a footnote definition fail to collect their definitions.

2. **Substantive — `packages/shared/src/markdownChunks.ts:709-714` (`continuesTable`)**: `continuesTable` requires `sourceLines[lineIndex - 1]!.includes("|")` and does not check that the paragraph is a single header line or that header and delimiter column counts match (with escaped pipes ignored), as GFM §4.10 and `packages/shared/src/markdownLinks.ts:552-568` require. This causes two opposite defects:
   - **Regression on 1-column tables without a header pipe**: on `"Header\n| --- |\n===\n[ref]: /target"`, `sourceLines[0]` has no `"|"`, so `inTable` stays `false`, `===` is treated as a Setext heading, and table body row `[ref]: /target` is wrongly collected into `definitions` (whereas `base` returned `""`; in `markdownFlowLineLookup` over a >16 KB file, `"Header\n| --- |\n===\n    \`\`\`"` is also wrongly cached as `"indented-code"`).
   - **Missed Setext headings on non-table pipe paragraphs**: `"a | b\n| --- |\n===\n[ref]: /target"` (2 cells vs 1 cell), `"Intro\na | b\n| --- | --- |\n===\n[ref]: /target"` (a GFM table cannot interrupt a multi-line paragraph), and `"a \\| b\n--- | ---\n===\n[ref]: /target"` (escaped pipe) are all paragraphs turned into Setext headings by `===`, yet `continuesTable` marks them as tables and returns `""`.
   - **Request**: Track whether the open paragraph is still a single candidate header line, validate GFM table delimiter/header column counts (matching `packages/shared/src/markdownLinks.ts:552-568`, including 1-column unpiped headers), and add tests for `"Header\n| --- |\n===\n[ref]: /target"`, `"a | b\n| --- |\n===\n[ref]: /target"`, `"Intro\na | b\n| --- | --- |\n===\n[ref]: /target"`, and `"a \\| b\n--- | ---\n===\n[ref]: /target"`.
   - **If declined**: 1-column GFM tables with unpiped headers suffer a regression where body rows are leaked into shared link definitions, and valid Setext headings whose text contains pipes fail to resolve following definitions.

3. **Substantive — `packages/shared/src/markdownChunks.ts:684` (concerns `chunked Markdown footnotes > treats indented code immediately after a Setext heading as literal when scanning footnote references`)**: On a single-hyphen Setext heading (`"Notes\n-\n    code[^a]"`), `LIST_ITEM_START.test("-")` at `:684` evaluates to `true` and sets `inList = true` before `setextHeading` is computed. On the next line (`"    code[^a]"`), `else if (!inList && (first || afterBlankLine || afterHeading))` at `:685` does not run, so `inIndentedCode` stays `false` and `[^a]` inside indented code is wrongly scanned as a footnote reference (returning `["1", "a"]` instead of `["1"]`).
   - **Request**: Do not set `inList = true` at `:684` when `line` is a Setext underline (or an empty `-` that cannot interrupt an open paragraph), and cover both `"==="` and `"-"` in `chunked Markdown footnotes > treats indented code immediately after a Setext heading as literal when scanning footnote references`.
   - **If declined**: Indented code immediately after a single-hyphen Setext heading is misclassified as footnote-bearing prose, producing bogus footnote references and wrong numbering in chunked previews.

4. **Substantive — `packages/shared/src/markdownChunks.ts:868` (`afterQuote`)**: `afterQuote = BLOCK_QUOTE.test(line) || (afterQuote && paragraphOpen)` sets `afterQuote = true` unconditionally on any blockquote line, even when the blockquote ends with no open paragraph (`">"`, `"> # Heading"`, `"> ---"`). In CommonMark §5.1, lazy continuation applies only to an open paragraph inside a blockquote, so `">\nNotes\n===\n[ref]: /target"` and `"> # Heading\nNotes\n===\n[ref]: /target"` close the blockquote on `Notes` and make `Notes\n===` a top-level Setext heading; the code instead keeps `afterQuote = true` through `Notes` and returns `""`.
   - **Request**: Set `afterQuote` only when the blockquote line can leave a paragraph open (i.e., its content after `>` is non-blank and does not open a non-paragraph block), and add a test such as `"> # Heading\nNotes\n===\n[ref]: /target"` (or `">\nNotes\n===\n[ref]: /target"`).
   - **If declined**: Link definitions immediately after a Setext heading that follows an empty blockquote or a blockquote ending in a heading or rule are silently dropped.

5. **Substantive — `packages/shared/src/markdownChunks.ts:814` (`listContentIndent`)**: The reset condition `else if (dedented && !blank && (afterBlankLine || afterFence || opensNonParagraph(line)))` omits `!paragraphOpen`. In CommonMark §5.2, dedented prose can be a lazy continuation only while a paragraph is open inside the list item; after a list item containing a non-paragraph block (`"- # Heading\nNotes\n===\n[ref]: /target"` or `"- ---\nNotes\n===\n[ref]: /target"`), `paragraphOpen` is `false`, so `Notes` closes the list and `Notes\n===` is a top-level Setext heading. Because `listContentIndent` remains `2`, `setextHeading` stays `false` and `definitions` is `""`.
   - **Request**: Include `!paragraphOpen` in the `listContentIndent = Infinity` reset condition at `:814`, and add a test such as `"- # Heading\nNotes\n===\n[ref]: /target"`.
   - **If declined**: Link definitions immediately after a Setext heading that follows a list item ending in a heading, rule, quote, or indented code block are silently dropped.

6. **Substantive — `packages/shared/src/markdownChunks.test.ts:489-512`**: Under `test-authoring` §4 (*One case per equivalence partition* and *A bug fix is tested over the rule the bug broke*), the negative underline-syntax cases test 4-space indentation, trailing text, and mixed `=-`, but leave the invalid partition of internal whitespace (`"Notes\n= =\n[ref]: /target"` or `"Notes\n- -\n[ref]: /target"`) untested. CommonMark §4.3 forbids internal spaces in a Setext underline (unlike `THEMATIC_BREAK`, which allows `- - -`), so a wrong `SETEXT_UNDERLINE` patterned after `THEMATIC_BREAK` (`(?:=[ \t]*)+`) would pass every existing test.
   - **Request**: Add a row to `splitMarkdown > does not collect a link definition after %s` for an underline with internal spaces, e.g. `["an underline with internal spaces", "Notes\n= =\n[ref]: /target"]`.
   - **If declined**: A regex change permitting internal whitespace in Setext underlines (matching `THEMATIC_BREAK`) goes undetected.

7. **Substantive — `packages/shared/src/markdownChunks.test.ts:470`**: The row `["an equals underline", "Notes\n===\n[ref]: /target"]` (`splitMarkdown > collects a link definition immediately after an equals underline`) has no wrong implementation of the changed behavior that fails it while passing the other tests: single-line line-0 equals underlines are exercised by `"a single equals underline"` (`:469`), and unindented LF `===` underlines are exercised by `"a multi-line Setext heading"` (`:477`), `"a Setext heading whose text contains a pipe"` (`:478`), `:479-484`, and `withMarkdownDefinitions > resolves a reference link in an earlier chunk when its definition follows a Setext heading` (`:536-546`). Because its expectation fails on `base`, it is not a control under `test-authoring` §7.
   - **Request**: Remove the redundant row `["an equals underline", "Notes\n===\n[ref]: /target"]` from `splitMarkdown > collects a link definition immediately after %s` (its case is already covered by `"a single equals underline"`, `"a Setext heading whose text contains a pipe"`, and `withMarkdownDefinitions > resolves a reference link in an earlier chunk when its definition follows a Setext heading`).
   - **If declined**: The row fails and must be edited together with the overlapping `===` cases on every behavior change without catching any distinct defect.

## Item 3a: level, placement, and the environment

none. All added tests are small, in-process Vitest tests in `packages/shared/src/markdownChunks.test.ts`, placed beside the nearest existing tests of the same unit and concern, reusing the existing `html` helper and writing structurally distinct Markdown inputs inline with no environment skips (`test-authoring` §3, §7, §9).

## Item 4: names by content, not by position

none. Checked every added `it` title, `it.each` case label, and inline comment in `packages/shared/src/markdownChunks.test.ts` and `packages/shared/src/markdownChunks.ts`; all name their inputs and scenarios by content rather than ordinal or position.

## Item 5: the failure report

none. Checked every added assertion in `packages/shared/src/markdownChunks.test.ts` against `test-authoring` §7 and `references/javascript/vitest.md`; all use operand-printing matchers (`toBe`, `toEqual`, `toHaveLength`, `toContain`) with actual before expected, unique `%s` case names, and `expect.soft` for grouped assertions on the multi-chunk result (`:541-545`).

## Item 6: what the writer says it verified

1. **Substantive — `packages/shared/src/markdownChunks.test.ts:307` (and `:468-487`, `:536-546`, `:871-891`; commit `245b8a8d`)**: Neither a red run of the added Vitest regression tests on `base` (nor a test-first commit) nor a mutation verdict is carried by the change or stated in `TASK.md`. Commit `245b8a8d` combines the fix and tests in one commit with a subject-only message, and `TASK.md` records only an ad-hoc repro on `origin/main` via `splitMarkdown`/`@pierre/words` for the multi-chunk `===` fixture rather than a failing test-runner output (file and line) for the added tests (`test-authoring` §1, §5 *A regression test never seen red*).
   - **Request**: Supply the failing output (with file and line) of the added regression tests run on `base`, a test-first commit ahead of the fix, or a mutation verdict over the diff.
   - **If declined**: There is no recorded evidence that the new regression tests actually fail on `base` for the bug's symptom.

## Item 7: siblings of the change

Checked all callers of `splitMarkdownBlocks` (`splitMarkdown` at `packages/shared/src/markdownChunks.ts:505` and `markdownFlowLineLookup` at `:62`), all callers of `splitMarkdown` (`apps/web/src/components/files/FilePreviewPanel.tsx:1236`, `apps/web/src/components/files/fullFileText.ts:82`, `apps/mobile/src/features/files/FileMarkdownPreview.tsx:274`), sibling Markdown scanners (`packages/shared/src/markdownLinks.ts`, `packages/shared/src/threadLinks.ts`, `apps/web/src/components/chat/markdownStreamBlocks.ts`), other `ATX_HEADING`/`THEMATIC_BREAK` checks in `packages/shared/src/markdownChunks.ts` (`opensNonParagraph`, `endsDefinitionRun`, `interruptsFootnoteDefinition`, `cutPoint`, and the `flowParser` lookahead), and `docs/`. None of the external callers or sibling scanners shares the defect, and no documentation states the old behavior. (`markdownFlowLineLookup` inherits the `continuesTable` and footnote-leak defects from `splitMarkdownBlocks`, already filed under Item 3.)

1. **Taste — `packages/shared/src/markdownChunks.ts:796` (and `SETEXT_EQUALS` at `:51`)**: `if (afterPlainProse && SETEXT_EQUALS.test(line)) closedBlock = true;` is now redundant dead code: whenever `afterPlainProse && SETEXT_EQUALS.test(line)` holds, `setextHeading` is already `true` and sets `afterHeading = true`, which feeds the same `startsDedentedBlock` disjunction at `:660` (the only consumer of `afterClosedBlock`).
   - **Request**: Remove `SETEXT_EQUALS` (`:51`) and the redundant `SETEXT_EQUALS.test(line)` branch at `:796`.
   - **What the alternative improves**: Keeps one single Setext-underline regex (`SETEXT_UNDERLINE`) and one block-closing path (`setextHeading`) in `markdownChunks.ts` instead of two overlapping checks.

## Item 8: cases added at one site

none. One non-test member (`splitMarkdownBlocks` in `packages/shared/src/markdownChunks.ts`) was collected manually over `base..HEAD` (no pull request merge base or `cross-review` round record was handed over, and `root-cause-fix` is not installed) and stopped at the screen with 1 change, below the 3-change threshold.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Footnote definitions do not reset `paragraphOpen`, `inTable`, or `afterQuote`, causing false Setext headings after a footnote and missed Setext headings after a quote/table + footnote | Substantive | `packages/shared/src/markdownChunks.ts:691` | 3 |
| `continuesTable` misses 1-column unpiped-header GFM tables and misclassifies non-table pipe paragraphs (mismatched column count, multi-line paragraph, escaped pipe) | Substantive | `packages/shared/src/markdownChunks.ts:709` | 3 |
| Single-hyphen Setext underline (`-`) sets `inList = true` in footnote scanning, so indented code immediately after it is scanned as prose | Substantive | `packages/shared/src/markdownChunks.ts:684` | 3 |
| `afterQuote` stays `true` after a blockquote line with no open paragraph, suppressing a following top-level Setext heading | Substantive | `packages/shared/src/markdownChunks.ts:868` | 3 |
| `listContentIndent` is not reset on dedented prose when `paragraphOpen` is `false`, suppressing a following top-level Setext heading | Substantive | `packages/shared/src/markdownChunks.ts:814` | 3 |
| Invalid Setext-underline partition with internal spaces (`= =` / `- -`) is untested | Substantive | `packages/shared/src/markdownChunks.test.ts:489` | 3 |
| Redundant row `["an equals underline", "Notes\n===\n[ref]: /target"]` has no unique failing wrong implementation | Substantive | `packages/shared/src/markdownChunks.test.ts:470` | 3 |
| No red run of the added regression tests on `base` and no mutation verdict are stated | Substantive | `packages/shared/src/markdownChunks.test.ts:307` | 6 |
| `SETEXT_EQUALS` (`:51`) and its check at `:796` are redundant with `setextHeading` | Taste | `packages/shared/src/markdownChunks.ts:796` | 7 |

`scripts/comment-drift.py` (including `--history`) parses only JVM languages and did not parse the changed TypeScript files (so changed members and history were inspected manually), and the skills `jsdoc-authoring`, `english-developer-style`, `change-description-authoring`, and `root-cause-fix` were not installed.
