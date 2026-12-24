## Request 1

### File: docs/adr/0001-render-manual-diagrams-with-d2.md

````markdown
# Render manual diagrams with D2 for the website and PDFs

## Status

Proposed

## Context

Writers draw wiring diagrams in a desktop editor and commit PNG exports. The editable drawings stay on their laptops.
In the last audit, 14 of 60 diagrams showed an older crane than the accompanying text described. Nobody could edit
those 14 diagrams.

Crane operators read the PDFs in the cab, where they have no network access. The repository’s `tools/pdf-export`
converts the built pages to PDF without running JavaScript.

### Goals

- **G1**. Let writers update a diagram and its accompanying text in the same pull request.
- **G2**. Let operators see every diagram in the PDF without a network connection.

## Decision

We will keep editable D2 sources beside the manual pages and render them to SVG at build time for both the website
and the PDFs.

### Terms

- **Manual page**: a Markdown file under `manual/`.
- **Diagram**: a drawing that a manual page displays or references as a diagram, including a wiring diagram.
- **Diagram export**: an image file produced from a diagram source, including a PNG from a desktop editor or an SVG
  from D2.

### Rules

#### Diagram sources

- **R1** (`manual`). For every diagram on a manual page, the repository contains its `.d2` source file in the same
  directory as that page.
- **R2** (`manual`). The repository contains no committed diagram exports.

#### Website and PDF builds

- **R3** (`docs build`). When `make docs` runs, it uses D2 to render every `.d2` file under `manual/` to SVG.
- **R4** (`docs build`). For every diagram on a manual page, the built website displays the SVG that `make docs`
  rendered from that diagram’s `.d2` file.
- **R5** (`docs build`, `tools/pdf-export`). For every diagram on a manual page, the PDF for that manual displays
  the diagram from the same SVG that the website uses, with no network access required.

### Implementation notes

Adds no requirement. For R1 and R2, redraw existing PNG diagrams in D2 and compare each drawing with the crane
described on the page before removing the PNG. For R3, see the [D2 command-line reference](https://d2lang.com/tour/man).

### Justification

Keeping the editable source beside the page lets reviewers compare changes to the wiring with changes to the text
(G1, R1). Leaving exports out of version control removes a second copy that writers would otherwise have to update
(R2).

Rendering once during the build gives the PDF exporter a drawing it can include without running JavaScript
(G2, R3, R4, R5).

### Alternatives considered

- **A1. Continue committing PNG exports from the desktop editor.** The audit showed that writers could lose the
  ability to update a diagram when the source stayed on one laptop (G1). R1 and R2 replace this practice.
- **A2. Render Mermaid diagrams in the reader’s browser.** In the trial, the PDFs showed Mermaid source text in
  place of the drawings. Operators would have to interpret the source in the cab (G2). R3 and R5 rule out this
  approach.

## Consequences

Negative:

- The `docs` CI job took 41 seconds before the change and 49 seconds with D2 when measured on the same 60 diagrams.
  We accept the extra 8 seconds on every pull request so writers can change a diagram and its text together (G1).
````

### Message to the user

ADR-0001 is **Proposed** pending sign-off from @manuals-lead. Has @manuals-lead approved the decision? If so, on what date?

Would you like a reading guide for checking changes against the ADRs? Adding it would require every change to code under the paths it maps to end both its commit message and pull request description with the applicable `Implements` and `Defers` trailers.

## Request 2

### File: docs/adr/0001-rotate-manuals-help-duty-weekly.md

````markdown
# Rotate duty in `#manuals-help` weekly among writers

## Status

Accepted

### Date

2026-12-01

## Context

Service engineers have had no chat channel for questions about the manuals. A question about a crane often takes
several days to resolve as engineers and writers exchange messages and photos from the site.

### Goals

- **G1**. Let one writer follow a question from the first message through to resolution in most cases.

## Decision

Starting January 11, 2027, service engineers can ask about any manual in `#manuals-help`. We will assign one writer
to the channel each week from Monday through Friday. The next writer in alphabetical order takes over the following
Monday.

The team calendar lists the assignments. The writer on duty plans half as many pages as usual for that week.

### Justification

A full week gives the writer who first sees the question time to review photos from the site and follow up with the
engineer over several days (G1).
````

### Message to the user

ADR-0001 is **Accepted** as of December 1, 2026. I took January 11 to mean January 11, 2027, the first January 11 after sign-off.

A repository check would report this ADR as unchecked because the team calendar holds the assignments and the rotation leaves no trace in the repository.
