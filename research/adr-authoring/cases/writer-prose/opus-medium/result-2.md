## Request 1

### File: docs/adr/0001-d2-for-diagrams.md

````markdown
# Keep diagrams as D2 source files and render them in `make docs`

## Status

Proposed

## Context

A writer draws a wiring diagram in a desktop editor, exports a PNG, and commits only the PNG. The drawing stays on the
writer's laptop. In the last audit, 14 of 60 diagrams showed an older crane than the text beside them, and nobody could
edit them.

Crane operators read the PDF in the cab, where there is no network, so every diagram has to be in the PDF.
`tools/pdf-export` turns the built pages into the PDF files and runs no JavaScript.

## Decision

We will write each diagram as a D2 source file, and `make docs` will render it for both the website and the PDF.

### Terms

- **diagram**: a drawing that a writer makes for a page under `manual/`, such as a wiring diagram. A photo or a
  screenshot is not a diagram, even with labels or arrows drawn on it.

### Rules

#### Source files

- **R1** (`manual`). The source of a diagram is a `.d2` file in the same directory as a page that shows the diagram.
- **R2** (`manual`). No exported or rendered picture of a diagram is committed, whatever its format.

#### Rendering

- **R3** (`docs-build`). `make docs` renders each `.d2` file under `manual/` to SVG.
- **R4** (`docs-build`, `pdf-export`). Wherever a page shows a diagram, both the website and the PDF of the manual
  contain the SVG that `make docs` rendered from the diagram's `.d2` file.

### Implementation notes

Adds no requirement. To move an existing diagram, add its `.d2` file, show it on the page, and delete the PNG in the
same pull request. The [D2 manual](https://d2lang.com/tour/man) lists the command-line options.

### Alternatives considered

- **A1. Mermaid diagrams drawn in the reader's browser.** Rejected by R4: in the PDF, the diagrams came out as source
  text.
- **A2. A PNG exported from a desktop editor.** This record reverses that practice. Rejected by R1 and R2: only the
  writer who has the drawing can edit it.

## Consequences

Negative:

- The `docs` job takes 49 s instead of 41 s, measured on the 60 existing diagrams. We accept 8 s more on every pull
  request because a diagram then changes in the same pull request as the text it belongs to.

## Open points

- **O1.** Does the decision cover every drawing that a writer makes for a page, or only wiring diagrams? The record
  assumes every drawing. @manuals-lead decides. The answer affects the term **diagram**, and with it R1, R2, R3, and
  R4.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-d2-for-diagrams.md`, the first record in the repository. Its status is `Proposed` until @manuals-lead accepts it and the open point is settled.

Questions:

1. **For @manuals-lead:** does the decision cover every drawing a writer makes, or only wiring diagrams? Your notes mention both "diagrams" and "a wiring diagram". I assumed every drawing, and excluded photos and screenshots (ADR-0001 O1).
2. **For you:** did anyone try rendering Mermaid to SVG during the build? The record rejects Mermaid only as drawn in the reader's browser, and an approver may ask about this variant. If you tried it, send me the result and I'll add it.

No existing check that I know of confirms these rules, so the record has no **Confirmation** section. Until there is one, reviewers have to catch a committed PNG (ADR-0001 R2) or a missing `.d2` file (ADR-0001 R1) themselves.

I left out three things from your notes:

- **The D2 options:** the record links to the D2 manual instead, because a copied list would go out of date.
- **The draft history from PR #412:** nobody needs it to understand the decision.
- **"We now have a tool that renders diagrams":** this only repeats the decision. The actual gain, changing a diagram together with its text, is given as the reason for accepting the extra 8 s.

## Request 2

### File: docs/adr/0001-weekly-duty-in-manuals-help.md

````markdown
# Put one writer on duty in `#manuals-help` for a whole week

## Status

Accepted

### Date

2026-12-01

## Context

Service engineers have had no chat channel for questions about the manuals. A question about a crane often takes several
days of back and forth, with photos from the site.

## Decision

On January 11, 2027, we will open the chat channel `#manuals-help`, where service engineers can ask about any manual.
One writer will be on duty there for a whole week, Monday to Friday, and then the next writer in the alphabet will take
over. The team's calendar shows who is on duty when, and nothing about the schedule goes into the repository.

### Justification

With a whole week on duty, one writer can usually see a question through from start to end.

## Consequences

Negative:

- The writer on duty plans half as many pages for that week. We accept this to have a writer available in the channel.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-weekly-duty-in-manuals-help.md`, the first record in the repository. Its status is `Accepted`, dated 2026-12-01, because the whole team signed it off and nothing is open.

- **Year:** your notes say "January 11". I wrote January 11, 2027, the first one after the sign-off, which is a Monday. Please correct it before the merge if you meant another year.
- **No numbered rules:** the decision is about how the team works and leaves no trace in the repository, so there is nothing to check a pull request against.
