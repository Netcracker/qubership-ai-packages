## Request 1

### File: docs/adr/0001-render-manual-diagrams-with-d2.md

````markdown
# Render manual diagrams with D2 for the website and PDFs

## Status

Proposed

## Context

Writers draw wiring diagrams in a desktop editor, commit the exported PNG, and keep the drawing on a laptop.
In the last audit, 14 of 60 diagrams showed an older crane model than the accompanying text described.
Nobody could edit those 14 diagrams.

Crane operators read the PDFs in the cab, where they have no network access. `tools/pdf-export` converts
the built pages to PDF without running JavaScript.

### Goals

- **G1**. Let writers update a diagram in the same pull request as the text it illustrates.
- **G2**. Let operators see every diagram in the manual offline.

## Decision

We will keep editable D2 sources with the manual pages and render the diagrams at build time for both
the website and the PDFs.

### Terms

- **Diagram**. Any diagram shown on a Markdown page under `manual/`, including wiring diagrams.
- **Exported image**. An image file produced by rendering a diagram, in any format.

### Rules

#### Diagram sources

- **R1** (`manual/`). Each diagram has a D2 source file with the `.d2` extension in the same directory
  as each Markdown page that shows it.
- **R2** (`manuals`, `docs build`, `tools/pdf-export`). The repository contains no committed exported
  images of diagrams.

#### Website and PDF builds

- **R3** (`docs build`). The diagram rendering step in `make docs` uses D2 to generate an SVG for
  each `.d2` file under `manual/`.
- **R4** (`docs build`). Each diagram on the website uses the SVG that `make docs` generates from
  that diagram's source.
- **R5** (`docs build`, `tools/pdf-export`). Each manual's PDF includes every diagram shown on its
  Markdown pages, using the same SVG that the website uses for each diagram.

### Implementation notes

Adds no requirement. For a diagram whose original drawing is unavailable, use the manual text and the
wiring details for the crane model it describes to recreate the drawing. For local previews, see the
[D2 command-line reference](https://d2lang.com/tour/man).

### Justification

Keeping the editable source beside the page lets reviewers compare changes to the drawing and the text
in one diff (G1, R1, R2). Rendering once gives both outputs the same drawing and lets the PDF exporter
include it without running JavaScript (G2, R3, R4, R5).

### Alternatives considered

- **A1. Continue committing PNG exports from the desktop editor.** R1 and R2 replace this practice.
  A writer who has only the repository cannot edit the original drawing when the crane changes (G1).
- **A2. Render Mermaid diagrams in the reader's browser.** R3, R4, and R5 rule out this approach.
  In the trial, the PDF showed Mermaid source text in place of the diagrams (G2).

## Consequences

Negative:

- With 60 diagrams, the `docs` job took 49 s with D2, up from 41 s. We accept the extra 8 s on every
  pull request so writers can update the diagram and text together (G1).
````

### Message to the user

ADR-0001 is **Proposed** pending sign-off from @manuals-lead. The `docs` job runs `make docs` on every pull request. The notes identify no check that verifies the diagrams in the finished PDFs, so I left out the Confirmation section.

### File: docs/adr/0001-rotate-manuals-help-duty-weekly.md

````markdown
# Rotate writer duty in `#manuals-help` each week

## Status

Accepted

### Date

2026-12-01

## Context

Service engineers can ask about any manual in `#manuals-help`. A question about a crane often takes
several days of discussion as engineers share photos from the site.

## Decision

We will assign one writer to `#manuals-help` from Monday through Friday each week, then rotate to
the next writer in alphabetical order. We will keep the schedule in the team's calendar.

### Justification

A full week on duty usually gives one writer enough time to follow a question from the first message
through resolution.

## Consequences

Negative:

- The writer on duty plans half as many pages as usual that week to leave time for questions and
  follow-up with service engineers.
````

### Message to the user

ADR-0001 records the team's **Accepted** decision dated 2026-12-01. The January 11 channel launch is a scheduling detail, so I left it out of the ADR. The rotation has no repository files or configuration to check, so a change review will report the record as unchecked.
