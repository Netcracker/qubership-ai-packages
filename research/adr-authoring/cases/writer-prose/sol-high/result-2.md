## Request 1

### File: docs/adr/0001-render-manual-diagrams-with-d2.md

````markdown
# Render manual diagrams with D2 at build time

## Status

Proposed

## Context

Writers draw wiring diagrams in a desktop editor and commit the exported PNGs. The editable drawings stay on the
writers' laptops. At the last audit, 14 of 60 diagrams showed an older crane model than the accompanying text described,
and nobody could edit those diagrams.

Crane operators read the manuals as PDFs in the cab, where they have no network access. The repository's
`tools/pdf-export` converts the built pages to PDF without running JavaScript.

### Goals

- **G1**. Let writers update a diagram and its accompanying text in the same pull request.
- **G2**. Let operators see every diagram in the PDF without a network connection.

## Decision

We will keep editable diagram sources with the manual pages and use D2 to render them for both the website and the
PDFs.

### Terms

- **Manual page**: a Markdown file under `manual/`.
- **Diagram**: a drawing that a manual page shows to explain a crane's parts, connections, or operation, including
  wiring diagrams.

### Rules

#### Diagram sources

- **R1** (`manual`). For every diagram a manual page shows, the repository contains its editable source as a `.d2`
  file in the same directory as the page.
- **R2** (`manual`). The repository contains no exported image of a diagram, in any format or directory.

#### Documentation build

- **R3** (`docs build`). When `make docs` runs, it uses D2 to render every `.d2` file under `manual/` to SVG.
- **R4** (`docs build`). For every diagram a manual page shows, the website uses the SVG that `make docs` rendered
  from that diagram's `.d2` file.
- **R5** (`docs build`, `tools/pdf-export`). For every diagram a manual page shows, the PDF for that manual includes
  the diagram from the same SVG that the website uses.

### Implementation notes

Adds no requirement. For an existing PNG, check the drawing against the crane model the page describes before
redrawing it in D2. To preview the result locally, run `d2 in.d2 out.svg`. See the [D2 command-line reference](https://d2lang.com/tour/man).

### Justification

Keeping the source beside the page lets reviewers compare changes to the diagram and text in one pull request
(G1, R1). Generating the image from that source at build time removes the need for a writer to export and commit a
fresh image after each edit (R2, R3). The PDF exporter can include the rendered diagram without running a browser
(G2, R5).

### Alternatives considered

- **A1. Continue committing PNGs from the desktop editor.** The repository would still lack the editable drawings
  that writers need to correct the diagrams found in the audit (G1, R1, R2).
- **A2. Render Mermaid diagrams in the reader's browser.** In the PDF trial, the diagrams appeared as source text
  because `tools/pdf-export` runs no JavaScript (G2, R5).

## Consequences

Negative:

- With 60 diagrams, the `docs` job took 49 seconds with D2, up from 41 seconds before. We accept the extra 8 seconds
  on every pull request so writers can update diagrams alongside the text they illustrate (G1).
````

### Message to the user

ADR-0001 is proposed for @manuals-lead’s approval. The `docs` job runs `make docs` on every pull request, but the notes identify no checks that verify the diagram rules. I left the Confirmation section out.

## Request 2

### File: docs/adr/0001-rotate-manuals-help-duty-weekly.md

````markdown
# Rotate `#manuals-help` duty weekly among writers

## Status

Accepted

### Date

2026-12-01

## Context

The team will open `#manuals-help` on January 11 so service engineers can ask about any manual. A question about a
crane often takes several days to resolve as the engineer and writer exchange messages and photos from the site.

## Decision

We will assign one writer to `#manuals-help` from Monday through Friday each week. The next writer in alphabetical
order takes over the following Monday. The team calendar lists the assignments.

### Justification

A full week on duty usually gives one writer enough time to follow a question from the first message through
resolution.

## Consequences

Negative:

- The writer on duty plans half as many pages as usual for that week to leave time for questions.
````

### Message to the user

ADR-0001 records the team’s December 1, 2026 approval. The team calendar holds the assignments, so a repository check would report this ADR as unchecked.
