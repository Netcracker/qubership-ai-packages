# Final review: links defined after Setext headings (`base..HEAD`, `bd7faed`)

Not installed: the doc-comment skill, `english-developer-style`, `change-description-authoring`, `root-cause-fix`; the
items that cite them file only what the form itself states. No pull request text and no earlier report were handed
over. Findings come from reading the code; nothing was run.

## Item 1: comments consistent with the code and with each other

**Substantive. `packages/shared/src/markdownChunks.ts:715`**, "An underline below a table row or a list item's lazy
continuation is just text." The condition it explains, `listContentIndent === Infinity`, rejects every underline inside
a list, not only one below a lazy continuation. In `- Notes\n  ===\n  [guide]: /url` the underline sits at the item's
content column and is a real heading, so the definition after it is still not collected and an earlier `[guide]` stays
literal. The task puts lists out of scope, so the behavior may stay. If
declined, a reader takes the skipped heading for text and never learns that the reported symptom remains there.
Request: say that a real heading inside a list item is skipped too, as a known limit (or handle it).

The other comments hold. The one above `THEMATIC_BREAK` (a lone `===` is left out) is still true, and the `afterQuote`
comment says "may be", which matches its conservative condition. No coined terms.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| The reported document: definition collected, chunk 0 renders the link | `resolves a reference link in an earlier chunk when its definition follows a Setext heading` |
| `=`, `===`, `-`, `--` underlines; up to three spaces, trailing whitespace, CRLF | the five underline rows of `collects a link definition immediately after %s` |
| Standalone `--` / `===` stays text | `a standalone two-hyphen line`; `===` in the existing `collects link definitions outside code with fence indent %j` |
| Blockquotes, lists, loose-list continuations | the two blockquote rows and the two list-item rows of `does not collect a link definition after %s` |
| Tables, indented code, HTML blocks | the three table rows, `an underline after an indented code block`, and the type-6 and type-7 rows |

**Substantive. Commit `bd7faed`.** The message is one subject line about link definitions after "equals-sign headings".
These changes are claimed by no sentence of it:

- `-` and `--` underlines are recognized too.
- `setextHeading` calls `resetFlow` (`markdownChunks.ts:725-732`), which moves chunk cuts after a long Setext heading.
  `cuts at a heading after inline HTML following a long Setext heading` asserts this. The task statement does not
  mention it either.
- Indented code right after a Setext heading no longer counts as holding footnote references.

If declined, someone who traces a moved chunk boundary to this commit finds no sign that it was intended. Request: a
commit body that claims the three effects.

## Item 3: boundaries, partitions, and the negative control

The rule: a definition right after a Setext heading is collected, and a line that is not an underline of a top-level
paragraph starts no heading. Its axes are the underline's shape, the block above it, and the state left by earlier
blocks. The first two are well covered, with controls. Three gaps and one repeat:

**Substantive, a defect the change introduces. `packages/shared/src/markdownChunks.ts:692`.** The footnote branch, and
the footnote continuation and blank lines handled before it, skip the code that updates `paragraphOpen`, `inTable`, and
`afterQuote`. Before the change a stale `paragraphOpen` could not make a heading; now it can. Traced by reading:

- `Intro\n[^1]: note\n\n===\n[ref]: /target`. `paragraphOpen` is still true from `Intro` when the standalone `===` is
  reached, so it counts as a heading and `[ref]: /target` is collected. The expected `definitions` is `""`, which is
  what the base returns. The false definition is then prepended to every chunk.
- `> Quote\n[^1]: note\n\nNotes\n===\n[ref]: /target`. `afterQuote` survives the footnote and its blank line, so the
  real heading is missed. A table before the footnote does the same through `inTable`.

If declined, paragraph text turns into a link target for the whole preview. Request: clear the three flags when a
footnote definition starts, and add the first input to `does not collect a link definition after %s` and the second to
`collects a link definition immediately after %s`.

**Substantive, a defect the change introduces. `packages/shared/src/markdownChunks.ts:709`.** `continuesTable` requires
a pipe in both the header line and the delimiter row. GFM as `remark-gfm` parses it also accepts a one-column table
whose delimiter row is marked by a colon alone, or whose header has no pipe: `Status\n:---\n===\n[ref]: /target` and
`Status\n| --- |\n===\n[ref]: /target`. There `===` and the last line are table rows, but the code sees an open paragraph
and collects `[ref]`; the base did not. The parser behavior is from my knowledge of it, since the dependencies are not
in the checkout, so confirm it with `remark-gfm` first. The table rows of the suite all have two columns with pipes in
both lines. If declined, a table cell becomes a shared definition. Request: accept these delimiter rows, with both
inputs as rows of `does not collect a link definition after %s`.

**Substantive. `packages/client-runtime/src/pullRequestMarkdown.test.ts:267`.** `markdownFlowLineLookup` runs the same
scan, and `afterHeading` feeds its `startsDedentedBlock`. So a tab-indented `~~~` after a long paragraph underlined by
`--` or `-` is now indented code, where it was unknown before. Only the `===` form is tested there (`a long setext
heading`), and it passed before the change through `SETEXT_EQUALS`. If declined, dropping the hyphen form on this path
fails no test. Request: a row `` `${"a".repeat(17_000)}\n--\n\t~~~` `` beside it.

**Substantive, a repeated test. `packages/shared/src/markdownChunks.test.ts:470`.** The row `an equals underline`
(`Notes\n===\n[ref]: /target`) uses the heading, underline, and definition of `resolves a reference link in an earlier
chunk when its definition follows a Setext heading`, which also asserts `definitions`. The one difference, a heading on
the document's first line, is held by the `=`, `-`, and `--` rows. I found no wrong implementation that only this row
catches. If declined, both are edited and fail together. Request: remove the row.

The other added tests each have a wrong implementation of their own: a `={2,}` pattern, a dropped `afterQuote`, a table
flag kept for one row only, a missing `resetFlow`, a missing `!setextHeading` in `paragraphOpen`, and so on.

## Item 3a: level, placement, and the environment

none. All tests are in-process, sit in the `describe` block of the function they exercise, and need no service.

## Item 4: names by content, not by position

none. Row names, test names, and comments were read; "type-6" and "type-7" are CommonMark's own names.

## Item 5: the failure report

none. Every assertion compares values with `toBe`, `toEqual`, `toHaveLength`, or `toContain`, and the related checks
of the rendering test use `expect.soft`.

## Item 6: what the writer says it verified

none as a finding. The task statement gives the reported document's result on the base commit (`definitions === ""` and
a literal `[guide]`), but neither it nor the commit states a red run of the added tests or a mutation verdict.

## Item 7: siblings of the change

none beyond the findings on `markdownChunks.ts:715` and `pullRequestMarkdown.test.ts:267`. `splitMarkdown` has four
production call sites (web `FilePreviewPanel.tsx`, two in `fullFileText.ts`, mobile `FileMarkdownPreview.tsx`); all get
the fix from the shared function. The other Setext patterns (`markdownLinks.ts`, `threadLinks.ts`,
`markdownStreamBlocks.ts`) already accept both `=` and `-`.

## Item 8: cases added at one site

none. The range holds one commit, so no member reaches three changes.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Footnote definitions leave `paragraphOpen`, `inTable`, `afterQuote` stale | Substantive | `packages/shared/src/markdownChunks.ts:692` | 3 |
| One-column tables without pipes in both lines are taken for paragraphs | Substantive | `packages/shared/src/markdownChunks.ts:709` | 3 |
| The hyphen underline is untested through `markdownFlowLineLookup` | Substantive | `packages/client-runtime/src/pullRequestMarkdown.test.ts:267` | 3 |
| The row `an equals underline` repeats the rendering test | Substantive | `packages/shared/src/markdownChunks.test.ts:470` | 3 |
| The comment hides that real headings in list items are skipped | Substantive | `packages/shared/src/markdownChunks.ts:715` | 1 |
| The commit message leaves out three behavior changes | Substantive | commit `bd7faed` | 2 |

`comment-drift.py` printed nothing for this TypeScript change, with or without `--history`, so the comments and the
history were read by hand.
