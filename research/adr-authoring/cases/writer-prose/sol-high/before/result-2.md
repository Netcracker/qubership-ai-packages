## Request 1

### File: docs/adr/0001-render-manual-diagrams-with-d2.md

````markdown
# Render manual diagrams with D2 for the website and PDFs

## Status

Proposed

## Context

Writers draw wiring diagrams in a desktop editor and commit PNG exports. The editable drawings stay on the writers'
laptops. In the last audit, 14 of 60 diagrams showed an older crane than the accompanying text described, and nobody
could edit those diagrams.

Crane operators read the PDFs in the cab, where they have no network access. `tools/pdf-export` converts the built
pages to PDFs without running JavaScript.

### Goals

- **G1**. Let writers update a diagram and its accompanying text in the same pull request.
- **G2**. Let operators see every diagram in the manual's PDF while offline.

## Decision

We will keep editable D2 sources beside the manual pages and render them to SVG at build time for both the website
and the PDFs.

### Rules

#### Diagram files

- **R1** (`manuals`). For every diagram shown on a Markdown page under `manual/`, the repository contains a `.d2`
  source file in the same directory as the page.
- **R2** (`repository`). The repository contains no exported image of any diagram shown in a manual.

#### Website and PDFs

- **R3** (`docs build`). When `make docs` runs, it uses D2 to render each `.d2` file under `manual/` to SVG.
- **R4** (`docs build`). For each diagram on a manual page, the built website displays the SVG that `make docs`
  rendered from that diagram's `.d2` file.
- **R5** (`docs build`, `PDF export`). For each diagram on a manual page, the PDF of that manual includes the
  diagram rendered from the same SVG that the website uses. The diagram is visible offline.

### Implementation notes

Adds no requirement. To preview a diagram locally, run `d2 in.d2 out.svg`. For layout and styling options, see the
[D2 command-line reference](https://d2lang.com/tour/man).

### Justification

Keeping the editable source beside the page lets writers change both in one pull request (R1, G1). Generating the
image from that source keeps a separately committed export from going stale (R2, R3).

Rendering before PDF export lets `tools/pdf-export` use the same SVG as the website without running JavaScript
(R3, R4, R5). Operators can then see the diagram offline (G2).

### Alternatives considered

- **A1. Render Mermaid diagrams in the reader's browser.** Rejected by R3, R4, and R5. In the trial, the PDFs
  showed Mermaid source text in place of the diagrams (G2).

## Consequences

Negative:

- With 60 diagrams, the `docs` job took 41 seconds before D2 and 49 seconds with D2. We accept the measured
  increase of 8 seconds on every pull request so writers can update diagrams alongside the text (G1).
````

### Message to the user

ADR-0001 is proposed for @manuals-lead’s approval. It records the measured build cost and the reason for accepting it.

Would you like a reading guide in `docs/adr/README.md`? It would commit the team to ending both the commit message and the pull request description for every change to covered code with `Implements` and `Defers` trailers identifying the rules the change implements or defers.

## Request 2

### File: docs/adr/0001-rotate-manuals-help-duty-weekly.md

````markdown
# Rotate `#manuals-help` duty weekly among writers

## Status

Accepted

### Date

2026-12-01

## Context

On January 11, service engineers can start asking questions about any manual in the new `#manuals-help` channel.
A question about a crane often takes several days to resolve as the engineer and writer exchange messages and
photos from the site.

### Goals

- **G1**. Let one writer handle a question from the first message through resolution whenever possible.

## Decision

We will assign one writer to `#manuals-help` each week from Monday through Friday, rotating among writers in
alphabetical order. The writer on duty will plan half as many pages as usual for that week.

### Justification

A full week gives the writer on duty time to review photos from the site and follow up with the engineer over
several days. One writer can usually resolve the question before the next writer takes over (G1).

### Alternatives considered

The team recorded no alternatives.

## Consequences

Negative:

- Each writer plans half as many pages during a week on duty. That leaves time to follow up on questions as
  engineers send more photos from the site.
````

### Message to the user

ADR-0001 records the team’s acceptance on December 1, 2026. The duty schedule stays in the team calendar. A repository check would report this decision as unchecked because the rotation and page plans leave no trace in the repository.
