## Request 1

### File: docs/adr/0001-render-manual-diagrams-with-d2.md

````markdown
# Keep diagram sources beside the manual pages and render them with D2

## Status

Proposed

## Context

Writers draw wiring diagrams in a desktop editor and commit the exported PNG files. The editable drawings stay on
the writers' laptops. In the last audit, 14 of 60 diagrams showed an older crane model than the accompanying text
described, and nobody could edit those diagrams.

Crane operators read the manuals as PDFs in cabs without network access. `make docs` builds the website and one PDF
per manual. [`tools/pdf-export`](../../tools/pdf-export) converts the built pages to PDF without running JavaScript.
The `docs` CI job runs `make docs` on every pull request.

### Goals

- **G1**. Let writers update a diagram and its accompanying text in the same pull request.
- **G2**. Let operators see every diagram in the PDF without a network connection.

## Decision

We will keep editable D2 sources beside the manual pages and render them during the build for both the website
and the PDFs.

### Terms

- **Diagram**: a drawing that a Markdown page under `manual/` displays as a diagram, including a wiring diagram.
- **Exported image**: an image file produced by rendering a diagram, including a PNG from a desktop editor or an SVG
  from D2.

### Rules

#### Diagram files

- **R1** (`manual`). For every diagram a page displays, the repository contains its editable `.d2` source file in
  the same directory as the page.
- **R2** (`repository`). The repository contains no exported images of diagrams.

#### Website and PDFs

- **R3** (`docs build`). When `make docs` runs, it uses D2 to render every `.d2` file under `manual/` to SVG.
- **R4** (`website`). For every diagram on a manual page, the website displays the SVG that `make docs` rendered
  from the diagram's `.d2` file.
- **R5** (`PDF export`). For every diagram on a manual page, `tools/pdf-export` embeds the SVG that `make docs`
  rendered from the diagram's `.d2` file in the PDF for that manual.

### Implementation notes

Adds no requirement. To try the rendering step in R3 on a single file, run `d2 in.d2 out.svg`. See the
[D2 command-line reference](https://d2lang.com/tour/man) for rendering options.

### Justification

Keeping the editable source beside the page lets writers review changes to the diagram and text together
(R1, G1). Generating the image from that source avoids a second file that writers would have to update
after each edit (R2, R3).

D2 renders the diagram before PDF export, so the exporter needs no JavaScript to include it (R3, R5, G2).
Using the same SVG on the website and in the PDF gives readers the same drawing in both formats (R4, R5).

### Alternatives considered

- **A1. Commit PNG files exported from a desktop editor and keep the drawings on writers' laptops.** This was
  the previous approach. When the drawing was unavailable, another writer couldn't update the diagram alongside
  the text (R1, R2, G1).
- **A2. Render Mermaid diagrams in the reader's browser.** In the trial, the PDF showed the Mermaid source text
  in place of each diagram. The PDF exporter runs no JavaScript, so the browser never renders the diagram for
  the PDF (R3, R5, G2).

## Consequences

Negative:

- With the 60 diagrams in the audit, the `docs` job took 49 seconds with D2 and 41 seconds before the change.
  We accept the measured increase of 8 seconds per pull request so writers can update diagrams alongside the
  text they describe (R1, R3, G1).
````

### Message to the user

ADR-0001 is proposed pending sign-off from @manuals-lead. Does @manuals-lead approve the decision, and what date should I record for acceptance?

Would you like a reading guide for checking changes against ADRs? It would require every change under the paths it covers to end both the commit message and the pull request description with `Implements` and `Defers` trailers.

## Request 2

### File: docs/adr/0001-rotate-manuals-help-duty-weekly.md

````markdown
# Rotate writer duty in `#manuals-help` each week

## Status

Accepted

### Date

2026-12-01

## Context

Service engineers have had no dedicated chat channel for questions about the manuals. A question about a crane
often takes several days of discussion and includes photos from the site.

### Goals

- **G1**. Give one writer enough time to follow a question from the first message through to an answer.

## Decision

We will open `#manuals-help` on January 11 so service engineers can ask about any manual. One writer will cover
the channel from Monday through Friday each week, and the next writer in alphabetical order will take over the
following Monday.

The team calendar lists the duty assignments.

### Justification

A full week gives the writer who first sees a question time to review site photos and follow up with the engineer.
That writer can usually see the question through to an answer (G1).

## Consequences

Negative:

- The writer on duty plans half as many pages as usual for that week to leave time for questions and follow-up
  (G1).
````

### Message to the user

ADR-0001 records the team’s acceptance on December 1, 2026. A repository check will report the decision as unchecked because the duty schedule lives in the team calendar.
