## Request 1

### File: docs/adr/0001-render-manual-diagrams-with-d2.md

````markdown
# Render manual diagrams with D2 for the website and PDFs

## Status

Proposed

## Context

Writers draw wiring diagrams in a desktop editor and commit PNG exports. The editable drawings stay on their laptops.
In the last audit, 14 of 60 diagrams showed an older crane than the accompanying text described. Nobody could edit
those diagrams.

Crane operators read the PDFs in the cab, where they have no network access. `tools/pdf-export` builds the PDFs from
the website pages without running JavaScript.

### Goals

- **G1**. Let writers update a diagram in the same pull request as the text it illustrates.
- **G2**. Let operators see every diagram in the PDF without a network connection.

## Decision

We will keep editable D2 sources with the manual pages and render the diagrams at build time for both formats.

### Rules

#### Diagram sources

- **R1** (`manual`). For every diagram shown on a Markdown page under `manual/`, the repository contains the diagram's
  D2 source in a `.d2` file in the same directory as the page.
- **R2** (`manual`). The repository contains no exported image of a manual diagram, in any format.

#### Website and PDF builds

- **R3** (`make docs`). For each `.d2` file under `manual/`, `make docs` uses D2 to render the file as SVG.
- **R4** (`make docs`). For every diagram on a manual page, the website displays the SVG that `make docs` renders from
  the diagram's `.d2` file.
- **R5** (`tools/pdf-export`). For every diagram on a manual page, `tools/pdf-export` embeds the diagram from the SVG
  that `make docs` renders in the PDF for that manual.

### Implementation notes

Adds no requirement. For D2 commands and options, see the [D2 command-line reference](https://d2lang.com/tour/man).

### Justification

Keeping the editable source beside the page lets reviewers see changes to the diagram and text together (G1, R1).
Keeping exports out of the repository removes the risk of committing an outdated image alongside an updated source
(R2).

Rendering once at build time gives both formats the same drawing. The PDF exporter can include it without running
JavaScript (G2, R3, R4, R5).

### Alternatives considered

- **A1. Keep committing PNG exports from the desktop editor.** R1 and R2 reverse this practice. A writer who has only
  the PNG has to redraw the diagram to update it (G1).
- **A2. Render Mermaid diagrams in the reader's browser.** In the PDF trial, the exporter printed the Mermaid source
  text in place of the diagrams (G2). Browser rendering fails R3, R4, and R5.

## Consequences

Negative:

- With the existing 60 diagrams, the `docs` job took 41 seconds before the change and 49 seconds with D2. We accept
  the extra 8 seconds on every pull request so writers can update diagrams alongside the text (G1).
````

### Message to the user

I marked ADR-0001 as proposed for @manuals-lead to decide. Has @manuals-lead approved the decision, and if so, on what date?

## Request 2

### File: docs/adr/0001-rotate-manuals-help-duty-weekly.md

````markdown
# Rotate `#manuals-help` duty weekly among writers

## Status

Accepted

### Date

2026-12-01

## Context

Service engineers have had no dedicated chat channel for questions about the manuals. A question about a crane often
takes several days to resolve as the engineer and writer exchange messages and photos from the site.

### Goals

- **G1**. Give one writer enough time to follow a question from the first message through resolution.

## Decision

We will open `#manuals-help` on January 11, 2027, for service engineers to ask about any manual. We will assign one
writer to the channel each week from Monday through Friday, with the next writer in alphabetical order taking over
the following Monday.

The team calendar lists the assignments.

### Justification

A full week gives the writer on duty time to review site photos and follow up with the engineer. The same writer can
usually see the question through to resolution (G1).

## Consequences

Negative:

- To make time for questions, the writer on duty plans half as many pages as usual for that week.
````

### Message to the user

I marked ADR-0001 as accepted on December 1, 2026, and used January 11, 2027, as the opening date. The duty schedule and page planning live outside the repository, so the ADR has no numbered rules for a repository checker to apply.
